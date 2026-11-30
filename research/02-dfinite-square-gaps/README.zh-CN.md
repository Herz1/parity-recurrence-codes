# 平方稀疏支撑导致的非 D-有限性

**分类：** research / special functions / holonomic sequences  
**来源问题：** [Mathematics Stack Exchange 5153915](https://math.stackexchange.com/questions/5153915/non-existence-of-closed-forms-for-sum-n-0-infty-fracxn2n2)  
**状态：** 精确子问题已严格证明；更广义的“闭式”及特殊值问题仍未解决。

## 摘要

研究整函数
\[
S(x)=\sum_{n=0}^{\infty}\frac{x^{n^2}}{(n^2)!}
=\sum_{k=0}^{\infty}a_kx^k,
\qquad
a_k=\begin{cases}1/k!,&k\text{ 为完全平方数},\\0,&\text{否则。}\end{cases}
\]
本文证明 \(S\) 不是 D-有限函数（亦称 holonomic）。证明只用一个“零系数间隙”论证：D-有限幂级数的系数必满足有限阶多项式系数递推，而固定阶递推不可能在非零项之前容许任意长的连续零段。平方数支撑恰好存在任意长的这种间隙。因此，\(S\) 不满足任何非平凡的多项式系数线性常微分方程。这排除了广义超几何函数、标准 Meijer-G 函数及 D-有限函数的有限和与乘积形式，但**并未**排除所有 Fox-H 参数表示，也没有解决任意非零代数数处的特殊值问题。

## 1. 问题与范围

原问题询问该级数能否用标准特殊函数表示，以及是否存在非零整数或代数数 \(\alpha\)，使 \(S(\alpha)\) 能化为熟悉常数的闭式。由于“闭式”并没有唯一公认的数学定义，本文先处理一个精确定义、且非常重要的函数类：D-有限函数，即满足多项式系数齐次线性微分方程的幂级数。该类包括代数函数、指数函数、三角函数、广义超几何函数、标准 Meijer-G 函数，并对有限和与乘积封闭。

## 2. 主定理

**定理。** 整函数
\[
S(x)=\sum_{n\geq0}\frac{x^{n^2}}{(n^2)!}
\]
不是 D-有限函数。等价地，其系数序列 \((a_k)_{k\geq0}\) 不是 P-recursive。

### 证明

若 \((a_k)\) 是 P-recursive，则存在整数 \(r\geq0\) 和多项式 \(p_0,\ldots,p_r\in\mathbb C[k]\)，其中 \(p_r\not\equiv0\)，使得对所有充分大的整数 \(k\)，
\[
\sum_{j=0}^{r}p_j(k)a_{k+j}=0.
\tag{1}
\]
由 D-有限幂级数与 P-recursive 系数序列的等价性，只需证明这样的递推不存在。

因为非零多项式 \(p_r\) 只有有限多个整数根，所以存在 \(K\)，使
\[
p_r(k)\ne0\qquad(k\geq K).
\tag{2}
\]

选取足够大的平方数 \(q^2\)，使
\[
q^2-r\geq K,\qquad 2q-2>r.
\tag{3}
\]
令 \(k=q^2-r\)。前面的 \(r\) 个指标
\[
q^2-r,\ q^2-r+1,\ldots,q^2-1
\]
由 (3) 可知都严格位于相邻平方数 \((q-1)^2\) 与 \(q^2\) 之间。因此它们均不是平方数，于是
\[
a_k=a_{k+1}=\cdots=a_{k+r-1}=0,
\qquad
a_{k+r}=a_{q^2}=\frac1{(q^2)!}\ne0.
\]
将这些值代入 (1)，只剩
\[
p_r(k)a_{k+r}=0,
\]
这与 (2) 及 \(a_{q^2}\ne0\) 矛盾。因此系数序列不是 P-recursive，故 \(S\) 不是 D-有限函数。\(\square\)

若 \(r=0\)，递推直接要求所有充分大的平方指标满足 \(p_0(k)a_k=0\)，同样与非零多项式只有有限多个根矛盾。因此证明也覆盖零阶情形。

## 3. 推论

1. **不存在多项式系数线性 ODE。** 不存在非零微分算子 \(L=\sum_{j=0}^d q_j(x)\,d^j/dx^j\)，其中 \(q_j\in\mathbb C[x]\)，使 \(L(S)=0\)。
2. **不是代数函数。** 代数幂级数均为 D-有限，因此 \(S\) 关于 \(\mathbb C(x)\) 超越。
3. **排除 D-有限意义下的广义超几何、标准 Meijer-G 表示。** 这些标准函数满足多项式系数线性微分方程；D-有限函数的有限和与乘积仍为 D-有限。
4. **结论只依赖支撑集合。** 将平方数位置的非零系数 \(1/(n^2)!\) 替换为任意非零数，而在非平方位置仍置零，同样的证明仍然成立。

## 4. 结论边界

- “不是 D-有限”不等于在所有可能的定义下“没有闭式”。更广的特殊函数体系可能包含非 D-有限函数。
- 本证明不能排除所有 Fox-H 表示；只有已知为 D-有限的相应表示才被本定理排除。
- 本证明不能判定某个非零代数数 \(\alpha\) 处的 \(S(\alpha)\) 是代数数、超越数，或能否化为熟悉常数。一个函数不是 D-有限，并不妨碍它在某些特殊点取简单值。

因此，本文解决的是原问题中一个精确定义的结构性子问题，而不是整个闭式与特殊值问题。

## 5. 可复核性

证明完全符号化，不依赖数值拟合或有限实验。对任意固定递推阶数 \(r\)，由于 \(2q-2\to\infty\)，条件 (3) 总能满足。有限检查平方数前的零段只能用于说明机制，不能替代一般证明。

## 参考文献

1. Daniel Eduardo Ruiz, “[non-existence of closed forms for \(\sum_{n=0}^{\infty}x^{n^2}/(n^2)!\)](https://math.stackexchange.com/questions/5153915/non-existence-of-closed-forms-for-sum-n-0-infty-fracxn2n2),” Mathematics Stack Exchange, question 5153915, 2026-11-09。本文仅解决该问题中的 D-有限子问题。
2. Richard P. Stanley, “Differentiably Finite Power Series,” *European Journal of Combinatorics* **1** (1980), 175–188. [作者主页 PDF](https://math.mit.edu/~rstan/pubs/pubfiles/45.pdf)。特别是定理 1.5：D-有限幂级数与 P-recursive 系数序列等价。

## 研究声明

本文为 AI 辅助数学研究短文。定理和证明已完整写出，可独立检查；尚未经外部同行评审。本文不声称解决原问题中更广义的特殊值问题。
