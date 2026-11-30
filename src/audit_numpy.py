#!/usr/bin/env python3
"""Independently recompute every seed in the 200-modulus census with NumPy.

This optional audit does not import any project implementation. It stores the
twenty parity entries for every seed, constructs a 4-by-5 array for each seed,
and evaluates each nonzero binary message by ordinary integer sums modulo two.
No parity-block or codeword bit packing is used.

Usage, from the repository root:
    python3 src/audit_numpy.py

NumPy is an optional dependency; the standard-library reproduction workflow
does not depend on this additional audit.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    import numpy as np
except ImportError:
    raise SystemExit('This optional audit requires NumPy: python3 -m pip install numpy')


ROOT = Path(__file__).resolve().parents[1]


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            return False
        divisor += 1
    return True


def intended_sample() -> list[tuple[int, str, int]]:
    primes = []
    n = 11
    while len(primes) < 100:
        if is_prime(n):
            primes.append(n)
        n += 1
    composites = []
    n = 4
    while len(composites) < 100:
        if not is_prime(n):
            composites.append(n)
        n += 1
    return [(m, 'prime', i + 1) for i, m in enumerate(primes)] + [
        (m, 'composite', i + 1) for i, m in enumerate(composites)
    ]


def audit_modulus(modulus: int) -> dict:
    if not 2 <= modulus < 3_000_000_000:
        raise ValueError('Modulus outside the exact signed-int64 recurrence range')
    count = modulus * modulus
    residues = np.arange(modulus, dtype=np.int64)
    previous = np.repeat(residues, modulus)
    current = np.tile(residues, modulus)
    parity = np.empty((count, 20), dtype=np.uint8)
    parity[:, 0] = previous % 2
    parity[:, 1] = current % 2
    for position in range(2, 20):
        following = (previous - current * current) % modulus
        parity[:, position] = following % 2
        previous, current = current, following
    block = parity.reshape(count, 4, 5)
    distances = np.full(count, 9, dtype=np.int64)
    for integer_message in range(1, 16):
        chosen_rows = [i for i in range(4) if integer_message & (1 << i)]
        # Each row is a separate coordinate vector; no codeword is bit-packed.
        codeword_parity = block[:, chosen_rows, :].sum(axis=1, dtype=np.int64) % 2
        weights = len(chosen_rows) + codeword_parity.sum(axis=1, dtype=np.int64)
        distances = np.minimum(distances, weights)
    all_counts = np.bincount(distances, minlength=10)
    if int(all_counts[0]) != 0 or np.any(all_counts[5:] != 0):
        raise ValueError(f'Unexpected distance outside 1,...,4 at modulus {modulus}')
    histogram = {f'd{d}': int(all_counts[d]) for d in range(1, 5)}
    maximum = int(distances.max())
    first_maximum = int(np.flatnonzero(distances == maximum)[0])
    optimal_positions = np.flatnonzero(distances == 4)
    first_optimal = int(optimal_positions[0]) if optimal_positions.size else None
    return {
        'seed_count': int(parity.shape[0]),
        **histogram,
        'max_distance': maximum,
        'best_a': first_maximum // modulus,
        'best_b': first_maximum % modulus,
        'first_d4_a': first_optimal // modulus if first_optimal is not None else -1,
        'first_d4_b': first_optimal % modulus if first_optimal is not None else -1,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=ROOT / 'data' / 'full_census.csv')
    parser.add_argument('--output', type=Path, default=ROOT / 'audit' / 'full_census_numpy.json')
    parser.add_argument('--quiet', action='store_true', help='Print only the final summary')
    args = parser.parse_args()
    started = datetime.now(timezone.utc).isoformat()
    clock_start = time.perf_counter()
    source_bytes = args.input.read_bytes()
    input_sha256 = hashlib.sha256(source_bytes).hexdigest()
    rows = list(csv.DictReader(io.StringIO(source_bytes.decode('utf-8'))))
    actual_sample = [(int(row['modulus']), row['kind'], int(row['index'])) for row in rows]
    if actual_sample != intended_sample():
        raise ValueError('Input is not the stated ordered sample of 100 primes and 100 composites')
    if any(row['layout'] != 'row' for row in rows):
        raise ValueError('This full audit is defined for row-major filling')

    reports = []
    actual_seed_count = 0
    comparison_fields = (
        'seed_count', 'd1', 'd2', 'd3', 'd4', 'max_distance',
        'best_a', 'best_b', 'first_d4_a', 'first_d4_b',
    )
    for row_index, expected in enumerate(rows, start=1):
        modulus = int(expected['modulus'])
        one_start = time.perf_counter()
        actual = audit_modulus(modulus)
        actual_seed_count += actual['seed_count']
        mismatches = {
            field: {'csv': int(expected[field]), 'recomputed': actual[field]}
            for field in comparison_fields
            if actual[field] != int(expected[field])
        }
        reports.append({
            'modulus': modulus,
            'kind': expected['kind'],
            'index': int(expected['index']),
            'layout': 'row',
            **actual,
            'all_fields_match': not mismatches,
            'mismatches': mismatches,
            'elapsed_seconds': round(time.perf_counter() - one_start, 6),
        })
        if not args.quiet and (row_index % 25 == 0 or mismatches):
            print(f'NumPy audit: {row_index}/200 moduli; '
                  f'{actual_seed_count:,} seeds; '
                  f'{sum(not r["all_fields_match"] for r in reports)} mismatching rows',
                  flush=True)

    if hashlib.sha256(args.input.read_bytes()).hexdigest() != input_sha256:
        raise ValueError('The input CSV changed during the audit')
    all_match = all(row['all_fields_match'] for row in reports)
    seed_count_match = actual_seed_count == sum(int(row['seed_count']) for row in rows)
    elapsed = time.perf_counter() - clock_start
    result = {
        'schema': 'parity-recurrence-full-census-numpy-audit-v1',
        'status': 'pass' if all_match and seed_count_match else 'fail',
        'all_histograms_match': all(
            all(f'd{d}' not in row['mismatches'] for d in range(1, 5)) for row in reports
        ),
        'all_maxima_match': all('max_distance' not in row['mismatches'] for row in reports),
        'all_fields_match': all_match,
        'seed_count_matches_input': seed_count_match,
        'moduli_recomputed': len(reports),
        'actual_seed_count': actual_seed_count,
        'nonzero_codeword_weights_evaluated': 15 * actual_seed_count,
        'compared_csv_fields': list(comparison_fields),
        'algorithm': {
            'recurrence': 'Generate a canonical-residue trajectory independently for every seed.',
            'parity_storage': 'An N-by-20 uint8 array, with N=m*m, including both seed entries.',
            'layout': 'Reshape to N-by-4-by-5 in row-major order.',
            'codewords': 'For each of 15 messages, add selected row vectors over integers, reduce each of five coordinates modulo 2, then add systematic weight.',
            'bit_packing': False,
            'project_modules_imported': [],
            'arithmetic': 'Signed int64 residues and sums; uint8 parity storage; no floating-point arithmetic in mathematical calculations.',
            'sample_validation': 'Independent trial-division generation of the stated first 100 primes from 11 and first 100 composites from 4.',
        },
        'environment': {
            'python_version': platform.python_version(),
            'python_implementation': platform.python_implementation(),
            'numpy_version': np.__version__,
        },
        'input_csv': 'data/full_census.csv',
        'input_csv_sha256': input_sha256,
        'input_csv_size_bytes': len(source_bytes),
        'started_utc': started,
        'completed_utc': datetime.now(timezone.utc).isoformat(),
        'elapsed_seconds': round(elapsed, 6),
        'results': reports,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: result[key] for key in (
        'status', 'all_histograms_match', 'all_maxima_match', 'all_fields_match',
        'moduli_recomputed', 'actual_seed_count', 'nonzero_codeword_weights_evaluated',
        'environment', 'input_csv_sha256', 'elapsed_seconds',
    )}, indent=2), flush=True)
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())
