"""Local read-only CLI for the existing DSL pipeline."""
import argparse
import json
import os
from pathlib import Path

from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.catalog.repository import CatalogError
from hardware_dsl.configuration.completion import load_completion_profiles
from hardware_dsl.configuration.engine import materialize_configuration
from hardware_dsl.constraints.engine import evaluate_constraints
from hardware_dsl.domain.type_profile import load_type_profile
from hardware_dsl.execution import parse_program_bounded, ExecutionError, ResourceLimitError
from hardware_dsl.execution.policy import DEFAULT_POLICY
from hardware_dsl.parser import parse_program, DSLParseError, ParserAmbiguityError, ParserResourceError
from hardware_dsl.validation.resolution import resolve_program
from hardware_dsl.validation.program_types import validate_program_types
from .reporting import json_value, render


class InputError(ValueError):
    pass


def arguments(argv):
    parser = argparse.ArgumentParser(prog='hardware-dsl', description='Parse and validate computer hardware DSL files.')
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('parse', 'validate'):
        command = commands.add_parser(name)
        command.add_argument('file', type=Path)
        command.add_argument('--format', choices=('text', 'json'), default='text')
        command.add_argument('--parser', choices=('bounded', 'in-process'),
                             default='bounded' if os.name == 'nt' else 'in-process')
        if name == 'validate':
            backend = command.add_mutually_exclusive_group(required=True)
            backend.add_argument('--catalog', type=Path)
            backend.add_argument('--mongo-revision')
            command.add_argument('--mongo-uri-env', default='HARDWARE_DSL_MONGO_URI')
            command.add_argument('--mongo-database', default='hardware_dsl')
            command.add_argument('--mongo-collection', default='catalog_snapshots')
            command.add_argument('--types', type=Path, required=True)
            command.add_argument('--computer', required=True)
            command.add_argument('--selections', type=Path)
            command.add_argument('--mode', choices=('draft', 'complete'), default='draft')
            command.add_argument('--completion-profiles', type=Path)
            command.add_argument('--profile')
    args = parser.parse_args(argv)
    if args.command == 'validate' and bool(args.completion_profiles) != bool(args.profile):
        parser.error('--completion-profiles and --profile must be supplied together')
    return args


def selections(path):
    if path is None:
        return {}
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise InputError('Duplicate selection key')
            result[key] = value
        return result
    def constant(value):
        raise InputError('Selections must contain standard JSON values')
    data = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=pairs, parse_constant=constant)
    if not isinstance(data, dict) or any(not isinstance(v, list) or any(not isinstance(s, str) for s in v) for v in data.values()):
        raise InputError('Selections must map group names to arrays of option names')
    return data


def catalog(args):
    if args.catalog is not None:
        return JsonCatalogRepository.from_file(args.catalog)
    uri = os.environ.get(args.mongo_uri_env)
    if not uri:
        raise InputError('Set the MongoDB URI in the environment variable named by --mongo-uri-env')
    try:
        from pymongo import MongoClient
        from pymongo.errors import PyMongoError
    except ImportError as exc:
        raise InputError('MongoDB requires the optional mongo dependency; see requirements-mongo.txt') from exc
    from hardware_dsl.catalog.mongo_repository import MongoCatalogRepository
    try:
        with MongoClient(uri, timeoutMS=5000) as client:
            return MongoCatalogRepository(client[args.mongo_database][args.mongo_collection], args.mongo_revision)
    except (PyMongoError, ValueError, TypeError) as exc:
        if isinstance(exc, CatalogError):
            raise
        # Never render connection strings, credentials, topology or server details.
        raise InputError('MongoDB connection or configuration failed; check server, credentials and settings') from None


