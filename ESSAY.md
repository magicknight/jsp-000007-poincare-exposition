# From Rubber-Band Loops to 28,773 Machine-Checked Files: The Three-Dimensional Poincaré Conjecture and Its 2026 Lean 4 Formalization

> **Exposition Submission for The Justin Sun Prize × MathDB Pilot**  
> **Problem ID**: [`JSP-000007`](https://github.com/TheJustinSunPrize/awards/blob/main/problems/catalog-0001-0100.md#JSP-000007) · [`MathDB #316224`](https://mathdb.com/p/316224/poincare-conjecture)  
> **Mathematical Proof**: Grigori Perelman (2002–2003), building on Richard Hamilton's Ricci Flow Program  
> **Lean 4 Formalization (Upstream)**: Ziyang Qin, Yuan Liao, Ayush Khaitan, and Bennett Chow (2026, `arXiv:2609.33842`, [`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry): `v0.1.3` initial Poincaré release 2026-09-27; `v0.1.5` preview 2026-10-09 on Lean/Mathlib `v4.35.0-rc3`, 28,773 `.lean` files)  
> **MathDB-Verified Revision**: [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3) (`mathdb-poincare-v0.1.3`, commit `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`, Lean/Mathlib `v4.33.1`, 14,234 modules / 22,902 Lake jobs, proving frozen target `FtpEvalBench.YPoincare_poincare_conjecture`)

---

## Abstract

For nearly a century, Henri Poincaré's 1904 question—whether every closed, simply connected three-dimensional manifold is topologically a three-sphere—stood as the central test of our ability to classify three-dimensional space. Paradoxically, higher dimensions ($n \ge 5$ and $n = 4$) fell first, leaving dimension three trapped between combinatorial chaos and geometric rigidity. The decisive breakthrough came not from purely topological cutting-and-pasting, but from treating the shape of space itself as a diffusive physical system: Richard Hamilton's **Ricci flow** ($\partial_t g = -2\,\mathrm{Ric}(g)$), completed by Grigori Perelman's 2002–2003 papers introducing entropy monotonicity, $\kappa$-non-collapsing, canonical neighborhood classification, controlled surgery across neck singularities, and finite-time extinction.

More than two decades later, in September 2026, a second watershed occurred: Ziyang Qin, Yuan Liao, Ayush Khaitan, and Bennett Chow completed a full, `sorry`-free formalization of both the smooth and topological three-dimensional Poincaré conjectures in **Lean 4** (initially released as `v0.1.3` on September 27, 2026 alongside `arXiv:2609.33842`, and expanded by October 9, 2026 in the `v0.1.5` preview to `28,773` `.lean` files across differential geometry, parabolic PDEs, spectral theory, Ricci flow with surgery, geometrization, and Moise's smoothing theorem). Their adapted `v0.1.3` submission fork (`liao9yuan/differential-geometry-mathdb`, commit `9f65eaf9`, `14,234` project modules) passed MathDB verification against the frozen homotopy-sphere target on November 11, 2026 and earned the inaugural **Justin Sun Prize × MathDB** Lean formalization award on November 25, 2026. This exposition guides readers from the topological intuition of Poincaré's 1904 mistake, through the analytic engine of Ricci flow with surgery, to the exact module architecture, the frozen MathDB target, and the epistemic scope of what Lean's kernel certifies.

---

## 1. Poincaré's 1904 Question and the Failure of Homology

In his 1900 *Second Complement to Analysis Situs*, Henri Poincaré conjectured that a closed, connected $n$-manifold with the same homology groups as the $n$-sphere $S^n$ must be homeomorphic to $S^n$. Four years later, in his 1904 *Fifth Complement*, Poincaré refuted his own conjecture by constructing a striking three-dimensional counterexample—now known as the **Poincaré homology sphere** $\Sigma^3$—and immediately replaced it with the sharper question that bears his name.

![Hopf Fibration of S^3](figures/fig1_hopf_s3.png)
*Figure 1. Stereographic projection of the Hopf fibration $S^1 \hookrightarrow S^3 \to S^2$. Nested tori decompose into mutually linked Villarceau circles, illustrating the rich global geometry of the three-sphere $S^3 \subset \mathbb{R}^4$.*

### 1.1 Homology vs. the Fundamental Group

Suppose $M$ is a closed, connected three-manifold without boundary. Homology $H_*(M;\mathbb{Z})$ counts $k$-dimensional cycles modulo boundaries; it is inherently **abelian**. When $M = \Sigma^3 = \mathrm{SO}(3)/I$ (the quotient of the 3D rotation group, or equivalently $\mathrm{SU}(2)/2I$, where $2I \subset \mathrm{SU}(2)$ is the **binary icosahedral group** of order $120$), its fundamental group is:

$$\pi_1(\Sigma^3) \cong 2I \cong \mathrm{SL}(2, \mathbb{F}_5).$$

Because $2I$ is a **perfect group**—meaning it equals its own commutator subgroup $[2I, 2I] = 2I$—its abelianization vanishes:

$$H_1(\Sigma^3; \mathbb{Z}) \cong \pi_1(\Sigma^3)^{\mathrm{ab}} = 2I / [2I, 2I] = 0.$$

By Poincaré duality and the Hurewicz theorem, $\Sigma^3$ therefore possesses the exact same homology groups as $S^3$:
$$H_0(\Sigma^3) \cong \mathbb{Z}, \quad H_1(\Sigma^3) = 0, \quad H_2(\Sigma^3) = 0, \quad H_3(\Sigma^3) \cong \mathbb{Z}.$$
Yet $\Sigma^3 \not\cong S^3$, because $\pi_1(\Sigma^3)$ has order $120$ while $\pi_1(S^3) = 1$.

### 1.2 The Lasso Test and the Exact Statement

Intuitively, a space is **simply connected** ($\pi_1(M) = 1$) if every closed loop drawn inside $M$ can be continuously contracted to a single point without leaving $M$. On a two-sphere $S^2$, every lasso slides smoothly off to a point ($\pi_1(S^2) = 0$). On a torus $T^2$, a loop encircling the tube or the central hole catches irrevocably ($\pi_1(T^2) \cong \mathbb{Z}^2$).

![Lasso Test on S^2 vs T^2](figures/fig2_lasso_test.png)
*Figure 2. The fundamental-group "lasso test": on $S^2$ (left), any closed loop shrinks continuously to a point; on $T^2$ (right), poloidal and toroidal loops catch around the central cavity.*

Poincaré's 1904 question asks whether triviality of $\pi_1$ characterizes the three-sphere:

> **Three-Dimensional Poincaré Conjecture (Topological Form).** *Every compact, Hausdorff, boundaryless, simply connected topological three-manifold $M$ is homeomorphic to the unit three-sphere $S^3 = \{x \in \mathbb{R}^4 : \|x\| = 1\}$.*

In Lean 4's Mathlib formulation (the exact target proved in `DifferentialGeometry/Topology/ThreeManifold/Poincare.lean`), this reads:
```lean
theorem poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₜ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1)
```

---

## 2. Why Dimension Three Was the Last Holdout

At first glance, higher dimensions seem harder. Yet the generalized Poincaré conjecture was solved *downward* in dimension:

| Dimension | Category | Breakthrough | Key Obstacle / Tool |
| :--- | :--- | :--- | :--- |
| $n = 2$ | `TOP` / `DIFF` | Classical (19th century) | Classification of surfaces via Euler characteristic $\chi = 2 - 2g$ |
| $n \ge 5$ | `DIFF` / `PL` / `TOP` | **Stephen Smale (1961)**, Stallings, Newman | **Whitney trick** has room ($2 + 2 < 5$) to cancel intersections via embedded 2-disks; $h$-cobordism theorem |
| $n = 4$ | `TOP` only | **Michael Freedman (1982)** | Infinite Casson handles substitute for missing Whitney disks (note: *smooth* 4D Poincaré remains open!) |
| **$n = 3$** | **`DIFF` & `TOP`** | **Grigori Perelman (2002–2003)** | No room for Whitney disks ($2 + 2 > 3$); topological knots and ambient complexity defeat pure handle theory |

### Bridging `TOP` and `DIFF`: Moise's Theorem

In dimension $n \ge 4$, topological (`TOP`) and smooth (`DIFF`) structures diverge dramatically (e.g., $\mathbb{R}^4$ admits uncountably many exotic smooth structures). Dimension three enjoys a crucial structural miracle established by **Edwin Moise (1952)**: every topological three-manifold admits an essentially unique piecewise-linear (`PL`) triangulation, and hence a compatible $C^\infty$ smooth structure.

This theorem is indispensable if one intends to attack the topological Poincaré conjecture using Riemannian geometry and partial differential equations (which require smooth metrics). Remarkably, the 2026 Lean 4 proof does not assume Moise's theorem as an axiom: it formalizes Moise's smoothing pipeline from scratch (`exists_isManifold_three` in `Moise352Producer.lean`, spanning 2,804 `.lean` files of planar Jordan–Schoenflies PL moves and three-dimensional chart gluing) to lift a purely topological 3-manifold `[ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]` into a smooth manifold `[IsManifold (𝓡 3) ∞ M]`.

### Thurston's Geometrization Horizon

In the 1970s–1980s, William Thurston embedded the Poincaré conjecture inside a sweeping vision: every compact orientable 3-manifold can be cut along embedded 2-spheres (prime decomposition) and incompressible tori (JSJ decomposition) into pieces, each admitting one of **eight homogeneous Thurston geometries** ($S^3, \mathbb{E}^3, \mathbb{H}^3, S^2 \times \mathbb{R}, \mathbb{H}^2 \times \mathbb{R}, \widetilde{\mathrm{SL}_2(\mathbb{R})}, \mathrm{Nil}, \mathrm{Sol}$). If $M$ is simply connected, no hyperbolic, flat, or product piece with infinite fundamental group can survive—leaving only $S^3$.

---

## 3. Hamilton's Ricci Flow Program (1982–1999)

In 1982, Richard Hamilton proposed an audacious analytic path to Thurston's program: equip a smooth closed 3-manifold $(M, g_0)$ with an arbitrary initial Riemannian metric and deform the metric by a geometric heat equation—the **Ricci flow**:

$$\frac{\partial}{\partial t} g_{ij}(t) = -2\,\mathrm{Ric}_{ij}(g(t)), \qquad g(0) = g_0.$$

![Ricci Flow Smoothing](figures/fig3_ricci_smoothing.png)
*Figure 3. Conceptual evolution under Ricci flow: regions of high positive scalar curvature (amber) shrink and relax, while negatively curved saddles (cyan) expand, smoothing metric irregularities toward round constant curvature.*

### 3.1 Why It Acts Like Heat Diffusion—and Why Gauge Fixing Is Needed

In harmonic coordinates around any point $p \in M$, the Ricci tensor expands as:
$$\mathrm{Ric}_{ij} = -\frac{1}{2}\,\Delta_g g_{ij} + \text{lower-order quadratic terms in }\partial g.$$
Thus $\partial_t g = -2\,\mathrm{Ric}$ looks tantalizingly like $\partial_t g \approx \Delta_g g$—a heat equation for the metric tensor! Intuitively, just as heat flow evens out hot spikes and cold troughs in temperature, Ricci flow shrinks positively curved bumps and swells negatively curved necks.

However, because $\mathrm{Ric}(g)$ is invariant under diffeomorphisms $\varphi \in \mathrm{Diff}(M)$, the linearized symbol of $-2\mathrm{Ric}$ vanishes along tangent directions generated by infinitesimal diffeomorphisms, making the raw PDE **weakly parabolic** rather than strictly parabolic. In 1983, Dennis DeTurck resolved this via the **Ricci–DeTurck trick**: fix a background metric $\bar{g}$ and evolve $\tilde{g}(t)$ by adding a Lie derivative term $\mathcal{L}_{W(t)}\tilde{g}(t)$ with $W^k = \tilde{g}^{ij}(\tilde{\Gamma}^k_{ij} - \bar{\Gamma}^k_{ij})$. This cancels the degenerate diffeomorphism directions, turning the equation into a strictly parabolic quasilinear system with guaranteed short-time existence and uniqueness. Solving the ODE for the flow of $-W$ then pulls $\tilde{g}(t)$ back to the true Ricci flow $g(t)$.

### 3.2 Hamilton's Three-Dimensional Curvature Arsenal

In his landmark 1982 paper, Hamilton proved that any closed 3-manifold admitting a metric with strictly positive Ricci curvature ($\mathrm{Ric}(g_0) > 0$) evolves under normalized Ricci flow to a round metric of constant positive sectional curvature, hence must be diffeomorphic to a spherical space form $S^3 / \Gamma$. For simply connected $M$, $\Gamma = 1$ and $M \cong S^3$.

For *arbitrary* initial metrics $g_0$ (which necessarily possess mixed positive and negative curvature), three analytical pillars developed by Hamilton became the backbone of Perelman's proof—and each sits inside the 2026 Lean 4 library:

1. **Hamilton–Ivey Pinching Estimate (1993)**: In dimension three, the Weyl tensor vanishes identically, so the full Riemann curvature operator $\mathrm{Rm}$ is algebraically controlled by $\mathrm{Ric}$ and scalar curvature $R$. Under Ricci flow on a closed 3-manifold with $\min \nu(0) \ge -1$, the lowest eigenvalue $\nu$ of $\mathrm{Rm}$ satisfies:
   $$R \ge (-\nu)\bigl[\ln(-\nu) + \ln(1+t) - 3\bigr] \qquad \text{whenever } \nu < 0.$$
   Crucially, wherever curvature blows up ($R \to +\infty$), any negative curvature becomes negligible compared to positive curvature: **ancient high-curvature regions are asymptotically nonnegatively curved** ($\sec \ge 0$)!
2. **Shi's Derivative Estimates (1989)**: Once $|\mathrm{Rm}| \le K$ on $M \times [0, T]$, every covariant derivative $|\nabla^m \mathrm{Rm}|$ is automatically bounded by $C_m(K, t)$, giving precompactness of pointed rescaled flows (Hamilton's compactness theorem).
3. **Hamilton's Matrix Harnack Inequality (1993)**: On complete solutions with bounded nonnegative curvature operator, a quadratic differential expression in $\mathrm{Rm}, \nabla \mathrm{Rm}, \nabla^2 R$ remains nonnegative, forcing $\partial_t R + \frac{R}{t} \ge 0$ and classifying blow-up limits.

### 3.3 The Roadblock of the 1990s: Singularity Formation & the Cigar

If $(M, g_0)$ is simply connected yet shaped like a thick dumbbell (two large spheres connected by a thin cylindrical neck $S^2 \times I$), the positive curvature of the $S^2$ cross-section along the neck drives it to pinch off at a finite time $T_1 < \infty$ while the outer bells remain macroscopic. Worse, Hamilton could not rule out two terrifying pathologies as $t \to T_1$:
- **Local collapsing**: Could curvature remain bounded relative to $r^{-2}$ while the volume of geodesic balls $\mathrm{Vol}(B(x,r))$ collapses to zero? If so, pointed Gromov–Hausdorff limits drop in dimension and blow up uncontrollably.
- **Cigar solitons**: Could a blow-up limit look like Hamilton's **cigar soliton** $\Sigma_{\mathrm{cigar}} \times \mathbb{R}$—an asymptotically flat, needle-like steady soliton whose tip collapses and defeats finite-time surgery?

For nearly a decade, Ricci flow stalled at this wall.

---

## 4. Perelman's Revolution (2002–2003)

In three preprints posted to arXiv between November 2002 and July 2003 (`math/0211159`, `math/0303109`, `math/0307245`), Grigori Perelman dismantled every analytic obstruction in Hamilton's program.

### 4.1 The $\mathcal{F}$- and $\mathcal{W}$-Entropy Functionals & $\kappa$-Non-Collapsing

Previously, Ricci flow was viewed as a non-variational parabolic flow. Perelman discovered that after coupling $g$ to a scalar potential $f$ and backward time scale $\tau > 0$ ($\partial_t \tau = -1$), Ricci flow becomes a **gradient flow** for two new Lyapunov functionals.

The scale-invariant **$\mathcal{W}$-entropy functional** is defined by:
$$\mathcal{W}(g, f, \tau) = \int_M \left[ \tau \left( R + |\nabla f|^2 \right) + f - n \right] (4\pi\tau)^{-n/2} e^{-f}\, dV_g,$$
subject to the probability constraint $\int_M (4\pi\tau)^{-n/2} e^{-f}\, dV_g = 1$. Along the coupled flow where $u = (4\pi\tau)^{-n/2}e^{-f}$ satisfies the **conjugate heat equation** $(-\partial_t - \Delta + R)u = 0$, Perelman proved the exact monotonicity formula:

$$\frac{d}{dt}\,\mathcal{W}(g, f, \tau) = 2\tau \int_M \left| \mathrm{Ric} + \nabla^2 f - \frac{1}{2\tau} g \right|^2 (4\pi\tau)^{-n/2} e^{-f}\, dV_g \;\ge\; 0.$$

Equality holds if and only if $(M, g)$ is a **shrinking Ricci soliton** ($\mathrm{Ric} + \nabla^2 f = \frac{1}{2\tau}g$). By testing $\mathcal{W}$ against bump functions supported on any small ball $B_g(x, r)$ whose volume ratio $\mathrm{Vol}(B_g(x,r))/r^n$ were too tiny, Perelman obtained an immediate contradiction with monotonicity! This established the celebrated **$\kappa$-non-collapsing theorem**: on finite time intervals, wherever $|\mathrm{Rm}| \le r^{-2}$ on $B(x,r)$, the volume satisfies:
$$\mathrm{Vol}_g(B_g(x, r)) \ge \kappa\, r^n.$$
Because the product $\Sigma_{\mathrm{cigar}} \times \mathbb{R}$ is $\kappa$-collapsed at large scales, **the cigar soliton was eliminated in one stroke**.

### 4.2 Canonical Neighborhoods & Ricci Flow with Surgery

Combining $\kappa$-non-collapsing, Hamilton–Ivey pinching ($\sec \ge 0$ in ancient limits), and Hamilton's Harnack inequality, Perelman classified *every* high-curvature region in dimension 3 (**Canonical Neighborhood Theorem**): any point with sufficiently large scalar curvature $R(x, t) \ge r_0^{-2}$ lies inside a neighborhood modeled (up to $\varepsilon$-precision after rescaling) on one of just three local geometries:
1. An **$\varepsilon$-neck**: isometric after scaling to a piece of the round cylinder $S^2 \times (-\varepsilon^{-1}, \varepsilon^{-1})$;
2. An **$\varepsilon$-cap**: a smooth cap diffeomorphic to $B^3$ or $\mathbb{R}P^3 \setminus \overline{B^3}$ closing off a neck (e.g., the Bryant soliton tip); or
3. A closed manifold of **positive sectional curvature** ($C$-component), which by Hamilton's 1982 theorem is already diffeomorphic to $S^3/\Gamma$.

![Neck Pinch and Surgery](figures/fig4_neck_pinch_surgery.png)
*Figure 4. Neck-pinch singularity and Perelman surgery: as scalar curvature concentrates in a thin cylindrical $\varepsilon$-neck (molten amber), surgery cuts along two $S^2$ cross-sections (cyan rings) and glues in smoothed standard 3-ball caps.*

Armed with this structural map, Perelman defined **Ricci flow with surgery** (`math/0303109`):
- Evolve the smooth flow until curvature blows up at the first singular time $T_1$.
- Identify the union of all high-curvature regions. Any closed component entirely covered by canonical neighborhoods is already known topologically (a spherical space form or $S^2 \times S^1$ bundle) and can be discarded and recorded.
- All remaining singular horns terminate in deep $\varepsilon$-necks. Slice across an $\varepsilon$-neck along an embedded $S^2$, discard the degenerate singular horn tip, and glue in a **standard capped 3-ball** $B^3$ whose metric smoothly interpolates to the round cylinder while preserving $\kappa$-non-collapsing and Hamilton–Ivey pinching.
- Crucially, Perelman proved that each surgery removes at least a uniform positive quantum of volume (relative to the surgery scale $\delta(t)$), ensuring **surgery times cannot accumulate**—only finitely many surgeries occur in any finite time interval $[0, T]$.

### 4.3 Finite-Time Extinction on Simply Connected Manifolds

The surgical flow proves Thurston's entire **Geometrization Conjecture** as $t \to \infty$. However, for a **simply connected** 3-manifold $M$, Perelman delivered an even cleaner finale in his third paper (`math/0307245`): **the flow goes extinct completely in finite time!**

Consider the nontrivial homotopy class of $S^3$ (or for a general simply connected prime summand, a nontrivial degree-1 sweepout $\Lambda$ of 2-spheres filling $M$). Define the **Colding–Minicozzi sweepout width** $W(g(t))$ as the infimum, over all sweepout maps $\sigma: S^2 \times [0,1] \to M$ in $\Lambda$, of the maximum area of any slice:
$$W(g(t)) = \inf_{\sigma \in \Lambda} \max_{s \in [0,1]} \mathrm{Area}_{g(t)}(\sigma(S^2 \times \{s\})).$$
By computing the evolution of minimal-2-sphere area along Ricci flow and analyzing how surgeries affect $W(t)$ (surgeries only discard or disconnect $S^2$ necks, *decreasing* or preserving the topological complexity of sweepouts), Perelman (and independently Colding–Minicozzi) showed that $W(t)$ satisfies the differential inequality:

$$\frac{d^+}{dt}\, W(g(t)) \le -4\pi + \frac{3}{4\bigl(t + \frac{1}{4}\bigr)}\, W(g(t)) \qquad \text{(schematic logarithmic decay rate)}.$$

The strictly negative $-4\pi$ driving term—coming from the Gauss–Bonnet theorem $\int_{S^2} K\, dA = 4\pi$ on minimal 2-spheres—forces $W(t)$ to hit **$0$ in finite time $T_{\mathrm{ext}} < \infty$**, leaving behind the **empty manifold $\emptyset$**!

![Finite-Time Extinction](figures/fig5_extinction_spheres.png)
*Figure 5. Post-surgery spherical components evolve smoothly under Ricci flow toward finite-time extinction ($W(t) \to 0$). Running the finitely many $S^2$-cap surgeries backward reconstructs $M$ as a connected sum of spherical factors—for simply connected $M$, forcing $M \cong S^3$.*

Working backward from the empty manifold through finitely many controlled $S^2$-neck surgeries, $M$ must be a finite connected sum of the closed spherical space forms discarded along the way. Since $\pi_1(M) = 1$, every prime summand must have trivial fundamental group, hence every summand is $S^3$, and $S^3 \# \cdots \# S^3 \cong S^3$.

---

## 5. From Human Verification to Machine Certification (2006–2026)

Perelman's three arXiv preprints were famously terse—roughly 70 pages combined for a theorem requiring years of PDE and geometric-analysis background to unpack. Between 2006 and 2008, independent human verification teams led by **Bruce Kleiner and John Lott** (`math/0605667`), **John Morgan and Gang Tian** (`math/0607607`), and **Huai-Dong Cao and Xi-Ping Zhu** wrote hundreds of pages filling in every analytical detail. Yet human peer review always carries a subtle social element: trust rests on a relatively small circle of geometric analysts checking delicate surgery bounds by hand.

### 5.1 The 2026 Lean 4 Formalization (`arXiv:2609.33842`)

On September 27, 2026, **Ziyang Qin** (Cornell Math+AI Lab), **Yuan Liao** (UC San Diego), **Ayush Khaitan** (Princeton University), and **Bennett Chow** (UC San Diego) released [`arXiv:2609.33842`](https://arxiv.org/abs/2609.33842) alongside the open-source Lean 4 library [`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry) (`v0.1.3` preview, commit `7a48598d`). Subsequent rapid releases added high-dimensional Poincaré (`v0.1.4`, October 5, 2026) and Thurston's geometrization conjecture plus Mostow–Prasad rigidity (`v0.1.5` preview, commit `bafefb7c`, October 9, 2026, pinned to Lean & Mathlib `v4.35.0-rc3`). On November 11, 2026, MathDB marked the adapted `v0.1.3` submission fork **Lean verified**, and on November 25, 2026, The Justin Sun Prize and MathDB conferred their inaugural pilot Lean formalization award (`JSP-000007`) on the four authors (with Qin and Liao noted as equal lead contributors).

![Lean 4 Crystal Proof Tower](figures/fig6_lean_crystal_tower.png)
*Figure 6. Architectural metaphor of the `qinz1yang/differential-geometry` Lean 4 library (reaching 28,773 `.lean` files by `v0.1.5`): foundational analysis, Sobolev/spectral theory, comparison geometry, Moise smoothing, and Ricci flow with surgery converging cleanly into the top-level theorem `poincare_conjecture`.*

Inspection of the upstream `qinz1yang/differential-geometry` repository (`v0.1.5` tree) reveals a monumental formal engineering achievement: **30,874 total files**, of which **28,773 are `.lean` source files** (while the narrower `v0.1.3` Poincaré closure verified on MathDB comprises `14,234` project modules / `22,902` Lake jobs). Rather than proving only a special smooth toy case, the authors built an end-to-end geometric analysis backbone:

| Subsystem (`DifferentialGeometry/...`) | `.lean` Files | Key Formalized Machinery |
| :--- | ---: | :--- |
| **`Geometry/Flow`** | **7,633** | DeTurck–Ricci equivalence, scalar curvature evolution, Hamilton–Ivey pinching (`DimensionThree/HamiltonIvey/{Pinching,RegionTransfer,RoundPinchingCone}.lean` & `Analysis/ODE/HamiltonIvey.lean`), Shi estimates (`TimeWeighted.lean`), Hamilton Matrix Harnack (`MatrixHarnack.lean`), Perelman $\mathcal{W}$-entropy (`PerelmanV.lean`), canonical neighborhoods, surgery existence & finite-time extinction (`exists_poincare_controlled_extinction`) |
| **`Topology/PiecewiseLinear`** | **2,804** | Moise's 1952 theorem (`Moise352Producer.lean`): polygonal Jordan/Schoenflies moves, ambient PL isotopy, and smoothing of arbitrary compact 3-manifolds (`exists_isManifold_three`) |
| **`Topology/ThreeManifold`** | **2,021** | Orientation from simple connectivity, prime/connected-sum reconstruction, `smooth_poincare_conjecture` & `poincare_conjecture` (`Poincare.lean`) |
| **`Geometry/Collapse`** | **1,981** | Gromov–Hausdorff collapse theory, Alexandrov/Cheeger–Colding local geometry |
| **`Geometry/Metric` & `Comparison`** | **2,411** | Metric completion, Bonnet–Myers diameter bound, Bishop–Gromov volume comparison |
| **`Analysis/Parabolic`, `Spectral`, `Sobolev`, `Elliptic`, `Integration`** | **2,925** | Strong parabolic maximum principles (scalar, cone, symmetric tensor), Li–Yau & Hamilton Harnack inequalities, Schauder regularity, chart-invariant divergence theorem, Bochner–Weitzenböck formulas, compact Laplacian resolvent, $H^k/W^{k,p}$ Sobolev towers, Moser tame estimates |
| **`Geometry/MinimalSurface`** | **405** | Minimal 2-spheres, sweepout width evolution under surgery (`SurgeryWidthEvolution.lean`) |
| **Other modules** (`Manifold`, `ODE`, `Curvature`, `Hyperbolic`, etc.) | **8,593** | Smooth ODE flow dependence, Mostow–Prasad rigidity, full Geometrization (`Geometrization.lean`), $n \ge 5$ Generalized Poincaré (`PoincareHighDim.lean`) |

### 5.2 Line-by-Line Walkthrough of the Top-Level Proof (`Poincare.lean`)

Remarkably, because all foundational and analytical lemmas are modularly encapsulated, the final file [`DifferentialGeometry/Topology/ThreeManifold/Poincare.lean`](https://github.com/qinz1yang/differential-geometry/blob/main/DifferentialGeometry/Topology/ThreeManifold/Poincare.lean) compresses the culmination of a century of mathematics into **just two concise theorems**:

```lean
theorem smooth_poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M] [IsManifold (𝓡 3) ∞ M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₘ⟮𝓡 3, 𝓡 3⟯ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1) := by
  -- 1. Equip smooth manifold M with a smooth Riemannian metric g
  obtain ⟨g⟩ := Geometry.nonempty_smoothRiemannianMetric (I := 𝓡 3) (M := M)
  -- 2. Simple connectivity forces orientability (π₁ = 1 => trivial first Stiefel-Whitney class)
  obtain ⟨o⟩ := Manifold.exists_manifoldOrientation_of_simply_connected
    (E := EuclideanSpace ℝ (Fin 3)) (M := M) (n := 3) (by simp)
  -- 3. Run Ricci flow with surgery from (M, g) to finite-time controlled extinction
  obtain ⟨W⟩ := PDE.RicciFlow.Surgery.exists_poincare_controlled_extinction
    { Carrier := M, orientation := o } g
  -- 4. Backward surgery reconstruction from the empty manifold yields M ≃_smooth S³
  exact W.nonempty_diffeomorph_sphere

theorem poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₜ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1) := by
  -- 5. Invoke Moise's smoothing theorem to install a compatible C^∞ atlas on topological M
  obtain ⟨C, hC⟩ := PiecewiseLinear.exists_isManifold_three (M := M)
  let := C
  let : IsManifold (𝓡 3) ∞ M := hC
  obtain ⟨f⟩ := smooth_poincare_conjecture M
  exact ⟨f.toHomeomorph⟩
```

### 5.3 The Frozen MathDB Target (`Submission.solution : Problem.Target`)

A crucial architectural detail distinguishes the upstream library from the exact artifact verified by MathDB on November 11, 2026. On MathDB [`#316224`](https://mathdb.com/p/316224/poincare-conjecture), the frozen benchmark statement comes from [`YPoincare_poincare_conjecture.lean`](https://github.com/mathdb-lean/problems/blob/26876961225fa83db241aa0d8b96f920cbc1c780/problems/millennium-poincare/YPoincare_poincare_conjecture.lean) (`mathdb-lean/problems` commit `26876961`, source SHA-256 `9609b79bd21353e74225bf0e87777ec0a5da6ba3448846fd0ee07b531a596d91`), which formulates Poincaré's conjecture via **homotopy equivalence to $S^3$** (`M ≃ₕ 𝕊³`, without assuming `CompactSpace M` or `SimplyConnectedSpace M` upfront):

```lean
def ConjectureFor (n : ℕ) : Prop :=
  ∀ (M : Type) [TopologicalSpace M] [T2Space M] [ChartedSpace (ℝ^n) M], M ≃ₕ 𝕊ⁿ → Nonempty (M ≃ₜ 𝕊ⁿ)

abbrev Target : Prop :=
    ConjectureFor 3
```

To match this frozen statement without altering upstream proofs, Yuan Liao maintained [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3) (branch `mathdb-poincare-v0.1.3`, verified commit `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`, pinned to MathDB's Lean/Mathlib `v4.33.1`). Built from upstream `v0.1.3` (`7a48598d`, `14,234` project modules / `22,902` Lake jobs), this fork backported the homotopy-sphere compactness bridge (`compactSpace_of_homotopyEquiv_sphere`) from `v0.1.4` and provided `Submission.lean`:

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

Commit `9f65eaf9` applied strictly limited verifier-compatibility edits (removing five trailing `run_cmd` axiom-inspection blocks and turning two `private opaque` declarations in `Barrier.lean` and `Construction.lean` into `private theorem` / `private def`) while keeping `Submission.lean` and the underlying proofs untouched.

### 5.4 Axiom Audit, Certification Scope, and Boundaries

In Lean 4, running `#print axioms` inspects the entire transitive dependency tree. Both the upstream theorem `DifferentialGeometry.Topology.poincare_conjecture` and MathDB's `Submission.solution` depend exclusively on Lean's three standard classical foundations, with **zero `sorryAx`** and **zero ad-hoc assumptions**:

```text
'DifferentialGeometry.Topology.poincare_conjecture' depends on axioms: [propext, Classical.choice, Quot.sound]
'Submission.solution' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Anyone with a workstation and Lean/Mathlib `v4.35.0-rc3` (or `v4.33.1` for the MathDB fork) can reproduce the build from source:
```bash
git clone https://github.com/qinz1yang/differential-geometry.git
cd differential-geometry
lake build DifferentialGeometry.Topology.ThreeManifold.Poincare
```

At the same time, epistemic rigor requires stating **what the Lean kernel check certifies and what it does not**:

| Scope | What Is Certified | What Is *Not* Certified by the Lean Kernel Alone |
| :--- | :--- | :--- |
| **Logical soundness** | Given the imported definitions and Lean 4/Mathlib axioms (`propext`, `Classical.choice`, `Quot.sound`), `Submission.solution` and `poincare_conjecture` are valid, `sorry`-free proofs of their formal types. | **Semantic correspondence of internal definitions**: Lean does not judge whether intermediate internal predicates (such as Ricci flow with surgery or PL smoothing definitions) capture textbook conventions; the library authors explicitly state that core definitions were human-verified. |
| **Frozen statement match** | `Submission.solution : Problem.Target` compiles directly against the unmodified frozen `FtpEvalBench.YPoincare_poincare_conjecture` module; overlapping environment constants match in type, value, and universe parameters. | **Trusted Computing Base (TCB)**: Correctness rests on the Lean 4 type checker, compiler, and standard Mathlib core remaining bug-free. |
| **Exposition audit** | Every statement, file path, commit SHA, and Lean snippet in this exposition was checked directly against the pinned GitHub repositories and official Justin Sun Prize / MathDB records. | **Local full rebuild**: The exposition author inspected the pinned sources, compatibility reports, and MathDB verification record rather than executing a multi-hour clean `lake build` from scratch. |

### 5.5 Authorship, Provenance, and AI-Assistance Disclosure

- **Original attribution**: All mathematical theorems are due to Henri Poincaré, Edwin Moise, Stephen Smale, Michael Freedman, Richard Hamilton, Grigori Perelman, Tobias Colding, William Minicozzi, and the verification expositions of Kleiner–Lott and Morgan–Tian. The Lean 4 formalization is solely the work of **Ziyang Qin, Yuan Liao, Ayush Khaitan, and Bennett Chow** (together with listed contributors to `qinz1yang/differential-geometry` and Mathlib). This repository contributes **exposition only**.
- **Claim traceability**: Every mathematical, formalization, and record claim in this exposition is mapped to its primary source in [`CLAIMS.md`](CLAIMS.md).
- **AI-assistance disclosure**: Generative AI tools assisted with editorial drafting, trilingual editorial translation and verification (English, Simplified Chinese, and French), provenance cross-checking, Blender 5.2 Cycles Python scene generation (`scripts/render_3d_assets.py`), instrumental background music synthesis (`scripts/generate_bgm.py`), and trilingual documentary voiceover synthesis (`Microsoft Edge neural TTS`: `en-US-BrianMultilingualNeural`, `zh-CN-YunyangNeural`, and `fr-FR-YvesNeural`, beat-aligned via `scripts/generate_voiceover.py`). All mathematical formulas, Lean source citations, translations, and visual/audio renders were verified against the primary files before publication.

---

## 6. References and Primary Sources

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
13. **Ziyang Qin, Yuan Liao, Ayush Khaitan, & Bennett Chow (2026)**, *A Lean Formalization of the Hamilton–Perelman Proof of the Three-Dimensional Poincaré Conjecture*, [`arXiv:2609.33842`](https://arxiv.org/abs/2609.33842) · Upstream Repository: [`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry) (`v0.1.3` / `v0.1.5`).
14. **The Justin Sun Prize × MathDB Record (`JSP-000007`)**: [Catalog Entry](https://github.com/TheJustinSunPrize/awards/blob/main/problems/catalog-0001-0100.md#JSP-000007) · [MathDB #316224](https://mathdb.com/p/316224/poincare-conjecture) · [Award Register](https://github.com/TheJustinSunPrize/awards/blob/main/awards/README.md) · [Lean Claim #5558](https://github.com/TheJustinSunPrize/awards/issues/5558) & [PR #5639](https://github.com/TheJustinSunPrize/awards/pull/5639).
15. **Yuan Liao (2026)**, *MathDB-specific Poincaré submission fork*, [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3) (branch `mathdb-poincare-v0.1.3`, commit `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`, `Submission.lean` & `MATHDB_SUBMISSION.md`).
16. **MathDB Frozen Statement (`YPoincare_poincare_conjecture.lean`)**: [`mathdb-lean/problems`](https://github.com/mathdb-lean/problems/blob/26876961225fa83db241aa0d8b96f920cbc1c780/problems/millennium-poincare/YPoincare_poincare_conjecture.lean) (commit `26876961225fa83db241aa0d8b96f920cbc1c780`).
