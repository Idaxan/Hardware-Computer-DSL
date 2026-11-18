"""Data-driven completion checks; not a compatibility constraint evaluator."""
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import json
from pathlib import Path
from types import MappingProxyType

from hardware_dsl.domain.instances import ComponentInstance


@dataclass(frozen=True, slots=True, kw_only=True)
class CapabilityAlternative:
    category: str
    property_path: tuple[str, ...] = ()
    expected: bool = True

    def __post_init__(self):
        if not isinstance(self.category, str) or not self.category or type(self.expected) is not bool:
            raise ValueError('Capability category and Boolean expected value are required')
        if any(not isinstance(p, str) or not p for p in self.property_path):
            raise ValueError('Capability paths need nonempty strings')
        object.__setattr__(self, 'property_path', tuple(self.property_path))


@dataclass(frozen=True, slots=True, kw_only=True)
class CapabilityRequirement:
    name: str
    alternatives: tuple[CapabilityAlternative, ...]

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name or not self.alternatives:
            raise ValueError('A capability needs a name and at least one alternative')
        object.__setattr__(self, 'alternatives', tuple(self.alternatives))


@dataclass(frozen=True, slots=True, kw_only=True)
class CompletionProfile:
    name: str
    model_type: str
    minimum_counts: Mapping[str, int]
    capabilities: tuple[CapabilityRequirement, ...] = ()

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name or self.model_type not in ('Desktop', 'Laptop', 'Server'):
            raise ValueError('Completion profile needs a name and supported model type')
        if any(not isinstance(k, str) or not k or type(v) is not int or v < 0 for k, v in self.minimum_counts.items()):
            raise ValueError('Category minima must be nonnegative integers')
        if len({c.name for c in self.capabilities}) != len(self.capabilities):
            raise ValueError('Duplicate capability names')
        object.__setattr__(self, 'minimum_counts', MappingProxyType(dict(self.minimum_counts)))
        object.__setattr__(self, 'capabilities', tuple(self.capabilities))


@dataclass(frozen=True, slots=True, kw_only=True)
class CompletionReport:
    status: str
    profile_name: str | None
    missing: tuple[str, ...] = ()


def check_completion(model_type: str, instances: Sequence[ComponentInstance],
                     profile: CompletionProfile | None) -> CompletionReport:
    if profile is None:
        return CompletionReport(status='profile_missing', profile_name=None)
    if profile.model_type != model_type:
        return CompletionReport(status='profile_mismatch', profile_name=profile.name,
                                missing=(f'Profile is for {profile.model_type}, not {model_type}',))
    counts = Counter(i.category for i in instances)
    missing = [f'{category}: requires {minimum}, has {counts[category]}'
               for category, minimum in profile.minimum_counts.items() if counts[category] < minimum]
    for capability in profile.capabilities:
        satisfied = False
        for alternative in capability.alternatives:
            for instance in instances:
                if instance.category != alternative.category:
                    continue
                if not alternative.property_path:
                    satisfied = True
                    break
                value = instance.properties
                for part in alternative.property_path:
                    if not isinstance(value, Mapping) or part not in value:
                        value = None
                        break
                    value = value[part].value
                if type(value) is bool and value == alternative.expected:
                    satisfied = True
                    break
            if satisfied:
                break
        if not satisfied:
            missing.append(f'Capability missing: {capability.name}')
    return CompletionReport(status='incomplete' if missing else 'satisfied',
                            profile_name=profile.name, missing=tuple(missing))


def load_completion_profiles(path: str | Path) -> Mapping[str, CompletionProfile]:
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'Duplicate profile key {key!r}')
            result[key] = value
        return result
    def shape(value, required, optional=()):
        if not isinstance(value, dict) or not set(required) <= value.keys() or value.keys()-set(required)-set(optional):
            raise ValueError('Malformed completion profile record')
    data = json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=pairs)
    shape(data, {'schema_version', 'profiles'})
    if type(data['schema_version']) is not int or data['schema_version'] != 1 or not isinstance(data['profiles'], list):
        raise ValueError('Expected profile version 1 and a profiles array')
    result = {}
    for row in data['profiles']:
        shape(row, {'name', 'model_type', 'minimum_counts'}, {'capabilities'})
        if not isinstance(row['minimum_counts'], dict) or not isinstance(row.get('capabilities', []), list):
            raise ValueError('Invalid profile collections')
        capabilities = []
        for cap in row.get('capabilities', []):
            shape(cap, {'name', 'alternatives'})
            if not isinstance(cap['alternatives'], list):
                raise ValueError('Capability alternatives must be an array')
            alternatives = []
            for alt in cap['alternatives']:
                shape(alt, {'category'}, {'property', 'equals'})
                if 'property' in alt and (not isinstance(alt['property'], list) or not alt['property']):
                    raise ValueError('A property path must be a nonempty array')
                if 'equals' in alt and 'property' not in alt:
                    raise ValueError('A Boolean flag comparison needs a property path')
                alternatives.append(CapabilityAlternative(category=alt['category'],
                    property_path=tuple(alt.get('property', ())), expected=alt.get('equals', True)))
            capabilities.append(CapabilityRequirement(name=cap['name'], alternatives=tuple(alternatives)))
        profile = CompletionProfile(name=row['name'], model_type=row['model_type'],
                                    minimum_counts=row['minimum_counts'], capabilities=tuple(capabilities))
        if profile.name in result:
            raise ValueError(f'Duplicate profile name {profile.name!r}')
        result[profile.name] = profile
    return MappingProxyType(result)