def execute(args):
    report = dict(report_version=1, command=args.command, status='error', stage='input',
                  parser=args.parser, diagnostics=[])
    try:
        with args.file.open('rb') as source:
            raw = source.read(DEFAULT_POLICY.source_bytes + 1) if args.parser == 'bounded' else source.read()
        if args.parser == 'bounded' and len(raw) > DEFAULT_POLICY.source_bytes:
            raise ResourceLimitError('RESOURCE_SOURCE_BYTES', source_id=str(args.file), limit=DEFAULT_POLICY.source_bytes)
        text = raw.decode('utf-8')
        report['stage'] = 'parse'
        parse = parse_program_bounded if args.parser == 'bounded' else parse_program
        program = parse(text, source_id=str(args.file))
        if args.command == 'parse':
            report.update(status='passed', declarations=len(program.declarations))
            if args.format == 'json':
                report['ast'] = program
            return report, 0
        report.update(mode=args.mode, computer=args.computer, stage='input')
        repo = catalog(args)
        schemas, units = load_type_profile(args.types)
        chosen = selections(args.selections)
        profile = None
        if args.completion_profiles:
            profiles = load_completion_profiles(args.completion_profiles)
            if args.profile not in profiles:
                raise InputError('The requested completion profile does not exist')
            profile = profiles[args.profile]
        report['stage'] = 'resolution'
        resolved = resolve_program(program, repo)
        if resolved.has_errors:
            report.update(status='failed', diagnostics=resolved.diagnostics)
            return report, 1
        report['stage'] = 'typing'
        typed = validate_program_types(resolved, schemas, units)
        if typed.has_errors:
            report.update(status='failed', diagnostics=typed.diagnostics)
            return report, 1
        report['stage'] = 'configuration'
        built = materialize_configuration(typed, args.computer, chosen, units=units, mode=args.mode, profile=profile)
        if built.has_errors:
            report.update(status='failed', diagnostics=built.diagnostics)
            return report, 1
        config = built.configuration
        report.update(completion=json_value(config.completion),
                      instances=[dict(name=i.name, category=i.category, catalog_model_id=i.catalog_model_id) for i in config.instances],
                      selected=[dict(group=s.group, option=s.option) for s in config.selected], stage='constraints')
        evaluated = evaluate_constraints(config, typed, units=units)
        report.update(status='passed' if evaluated.passed else 'failed',
                      diagnostics=evaluated.errors, constraints_evaluated=evaluated.configuration.constraints_evaluated,
                      requirements=[dict(occurrence=o.occurrence, status=o.status, message=o.message,
                                         ruleset=o.ruleset_name, span=o.requirement.span,
                                         application_span=o.application_span, rounded=o.rounded) for o in evaluated.outcomes])
        return report, 0 if evaluated.passed else 1
    except DSLParseError as exc:
        report.update(status='failed', diagnostics=[exc.diagnostic])
        return report, 1
    except (ExecutionError, ResourceLimitError, ParserResourceError, ParserAmbiguityError) as exc:
        report['diagnostics'] = [dict(code=getattr(exc, 'code', type(exc).__name__), message=str(exc), span=getattr(exc, 'span', None))]
    except CatalogError as exc:
        report['diagnostics'] = [dict(code=exc.code, message=str(exc), location=exc.location)]
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        # Existing profile loaders may raise KeyError/TypeError for malformed records.
        report['diagnostics'] = [dict(code='CLI_INPUT_ERROR', message=str(exc) if isinstance(exc, InputError) else f'Unable to load input ({type(exc).__name__}); check source/catalog/profile files')]
    except (RecursionError, MemoryError):
        report['diagnostics'] = [dict(code='CLI_RESOURCE_ERROR', message='In-process resource limit reached')]
    return report, 2


def main(argv=None):
    args = arguments(argv)
    report, code = execute(args)
    try:
        output = render(report, args.format)
    except (RecursionError, MemoryError):
        output = render(dict(report_version=1, command=args.command, status='error', stage='output',
                             diagnostics=[dict(code='CLI_RESOURCE_ERROR', message='Report exceeds serialization resources')]), args.format)
        code = 2
    print(output)
    return code
