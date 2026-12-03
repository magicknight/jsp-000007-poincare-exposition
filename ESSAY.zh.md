# 从橡皮筋套索到 28,773 个机器核验文件：三维庞加莱猜想及其 2026 年 Lean 4 形式化证明

> **孙宇晨奖 × MathDB 试点征集专题解析投稿（简体中文版 / 英文主版见 [`ESSAY.md`](ESSAY.md)）**  
> **问题编号**：[`JSP-000007`](https://github.com/TheJustinSunPrize/awards/blob/main/problems/catalog-0001-0100.md#JSP-000007) · [`MathDB #316224`](https://mathdb.com/p/316224/poincare-conjecture)  
> **数学证明**：格里戈里·佩雷尔曼（Grigori Perelman，2002–2003），承接理查德·汉密尔顿（Richard Hamilton）的里奇流纲领  
> **Lean 4 形式化（上游主干库）**：Ziyang Qin、Yuan Liao、Ayush Khaitan 与 Bennett Chow（2026，`arXiv:2609.33842`，[`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry)：`v0.1.3` 2026-09-27 首发版；`v0.1.5` 2026-10-09 预览版，基于 Lean/Mathlib `v4.35.0-rc3`，共 `28,773` 个 `.lean` 文件）  
> **MathDB 实际验证版本**：[`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3)（分支 `mathdb-poincare-v0.1.3`，提交 `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`，Lean/Mathlib `v4.33.1`，`14,234` 个项目模块 / `22,902` 个 Lake 编译任务，证明冻结目标 `FtpEvalBench.YPoincare_poincare_conjecture`）

---

## 摘要

近一个世纪以来，昂利·庞加莱（Henri Poincaré）在 1904 年提出的问题——是否每一个封闭、单连通的三维流形在拓扑上都等价于三维球面——始终是检验人类能否分类三维空间的核心试金石。吊诡的是，更高维度（$n \ge 5$ 与 $n = 4$）反而率先告破，唯独三维空间被困在组合拓扑的混沌与几何刚性的夹缝之间。决定性的突破并非来自纯粹拓扑意义上的剪切粘贴，而是源自把空间本身的几何形状视为一种热扩散物理系统：理查德·汉密尔顿提出的**里奇流（Ricci flow）**（$\partial_t g = -2\,\mathrm{Ric}(g)$），再由格里戈里·佩雷尔曼在 2002–2003 年的三篇论文中引入单调熵泛函、$\kappa$-非坍缩定理、标准邻域分类、奇点颈部可控手术以及有限时间熄灭，最终完成闭环。

二十多年后的 2026 年 9 月，第二座里程碑拔地而起：Ziyang Qin、Yuan Liao、Ayush Khaitan 与 Bennett Chow 在 **Lean 4** 中完成了光滑版与拓扑版三维庞加莱猜想的完整、零 `sorry` 形式化证明（2026 年 9 月 27 日随 `arXiv:2609.33842` 首发 `v0.1.3`，并在 10 月 9 日的 `v0.1.5` 预览版扩展至横跨微分几何、抛物型偏微分方程、谱理论、带手术里奇流、几何化定理与 Moise 光滑化定理的 `28,773` 个 `.lean` 源码文件）。其适配版 `v0.1.3` 提交分支（`liao9yuan/differential-geometry-mathdb`，提交 `9f65eaf9`，`14,234` 个模块）于 2026 年 11 月 11 日在 MathDB 针对冻结同伦球面命题通过形式化核验，并于 2026 年 11 月 25 日斩获首届 **孙宇晨奖 × MathDB** Lean 形式化奖项。本文引导读者从庞加莱 1904 年构造反例的拓扑直觉出发，穿过带手术里奇流的分析引擎，直达完整 Lean 模块架构、MathDB 冻结命题目标以及形式化内核认证的严谨边界。

---

## 1. 庞加莱 1904 年之问与同调群的失效

在 1900 年的*《位置分析第二补篇》（Second Complement to Analysis Situs）*中，庞加莱曾猜想：任何与 $n$ 维球面 $S^n$ 具有相同同调群的封闭连通 $n$ 维流形必定同胚于 $S^n$。四年之后，在 1904 年的*《第五补篇》*中，庞加莱自己推翻了这一猜想——他构造出一个惊人的三维反例，即今天所称的**庞加莱同调球面（Poincaré homology sphere）** $\Sigma^3$——并随即将问题修正为至今仍以他名字命名的更精准命题。

![Hopf Fibration of S^3](figures/fig1_hopf_s3.png)
*图 1. Hopf 纤维丛 $S^1 \hookrightarrow S^3 \to S^2$ 的球极投影。多层嵌套环面分解为彼此环链的 Villarceau 圆周，直观展现嵌入 $\mathbb{R}^4$ 中的三维球面 $S^3$ 的丰富整体几何结构。*

### 1.1 同调群与基本群的本质差异

设 $M$ 为无边界的封闭连通三维流形。同调群 $H_*(M;\mathbb{Z})$ 计算模掉边界后的 $k$ 维闭链，它本质上是**阿贝尔（可交换）**的。当取 $M = \Sigma^3 = \mathrm{SO}(3)/I$（三维旋转群商去二十面体旋转群，等价于 $\mathrm{SU}(2)/2I$，其中 $2I \subset \mathrm{SU}(2)$ 为 120 阶的**二元二十面体群**）时，它的基本群为：

$$\pi_1(\Sigma^3) \cong 2I \cong \mathrm{SL}(2, \mathbb{F}_5).$$

由于 $2I$ 是一个**完全群（perfect group）**——即其自身恰好等于其换位子群 $[2I, 2I] = 2I$——它的阿贝尔化彻底消没：

$$H_1(\Sigma^3; \mathbb{Z}) \cong \pi_1(\Sigma^3)^{\mathrm{ab}} = 2I / [2I, 2I] = 0.$$

根据庞加莱对偶性与 Hurewicz 定理，$\Sigma^3$ 因而拥有与 $S^3$ 完全一致的各阶同调群：
$$H_0(\Sigma^3) \cong \mathbb{Z}, \quad H_1(\Sigma^3) = 0, \quad H_2(\Sigma^3) = 0, \quad H_3(\Sigma^3) \cong \mathbb{Z}.$$
然而 $\Sigma^3 \not\cong S^3$，因为 $\pi_1(\Sigma^3)$ 的阶数是 $120$，而 $\pi_1(S^3) = 1$。

### 1.2 套索检验与精确命题表述

直观而言，如果一个空间 $M$ 中任意一条闭合回路都可以不离开 $M$ 而连续收缩为一个点，那么该空间就是**单连通（simply connected）**的（$\pi_1(M) = 1$）。在二维球面 $S^2$ 上，任何套索都能顺滑地收紧为一个点（$\pi_1(S^2) = 0$）；而在环面 $T^2$ 上，绕过管壁或穿过中央孔洞的套索会被彻底卡住，无法缩为一点（$\pi_1(T^2) \cong \mathbb{Z}^2$）。

![Lasso Test on S^2 vs T^2](figures/fig2_lasso_test.png)
*图 2. 基本群的“套索检验”：在球面 $S^2$（左）上，任意闭合回路都能连续收缩为一点；在环面 $T^2$（右）上，经向（金色）与纬向（青色）回路均被中央孔洞或管腔卡住。*

庞加莱 1904 年的猜想正是追问 $\pi_1$ 的平凡性是否足以唯一刻画三维球面：

> **三维庞加莱猜想（拓扑形式）。** *任意紧致、Hausdorff、无边界且单连通的拓扑三维流形 $M$ 都同胚于单位三维球面 $S^3 = \{x \in \mathbb{R}^4 : \|x\| = 1\}$。*

在 Lean 4 的 Mathlib 形式化语言（即 `DifferentialGeometry/Topology/ThreeManifold/Poincare.lean` 所证明的目标）中，它写作：
```lean
theorem poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₜ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1)
```

---

## 2. 为何三维反而是最后被攻克的维度

乍看之下，高维空间似乎更难把握；然而广义庞加莱猜想在历史上却是**自高向低**逐维攻破的：

| 维度 | 范畴 | 历史突破 | 核心障碍与关键工具 |
| :--- | :--- | :--- | :--- |
| $n = 2$ | `TOP` / `DIFF` | 经典结论（19 世纪） | 利用欧拉示性数 $\chi = 2 - 2g$ 对曲面完成完全分类 |
| $n \ge 5$ | `DIFF` / `PL` / `TOP` | **斯梅尔（Stephen Smale，1961）**、Stallings、Newman | **Whitney 技巧**拥有充足空间（$2 + 2 < 5$），可通过嵌入二维圆盘消去相交点；配以 $h$-配边定理 |
| $n = 4$ | 仅 `TOP` | **弗里德曼（Michael Freedman，1982）** | 用无穷 Casson 柄替代缺失的 Whitney 圆盘（注：*光滑*四维庞加莱猜想至今仍未解决！） |
| **$n = 3$** | **`DIFF` 与 `TOP`** | **佩雷尔曼（Grigori Perelman，2002–2003）** | 维度过于拥挤（$2 + 2 > 3$），放不下 Whitney 圆盘；扭结与环境复杂性使纯柄分解方法失效 |

### 2.1 沟通 `TOP` 与 `DIFF`：Moise 光滑化定理

在 $n \ge 4$ 维空间中，拓扑结构（`TOP`）与光滑结构（`DIFF`）会出现剧烈分歧（例如 $\mathbb{R}^4$ 竟存在不可数多个互不微分同胚的怪异光滑结构）。然而三维空间享有一个由 **Edwin Moise（1952）** 证明的奇迹性质：任意拓扑三维流形都存在本质唯一的分段线性（`PL`）三角剖分，从而也唯一容许相容的 $C^\infty$ 光滑微分结构。

如果想借助黎曼几何与偏微分方程（这需要光滑度量）来攻克拓扑版庞加莱猜想，Moise 定理是不可或缺的桥梁。令人惊叹的是，2026 年的 Lean 4 证明并未把 Moise 定理当作公理直接引入，而是从零形式化了整条 Moise 光滑化链路（`Moise352Producer.lean` 中的 `exists_isManifold_three`，横跨 `2,804` 个 `.lean` 文件，涵盖平面 Jordan–Schoenflies 分段线性移动、三维环境 PL 同痕及坐标卡粘合），将纯拓扑三维流形 `[ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]` 严格提升为光滑流形 `[IsManifold (𝓡 3) ∞ M]`。

### 2.2 瑟斯顿几何化图景

20 世纪七八十年代，威廉·瑟斯顿（William Thurston）将庞加莱猜想纳入更宏伟的框架：任何紧致可定向三维流形都可以沿嵌入二维球面（素分解）和不可压缩环面（JSJ 分解）切开，使每一块均承载**八种齐性 Thurston 几何**之一（$S^3, \mathbb{E}^3, \mathbb{H}^3, S^2 \times \mathbb{R}, \mathbb{H}^2 \times \mathbb{R}, \widetilde{\mathrm{SL}_2(\mathbb{R})}, \mathrm{Nil}, \mathrm{Sol}$）。一旦 $M$ 单连通，任何具有无穷基本群的双曲块、平坦块或乘积块都无法存活——唯一剩下的只有 $S^3$。

---

## 3. 汉密尔顿的里奇流纲领（1982–1999）

1982 年，理查德·汉密尔顿提出了一条大胆的分析路径来推进瑟斯顿纲领：为光滑封闭三维流形 $(M, g_0)$ 赋予任意初始黎曼度量，并让度量按照一道几何热方程演化——这就是**里奇流（Ricci flow）**：

$$\frac{\partial}{\partial t} g_{ij}(t) = -2\,\mathrm{Ric}_{ij}(g(t)), \qquad g(0) = g_0.$$

![Ricci Flow Smoothing](figures/fig3_ricci_smoothing.png)
*图 3. 里奇流驱动的演化示意：高正标量曲率区域（琥珀色凸起）随流动收缩变平，负曲率马鞍区域（青色凹部）扩张舒展，将凹凸不平的初始度量逐渐抹平为常正曲率圆球。*

### 3.1 为何它像热扩散——以及为何需要规范固定

在任意点 $p \in M$ 附近的调和坐标系下，里奇张量展开为：
$$\mathrm{Ric}_{ij} = -\frac{1}{2}\,\Delta_g g_{ij} + \text{关于 }\partial g\text{ 的低阶二次项}.$$
因此 $\partial_t g = -2\,\mathrm{Ric}$ 看上去惊人地酷似 $\partial_t g \approx \Delta_g g$——度量张量的热方程！正如同热传导会抹平温度分布中的尖峰与深谷，里奇流也会压缩正曲率凸起并撑开负曲率凹颈。

然而，由于 $\mathrm{Ric}(g)$ 在微分同胚群 $\varphi \in \mathrm{Diff}(M)$ 作用下不变，$-2\mathrm{Ric}$ 线性化主象征在无穷小微分同胚切方向上退化为零，导致原始 PDE 仅是**弱抛物（weakly parabolic）**而非严格抛物的。1983 年，Dennis DeTurck 用**里奇–DeTurck 技巧**消除了这层障碍：固定一个背景度量 $\bar{g}$，在演化方程中加入李导数修正项 $\mathcal{L}_{W(t)}\tilde{g}(t)$（其中 $W^k = \tilde{g}^{ij}(\tilde{\Gamma}^k_{ij} - \bar{\Gamma}^k_{ij})$），精确抵消退化方向，使系统成为严格抛物拟线性方程，从而立即获得短时存在性与唯一性。再求解 $-W$ 向量场生成的常微分方程流，即可把 $\tilde{g}(t)$ 拉回真正的里奇流 $g(t)$。

### 3.2 汉密尔顿的三维曲率估计武器库

在 1982 年的奠基论文中，汉密尔顿证明了：任何容许严格正里奇曲率度量（$\mathrm{Ric}(g_0) > 0$）的封闭三维流形，在归一化里奇流下都会收敛到常正截面曲率度量，因此必然微分同胚于球面空间形式 $S^3/\Gamma$；对于单连通流形，$\Gamma = 1$，故 $M \cong S^3$。

而面对*任意*初始度量 $g_0$（不可避免地同时包含正曲率与负曲率），汉密尔顿发展出三大分析支柱，它们构成佩雷尔曼证明的骨架，并且全部被收入 2026 年的 Lean 4 形式化库中：

1. **Hamilton–Ivey 挤压估计（1993）**：在三维空间中，Weyl 外尔张量恒为零，完整黎曼曲率算子 $\mathrm{Rm}$ 完全由 $\mathrm{Ric}$ 与标量曲率 $R$ 代数决定。在满足 $\min \nu(0) \ge -1$ 的封闭三维流形上，$\mathrm{Rm}$ 的最小特征值 $\nu$ 沿流满足：
   $$R \ge (-\nu)\bigl[\ln(-\nu) + \ln(1+t) - 3\bigr] \qquad \text{当 }\nu < 0.$$
   关键在于：每当曲率爆破（$R \to +\infty$），任何负曲率相对于正曲率都会变得微不足道——**高曲率古老解在渐近极限下必具有非负截面曲率**（$\sec \ge 0$）！
2. **Shi 导数估计（1989）**：一旦在 $M \times [0, T]$ 上有界 $|\mathrm{Rm}| \le K$，所有各阶协变导数 $|\nabla^m \mathrm{Rm}|$ 便自动受 $C_m(K, t)$ 控制，由此导出带基点重标度流序列的预紧性（汉密尔顿紧致性定理）。
3. **汉密尔顿矩阵 Harnack 不等式（1993）**：在曲率算子非负且有界的完备解上，由 $\mathrm{Rm}, \nabla \mathrm{Rm}, \nabla^2 R$ 组成的二次微分表达式保持非负，迫使 $\partial_t R + \frac{R}{t} \ge 0$ 成立，从而严格约束奇点爆破极限的几何形态。

### 3.3 1990 年代的瓶颈：颈缩奇点与雪茄孤子

如果 $(M, g_0)$ 虽然单连通却长成一只粗哑铃（两个大球由一根细长柱形颈 $S^2 \times I$ 连接），颈部横截面 $S^2$ 的正曲率会驱动细颈在有限时刻 $T_1 < \infty$ 夹断爆破，而两端的球体依然保持宏观尺度。更棘手的是，当 $t \to T_1$ 时，汉密尔顿始终无法排除两种致命病态：
- **局部坍缩（Local collapsing）**：曲率相对 $r^{-2}$ 有界的同时，测地球体积比 $\mathrm{Vol}(B(x,r))/r^3$ 会不会塌陷趋零？如果会，带基点 Gromov–Hausdorff 极限就会降维，令分析彻底失控。
- **雪茄孤子（Cigar solitons）**：爆破极限会不会呈现出汉密尔顿的**雪茄孤子** $\Sigma_{\mathrm{cigar}} \times \mathbb{R}$——一种渐近平坦、针状的稳态孤子，其尖端坍缩将令有限次手术规划彻底破产？

整整近十年时间，里奇流研究停滞在这道高墙之前。

---

## 4. 佩雷尔曼的革命性突破（2002–2003）

在 2002 年 11 月至 2003 年 7 月发表于 arXiv 的三篇预印本（`math/0211159`、`math/0303109`、`math/0307245`）中，格里戈里·佩雷尔曼逐一拆除了汉密尔顿纲领上的所有分析障碍。

### 4.1 $\mathcal{F}$- 与 $\mathcal{W}$-熵泛函及 $\kappa$-非坍缩定理

此前，里奇流一直被视为非变分抛物方程。佩雷尔曼发现：只需将度量 $g$ 与标量势函数 $f$ 及逆向时间尺度 $\tau > 0$（$\partial_t \tau = -1$）耦合，里奇流立刻摇身一变为两个全新李雅普诺夫（Lyapunov）泛函的**梯度流**。

尺度不变的 **$\mathcal{W}$-熵泛函** 定义为：
$$\mathcal{W}(g, f, \tau) = \int_M \left[ \tau \left( R + |\nabla f|^2 \right) + f - n \right] (4\pi\tau)^{-n/2} e^{-f}\, dV_g,$$
并受概率归一化约束 $\int_M (4\pi\tau)^{-n/2} e^{-f}\, dV_g = 1$。当 $u = (4\pi\tau)^{-n/2}e^{-f}$ 满足**共轭热方程** $(-\partial_t - \Delta + R)u = 0$ 时，佩雷尔曼证明了精确的单调递增公式：

$$\frac{d}{dt}\,\mathcal{W}(g, f, \tau) = 2\tau \int_M \left| \mathrm{Ric} + \nabla^2 f - \frac{1}{2\tau} g \right|^2 (4\pi\tau)^{-n/2} e^{-f}\, dV_g \;\ge\; 0.$$

等号成立当且仅当 $(M, g)$ 是**收缩里奇孤子**（$\mathrm{Ric} + \nabla^2 f = \frac{1}{2\tau}g$）。只要用支集落在任意小测地球 $B_g(x, r)$ 上的截断测试函数去检验 $\mathcal{W}$，若其体积比 $\mathrm{Vol}(B_g(x,r))/r^n$ 过小，就会立刻与 $\mathcal{W}$-熵的单调性产生矛盾！这便确立了举世闻名的 **$\kappa$-非坍缩定理**：在有限时间区间内，只要 $|\mathrm{Rm}| \le r^{-2}$ 在 $B(x,r)$ 上成立，就必有下界：
$$\mathrm{Vol}_g(B_g(x, r)) \ge \kappa\, r^n.$$
由于乘积流形 $\Sigma_{\mathrm{cigar}} \times \mathbb{R}$ 在大尺度下恰恰是 $\kappa$-坍缩的，**雪茄孤子的幽灵被一击驱散**。

### 4.2 标准邻域分类与带手术的里奇流

结合 $\kappa$-非坍缩、Hamilton–Ivey 挤压（古老极限 $\sec \ge 0$）以及矩阵 Harnack 不等式，佩雷尔曼对三维中*所有*高曲率区域给出了彻底分类（**标准邻域定理**）：只要某点标量曲率足够大 $R(x, t) \ge r_0^{-2}$，重标度后的邻域在 $\varepsilon$-精度下必定落入以下三种局部几何之一：
1. **$\varepsilon$-颈（$\varepsilon$-neck）**：重标度后近乎等距于标准圆柱面 $S^2 \times (-\varepsilon^{-1}, \varepsilon^{-1})$；
2. **$\varepsilon$-帽（$\varepsilon$-cap）**：微分同胚于三维球 $B^3$ 或 $\mathbb{R}P^3 \setminus \overline{B^3}$ 的光滑帽盖，用来封闭一段细颈（如 Bryant 孤子顶端）；或
3. **正截面曲率闭组件**（$C$-component），由汉密尔顿 1982 年定理可知其必然已经微分同胚于 $S^3/\Gamma$。

![Neck Pinch and Surgery](figures/fig4_neck_pinch_surgery.png)
*图 4. 颈缩奇点与佩雷尔曼手术：当标量曲率集中到细长圆柱状 $\varepsilon$-颈（熔岩琥珀色）时，手术沿两个 $S^2$ 横截面（青色光环）精准切开，丢弃奇异角部并无缝粘接光滑的标准三维球帽。*

手握这张结构图谱，佩雷尔曼严格定义了**带手术的里奇流**（`math/0303109`）：
- 让光滑流自然演化，直至曲率在首个奇异时刻 $T_1$ 爆破。
- 识别全部高曲率区域：任何完全被标准邻域覆盖的封闭连通分支，其拓扑类型已完全已知（必为球面空间形式或 $S^2 \times S^1$ 纤维丛），予以记录后直接剔除。
- 余下所有奇异角（horns）均终结于深层 $\varepsilon$-颈。沿嵌入的 $S^2$ 截面切开 $\varepsilon$-颈，丢弃退化奇异端，缝合一个**标准加帽三维球** $B^3$，使其度量光滑过渡到标准圆柱并严格保持 $\kappa$-非坍缩性与 Hamilton–Ivey 挤压界。
- 更为关键的是，佩雷尔曼证明了每一次手术都会切除至少一个统一的正常数体积（相对于手术尺度 $\delta(t)$），从而保证**手术时刻绝对不会在有限时间内聚点累积**——任意有限区间 $[0, T]$ 内至多发生有限多次手术。

### 4.3 单连通流形的有限时间熄灭

当 $t \to \infty$ 时，带手术里奇流足以证明完整的瑟斯顿**几何化猜想**。而针对**单连通**三维流形 $M$，佩雷尔曼在第三篇论文（`math/0307245`）给出了更干脆利落的收官之击：**里奇流会在有限时间内彻底熄灭！**

考察 $S^3$ 的非平凡同伦类（对一般单连通素直和项，取充满 $M$ 的非平凡 1 度二维球面扫掠族 $\Lambda$），定义 **Colding–Minicozzi 扫掠宽度** $W(g(t))$ 为遍历族 $\Lambda$ 中所有扫掠映射 $\sigma: S^2 \times [0,1] \to M$ 时切片极大面积的下确界：
$$W(g(t)) = \inf_{\sigma \in \Lambda} \max_{s \in [0,1]} \mathrm{Area}_{g(t)}(\sigma(S^2 \times \{s\})).$$
通过计算极小二维球面面积沿里奇流的时间导数并分析手术对 $W(t)$ 的影响（手术仅丢弃组件或沿 $S^2$ 截断，只会*降低*或维持扫掠的拓扑复杂度），佩雷尔曼（以及独立发表的 Colding–Minicozzi）证明 $W(t)$ 满足微分不等式：

$$\frac{d^+}{dt}\, W(g(t)) \le -4\pi + \frac{3}{4\bigl(t + \frac{1}{4}\bigr)}\, W(g(t)) \qquad \text{（对数衰减上界示意）}.$$

源于极小二维球面上高斯–博内定理 $\int_{S^2} K\, dA = 4\pi$ 的严格负项 $-4\pi$，强迫扫掠宽度 $W(t)$ 必然在**有限时间 $T_{\mathrm{ext}} < \infty$ 跌至 $0$**，令整个流形演化为空集 $\emptyset$！

![Finite-Time Extinction](figures/fig5_extinction_spheres.png)
*图 5. 手术分离出的各球面分支在里奇流下平顺收缩直至有限时间熄灭（$W(t) \to 0$）。从空集出发沿有限多次 $S^2$ 手术逆推重构，即证明单连通流形 $M$ 同胚于 $S^3$。*

从空流形出发，沿着有限多次可控的 $S^2$-颈手术逆向重构，$M$ 必然是演化途中被记录并剥离的有限多个封闭球面空间形式的连通和。既然 $\pi_1(M) = 1$，每一个素直和项的基本群都只能平凡，故所有因子都是 $S^3$，即 $S^3 \# \cdots \# S^3 \cong S^3$。

---

## 5. 从人工审稿到机器内核认证（2006–2026）

佩雷尔曼的三篇预印本素以凝练著称——三篇合计仅约 70 页，却压缩了需要多年偏微分方程与几何分析训练才能消化的深度论证。2006 至 2008 年间，由 **Bruce Kleiner 与 John Lott**（`math/0605667`）、**John Morgan 与田刚（Gang Tian）**（`math/0607607`）以及 **曹怀东与朱熹平** 领衔的团队撰写了数百页详细验证论著逐行填补分析细节。即便如此，传统人工同行评审始终依赖一个高度专业化的数学家小圈子去手工核查脆弱的手术估计。

### 5.1 2026 年 Lean 4 形式化工程（`arXiv:2609.33842`）

2026 年 9 月 27 日，**Ziyang Qin**（康奈尔大学 Math+AI 实验室）、**Yuan Liao**（加州大学圣迭戈分校）、**Ayush Khaitan**（普林斯顿大学）与 **Bennett Chow**（加州大学圣迭戈分校）联合发布预印本 [`arXiv:2609.33842`](https://arxiv.org/abs/2609.33842) 及开源 Lean 4 数学库 [`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry)（`v0.1.3` 预览版，commit `7a48598d`）。团队随后在十天内接连推进出高维庞加莱猜想（`v0.1.4`，10 月 5 日）及瑟斯顿几何化猜想与 Mostow–Prasad 刚性定理（`v0.1.5` 预览版，commit `bafefb7c`，10 月 9 日，锁定 Lean & Mathlib `v4.35.0-rc3`）。2026 年 11 月 11 日，MathDB 将其适配版 `v0.1.3` 提交分支标记为 **Lean verified**；11 月 25 日，孙宇晨奖 × MathDB 正式将首届试点 Lean 形式化大奖（`JSP-000007`）授予四位作者（Qin 与 Liao 并列第一贡献者）。

![Lean 4 Crystal Proof Tower](figures/fig6_lean_crystal_tower.png)
*图 6. `qinz1yang/differential-geometry`（至 `v0.1.5` 扩展为 28,773 个 `.lean` 文件）的晶塔结构隐喻：基础分析、Sobolev 与谱理论、比较几何、Moise 光滑化以及带手术里奇流层层递进，最终汇聚至顶层定理 `poincare_conjecture`。*

对上游 `qinz1yang/differential-geometry`（`v0.1.5` 代码树）的源码盘点显示了这项形式工程的惊人体量：**全仓共 30,874 个文件，其中包含 28,773 个 `.lean` 源码文件**（而 MathDB 实际通过编译核验的窄化 `v0.1.3` 庞加莱闭环包含 `14,234` 个项目模块 / `22,902` 个 Lake 编译任务）。作者并未只证明光滑特例，而是从根基搭建了一整套几何分析基础设施：

| 子系统（`DifferentialGeometry/...`） | `.lean` 文件数 | 核心形式化内容 |
| :--- | ---: | :--- |
| **`Geometry/Flow`** | **7,633** | DeTurck–Ricci 等价性、标量曲率演化、Hamilton–Ivey 挤压（`DimensionThree/HamiltonIvey/{Pinching,RegionTransfer,RoundPinchingCone}.lean` 与 `Analysis/ODE/HamiltonIvey.lean`）、Shi 导数估计（`TimeWeighted.lean`）、汉密尔顿矩阵 Harnack（`MatrixHarnack.lean`）、佩雷尔曼 $\mathcal{W}$-熵（`PerelmanV.lean`）、标准邻域、手术存在性与有限时间熄灭（`exists_poincare_controlled_extinction`） |
| **`Topology/PiecewiseLinear`** | **2,804** | Moise 1952 定理（`Moise352Producer.lean`）：多边形 Jordan/Schoenflies 移动、环境 PL 同痕及紧致三维流形光滑化（`exists_isManifold_three`） |
| **`Topology/ThreeManifold`** | **2,021** | 由单连通性推出可定向性、素分解与连通和重构、`smooth_poincare_conjecture` 与 `poincare_conjecture`（`Poincare.lean`） |
| **`Geometry/Collapse`** | **1,981** | Gromov–Hausdorff 坍缩理论、Alexandrov/Cheeger–Colding 局部几何 |
| **`Geometry/Metric` 与 `Comparison`** | **2,411** | 度量完备化、Bonnet–Myers 直径界、Bishop–Gromov 体积比较定理 |
| **`Analysis/Parabolic`, `Spectral`, `Sobolev`, `Elliptic`, `Integration`** | **2,925** | 强抛物极值原理（标量、锥面、对称张量）、Li–Yau 与汉密尔顿 Harnack 不等式、Schauder 正则性、坐标卡不变散度定理、Bochner–Weitzenböck 公式、紧拉普拉斯预解式、$H^k/W^{k,p}$ Sobolev 塔、Moser 驯服估计 |
| **`Geometry/MinimalSurface`** | **405** | 极小二维球面、手术过程扫掠宽度演化（`SurgeryWidthEvolution.lean`） |
| **其余模块**（`Manifold`、`ODE`、`Curvature`、`Hyperbolic` 等） | **8,593** | ODE 光滑流依赖性、Mostow–Prasad 刚性、完整几何化猜想（`Geometrization.lean`）、$n \ge 5$ 广义庞加莱猜想（`PoincareHighDim.lean`） |

### 5.2 顶层证明源码逐行解析（`Poincare.lean`）

得益于底层引理的高度模块化封装，最终文件 [`DifferentialGeometry/Topology/ThreeManifold/Poincare.lean`](https://github.com/qinz1yang/differential-geometry/blob/main/DifferentialGeometry/Topology/ThreeManifold/Poincare.lean) 将百年数学征程浓缩为**短短两则顶层定理**：

```lean
theorem smooth_poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M] [IsManifold (𝓡 3) ∞ M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₘ⟮𝓡 3, 𝓡 3⟯ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1) := by
  -- 1. 为光滑流形 M 配备光滑黎曼度量 g
  obtain ⟨g⟩ := Geometry.nonempty_smoothRiemannianMetric (I := 𝓡 3) (M := M)
  -- 2. 单连通性推出可定向性（π₁ = 1 => 第一 Stiefel-Whitney 类平凡）
  obtain ⟨o⟩ := Manifold.exists_manifoldOrientation_of_simply_connected
    (E := EuclideanSpace ℝ (Fin 3)) (M := M) (n := 3) (by simp)
  -- 3. 从 (M, g) 启动带手术的里奇流直至有限时间可控熄灭
  obtain ⟨W⟩ := PDE.RicciFlow.Surgery.exists_poincare_controlled_extinction
    { Carrier := M, orientation := o } g
  -- 4. 从空流形逆推手术过程得到 M ≃_smooth S³
  exact W.nonempty_diffeomorph_sphere

theorem poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₜ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1) := by
  -- 5. 调用 Moise 光滑化定理为拓扑流形 M 安装相容 C^∞ 图册
  obtain ⟨C, hC⟩ := PiecewiseLinear.exists_isManifold_three (M := M)
  let := C
  let : IsManifold (𝓡 3) ∞ M := hC
  obtain ⟨f⟩ := smooth_poincare_conjecture M
  exact ⟨f.toHomeomorph⟩
```

### 5.3 MathDB 冻结基准命题（`Submission.solution : Problem.Target`）

一个常被忽略但极为关键的架构细节，区分了上游开源库与 2026 年 11 月 11 日在 MathDB 实际通过验证的提交版本。在 MathDB [`#316224`](https://mathdb.com/p/316224/poincare-conjecture) 上，冻结评估语句来自 [`YPoincare_poincare_conjecture.lean`](https://github.com/mathdb-lean/problems/blob/26876961225fa83db241aa0d8b96f920cbc1c780/problems/millennium-poincare/YPoincare_poincare_conjecture.lean)（`mathdb-lean/problems` 提交 `26876961`，源码 SHA-256 为 `9609b79bd21353e74225bf0e87777ec0a5da6ba3448846fd0ee07b531a596d91`），该冻结目标直接用**与 $S^3$ 同伦等价**（`M ≃ₕ 𝕊³`）表述猜想，并未在签名中预先假设 `CompactSpace M` 或 `SimplyConnectedSpace M`：

```lean
def ConjectureFor (n : ℕ) : Prop :=
  ∀ (M : Type) [TopologicalSpace M] [T2Space M] [ChartedSpace (ℝ^n) M], M ≃ₕ 𝕊ⁿ → Nonempty (M ≃ₜ 𝕊ⁿ)

abbrev Target : Prop :=
    ConjectureFor 3
```

为了在不改动上游定理的前提下严丝合缝地对接该冻结命题，Yuan Liao 维护了专用提交分支 [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3)（分支 `mathdb-poincare-v0.1.3`，验证提交 `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`，锁定 MathDB 环境的 Lean/Mathlib `v4.33.1`）。该分支基于上游 `v0.1.3`（`7a48598d`，`14,234` 个项目模块 / `22,902` 个 Lake 任务），从 `v0.1.4` 移植回同伦球面紧致性引理 `compactSpace_of_homotopyEquiv_sphere`，并编写 `Submission.lean` 完成闭环：

```lean
theorem solution : Problem.Target := by
  intro M _ _ _ h
  let : CompactSpace M :=
    DifferentialGeometry.Topology.compactSpace_of_homotopyEquiv_sphere h
  let : SimplyConnectedSpace (Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1) :=
    DifferentialGeometry.Topology.simplyConnectedSpace_sphere_of_two_le (by decide : 2 ≤ 3)
  let : SimplyConnectedSpace M := h.simplyConnectedSpace
  exact DifferentialGeometry.Topology.poincare_conjecture M
```

提交 `9f65eaf9` 仅做了严格受限的验证器兼容性微调（移除末尾五个 `#print axioms` 检查用 `run_cmd` 块，并将 `Barrier.lean` 与 `Construction.lean` 中的两个 `private opaque` 声明改为 `private theorem` / `private def`），`Submission.lean` 与核心证明主体均保持原样。

### 5.4 公理审计、认证范围与认知边界

在 Lean 4 中，执行 `#print axioms` 会递归核查整个传递依赖树。无论是上游主定理 `DifferentialGeometry.Topology.poincare_conjecture` 还是 MathDB 提交定理 `Submission.solution`，均完全不依赖 `sorryAx` 与任何自定义公理，仅依赖 Lean 的三条经典标准逻辑基础：

```text
'DifferentialGeometry.Topology.poincare_conjecture' depends on axioms: [propext, Classical.choice, Quot.sound]
'Submission.solution' depends on axioms: [propext, Classical.choice, Quot.sound]
```

任何配备工作站与 Lean/Mathlib `v4.35.0-rc3`（或对应 MathDB 分支的 `v4.33.1`）的读者均可从源码复现构建：
```bash
git clone https://github.com/qinz1yang/differential-geometry.git
cd differential-geometry
lake build DifferentialGeometry.Topology.ThreeManifold.Poincare
```

同时，严谨的科学精神要求清晰界定**Lean 内核验证了什么，又没有自动验证什么**：

| 维度 | Lean 内核严格保证的内容 | 仅凭 Lean 内核本身*无法*自动保证的内容 |
| :--- | :--- | :--- |
| **逻辑完备性** | 在导入定义及三条经典公理（`propext`、`Classical.choice`、`Quot.sound`）下，`Submission.solution` 与 `poincare_conjecture` 构成零 `sorry`、无漏洞的合法类型推导证明。 | **内部定义的数学语义保真度**：内核并不判断中间内部谓词（如带手术里奇流、PL 光滑化定义）是否忠实对应教材习惯；原库作者已在文档中明确说明核心几何定义均经过人工逐条核对。 |
| **冻结命题匹配** | `Submission.solution : Problem.Target` 直接基于未修改的冻结模块 `FtpEvalBench.YPoincare_poincare_conjecture` 编译通过；同名环境常量在类型、值与宇宙层级上均严格一致。 | **可信计算基（TCB）**：形式可靠性最终以 Lean 4 类型检查器、编译器及 Mathlib 基础核心本身无致命漏洞为前提。 |
| **本解析核查方式** | 本文所有结论、文件路径、提交 SHA 与 Lean 代码摘录均直接核对自锁定版本的 GitHub 仓库与 Justin Sun Prize / MathDB 官方档案。 | **本机全量重编**：本解析作者系直接审读源码树、兼容性记录与 MathDB 官方验证结果，而非在本机耗时数小时从零执行全仓 `lake build`。 |

### 5.5 署名归属、溯源账本与 AI 辅助披露

- **原始归属**：全部数学定理均归功于 Henri Poincaré、Edwin Moise、Stephen Smale、Michael Freedman、Richard Hamilton、Grigori Perelman、Tobias Colding、William Minicozzi，以及 Kleiner–Lott 与 Morgan–Tian 的验证论著；Lean 4 形式化工程完全归功于 **Ziyang Qin、Yuan Liao、Ayush Khaitan 与 Bennett Chow**（及 `qinz1yang/differential-geometry` 与 Mathlib 贡献者）。本仓库仅提供**数学与形式化专题解析**。
- **论断可追溯性**：本文所有数学、形式化与记录型论断均在 [`CLAIMS.md`](CLAIMS.md) 中逐条登记对应原始出处。
- **AI 辅助透明披露**：生成式 AI 工具辅助了本文的编辑起草、英/简中/法三语版本翻译校对、溯源核查、Blender 5.2 Cycles 3D 场景 Python 脚本编写（`scripts/render_3d_assets.py`）、纯器乐配乐合成（`scripts/generate_bgm.py`），以及三语纪录片旁白语音合成（`Microsoft Edge neural TTS`：`en-US-BrianMultilingualNeural`、`zh-CN-YunyangNeural` 与 `fr-FR-YvesNeural`，经 `scripts/generate_voiceover.py` 按节拍精准对齐）。发布前所有数学公式、Lean 源码引用、多语译文及视听渲染均已完成人工与工具核验。

---

## 6. 参考文献与原始文献

1. **Henri Poincaré (1904)**, *Cinquième complément à l'analysis situs*, Rendiconti del Circolo Matematico di Palermo **18**, 45–110.
2. **Edwin E. Moise (1952)**, *Affine structures in 3-manifolds. V. The triangulation theorem and Hauptvermutung*, Annals of Mathematics **56** (1), 96–114.
3. **Stephen Smale (1961)**, *Generalized Poincaré's conjecture in dimensions greater than four*, Annals of Mathematics **74** (2), 391–406.
4. **Michael H. Freedman (1982)**, *The topology of four-dimensional manifolds*, Journal of Differential Geometry **17** (3), 357–453.
5. **Richard S. Hamilton (1982)**, *Three-manifolds with positive Ricci curvature*, Journal of Differential Geometry **17** (2), 255–306.
6. **Richard S. Hamilton (1993)**, *The Harnack estimate for the Ricci flow*, Journal of Differential Geometry **37** (1), 225–243.
7. **Grigori Perelman (2002)**, *The entropy formula for the Ricci flow and its geometric applications*, [`arXiv:math/0211159`](https://arxiv.org/abs/math/0211159).
8. **Grigori Perelman (2003)**, *Ricci flow with surgery on three-manifolds*, [`arXiv:math/0303109`](https://arxiv.org/abs/math/0303109).
9. **Grigori Perelman (2003)**, *Finite extinction time for the solutions to the Ricci flow on certain three-manifolds*, [`arXiv:math/0307245`](https://arxiv.org/abs/math/0307245).
10. **Bruce Kleiner & John Lott (2008 / 2006)**, *Notes on Perelman's papers*, Geometry & Topology **12**, 2587–2855 ([`arXiv:math/0605667`](https://arxiv.org/abs/math/0605667)).
11. **John W. Morgan & Gang Tian (2007 / 2006)**, *Ricci Flow and the Poincaré Conjecture*, Clay Mathematics Monographs **3** ([`arXiv:math/0607607`](https://arxiv.org/abs/math/0607607)).
12. **Tobias H. Colding & William P. Minicozzi II (2005)**, *Estimates for the extinction time for the Ricci flow on certain 3-manifolds and a question of Perelman*, J. Amer. Math. Soc. **18**, 561–569.
13. **Ziyang Qin, Yuan Liao, Ayush Khaitan, & Bennett Chow (2026)**, *A Lean Formalization of the Hamilton–Perelman Proof of the Three-Dimensional Poincaré Conjecture*, [`arXiv:2609.33842`](https://arxiv.org/abs/2609.33842) · 上游仓库：[`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry)（`v0.1.3` / `v0.1.5`）。
14. **孙宇晨奖 × MathDB 官方档案（`JSP-000007`）**：[问题目录条目](https://github.com/TheJustinSunPrize/awards/blob/main/problems/catalog-0001-0100.md#JSP-000007) · [MathDB #316224](https://mathdb.com/p/316224/poincare-conjecture) · [获奖登记表](https://github.com/TheJustinSunPrize/awards/blob/main/awards/README.md) · [Lean 认领 Issue #5558](https://github.com/TheJustinSunPrize/awards/issues/5558) 与 [PR #5639](https://github.com/TheJustinSunPrize/awards/pull/5639)。
15. **Yuan Liao (2026)**, *MathDB 庞加莱提交适配分支*, [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3)（分支 `mathdb-poincare-v0.1.3`，提交 `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`，含 `Submission.lean` 与 `MATHDB_SUBMISSION.md`）。
16. **MathDB 冻结基准陈述（`YPoincare_poincare_conjecture.lean`）**：[`mathdb-lean/problems`](https://github.com/mathdb-lean/problems/blob/26876961225fa83db241aa0d8b96f920cbc1c780/problems/millennium-poincare/YPoincare_poincare_conjecture.lean)（提交 `26876961225fa83db241aa0d8b96f920cbc1c780`）。
