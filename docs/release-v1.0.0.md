# Research note v1.0.0

This release gives an exact answer, under explicit sequential filling
conventions, to the structural question in
[MathOverflow 518117](https://mathoverflow.net/q/518117).

## Results

- For every even modulus, the systematic binary code has distance 1 for
  two even seeds and distance 2 for every other seed, under row-major or
  column-major filling.
- Row-major filling at `m = 242r + 11`, with seeds `(110r + 5, 0)`, has
  optimal distance 4 for every integer `r >= 0`.
- A complete 289-state certificate proves that modulus 17 has maximum
  distance 3 in both specified layouts.
- An explicit permutation counterexample shows that arbitrary filling
  rules can produce distance 4 even at modulus 2.

## Evidence

The source experiment is reproduced across 200 moduli and 10,271,911 ordered
seeds. A separate NumPy implementation independently recalculates all
154,078,665 nonzero-codeword weights; every histogram, maximum, and first
witness agrees. Run `make reproduce` for the dependency-free Python/C++
verification workflow. The optional independent audit is described in
`audit/README.md`.

The release includes the seven-page PDF, LaTeX source, bilingual explanation,
source audit, exact data, reproducible certificates, and citation metadata.

## Scope and attribution

The parity-map mechanism was already pointed out by Shahrooz Janbaz in a
comment on Shahd Yousif's question. This note credits that observation and
supplies the sharp distance proof and the other explicit results above.
The infinite displayed family consists of odd composite moduli except for
its initial member 11; it is not a classification of all odd moduli.

Prepared with AI assistance for research, derivation, implementation,
verification, and writing. This public research note has not undergone
external peer review; its finite literature search does not guarantee
global priority.
