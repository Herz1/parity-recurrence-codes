#!/usr/bin/env python3
"""Independently verify the mod-17 cycle certificate using exact integers.

No project modules or third-party packages are imported.  The verifier checks
every transition and every one of the fifteen nonzero messages at every seed.
An invalid certificate raises an error even when Python is run with ``-O``.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class VerificationError(ValueError):
    """A mathematical or format claim in the certificate was false."""


def require(condition: bool, explanation: str) -> None:
    if not condition:
        raise VerificationError(explanation)


def message_weights(bits: list[int], order: str) -> tuple[list[int], list[list[int]]]:
    """Construct all codewords directly as nine-entry binary vectors."""
    require(len(bits) == 20 and set(bits) <= {0, 1}, 'Expected twenty binary entries')
    require(order in ('row_major', 'column_major'), 'Unknown block convention')
    block = [[0 for _ in range(5)] for _ in range(4)]
    for index, bit in enumerate(bits):
        row, column = divmod(index, 5) if order == 'row_major' else (index % 4, index // 4)
        block[row][column] = bit
    generator = [
        [int(i == j) for j in range(4)] + block[i]
        for i in range(4)
    ]
    weights = []
    for integer_message in range(1, 16):
        codeword = [0] * 9
        for row in range(4):
            if integer_message & (1 << row):
                for coordinate in range(9):
                    codeword[coordinate] ^= generator[row][coordinate]
        weights.append(sum(codeword))
    return weights, block


def first_twenty(modulus: int, seed: list[int]) -> list[int]:
    values = list(seed)
    require(len(values) == 2, 'Seed must have two entries')
    require(all(type(x) is int and 0 <= x < modulus for x in values), 'Invalid seed')
    for _ in range(18):
        values.append((values[-2] - values[-1] ** 2) % modulus)
    return values


def verify_cycles(path: Path) -> dict:
    data = json.loads(path.read_text(encoding='utf-8'))
    require(data['schema'] == 'parity-recurrence-mod17-cycles-v1', 'Wrong cycle schema')
    require(data['modulus'] == 17, 'This certificate must concern modulus 17')
    require(data['state_count'] == 289, 'Wrong claimed state count')
    require(data['cycle_count'] == 9 == len(data['cycles']), 'Wrong claimed cycle count')
    seen: set[tuple[int, int]] = set()
    totals = {'row_major': Counter(), 'column_major': Counter()}
    table = []

    for index, cycle in enumerate(data['cycles']):
        states = cycle['states']
        length = cycle['length']
        label = f'cycle {index + 1}, seed {cycle["seed"]}'
        require(type(length) is int and length > 0, f'{label}: invalid length')
        require(len(states) == length, f'{label}: wrong number of states')
        require(states[0] == cycle['seed'], f'{label}: wrong initial state')
        local: set[tuple[int, int]] = set()
        for offset, state in enumerate(states):
            require(isinstance(state, list) and len(state) == 2, f'{label}: invalid state')
            require(all(type(v) is int and 0 <= v < 17 for v in state),
                    f'{label}: noncanonical residue')
            pair = tuple(state)
            require(pair not in local, f'{label}: repeated state before closure')
            require(pair not in seen, f'{label}: overlapping cycles')
            local.add(pair)
            a, b = pair
            expected_next = [b, (a - b * b) % 17]
            require(states[(offset + 1) % length] == expected_next,
                    f'{label}, offset {offset}: transition or closure fails')
        seen.update(local)
        require(cycle['seed'] == list(min(local)), f'{label}: seed is not canonical')
        parity_word = ''.join(str(state[0] % 2) for state in states)
        require(cycle['parity_word'] == parity_word, f'{label}: incorrect parity word')
        row = {'seed': cycle['seed'], 'length': length}

        for order in ('row_major', 'column_major'):
            stored = cycle[order]
            distances = []
            witnesses = []
            for offset, state in enumerate(states):
                bits = [int(parity_word[(offset + t) % length]) for t in range(20)]
                # Also regenerate the window directly from the recurrence.
                require(bits == [v % 2 for v in first_twenty(17, state)],
                        f'{label}, offset {offset}: cyclic window mismatch')
                weights, _ = message_weights(bits, order)
                distance = min(weights)
                witness = weights.index(distance) + 1
                require(1 <= distance <= 3,
                        f'{label}, offset {offset}, {order}: distance exceeds three')
                distances.append(distance)
                witnesses.append(witness)
            counts = {str(d): distances.count(d) for d in range(1, 5)}
            require(distances == stored['minimum_distances'], f'{label}: wrong distances')
            require(witnesses == stored['minimizing_messages'], f'{label}: wrong witnesses')
            require(counts == stored['distance_counts'], f'{label}: wrong distance counts')
            totals[order].update(distances)
            row[order] = counts
        table.append(row)

    require(seen == {(a, b) for a in range(17) for b in range(17)},
            'Cycles do not partition all 289 states')
    output_totals = {
        order: {str(d): totals[order][d] for d in range(1, 5)}
        for order in ('row_major', 'column_major')
    }
    require(output_totals == data['totals'], 'Wrong global distance counts')
    require(totals['row_major'][3] > 0 and totals['column_major'][3] > 0,
            'The claimed maximum three is not attained')
    return {'modulus': 17, 'states_verified': len(seen), 'cycles_verified': len(table),
            'nonzero_messages_per_seed_per_layout': 15,
            'table': table, 'totals': output_totals}


def verify_lift_examples(path: Path) -> dict:
    data = json.loads(path.read_text(encoding='utf-8'))
    require(data['schema'] == 'parity-recurrence-lift-examples-v1', 'Wrong lift schema')
    require(data['base_modulus'] == 11 and data['base_seed'] == [5, 0],
            'Wrong base example')
    base = first_twenty(11, [5, 0])
    require(base == data['base_first_twenty_values'], 'Wrong base orbit window')
    base_weights, base_block = message_weights([x % 2 for x in base], 'row_major')
    require(base_block == data['base_parity_block_row_major'], 'Wrong base block')
    require(base_weights == data['base_nonzero_message_weights'], 'Wrong base weights')
    require(Counter(base_weights) == Counter({4: 9, 6: 6}), 'Wrong base enumerator')
    parameters = []
    for example in data['examples']:
        r = example['r']
        require(type(r) is int and r >= 0, 'Invalid lift parameter')
        multiplier = 22 * r + 1
        modulus = 242 * r + 11
        seed = [110 * r + 5, 0]
        require(example['multiplier'] == multiplier, 'Wrong multiplier')
        require(example['modulus'] == modulus and example['seed'] == seed,
                'Wrong lifted modulus or seed')
        values = first_twenty(modulus, seed)
        require(values == example['first_twenty_values'], 'Wrong lifted orbit window')
        require(values == [multiplier * x for x in base], 'Scaling identity fails')
        weights, block = message_weights([x % 2 for x in values], 'row_major')
        require(block == base_block, 'Lift did not preserve parity block')
        counts = {str(w): weights.count(w) for w in sorted(set(weights))}
        require(counts == example['weight_counts'] == {'4': 9, '6': 6},
                'Wrong lifted weight enumerator')
        require(min(weights) == example['minimum_distance'] == 4, 'Wrong lift distance')
        parameters.append(r)
    require(parameters == [0, 1, 2, 3, 4, 10, 100], 'Incomplete finite example set')
    return {'finite_examples_verified': len(parameters), 'parameters_r': parameters,
            'scope': 'Finite checks; the universal lifting theorem is proved algebraically.'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--certificate', type=Path,
                        default=ROOT / 'certificates' / 'mod17_cycles.json')
    parser.add_argument('--lift-certificate', type=Path,
                        default=ROOT / 'certificates' / 'lift_examples.json')
    parser.add_argument('--json', action='store_true', help='Print machine-readable results')
    args = parser.parse_args()
    try:
        result = {'mod17': verify_cycles(args.certificate),
                  'lift_examples': verify_lift_examples(args.lift_certificate)}
    except (VerificationError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        print(f'CERTIFICATE VERIFICATION FAILED: {exc}', file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print('Verified: nine closed, disjoint cycles partition all 289 states modulo 17.')
        print('Every seed has exact minimum distance at most three in both layouts.')
        print('seed       length  row-major d=1,2,3   column-major d=1,2,3')
        for row in result['mod17']['table']:
            r = row['row_major']
            c = row['column_major']
            seed = str(tuple(row['seed']))
            print(f'{seed:10s} {row["length"]:6d}  {r["1"]:3d},{r["2"]:3d},{r["3"]:3d}'
                  f'            {c["1"]:3d},{c["2"]:3d},{c["3"]:3d}')
        print('Totals:', json.dumps(result['mod17']['totals'], sort_keys=True))
        print('Verified seven finite lift examples, r = 0,1,2,3,4,10,100.')
        print('The assertion for every r >= 0 follows from the algebraic lifting proof.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
