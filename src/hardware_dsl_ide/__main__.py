"""Source-checkout launcher: preflight, session token, loopback service."""
import argparse
import importlib.util
import os
from pathlib import Path
import secrets
import socket
import sys


def preflight():
    errors=[]
    if os.name != 'nt' or sys.version_info < (3,11):
        errors.append('The local bounded parser requires Windows and Python 3.11 or newer.')
    for package in ('fastapi','uvicorn','lark'):
        if importlib.util.find_spec(package) is None:
            errors.append(f'Missing dependency: {package}. Use the documented project environment.')
    root=Path(__file__).resolve().parents[2]
    for path in ('ide/frontend/index.html','ide/frontend/app.js','data/ide/backend.json'):
        if not (root/path).is_file():
            errors.append(f'Missing checkout asset: {path}. Run from the complete source checkout.')
    token=os.environ.get('HARDWARE_DSL_IDE_TOKEN')
    if token is not None and (len(token)<32 or not token.isascii()):
        errors.append('HARDWARE_DSL_IDE_TOKEN must contain at least 32 ASCII characters, or be unset.')
    try:
        from .registry import default_registry
        default_registry()
    except Exception:
        errors.append('Cannot load IDE configuration. Check HARDWARE_DSL_IDE_CONFIG and the backend configuration file.')
    with socket.socket() as probe:
        probe.settimeout(0.5)
        if probe.connect_ex(('127.0.0.1',8765))==0:
            errors.append('Port 8765 is already in use. Use the running IDE or stop its terminal with Ctrl+C before restarting.')
    return errors


def main(argv=None):
    parser=argparse.ArgumentParser(description='Start Hardware Studio from this source checkout.')
    parser.add_argument('--check',action='store_true',help='Check local prerequisites without starting a server or creating a token.')
    parser.add_argument('--check-mongo',action='store_true',help='Read configured Mongo catalog snapshots without starting the server.')
    args=parser.parse_args(argv)
    if not os.environ.get('HARDWARE_DSL_IDE_CONFIG') and 'HARDWARE_DSL_MONGO_URI' not in os.environ:
        os.environ['HARDWARE_DSL_MONGO_URI'] = 'mongodb://127.0.0.1:27017'
        print('Using local MongoDB at 127.0.0.1:27017 for this process. Custom URI settings take precedence.')
    if args.check_mongo:
        from .registry import default_registry, RegistryError
        try:
            registry = default_registry()
        except Exception:
            print('Cannot load IDE configuration. Check HARDWARE_DSL_IDE_CONFIG.', file=sys.stderr)
            return 1
        failed = False
        for row in registry.choices()['catalogs']:
            if row['backend'] != 'mongo':
                continue
            try:
                _, ids, revision, _ = registry.catalog_index(row['id'])
                print(f"{row['id']}: OK, {len(ids)} products, revision {revision}")
            except RegistryError as exc:
                print(f"{row['id']}: {exc.code}", file=sys.stderr)
                failed = True
        return 1 if failed else 0
    errors=preflight()
    if errors:
        for error in errors: print(error,file=sys.stderr)
        return 1
    if args.check:
        print('Local startup checks passed. This does not check Mongo availability or browser behavior.')
        return 0
    import uvicorn
    from .app import create_app
    token=os.environ.get('HARDWARE_DSL_IDE_TOKEN')
    if token is None:
        token=secrets.token_urlsafe(32)
        print('Session token (copy into Connect; kept only in this process): '+token,flush=True)
    else:
        print('Using the session token already configured in HARDWARE_DSL_IDE_TOKEN.',flush=True)
    print('Open http://127.0.0.1:8765 in your browser. Keep this terminal open; Ctrl+C stops the IDE.',flush=True)
    uvicorn.run(create_app(token=token), host='127.0.0.1', port=8765, workers=1,
                access_log=False, log_level='warning')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
