# Literature and scope audit

**Audit date:** 2026-11-30.

**Status:** A finite, independent literature search supporting an AI-assisted research note. The note has not undergone external peer review. This document does not certify global novelty or establish priority over material that was not found.

## 1. Public question and prior observation

The motivating source is [MathOverflow question 518117](https://mathoverflow.net/questions/518117/minimum-distance-and-griesmer-bound-of-9-4-binary-linear-codes-from-x-t1), posted by the account **Shahd Yousif** on 2026-11-23. The complete question and its displayed comments were inspected on the audit date. No answer was displayed at that time.

The source asks why a quadratic modular recurrence produces different minimum distances for binary systematic codes when the modulus is even or odd. It reports a finite experiment, including an exceptional prime modulus of 17. A **Shahrooz Janbaz** comment dated 2026-11-23, displayed at 05:55 on the source page, already identifies the parity homomorphism for even moduli and the possibility of parity changes during modular reduction for odd moduli. That comment explicitly leaves the codeword-weight argument for an even-modulus distance bound to be supplied.

The algebraic distinction between even and odd moduli must therefore be attributed to that prior comment. The present note supplies the period-three classification, the exact distances under specified layouts, and reproducible finite computations. The source does not explicitly specify the matrix filling order; the note must state its convention rather than silently attribute one to the questioner.

## 2. Classical coding-theoretic source

The appropriate original reference is:

> J. H. Griesmer, *A Bound for Error-Correcting Codes*, IBM Journal of Research and Development **4**(5), 532–542, November 1960. DOI: [10.1147/rd.45.0532](https://doi.org/10.1147/rd.45.0532).

The [scan of the original paper](https://bitsavers.trailing-edge.com/pdf/ibm/IBM_Journal_of_Research_and_Development/045/ibmrd0405M.pdf) was inspected on 2026-11-30. Its printed page footers establish the November 1960 issue date. Section 2 develops the binary length bound, with Theorem 2 giving the sum of rounded terms. The bibliographic volume, issue, and page range were also checked against [the DBLP record for volume 4](https://dblp1.uni-trier.de/db/journals/ibmrd/ibmrd4.html). The DOI resolver itself was not accessible during this audit; the original scan, rather than a generated summary, was used for the mathematical reference.

In modern notation the binary bound is

$$
n\geq g_2(k,d):=\sum_{j=0}^{k-1}\left\lceil\frac{d}{2^j}\right\rceil.
$$

For length 9 and dimension 4,

$$
g_2(4,5)=5+3+2+1=11>9,
\qquad
g_2(4,4)=4+2+1+1=8.
$$

Consequently, distance 4 attains the distance upper bound obtained from Griesmer for these fixed parameters. It does **not** make a length-9 code a Griesmer code in the strict sense of equality in the length bound. Neither the bound nor this terminology distinction is a new result of the note.

## 3. Search record

All searches below were performed on 2026-11-30, using two general web-search indexes. Queries were varied because formulas, punctuation, and page identifiers are indexed inconsistently. These are the actual query strings or the explicitly identified short title fragment used in the searches.

| Search target | Queries used | Result relevant to this note |
|---|---|---|
| Question identifier and title | `"518117" "Griesmer"`; `"518117" "mathoverflow"`; `"518117" "mathoverflow" "solution"`; `"Minimum distance and Griesmer bound"`; `"minimum-distance-and-griesmer-bound-of-9-4"` | The question and MathOverflow listing pages were located. No separate complete solution was found. |
| Title outside MathOverflow | `"Minimum distance and Griesmer bound" -site:mathoverflow.net` | No relevant external solution was found among the returned results. |
| Recurrence and coding terminology | `"x_{t-1}" "x_t^2" "binary" codes`; `"x_{t+1}" "x_{t-1}" "Griesmer"`; `"minimum distance" "Griesmer" "x_t" "moduli"`; `"9,4" "even moduli" codes` | Relevant hits led back to the motivating question; other coding-theory results concerned different constructions. |
| Attribution and prior mechanism | `"Shahd Yousif" "codes"`; `"Shahd Yousif" Griesmer`; `"Shahd Yousif" "recurrence"`; `"parity-preserving ring homomorphism" "codes"` | No separate full treatment of this construction was found. Unrelated personal-name matches were discarded. |
| Left to Solve | `"518117" site:lefttosolve.com`; `"518117" "lefttosolve"`; `site:lefttosolve.com "Griesmer" "moduli"` | No indexed matching solution was found. The public homepage was inspected; this was not an exhaustive inspection of the site's complete database. |
| trureturing and its associated book | `"518117" site:trureturing.org`; `site:trureturing.org "Griesmer" "recurrence"`; `"518117" site:the-omega-institute.github.io` | No indexed matching solution was found. An attempted access to the generic `/research/` path returned 404, which is not evidence that no relevant page exists elsewhere. |
| Original Griesmer reference | `"A bound for error-correcting codes" Griesmer 1960`; `"Griesmer" "532–542" "1960" "IBM"`; `"A Bound for Error-Correcting Codes" "Theorem 2"` | The original paper scan and matching bibliographic metadata were located and inspected. |

Public sites checked include [MathOverflow](https://mathoverflow.net/), [Left to Solve](https://lefttosolve.com/), [trureturing](https://www.trureturing.org/), and the [trureturing book](https://the-omega-institute.github.io/trureturing-mdbook/). Searches of the latter sites were targeted checks, not certifications of their contents. The absence of a search hit does not exclude an unindexed answer, a different title, an unpublished proof, or an elementary treatment in another source.

## 4. Mathematical scope checked independently

For even moduli, parity is independent of the integer representative. Reduction of the recurrence to the binary field gives a sequence of period dividing three. Under either consecutive row-major filling or consecutive column-major filling of a 4-by-5 parity block, its first and fourth rows agree. A nonzero initial parity pair gives no zero parity row, so the associated systematic code has distance exactly 2; an initially even pair gives distance 1. This argument remains valid after a fixed starting offset.

For odd moduli, the phrase “take parity” requires a representative convention. The note uses least nonnegative residues. The failure of the period-three argument removes that particular obstruction; it does not prove the existence of a distance-4 seed for every odd modulus or an asymptotic statement about most odd moduli.

### Filling order is a substantive assumption

An unrestricted permutation of the twenty output positions can defeat the repeated-row obstruction. For example, the first twenty bits of the nonzero period-three sequence starting with `(0,1)` contain thirteen ones. They can therefore be rearranged into

$$
P=\begin{pmatrix}
1&1&1&0&0\\
1&1&0&1&0\\
1&1&0&0&1\\
0&1&1&1&1
\end{pmatrix}.
$$

An independent exact enumeration of all fifteen nonzero binary messages gives six codewords of weight 4, eight of weight 5, and one of weight 8 for `[I_4 | P]`; including the zero word, its weight enumerator is $1+6z^4+8z^5+z^8$. The matrix and the explicit permutation are recorded in [`data/layout_counterexample.json`](../data/layout_counterexample.json). Thus this rearranged construction has distance 4 even for an even modulus. This example shows why a theorem about the usual layouts must not be stated as a theorem about arbitrary filling rules. The layout restriction concerns the mathematical claim, not merely implementation style.

## 5. Publication wording and limits

Suitable wording for the manuscript is:

> We give a self-contained answer to the even-modulus obstruction in MathOverflow question 518117 under explicitly specified consecutive row-major and column-major filling conventions. Building on Janbaz's prior parity observation, we classify the attainable binary sequences and determine the exact minimum distance for every seed and every even modulus. Exact finite computations illustrate the odd-modulus case. A targeted literature search completed on 30 November 2026 did not locate a previously published complete treatment of this specific construction; no claim of exhaustive novelty or priority is made. This is an AI-assisted working note that has not undergone external peer review.

The note should not describe this as the solution of a longstanding major open problem, claim that the parity homomorphism observation is new, imply that numerical experiments establish an infinite family, or claim to classify all odd moduli. A MathOverflow page without answers is evidence of that page's displayed state, not proof that the underlying mathematics was unknown worldwide.

## 6. Attribution and updates

The questioner's and commenter's public display names are used solely to attribute their mathematical contributions. The source question and comments should remain cited even if a shorter proof is presented. This audit contains no claim that the original questioner or commenter has reviewed or endorsed the note. If earlier work or a source clarification is identified, the manuscript and this audit should be updated with the precise reference and any resulting change of scope.
