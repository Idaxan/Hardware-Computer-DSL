"""Repeat the real bounded service; no dependencies or policy overrides."""
import argparse
import json
import math
import os
from pathlib import Path
import platform
import sys
import time

from hardware_dsl.execution.api import _execute
from hardware_dsl.parser import DSLParseError


def cases():
    ordinary = 'Desktop "D" {'+''.join(f'CPU C{i} {{TDP: 120 W}}' for i in range(100))+'}'
    near = 'Desktop "D" {'+''.join(f'CPU C{i} {{TDP: 120 W}}' for i in range(1000))+'}'
    # 1,000 immediate components, depth 64, a 16 KiB string, exactly 128 KiB source.
    first = 'CPU C0 {X: '+'['*62+'0'+']'*62+' S: "'+'s'*16382+'"}'
    combined = 'Desktop "D" {'+first+''.join(f'CPU C{i} {{TDP: 120 W}}' for i in range(1,1000))+'}'
    remaining = 131072-len(combined.encode('utf-8'))
    while remaining >= 4:
        length = min(32768, remaining)
        combined += '/*'+'c'*(length-4)+'*/'
        remaining -= length
    combined += ' '*remaining
    # Preserve all large source payloads; omit the model's closing delimiter.
    close = combined.index('}/*')
    malformed = combined[:close]+' '+combined[close+1:]
    return {'ordinary': ordinary, 'near_components': near, 'combined': combined, 'late_error': malformed}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--samples', type=int, default=20)
    args = p.parse_args()
    report = {'python': sys.version, 'executable': sys.executable, 'platform': platform.platform(),
              'processor': platform.processor(), 'logical_cpus': os.cpu_count(),
              'samples_per_case': args.samples, 'percentile': 'nearest rank', 'results': [], 'summary': {}}
    for name, text in cases().items():
        for i in range(args.samples):
            started = time.monotonic()
            try:
                _, metrics = _execute(text, 'benchmark:'+name)
                row = {'case': name, 'sample': i+1, 'status': 'ok', **metrics}
            except DSLParseError as exc:
                row = {'case': name, 'sample': i+1, 'status': 'syntax', 'code': exc.diagnostic.code,
                       'end_to_end_seconds': time.monotonic()-started}
            except Exception as exc:
                row = {'case': name, 'sample': i+1, 'status': type(exc).__name__, 'detail': str(exc),
                       'end_to_end_seconds': time.monotonic()-started}
            report['results'].append(row)
            args.output.parent.mkdir(exist_ok=True, parents=True)
            args.output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
            print(name, i+1, row['status'], round(row['end_to_end_seconds'], 3), flush=True)
        rows = [r for r in report['results'] if r['case'] == name]
        summary = {'input_bytes': len(text.encode('utf-8')), 'statuses': sorted(set(r['status'] for r in rows))}
        for metric in ('parse_seconds', 'end_to_end_seconds', 'peak_working_set_bytes',
                       'peak_job_commit_bytes', 'cleanup_seconds'):
            values = sorted(r[metric] for r in rows if metric in r)
            if values:
                summary[metric] = {'max': max(values), 'p95': values[math.ceil(.95*len(values))-1]}
        report['summary'][name] = summary
    args.output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
