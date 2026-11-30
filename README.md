# Parity obstruction and lifting in quadratic recurrence codes

**An exact answer to a small public mathematical question, with reproducible computation.**

[Manuscript (PDF)](paper/main.pdf) · [LaTeX source](paper/main.tex) · [中文说明](docs/README.zh-CN.md) · [Literature and scope audit](docs/literature-audit.md) · [Certificate documentation](certificates/README.md)

This research note studies the construction in [MathOverflow question 518117](https://mathoverflow.net/questions/518117/minimum-distance-and-griesmer-bound-of-9-4-binary-linear-codes-from-x-t1), posted by **Shahd Yousif** on 23 November 2026. It explains the even-modulus obstruction, determines the exact minimum distance for every seed and every even modulus under two specified filling conventions, constructs infinitely many odd-modulus examples of optimal distance four, and reproduces the source's finite experiment.

The parity-homomorphism observation for even moduli and the odd-modulus wraparound distinction were already made in **Shahrooz Janbaz's comment** on the source question. This note credits that observation and supplies the subsequent distance proof and exact computations. The underlying algebra and coding-theoretic bounds are standard. This is a narrowly scoped research note; it does not claim a major longstanding conjecture, an exhaustive novelty search, or external peer review.

## Additional research notes

The repository now also contains a separately categorized note on special functions: [Research index](research/README.md) · [Square-gap obstruction to D-finiteness](research/02-dfinite-square-gaps/README.md). It proves that the square-supported factorial series in a recent public question is not D-finite, while explicitly leaving broader closed-form and special-value questions open.

## Construction and conventions

For an integer modulus $m\ge2$, start with canonical residues $0\le x_1,x_2<m$ and set

$$
x_{t+1}=(x_{t-1}-x_t^2)\bmod m,\qquad b_t=x_t\bmod2.
$$

Here `mod` always returns the **least nonnegative residue**. The first twenty entries include the two seed entries. Form a binary $4\times5$ block $P$ and the systematic generator $G=[I_4\mid P]$.

Using one-based mathematical indices, the conventions studied are

$$
P_{ij}=b_{5(i-1)+j}\quad\text{(row major)},\qquad
P_{ij}=b_{4(j-1)+i}\quad\text{(column major)}.
$$

The source does not explicitly specify a filling order. Row-major filling reproduces its reported experiment exactly. This is evidence for that interpretation, not a claim that the missing convention was stated in the source. The main census uses row-major filling; both conventions are checked in the small census and modulus-17 certificates.

## Main results

### Exact distance for every even modulus

For either specified filling convention,

$$
d_{\min}=\begin{cases}
1,&x_1\equiv x_2\equiv0\pmod2,\\
2,&\text{otherwise}.
\end{cases}
$$

For even $m$, parity respects reduction modulo $m$. The output therefore satisfies $b_{t+1}=b_{t-1}+b_t$ over $\mathbb F_2$, so $b_{t+3}=b_t$. Every nonzero parity state produces a cyclic shift of `011`. In either layout the first and fourth rows of $P$ coincide, producing a weight-two codeword. No row of $P$ is zero in the nonzero-parity case, which rules out weight-one codewords. This proves the exact distance, rather than only the failure to reach four. The same distance statement holds after any fixed starting offset.

### An infinite odd-modulus family of distance four

For every integer $r\ge0$, row-major filling with

$$
m=242r+11,\qquad (x_1,x_2)=(110r+5,0)
$$

gives a binary $[9,4,4]$ code with weight enumerator

$$
W(z)=1+9z^4+6z^6.
$$

The proof begins with the exact modulus-11 seed `(5,0)` and uses a scaling identity: if $q$ and $k$ are odd and $k\equiv1\pmod q$, multiplying a canonical orbit modulo $q$ by $k$ gives a canonical orbit modulo $qk$ with the same parity sequence. The universal statement follows algebraically; it is not inferred from a finite search. The displayed family consists of composite moduli for $r>0$ and makes no assertion about infinitely many successful prime moduli.

Distance four is optimal at length nine and dimension four: the Griesmer bound excludes $d\ge5$ because $5+3+2+1=11>9$. A $[9,4,4]$ code does **not** attain equality in the Griesmer length bound, since $4+2+1+1=8<9$.

### An exact finite exception and a layout limitation

For modulus 17, every one of the 289 seeds has distance at most three in both specified layouts, and distance three is attained. A standalone verifier checks a decomposition of the entire state space into nine cycles, every transition, every twenty-bit window, and all fifteen nonzero messages per seed. See [the certificates](certificates/README.md).

The layout assumption is substantive. If arbitrary permutations of the twenty bits are allowed, an even modulus can produce distance four. An explicit modulus-2 counterexample is recorded in [layout_counterexample.json](data/layout_counterexample.json). Thus the even-modulus theorem is not a theorem about arbitrary filling rules.

## Reproduced experiment

The C++ program exhaustively evaluates **10,271,911 ordered seeds** using exact integer arithmetic and all fifteen nonzero messages for each seed.

| Modulus selection | Endpoints | Number of moduli | Moduli attaining distance four |
|---|---:|---:|---:|
| First 100 primes starting at 11 | 11–569 | 100 | **99** |
| First 100 composites starting at 4 | 4–133 | 100 | **32** |

These counts match the source question's experiment under the row-major convention. The only failing prime in this finite selection is **17**. The failing odd composites are **9, 15, and 25**; every even modulus fails for the proved reason above.

The complete [census CSV](data/full_census.csv) records each distance histogram, maximum distance, first maximizing seed, and first distance-four seed where one exists. [Optimal witnesses](data/optimal_witnesses.json) include the recurrence window, parity matrix, and every codeword weight. These finite results do not establish that most odd moduli succeed in an asymptotic or probabilistic sense.

## Reproduce and verify

Core requirements: **Python 3.9+**, a **C++17 compiler** such as `g++`, and no third-party Python packages. GNU Make is optional; `make checksums` additionally uses `sha256sum`.

From the repository root, one command reruns the full census and both independent verifiers:

```sh
make reproduce
```

The equivalent direct commands are:

```sh
python3 src/verify.py --full
python3 src/verify_cycles.py
```

`--full` compiles the C++ source and recomputes the complete census in a temporary directory. It requires byte-for-byte agreement with the existing committed census before performing the Python checks, and compares the derived evidence without replacing the committed data. A mismatch or missing file is an error. To inspect and verify the committed data without compiling or rerunning the large census:

```sh
python3 src/verify.py
python3 src/verify_cycles.py
```

The first verifier checks the existing SHA-256 manifest before processing the committed data. A separate checksum check is available with `make checksums`. The [GitHub Actions workflow](.github/workflows/verify.yml) reruns the full standard-library workflow and checks that the regenerated data match the committed files.

### What is independently checked?

The C++ census uses packed binary words. The Python verifier independently constructs explicit coordinate tuples and computes the parity coordinates by binary dot products. It checks:

- Every seed for $m=2,\ldots,31$ in both layouts: **20,830 seed/layout cases**.
- Both modulus-17 seed certificates: **578 rows**.
- All **200 reported optimal witnesses** in the full census.
- All **200 reported maxima**, using a distance-four witness and the Griesmer upper bound, the exact even-modulus theorem, or independent exhaustive enumeration of the remaining small odd exceptions.
- The even-modulus weight enumerators, finite examples of the algebraic lifting construction, and the arbitrary-permutation counterexample.

The separate cycle verifier imports no project implementation. It checks all 289 states and all fifteen nonzero messages per state in both layouts, giving **8,670 explicit nonzero-codeword weight calculations**.

The full large-odd-modulus histograms are generated by C++ exhaustive enumeration; they are **not all independently re-enumerated in the standard-library Python verifier**. The exact scope of that verifier is recorded in [verification_report.json](data/verification_report.json). A separate complete NumPy audit, described below, independently checks those histograms as well. These computations are not formal proof-assistant developments.

### Completed independent full-census audit (optional NumPy workflow)

The separately implemented [NumPy audit](src/audit_numpy.py) has recomputed all **200 moduli**, **10,271,911 ordered seeds**, and **154,078,665 nonzero-codeword weights**. It stores explicit parity coordinates and uses ordinary integer row sums modulo two, without importing the main implementation or packing codewords into integers. **Every distance histogram, maximum, first maximizing seed, and first distance-four seed agrees with the C++ census.**

The [recorded audit report](audit/full_census_numpy.json) contains the per-modulus comparisons, the input CSV's SHA-256, and the actual Python/NumPy environment. To rerun this additional audit, NumPy is the only extra dependency:

```sh
python3 -m pip install numpy
python3 src/audit_numpy.py --output audit/local_numpy_audit.json
```

The separate output path preserves the recorded audit report. NumPy is optional for the standard-library workflow and CI above; the completed audit is additional evidence, not an implied dependency of `src/verify.py`.

## Repository guide

| Path | Contents |
|---|---|
| [paper/main.pdf](paper/main.pdf) | Research manuscript, including statements, proofs, computation, and limitations |
| [paper/main.tex](paper/main.tex) | Editable LaTeX source |
| [docs/README.zh-CN.md](docs/README.zh-CN.md) | Detailed Chinese explanation |
| [docs/literature-audit.md](docs/literature-audit.md) | Source attribution, search record, and scope audit |
| [src/scan.cpp](src/scan.cpp) | C++17 exhaustive census |
| [src/verify.py](src/verify.py) | Independent Python checks and full reproduction command |
| [src/verify_cycles.py](src/verify_cycles.py) | Standalone cycle and lift-certificate verifier |
| [src/audit_numpy.py](src/audit_numpy.py) | Optional independent full-census recomputation with explicit NumPy coordinates |
| [audit/full_census_numpy.json](audit/full_census_numpy.json) | Completed audit of every histogram, maximum, and first witness |
| [data/](data/) | Census, witnesses, verification report, and SHA-256 manifest |
| [certificates/README.md](certificates/README.md) | Certificate format, cycle table, and verification boundaries |

Build the paper with `make paper` using `latexmk`, or its `pdflatex` fallback. The compiled PDF is included for readers who do not have a TeX installation.

## References, status, and attribution

1. Shahd Yousif, [MathOverflow question 518117](https://mathoverflow.net/questions/518117/minimum-distance-and-griesmer-bound-of-9-4-binary-linear-codes-from-x-t1), 23 November 2026, and Shahrooz Janbaz's same-day comment. Accessed 30 November 2026.
2. J. H. Griesmer, *A Bound for Error-Correcting Codes*, IBM Journal of Research and Development **4**(5), 532–542 (1960), [doi:10.1147/rd.45.0532](https://doi.org/10.1147/rd.45.0532).

The [literature audit](docs/literature-audit.md) records what was checked and what remains uncertain. No answer was displayed on the source page when inspected; this does not establish worldwide novelty or priority. The result answers the stated structural mechanism under explicit conventions, with a stronger exact even-modulus bound. It does not classify every odd modulus or prove the source's empirical “most odd moduli” pattern.

**Maintainer:** [Herz1](https://github.com/Herz1). **Status:** AI-assisted working research note, not externally peer reviewed. AI tools carried out the mathematical derivation, implementation, computational checks, and drafting for this repository. This disclosure is not an assertion of human independent verification or endorsement by the original questioner or commenter. Corrections and prior references should be assessed against the explicit proofs and reproducible evidence.
