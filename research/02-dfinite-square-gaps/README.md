# A square-gap obstruction to D-finiteness

**Category:** research / special functions / holonomic sequences  
**Source problem:** [Mathematics Stack Exchange, question 5153915](https://math.stackexchange.com/questions/5153915/non-existence-of-closed-forms-for-sum-n-0-infty-fracxn2n2)  
**Status:** exact theorem proved; the broader “closed form” and special-value questions remain open here.

## Abstract

Consider
\[
S(x)=\sum_{n=0}^{\infty}\frac{x^{n^2}}{(n^2)!}
=\sum_{k=0}^{\infty}a_kx^k,
\qquad
a_k=\begin{cases}1/k!,&k\text{ is a square},\\0,&k\text{ is not a square.}\end{cases}
\]
We prove that \(S\) is not D-finite (equivalently, not holonomic). The proof is a short gap argument: coefficients of a D-finite series are P-recursive, and a polynomial-coefficient recurrence of fixed order cannot have arbitrarily long blocks of zeros immediately before nonzero terms. The square support has precisely such gaps. Consequently, \(S\) cannot be represented by a solution of a linear differential equation with polynomial coefficients. This rules out generalized hypergeometric and Meijer-G representations, and finite combinations of D-finite functions, whenever the proposed representation would be D-finite. It does **not** settle every meaning of “closed form”, every Fox-H parameterization, or the arithmetic nature of \(S(\alpha)\) at nonzero algebraic \(\alpha\).

## 1. Problem and scope

The source question asks whether \(S(x)\) has a closed form in standard special functions, and whether any nonzero integer or algebraic input gives a familiar closed-form constant. The power series is entire, since \(|a_k|\leq1/k!\).

The phrase “closed form” is not a mathematically fixed class. We therefore isolate a precise and important subclass: D-finite functions, namely formal power series satisfying a nontrivial homogeneous linear differential equation with polynomial coefficients. This class includes algebraic functions, exponentials, trigonometric functions, generalized hypergeometric functions, Meijer-G functions (where defined by their standard differential equations), and is closed under finite sums and products.

## 2. Main theorem

**Theorem.** The entire function
\[
S(x)=\sum_{n\geq0}\frac{x^{n^2}}{(n^2)!}
\]
is not D-finite over \(\mathbb C(x)\). Equivalently, its coefficient sequence \((a_k)_{k\geq0}\) is not P-recursive.

### Proof

Recall that a sequence \((a_k)\) is P-recursive if there are an integer \(r\geq0\) and polynomials \(p_0,\ldots,p_r\in\mathbb C[k]\), with \(p_r\not\equiv0\), such that
\[
\sum_{j=0}^{r}p_j(k)a_{k+j}=0
\tag{1}
\]
for all sufficiently large integers \(k\). By the D-finite/P-recursive equivalence, it is enough to show that no such recurrence exists.

Suppose, for contradiction, that (1) holds. Since \(p_r\) is a nonzero polynomial, it has only finitely many integer roots. Thus there is \(K\) such that
\[
p_r(k)\ne0\qquad(k\geq K).
\tag{2}
\]

Choose a square \(q^2\) so large that
\[
q^2-r\geq K,\qquad 2q-2>r.
\tag{3}
\]
Set \(k=q^2-r\). The preceding \(r\) indices
\[
q^2-r,\ q^2-r+1,\ldots,q^2-1
\]
are all strictly between \((q-1)^2\) and \(q^2\), by (3). None is a square. Hence
\[
a_k=a_{k+1}=\cdots=a_{k+r-1}=0,
\qquad
a_{k+r}=a_{q^2}=\frac1{(q^2)!}\ne0.
\]
Substituting this into (1) leaves
\[
p_r(k)a_{k+r}=0,
\]
contradicting (2) and the nonzero value of \(a_{q^2}\). Therefore \((a_k)\) is not P-recursive, and \(S\) is not D-finite. \(\square\)

### Edge case: recurrence order zero

If \(r=0\), equation (1) says \(p_0(k)a_k=0\) for all sufficiently large \(k\). Taking arbitrarily large square indices immediately contradicts the fact that a nonzero polynomial has only finitely many roots. Thus the argument also covers order zero.

## 3. Consequences

1. **No polynomial-coefficient linear ODE.** There is no nonzero operator \(L=\sum_{j=0}^d q_j(x)\,d^j/dx^j\), with \(q_j\in\mathbb C[x]\), such that \(L(S)=0\).
2. **No algebraic representation.** Algebraic power series are D-finite, so \(S\) is transcendental over \(\mathbb C(x)\).
3. **No generalized-hypergeometric or standard Meijer-G representation as a D-finite function.** These standard functions satisfy polynomial-coefficient linear differential equations. A finite expression built from D-finite functions using sums and products is also D-finite, so it cannot equal \(S\).
4. **The proof uses support, not coefficient size.** The factorial values \(1/(n^2)!\) can be replaced by any nonzero values on the squares and zero elsewhere; the same proof shows that the resulting sequence is not P-recursive.

## 4. What this does not prove

- “Not D-finite” is not the same as “has no closed form” under every possible definition. More general special-function classes can include non-D-finite functions.
- The proof does not rule out every possible Fox-H representation. Fox-H functions admit broad parameter regimes; only representations known to be D-finite are excluded by this theorem.
- It says nothing decisive about whether \(S(\alpha)\) is algebraic, transcendental, or expressible using familiar constants for a particular nonzero algebraic \(\alpha\). A function can be non-D-finite while some of its special values have simple forms.

Thus this note resolves a precise structural subproblem of the source question, not the entire question.

## 5. Reproducibility and verification

The proof is symbolic and consists of the finite-order recurrence assumption, the fact that a nonzero polynomial has finitely many roots, and the increasing gaps between consecutive squares. It does not depend on numerical fitting or finite computation. The inequalities in (3) can be satisfied for every fixed recurrence order \(r\), because \(2q-2\to\infty\).

A simple finite sanity check is to inspect the zero run immediately before each square. For fixed \(r\), once \(q> (r+2)/2\), the \(r\) indices immediately before \(q^2\) are non-squares. This check illustrates the proof but is not a substitute for it.

## References

1. Daniel Eduardo Ruiz, “[non-existence of closed forms for \(\sum_{n=0}^{\infty}x^{n^2}/(n^2)!\)](https://math.stackexchange.com/questions/5153915/non-existence-of-closed-forms-for-sum-n-0-infty-fracxn2n2),” Mathematics Stack Exchange, question 5153915, asked 9 November 2026. The present note addresses the D-finite subclass of the question.
2. Richard P. Stanley, “Differentiably Finite Power Series,” *European Journal of Combinatorics* **1** (1980), 175–188. [Author-hosted PDF](https://math.mit.edu/~rstan/pubs/pubfiles/45.pdf). In particular, Theorem 1.5 gives the equivalence between D-finite power series and P-recursive coefficient sequences.

## Research disclosure

This is an AI-assisted mathematical note. The theorem and proof are explicit above and can be checked independently. The note has not undergone external peer review. It does not claim that the original broad special-value question has been solved.
