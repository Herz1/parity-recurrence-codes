# Exact certificates

Run from the repository root:

```sh
python3 src/verify_cycles.py
python3 src/verify_cycles.py --json
```

The verifier uses Python's standard library and exact integer arithmetic. It
imports no implementation from the main search program. Assertions are explicit
checks rather than Python `assert` statements, so optimization with `python3 -O`
does not disable them.

## Modulus 17

`mod17_cycles.json` contains the nine cycles of

$$
T(a,b)=(b,(a-b^2)\bmod17)
$$

on the canonical residue pairs $\{0,\ldots,16\}^2$. Each cycle starts at its
lexicographically least pair and lists every state exactly once. Its length,
cyclic parity word, exact minimum distances, and least integer minimizing
messages are also stored. The integer message $u\in\{1,\ldots,15\}$ represents
the row-coefficient vector whose coordinate $i$ is `(u >> i) & 1`.

For every state, the first twenty recurrence terms include the two seed entries.
For zero-based indices, the two checked conventions are

$$
P_{ij}=b_{5i+j}\quad\text{(row major)},\qquad
P_{ij}=b_{4j+i}\quad\text{(column major)}.
$$

Both use the systematic generator $[I_4\mid P]$. The verifier checks:

1. Every listed transition, including the final transition back to the seed.
2. Absence of repeated states within cycles and overlap between cycles.
3. Equality of the union of states with the entire set of 289 residue pairs.
4. Every twenty-bit window, both by cyclic indexing and by fresh recurrence
   evaluation.
5. All fifteen nonzero messages for every seed and each block convention, giving
   8,670 explicit codeword-weight computations.
6. The recorded minimizing messages, distances, and all frequency totals.

The identity block guarantees dimension four, so these fifteen messages yield
all nonzero codewords. Thus the complete calculation certifies the maximum
minimum distance to be exactly three for modulus 17 in either specified layout.
It does not address arbitrary permutations of the twenty bits or other moduli.

| Cycle seed | Length | Row-major counts $d=1,2,3$ | Column-major counts $d=1,2,3$ |
| --- | ---: | --- | --- |
| (0, 0) | 1 | 1, 0, 0 | 1, 0, 0 |
| (0, 1) | 34 | 12, 20, 2 | 14, 20, 0 |
| (0, 2) | 42 | 0, 21, 21 | 0, 39, 3 |
| (0, 3) | 40 | 0, 31, 9 | 0, 29, 11 |
| (0, 4) | 46 | 16, 12, 18 | 16, 27, 3 |
| (0, 5) | 86 | 31, 40, 15 | 8, 54, 24 |
| (1, 15) | 26 | 0, 18, 8 | 20, 6, 0 |
| (2, 2) | 10 | 0, 10, 0 | 0, 0, 10 |
| (3, 5) | 4 | 0, 0, 4 | 4, 0, 0 |
| **Total** | **289** | **60, 152, 77** | **63, 175, 51** |

## Finite examples from the infinite lifting family

`lift_examples.json` records the examples

$$
m=242r+11,\qquad (x_1,x_2)=(110r+5,0),
\qquad r\in\{0,1,2,3,4,10,100\}.
$$

All use row-major filling. Each has weight enumerator
$1+9z^4+6z^6$, hence minimum distance four. The verifier checks the integer
orbit windows, parity blocks, and full weight enumerators. These are finite
checks; the universal statement for every nonnegative integer $r$ is proved
by the scaling identity in the manuscript, not inferred from the examples.

## Trust boundary

This is a small, reproducible computational certificate, not a proof checked by
a formal proof assistant. It relies on the stated Python verifier, integer
arithmetic, and the explicit interpretation of the source question. The
even-modulus obstruction and the infinite lifting theorem have independent
algebraic proofs in the manuscript.
