# Des boucles élastiques aux 28 773 fichiers vérifiés par machine : la conjecture de Poincaré en dimension trois et sa formalisation en Lean 4 de 2026

> **Soumission d'exposé pour le pilote The Justin Sun Prize × MathDB (Édition française en hommage à Henri Poincaré · Édition canonique en anglais : [`ESSAY.md`](ESSAY.md))**  
> **Identifiant du problème** : [`JSP-000007`](https://github.com/TheJustinSunPrize/awards/blob/main/problems/catalog-0001-0100.md#JSP-000007) · [`MathDB #316224`](https://mathdb.com/p/316224/poincare-conjecture)  
> **Preuve mathématique** : Grigori Perelman (2002–2003), dans le sillage du programme du flot de Ricci de Richard Hamilton  
> **Formalisation Lean 4 (dépôt amont)** : Ziyang Qin, Yuan Liao, Ayush Khaitan et Bennett Chow (2026, `arXiv:2609.33842`, [`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry) : `v0.1.3` le 27/09/2026 ; aperçu `v0.1.5` le 09/10/2026 sous Lean/Mathlib `v4.35.0-rc3`, `28 773` fichiers `.lean`)  
> **Révision vérifiée sur MathDB** : [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3) (`mathdb-poincare-v0.1.3`, commit `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`, Lean/Mathlib `v4.33.1`, `14 234` modules / `22 902` tâches Lake, démontrant la cible gelée `FtpEvalBench.YPoincare_poincare_conjecture`)

---

## Résumé

Pendant près d'un siècle, la question posée en 1904 par Henri Poincaré — toute variété fermée et simplement connexe de dimension trois est-elle topologiquement une sphère $S^3$ ? — a constitué l'épreuve décisive de notre capacité à classifier l'espace tridimensionnel. Paradoxalement, les dimensions supérieures ($n \ge 5$ et $n = 4$) sont tombées les premières, laissant la dimension trois piégée entre chaos combinatoire et rigidité géométrique. La percée décisive ne vint pas de découpages purement topologiques, mais d'une idée physique qui traite la forme de l'espace comme un phénomène de diffusion thermique : le **flot de Ricci** de Richard Hamilton ($\partial_t g = -2\,\mathrm{Ric}(g)$), achevé par les articles de Grigori Perelman de 2002–2003 grâce à la monotonie de l'entropie, au théorème de $\kappa$-non-effondrement, à la classification des voisinages canoniques, à la chirurgie contrôlée à travers les singularités de col et à l'extinction en temps fini.

Plus de deux décennies plus tard, en septembre 2026, un second jalon historique a été franchi : Ziyang Qin, Yuan Liao, Ayush Khaitan et Bennett Chow ont achevé en **Lean 4** une formalisation complète et sans `sorry` des conjectures de Poincaré tridimensionnelles lisse et topologique (publiée initialement en `v0.1.3` le 27 septembre 2026 avec `arXiv:2609.33842`, puis étendue le 9 octobre 2026 dans l'aperçu `v0.1.5` à `28 773` fichiers `.lean` couvrant géométrie différentielle, EDP paraboliques, théorie spectrale, flot de Ricci avec chirurgie, géométrisation et théorème de lissage de Moise). Leur fork adapté `v0.1.3` (`liao9yuan/differential-geometry-mathdb`, commit `9f65eaf9`, `14 234` modules) a passé la vérification MathDB sur la cible gelée d'équivalence d'homotopie le 11 novembre 2026 et remporté le premier prix pilote **Justin Sun Prize × MathDB** pour Lean le 25 novembre 2026. Cet exposé guide le lecteur de l'intuition topologique de l'erreur initiale de Poincaré jusqu'au moteur analytique du flot de Ricci avec chirurgie, à l'architecture exacte des modules Lean, à la cible gelée de MathDB et à la portée épistémique de ce que certifie le noyau Lean.

---

## 1. La question de Poincaré en 1904 et l'insuffisance de l'homologie

Dans son *Deuxième complément à l'Analysis Situs* (1900), Henri Poincaré avait conjecturé qu'une $n$-variété fermée et connexe ayant les mêmes groupes d'homologie que la $n$-sphère $S^n$ devait être homéomorphe à $S^n$. Quatre ans plus tard, dans son *Cinquième complément* (1904), Poincaré réfuta sa propre conjecture en construisant un contre-exemple tridimensionnel célèbre — aujourd'hui appelé **sphère d'homologie de Poincaré** $\Sigma^3$ — et lui substitua aussitôt la question plus fine qui porte désormais son nom.

![Fibration de Hopf de S^3](figures/fig1_hopf_s3.png)
*Figure 1. Projection stéréographique de la fibration de Hopf $S^1 \hookrightarrow S^3 \to S^2$. Des tores emboîtés se décomposent en cercles de Villarceau mutuellement enlacés, révélant la riche géométrie globale de la sphère $S^3 \subset \mathbb{R}^4$.*

### 1.1 Homologie contre groupe fondamental

Soit $M$ une variété fermée connexe de dimension 3 sans bord. L'homologie $H_*(M;\mathbb{Z})$ dénombre les cycles de dimension $k$ modulo les bords ; elle est intrinsèquement **abélienne**. Lorsque $M = \Sigma^3 = \mathrm{SO}(3)/I$ (quotient du groupe des rotations 3D, ou de façon équivalente $\mathrm{SU}(2)/2I$, où $2I \subset \mathrm{SU}(2)$ est le **groupe binaire icosaédral** d'ordre $120$), son groupe fondamental est :

$$\pi_1(\Sigma^3) \cong 2I \cong \mathrm{SL}(2, \mathbb{F}_5).$$

Comme $2I$ est un **groupe parfait** — égal à son propre sous-groupe dérivé $[2I, 2I] = 2I$ — son abélianisé s'annule :

$$H_1(\Sigma^3; \mathbb{Z}) \cong \pi_1(\Sigma^3)^{\mathrm{ab}} = 2I / [2I, 2I] = 0.$$

Par dualité de Poincaré et par le théorème d'Hurewicz, $\Sigma^3$ possède exactement les mêmes groupes d'homologie que $S^3$ :
$$H_0(\Sigma^3) \cong \mathbb{Z}, \quad H_1(\Sigma^3) = 0, \quad H_2(\Sigma^3) = 0, \quad H_3(\Sigma^3) \cong \mathbb{Z}.$$
Pourtant $\Sigma^3 \not\cong S^3$, car $\pi_1(\Sigma^3)$ est d'ordre $120$ tandis que $\pi_1(S^3) = 1$.

### 1.2 Le test du lasso et l'énoncé exact

Intuitivement, un espace est **simplement connexe** ($\pi_1(M) = 1$) si tout lacet fermé tracé dans $M$ peut être contracté continûment en un point sans quitter $M$. Sur la sphère $S^2$, tout lasso glisse jusqu'à un point ($\pi_1(S^2) = 0$). Sur le tore $T^2$, un lacet enserrant le tube ou la cavité centrale reste irrémédiablement accroché ($\pi_1(T^2) \cong \mathbb{Z}^2$).

![Test du lasso sur S^2 et T^2](figures/fig2_lasso_test.png)
*Figure 2. Le « test du lasso » pour le groupe fondamental : sur $S^2$ (à gauche), toute boucle fermée se contracte continûment en un point ; sur $T^2$ (à droite), les lacets poloïdal (or) et longitudinal (cyan) restent bloqués autour du trou central.*

La question de Poincaré de 1904 demande si la trivialité de $\pi_1$ suffit à caractériser la sphère $S^3$ :

> **Conjecture de Poincaré en dimension 3 (forme topologique).** *Toute variété topologique de dimension trois, compacte, séparée (Hausdorff), sans bord et simplement connexe $M$ est homéomorphe à la sphère unité $S^3 = \{x \in \mathbb{R}^4 : \|x\| = 1\}$.*

Dans le formalisme Mathlib de Lean 4 (cible exacte démontrée dans `DifferentialGeometry/Topology/ThreeManifold/Poincare.lean`), cet énoncé s'écrit :
```lean
theorem poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₜ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1)
```

---

## 2. Pourquoi la dimension trois a résisté en dernier

À première vue, les grandes dimensions paraissent plus redoutables. Pourtant, la conjecture de Poincaré généralisée fut résolue *en descendant* les dimensions :

| Dimension | Catégorie | Percée décisive | Obstacle principal / Outil |
| :--- | :--- | :--- | :--- |
| $n = 2$ | `TOP` / `DIFF` | Classique (XIXe siècle) | Classification des surfaces par la caractéristique d'Euler $\chi = 2 - 2g$ |
| $n \ge 5$ | `DIFF` / `PL` / `TOP` | **Stephen Smale (1961)**, Stallings, Newman | L'**astuce de Whitney** dispose de place ($2 + 2 < 5$) pour annuler les intersections via des disques 2D plongés ; théorème du $h$-cobordisme |
| $n = 4$ | `TOP` uniquement | **Michael Freedman (1982)** | Des anses de Casson infinies remplacent les disques de Whitney manquants (remarque : la version *lisse* en 4D reste ouverte !) |
| **$n = 3$** | **`DIFF` & `TOP`** | **Grigori Perelman (2002–2003)** | Espace trop exigu pour les disques de Whitney ($2 + 2 > 3$) ; nouage topologique et complexité ambiante tiennent la théorie pure des anses en échec |

### 2.1 Relier `TOP` et `DIFF` : le théorème de Moise

Pour $n \ge 4$, les structures topologiques (`TOP`) et différentielles lisses (`DIFF`) divergent fortement (par exemple, $\mathbb{R}^4$ admet une infinité non dénombrable de structures lisses exotiques). La dimension trois jouit d'un miracle structural établi par **Edwin Moise (1952)** : toute 3-variété topologique admet une triangulation linéaire par morceaux (`PL`) essentiellement unique, et donc une structure lisse $C^\infty$ compatible.

Ce théorème est indispensable pour attaquer la conjecture topologique à l'aide de la géométrie riemannienne et des équations aux dérivées partielles (qui exigent une métrique lisse). Fait remarquable, la preuve Lean 4 de 2026 ne pose pas le théorème de Moise comme axiome : elle formalise intégralement le lissage de Moise (`exists_isManifold_three` dans `Moise352Producer.lean`, couvrant `2 804` fichiers `.lean` de mouvements PL de Jordan–Schoenflies et de recollement de cartes 3D) pour munir toute 3-variété purement topologique `[ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]` d'une structure lisse `[IsManifold (𝓡 3) ∞ M]`.

### 2.2 L'horizon de géométrisation de Thurston

Dans les années 1970–1980, William Thurston replaça la conjecture de Poincaré dans une vision globale : toute 3-variété compacte orientable se découpe le long de 2-sphères plongées (décomposition en facteurs premiers) et de tores incompressibles (décomposition JSJ) en morceaux portant chacun l'une des **huit géométries homogènes de Thurston** ($S^3, \mathbb{E}^3, \mathbb{H}^3, S^2 \times \mathbb{R}, \mathbb{H}^2 \times \mathbb{R}, \widetilde{\mathrm{SL}_2(\mathbb{R})}, \mathrm{Nil}, \mathrm{Sol}$). Si $M$ est simplement connexe, aucun morceau hyperbolique, plat ou produit à groupe fondamental infini ne peut subsister — il ne reste que $S^3$.

---

## 3. Le programme du flot de Ricci de Hamilton (1982–1999)

En 1982, Richard Hamilton proposa une voie analytique audacieuse vers le programme de Thurston : équiper une 3-variété lisse fermée $(M, g_0)$ d'une métrique riemannienne initiale quelconque et la déformer selon une équation de la chaleur géométrique — le **flot de Ricci** :

$$\frac{\partial}{\partial t} g_{ij}(t) = -2\,\mathrm{Ric}_{ij}(g(t)), \qquad g(0) = g_0.$$

![Lissage par flot de Ricci](figures/fig3_ricci_smoothing.png)
*Figure 3. Évolution conceptuelle sous le flot de Ricci : les régions de forte courbure scalaire positive (ambre) se contractent et se détendent, tandis que les cols à courbure négative (cyan) s'élargissent, lissant les irrégularités vers une courbure constante sphérique.*

### 3.1 Diffusion thermique et fixation de jauge

En coordonnées harmoniques autour de tout point $p \in M$, le tenseur de Ricci se développe sous la forme :
$$\mathrm{Ric}_{ij} = -\frac{1}{2}\,\Delta_g g_{ij} + \text{termes quadratiques d'ordre inférieur en }\partial g.$$
Ainsi $\partial_t g = -2\,\mathrm{Ric}$ ressemble de près à $\partial_t g \approx \Delta_g g$ — une équation de la chaleur pour le tenseur métrique ! Tout comme la chaleur nivelle pics chauds et creux froids, le flot de Ricci résorbe les bosses de courbure positive et dilate les cols à courbure négative.

Toutefois, comme $\mathrm{Ric}(g)$ est invariant sous l'action des difféomorphismes $\varphi \in \mathrm{Diff}(M)$, le symbole linéarisé de $-2\mathrm{Ric}$ s'annule dans les directions tangentes engendrées par les difféomorphismes infinitésimaux, rendant l'EDP brute **faiblement parabolique**. En 1983, Dennis DeTurck résolut ce défaut via l'**astuce de Ricci–DeTurck** : en fixant une métrique de référence $\bar{g}$ et en ajoutant la dérivée de Lie $\mathcal{L}_{W(t)}\tilde{g}(t)$ où $W^k = \tilde{g}^{ij}(\tilde{\Gamma}^k_{ij} - \bar{\Gamma}^k_{ij})$, on annule les directions de jauge dégénérées et on obtient un système quasi-linéaire strictement parabolique assurant existence et unicité en temps court. La résolution de l'EDO associée à $-W$ ramène ensuite $\tilde{g}(t)$ au flot de Ricci véritable $g(t)$.

### 3.2 L'arsenal de courbure tridimensionnelle de Hamilton

Dans son article fondateur de 1982, Hamilton montra que toute 3-variété fermée admettant une métrique à courbure de Ricci strictement positive ($\mathrm{Ric}(g_0) > 0$) évolue sous le flot normalisé vers une métrique ronde à courbure sectionnelle constante positive, et est donc difféomorphe à un espace sphérique $S^3/\Gamma$ (et $M \cong S^3$ si $\pi_1(M) = 1$).

Pour des métriques initiales *arbitraires* $g_0$ (présentant à la fois des courbures positives et négatives), Hamilton bâtit trois piliers analytiques qui forment l'ossature de la preuve de Perelman — et figurent intégralement dans la bibliothèque Lean 4 de 2026 :

1. **Estimation de pincement de Hamilton–Ivey (1993)** : En dimension 3, le tenseur de Weyl s'annule identiquement ; tout l'opérateur de courbure de Riemann $\mathrm{Rm}$ est donc contrôlé algébriquement par $\mathrm{Ric}$ et la courbure scalaire $R$. Sous le flot de Ricci sur une 3-variété fermée vérifiant $\min \nu(0) \ge -1$, la plus petite valeur propre $\nu$ de $\mathrm{Rm}$ satisfait :
   $$R \ge (-\nu)\bigl[\ln(-\nu) + \ln(1+t) - 3\bigr] \qquad \text{dès que }\nu < 0.$$
   Conséquence cruciale : partout où la courbure explose ($R \to +\infty$), toute courbure négative devient négligeable devant la courbure positive — **les limites anciennes à haute courbure sont asymptotiquement à courbure sectionnelle non négative** ($\sec \ge 0$) !
2. **Estimations des dérivées de Shi (1989)** : Dès que $|\mathrm{Rm}| \le K$ sur $M \times [0, T]$, toutes les dérivées covariantes $|\nabla^m \mathrm{Rm}|$ sont uniformément bornées par $C_m(K, t)$, garantissant la précompacité des flots renormalisés pointés (théorème de compacité de Hamilton).
3. **Inégalité de Harnack matricielle de Hamilton (1993)** : Sur les solutions complètes à opérateur de courbure borné et non négatif, une expression différentielle quadratique en $\mathrm{Rm}, \nabla \mathrm{Rm}, \nabla^2 R$ demeure positive, imposant $\partial_t R + \frac{R}{t} \ge 0$ et classifiant les modèles d'explosion.

### 3.3 L'impasse des années 1990 : pincement de col et soliton cigare

Si $(M, g_0)$, bien que simplement connexe, a la forme d'un haltère (deux grandes sphères reliées par un mince col cylindrique $S^2 \times I$), la courbure positive des sections $S^2$ du col provoque son pincement en un temps fini $T_1 < \infty$ tandis que les lobes externes restent macroscopiques. Pire, à l'approche de $T_1$, Hamilton ne parvenait pas à écarter deux pathologies redoutables :
- **L'effondrement local (local collapsing)** : Le volume de boules géodésiques $\mathrm{Vol}(B(x,r))$ pourrait-il s'effondrer par rapport à $r^3$ alors que $|\mathrm{Rm}| \le r^{-2}$, faisant chuter la dimension des limites de Gromov–Hausdorff ?
- **Les solitons cigares** : Une limite d'explosion pourrait-elle ressembler au **soliton cigare** $\Sigma_{\mathrm{cigar}} \times \mathbb{R}$, dont l'extrémité effilée s'effondre et ferait échouer la chirurgie en temps fini ?

Pendant près de dix ans, le programme s'est heurté à ce mur.

---

## 4. La révolution de Perelman (2002–2003)

Dans trois prépublications mises en ligne sur arXiv entre novembre 2002 et juillet 2003 (`math/0211159`, `math/0303109`, `math/0307245`), Grigori Perelman leva chacun des blocages analytiques du programme de Hamilton.

### 4.1 Fonctionnelles d'entropie $\mathcal{F}$ et $\mathcal{W}$ et $\kappa$-non-effondrement

Jusque-là, le flot de Ricci était vu comme une EDP parabolique non variationnelle. Perelman découvrit qu'en couplant $g$ à un potentiel scalaire $f$ et à une échelle de temps rétrograde $\tau > 0$ ($\partial_t \tau = -1$), le flot devient un **flot de gradient** pour deux nouvelles fonctionnelles de Lyapounov.

La **fonctionnelle d'entropie $\mathcal{W}$**, invariante d'échelle, est définie par :
$$\mathcal{W}(g, f, \tau) = \int_M \left[ \tau \left( R + |\nabla f|^2 \right) + f - n \right] (4\pi\tau)^{-n/2} e^{-f}\, dV_g,$$
sous la contrainte $\int_M (4\pi\tau)^{-n/2} e^{-f}\, dV_g = 1$. Lorsque $u = (4\pi\tau)^{-n/2}e^{-f}$ vérifie l'**équation de la chaleur conjuguée** $(-\partial_t - \Delta + R)u = 0$, Perelman démontra la formule exacte de monotonie :

$$\frac{d}{dt}\,\mathcal{W}(g, f, \tau) = 2\tau \int_M \left| \mathrm{Ric} + \nabla^2 f - \frac{1}{2\tau} g \right|^2 (4\pi\tau)^{-n/2} e^{-f}\, dV_g \;\ge\; 0.$$

L'égalité n'a lieu que si $(M, g)$ est un **soliton de Ricci contractant** ($\mathrm{Ric} + \nabla^2 f = \frac{1}{2\tau}g$). En testant $\mathcal{W}$ sur des fonctions de coupure portées par une petite boule $B_g(x, r)$ dont le rapport volumique $\mathrm{Vol}(B_g(x,r))/r^n$ serait trop petit, on obtient immédiatement une contradiction avec la croissance de $\mathcal{W}$ ! C'est le célèbre **théorème de $\kappa$-non-effondrement** : sur tout intervalle de temps fini, dès que $|\mathrm{Rm}| \le r^{-2}$ sur $B(x,r)$, le volume vérifie :
$$\mathrm{Vol}_g(B_g(x, r)) \ge \kappa\, r^n.$$
Puisque le produit $\Sigma_{\mathrm{cigar}} \times \mathbb{R}$ est $\kappa$-effondré à grande échelle, **le soliton cigare était éliminé d'un seul trait**.

### 4.2 Voisinages canoniques et flot de Ricci avec chirurgie

En combinant $\kappa$-non-effondrement, pincement de Hamilton–Ivey ($\sec \ge 0$ dans les limites anciennes) et inégalité de Harnack, Perelman classifia *toutes* les zones de haute courbure en dimension 3 (**théorème des voisinages canoniques**) : tout point où $R(x, t) \ge r_0^{-2}$ est entouré d'un voisinage modelé (à $\varepsilon$ près après rééchelonnage) sur l'une de trois géométries seulement :
1. Un **$\varepsilon$-col** : proche d'un cylindre sphérique $S^2 \times (-\varepsilon^{-1}, \varepsilon^{-1})$ ;
2. Une **$\varepsilon$-calotte (cap)** : difféomorphe à $B^3$ ou $\mathbb{R}P^3 \setminus \overline{B^3}$ refermant un col (par exemple le bout d'un soliton de Bryant) ; ou
3. Une composante fermée à **courbure sectionnelle positive** (composante $C$), déjà difféomorphe à $S^3/\Gamma$ d'après Hamilton (1982).

![Pincement de col et chirurgie](figures/fig4_neck_pinch_surgery.png)
*Figure 4. Singularité par pincement de col et chirurgie de Perelman : alors que la courbure scalaire se concentre dans un fin $\varepsilon$-col cylindrique (ambre incandescent), la chirurgie sectionne le long de deux coupes $S^2$ (anneaux cyan) et recolle des calottes lisses de boules $B^3$.*

Muni de cette carte structurale, Perelman définit le **flot de Ricci avec chirurgie** (`math/0303109`) :
- Faire évoluer le flot lisse jusqu'au premier temps singulier $T_1$.
- Recenser les composantes entièrement recouvertes par des voisinages canoniques : leur topologie étant déjà connue (espaces sphériques ou fibrés $S^2 \times S^1$), on les enregistre et on les retire.
- Les cornes singulières restantes s'achèvent toutes par de profonds $\varepsilon$-cols. On coupe alors le long d'une section sphérique $S^2$, on écarte la pointe singulière dégénérée et on greffe une **boule standard $B^3$ coiffée** qui se raccorde lissement au cylindre tout en préservant le $\kappa$-non-effondrement et le pincement de Hamilton–Ivey.
- Point fondamental : Perelman montra que chaque chirurgie retranche au moins un quantum strictement positif de volume (à l'échelle chirurgicale $\delta(t)$), ce qui interdit toute accumulation — **seules un nombre fini de chirurgies surviennent sur tout intervalle $[0, T]$**.

### 4.3 Extinction en temps fini sur les variétés simplement connexes

Tandis que l'asymptote $t \to \infty$ démontre toute la **conjecture de géométrisation** de Thurston, Perelman apporta pour les 3-variétés **simplement connexes** un dénouement encore plus net dans son troisième article (`math/0307245`) : **le flot s'éteint complètement en temps fini !**

Considérons la classe d'homotopie non triviale de $S^3$ (ou, pour un facteur premier simplement connexe, un balayage $\Lambda$ de degré 1 par des 2-sphères remplissant $M$). La **largeur de balayage de Colding–Minicozzi** $W(g(t))$ est définie comme l'infimum, sur tous les balayages $\sigma: S^2 \times [0,1] \to M$ dans $\Lambda$, de l'aire maximale d'une tranche :
$$W(g(t)) = \inf_{\sigma \in \Lambda} \max_{s \in [0,1]} \mathrm{Area}_{g(t)}(\sigma(S^2 \times \{s\})).$$
En analysant l'évolution de l'aire des 2-sphères minimales et le fait que les chirurgies ne font que déconnecter ou retirer des cols $S^2$ (diminuant ou conservant la complexité de balayage), Perelman (et indépendamment Colding–Minicozzi) établit l'inégalité différentielle :

$$\frac{d^+}{dt}\, W(g(t)) \le -4\pi + \frac{3}{4\bigl(t + \frac{1}{4}\bigr)}\, W(g(t)) \qquad \text{(taux logarithmique schématique)}.$$

Le terme moteur strictement négatif $-4\pi$ — issu du théorème de Gauss–Bonnet $\int_{S^2} K\, dA = 4\pi$ sur les 2-sphères minimales — force $W(t)$ à atteindre **$0$ en un temps fini $T_{\mathrm{ext}} < \infty$**, laissant la **variété vide $\emptyset$** !

![Extinction en temps fini](figures/fig5_extinction_spheres.png)
*Figure 5. Les composantes sphériques post-chirurgie se contractent régulièrement sous le flot de Ricci jusqu'à l'extinction en temps fini ($W(t) \to 0$). En remontant le nombre fini de chirurgies sur sections $S^2$, on reconstruit $M$ comme somme connexe de facteurs sphériques — ce qui force $M \cong S^3$ lorsque $\pi_1(M) = 1$.*

En remontant à rebours depuis la variété vide à travers un nombre fini de chirurgies contrôlées sur des cols $S^2$, $M$ s'avère être une somme connexe finie des facteurs sphériques écartés en chemin. Comme $\pi_1(M) = 1$, chaque facteur premier est simplement connexe, donc homéomorphe à $S^3$, et $S^3 \# \cdots \# S^3 \cong S^3$.

---

## 5. De la relecture humaine à la certification machine (2006–2026)

Les trois textes de Perelman étaient notoirement concis — environ 70 pages au total pour une démonstration requérant des années d'expertise en EDP et analyse géométrique. Entre 2006 et 2008, des équipes menées par **Bruce Kleiner et John Lott** (`math/0605667`), **John Morgan et Gang Tian** (`math/0607607`), ainsi que **Huai-Dong Cao et Xi-Ping Zhu** rédigèrent des centaines de pages détaillant chaque estimation. Néanmoins, l'évaluation par les pairs reste humaine : la confiance repose sur un petit cercle d'analystes vérifiant manuellement des bornes chirurgicales délicates.

### 5.1 La formalisation en Lean 4 de 2026 (`arXiv:2609.33842`)

Le 27 septembre 2026, **Ziyang Qin** (Cornell Math+AI Lab), **Yuan Liao** (UC San Diego), **Ayush Khaitan** (Princeton University) et **Bennett Chow** (UC San Diego) ont publié [`arXiv:2609.33842`](https://arxiv.org/abs/2609.33842) avec la bibliothèque open source Lean 4 [`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry) (`v0.1.3`, commit `7a48598d`). Des mises à jour rapides ont ensuite ajouté la conjecture de Poincaré en dimensions supérieures (`v0.1.4`, 5 octobre 2026) puis la géométrisation de Thurston et la rigidité de Mostow–Prasad (`v0.1.5` aperçu, commit `bafefb7c`, 9 octobre 2026, sous Lean/Mathlib `v4.35.0-rc3`). Le 11 novembre 2026, MathDB a certifié **Lean verified** le fork adapté `v0.1.3`, et le 25 novembre 2026, The Justin Sun Prize et MathDB ont décerné leur prix pilote inaugural de formalisation Lean (`JSP-000007`) aux quatre auteurs (Qin et Liao étant co-auteurs principaux à égalité).

![Tour de cristal de la preuve Lean 4](figures/fig6_lean_crystal_tower.png)
*Figure 6. Métaphore architecturale de la bibliothèque Lean 4 `qinz1yang/differential-geometry` (atteignant 28 773 fichiers `.lean` en `v0.1.5`) : analyse fondamentale, théorie spectrale et de Sobolev, géométrie de comparaison, lissage de Moise et flot de Ricci avec chirurgie convergent vers le théorème final `poincare_conjecture`.*

L'inspection du dépôt amont `qinz1yang/differential-geometry` (`v0.1.5`) révèle une œuvre d'ingénierie formelle monumentale : **30 874 fichiers au total, dont 28 773 fichiers source `.lean`** (tandis que la clôture `v0.1.3` plus ciblée vérifiée sur MathDB comprend `14 234` modules de projet / `22 902` tâches Lake). Plutôt qu'un cas-jouet lisse, les auteurs ont bâti une infrastructure complète d'analyse géométrique :

| Sous-système (`DifferentialGeometry/...`) | Fichiers `.lean` | Machinerie formalisée |
| :--- | ---: | :--- |
| **`Geometry/Flow`** | **7 633** | Équivalence DeTurck–Ricci, évolution de la courbure scalaire, pincement de Hamilton–Ivey (`DimensionThree/HamiltonIvey/{Pinching,RegionTransfer,RoundPinchingCone}.lean` & `Analysis/ODE/HamiltonIvey.lean`), estimations de Shi (`TimeWeighted.lean`), Harnack matriciel de Hamilton (`MatrixHarnack.lean`), $\mathcal{W}$-entropie de Perelman (`PerelmanV.lean`), voisinages canoniques, chirurgie et extinction en temps fini (`exists_poincare_controlled_extinction`) |
| **`Topology/PiecewiseLinear`** | **2 804** | Théorème de Moise de 1952 (`Moise352Producer.lean`) : mouvements PL de Jordan/Schoenflies, isotopie ambiante PL et lissage de toute 3-variété compacte (`exists_isManifold_three`) |
| **`Topology/ThreeManifold`** | **2 021** | Orientabilité déduite de la simple connexité, reconstruction par facteurs premiers/somme connexe, `smooth_poincare_conjecture` et `poincare_conjecture` (`Poincare.lean`) |
| **`Geometry/Collapse`** | **1 981** | Théorie d'effondrement de Gromov–Hausdorff, géométrie locale d'Alexandrov et Cheeger–Colding |
| **`Geometry/Metric` & `Comparison`** | **2 411** | Complétion métrique, borne de diamètre de Bonnet–Myers, comparaison volumique de Bishop–Gromov |
| **`Analysis/Parabolic`, `Spectral`, `Sobolev`, `Elliptic`, `Integration`** | **2 925** | Principes du maximum paraboliques forts, inégalités de Harnack (Li–Yau, Hamilton), régularité de Schauder, théorème de divergence invariant par cartes, formules de Bochner–Weitzenböck, résolvante compacte du laplacien, tours de Sobolev $H^k/W^{k,p}$, estimations domptées de Moser |
| **`Geometry/MinimalSurface`** | **405** | 2-sphères minimales, évolution de la largeur de balayage sous chirurgie (`SurgeryWidthEvolution.lean`) |
| **Autres modules** (`Manifold`, `ODE`, `Curvature`, `Hyperbolic`, etc.) | **8 593** | Dépendance lisse des flots EDO, rigidité de Mostow–Prasad, Géométrisation complète (`Geometrization.lean`), Poincaré en dimension $n \ge 5$ (`PoincareHighDim.lean`) |

### 5.2 Lecture pas à pas de la preuve finale (`Poincare.lean`)

Parce que tous les lemmes analytiques et topologiques sont encapsulés de façon modulaire, le fichier final [`DifferentialGeometry/Topology/ThreeManifold/Poincare.lean`](https://github.com/qinz1yang/differential-geometry/blob/main/DifferentialGeometry/Topology/ThreeManifold/Poincare.lean) résume un siècle de mathématiques en **deux théorèmes concis** :

```lean
theorem smooth_poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M] [IsManifold (𝓡 3) ∞ M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₘ⟮𝓡 3, 𝓡 3⟯ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1) := by
  -- 1. Munir la variété lisse M d'une métrique riemannienne lisse g
  obtain ⟨g⟩ := Geometry.nonempty_smoothRiemannianMetric (I := 𝓡 3) (M := M)
  -- 2. La simple connexité implique l'orientabilité (π₁ = 1 => 1re classe de Stiefel-Whitney triviale)
  obtain ⟨o⟩ := Manifold.exists_manifoldOrientation_of_simply_connected
    (E := EuclideanSpace ℝ (Fin 3)) (M := M) (n := 3) (by simp)
  -- 3. Lancer le flot de Ricci avec chirurgie depuis (M, g) jusqu'à l'extinction contrôlée
  obtain ⟨W⟩ := PDE.RicciFlow.Surgery.exists_poincare_controlled_extinction
    { Carrier := M, orientation := o } g
  -- 4. La reconstruction rétrograde à partir du vide fournit M ≃_smooth S³
  exact W.nonempty_diffeomorph_sphere

theorem poincare_conjecture
    (M : Type u) [TopologicalSpace M]
    [ChartedSpace (EuclideanSpace ℝ (Fin 3)) M]
    [T2Space M] [CompactSpace M] [SimplyConnectedSpace M] :
    Nonempty (M ≃ₜ Metric.sphere (0 : EuclideanSpace ℝ (Fin 4)) 1) := by
  -- 5. Invoquer le théorème de lissage de Moise pour doter M d'un atlas C^∞ compatible
  obtain ⟨C, hC⟩ := PiecewiseLinear.exists_isManifold_three (M := M)
  let := C
  let : IsManifold (𝓡 3) ∞ M := hC
  obtain ⟨f⟩ := smooth_poincare_conjecture M
  exact ⟨f.toHomeomorph⟩
```

### 5.3 La cible gelée de MathDB (`Submission.solution : Problem.Target`)

Un détail architectural essentiel distingue la bibliothèque amont de l'artefact exact vérifié sur MathDB le 11 novembre 2026. Sur MathDB [`#316224`](https://mathdb.com/p/316224/poincare-conjecture), l'énoncé gelé de référence provient de [`YPoincare_poincare_conjecture.lean`](https://github.com/mathdb-lean/problems/blob/26876961225fa83db241aa0d8b96f920cbc1c780/problems/millennium-poincare/YPoincare_poincare_conjecture.lean) (`mathdb-lean/problems` commit `26876961`, SHA-256 `9609b79bd21353e74225bf0e87777ec0a5da6ba3448846fd0ee07b531a596d91`), qui formule la conjecture par **équivalence d'homotopie à $S^3$** (`M ≃ₕ 𝕊³`, sans supposer `CompactSpace M` ni `SimplyConnectedSpace M` a priori) :

```lean
def ConjectureFor (n : ℕ) : Prop :=
  ∀ (M : Type) [TopologicalSpace M] [T2Space M] [ChartedSpace (ℝ^n) M], M ≃ₕ 𝕊ⁿ → Nonempty (M ≃ₜ 𝕊ⁿ)

abbrev Target : Prop :=
    ConjectureFor 3
```

Pour satisfaire cet énoncé gelé sans altérer les preuves amont, Yuan Liao a maintenu le fork [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3) (branche `mathdb-poincare-v0.1.3`, commit vérifié `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`, épinglé sur Lean/Mathlib `v4.33.1`). Construit à partir de `v0.1.3` (`7a48598d`, `14 234` modules / `22 902` tâches Lake), ce fork a rétroporté le pont de compacité (`compactSpace_of_homotopyEquiv_sphere`) depuis `v0.1.4` et fourni `Submission.lean` :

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

Le commit `9f65eaf9` n'apporte que des ajustements mineurs de compatibilité pour le vérificateur (suppression de cinq blocs `run_cmd` d'audit d'axiomes en fin de fichier et passage de deux déclarations `private opaque` dans `Barrier.lean` et `Construction.lean` en `private theorem` / `private def`), laissant `Submission.lean` et les preuves inchangés.

### 5.4 Audit des axiomes, portée et limites de la certification

Dans Lean 4, la commande `#print axioms` inspecte tout l'arbre de dépendances transitives. Tant le théorème amont `DifferentialGeometry.Topology.poincare_conjecture` que `Submission.solution` sur MathDB reposent exclusivement sur les trois fondements classiques standard de Lean, avec **zéro `sorryAx`** et **aucun axiome ad hoc** :

```text
'DifferentialGeometry.Topology.poincare_conjecture' depends on axioms: [propext, Classical.choice, Quot.sound]
'Submission.solution' depends on axioms: [propext, Classical.choice, Quot.sound]
```

Tout lecteur disposant d'une station de travail avec Lean/Mathlib `v4.35.0-rc3` (ou `v4.33.1` pour le fork MathDB) peut reproduire la compilation depuis les sources :
```bash
git clone https://github.com/qinz1yang/differential-geometry.git
cd differential-geometry
lake build DifferentialGeometry.Topology.ThreeManifold.Poincare
```

La rigueur épistémique impose toutefois de distinguer **ce que le noyau Lean certifie de ce qu'il ne certifie pas à lui seul** :

| Portée | Ce qui est certifié | Ce qui n'est *pas* certifié par le seul noyau Lean |
| :--- | :--- | :--- |
| **Validité logique** | Étant donné les définitions importées et les axiomes de Lean 4/Mathlib (`propext`, `Classical.choice`, `Quot.sound`), `Submission.solution` et `poincare_conjecture` sont des preuves valides et sans `sorry` de leurs types formels. | **Adéquation sémantique des définitions internes** : Lean ne juge pas si les prédicats intermédiaires (flot de Ricci avec chirurgie, lissage PL) capturent fidèlement les conventions des manuels ; les auteurs précisent que les définitions centrales ont été vérifiées manuellement. |
| **Conformité à la cible gelée** | `Submission.solution : Problem.Target` compile directement contre le module gelé `FtpEvalBench.YPoincare_poincare_conjecture` ; les constantes communes coïncident en type, valeur et niveaux d'univers. | **Base de calcul de confiance (TCB)** : La fiabilité suppose l'absence de bogue critique dans le vérificateur de types Lean 4, son compilateur et le cœur de Mathlib. |
| **Audit du présent exposé** | Chaque énoncé, chemin de fichier, empreinte de commit et extrait Lean a été contrôlé directement sur les dépôts GitHub épinglés et les registres officiels Justin Sun Prize / MathDB. | **Recompilation locale complète** : L'auteur de l'exposé a vérifié les sources épinglées, rapports de compatibilité et fiches MathDB sans relancer localement un `lake build` vierge de plusieurs heures. |

### 5.5 Paternité, traçabilité et transparence sur l'assistance par IA

- **Attribution originale** : Tous les théorèmes mathématiques sont dus à Henri Poincaré, Edwin Moise, Stephen Smale, Michael Freedman, Richard Hamilton, Grigori Perelman, Tobias Colding, William Minicozzi, ainsi qu'aux exposés de vérification de Kleiner–Lott et Morgan–Tian. La formalisation Lean 4 est l'œuvre exclusive de **Ziyang Qin, Yuan Liao, Ayush Khaitan et Bennett Chow** (avec les contributeurs listés de `qinz1yang/differential-geometry` et de Mathlib). Ce dépôt ne contribue qu'un travail d'**exposition**.
- **Traçabilité des assertions** : Chaque affirmation mathématique, formelle ou factuelle est reliée à sa source primaire dans [`CLAIMS.md`](CLAIMS.md).
- **Divulgation de l'assistance par IA** : Des outils d'IA générative ont assisté la rédaction éditoriale, la traduction et vérification trilingue (anglais, chinois simplifié et français), le contrôle croisé des sources, la génération de scripts Python pour Blender 5.2 Cycles (`scripts/render_3d_assets.py`), la synthèse musicale instrumentale (`scripts/generate_bgm.py`) et la synthèse vocale documentaire trilingue (`Microsoft Edge neural TTS` : `en-US-BrianMultilingualNeural`, `zh-CN-YunyangNeural` et `fr-FR-YvesNeural`, alignées par séquences via `scripts/generate_voiceover.py`). L'ensemble des formules mathématiques, citations Lean, traductions et rendus audiovisuels a été vérifié avant publication.

---

## 6. Références et sources primaires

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
13. **Ziyang Qin, Yuan Liao, Ayush Khaitan, & Bennett Chow (2026)**, *A Lean Formalization of the Hamilton–Perelman Proof of the Three-Dimensional Poincaré Conjecture*, [`arXiv:2609.33842`](https://arxiv.org/abs/2609.33842) · Dépôt amont : [`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry) (`v0.1.3` / `v0.1.5`).
14. **Archives officielles The Justin Sun Prize × MathDB (`JSP-000007`)** : [Catalogue](https://github.com/TheJustinSunPrize/awards/blob/main/problems/catalog-0001-0100.md#JSP-000007) · [MathDB #316224](https://mathdb.com/p/316224/poincare-conjecture) · [Registre des prix](https://github.com/TheJustinSunPrize/awards/blob/main/awards/README.md) · [Ticket Lean #5558](https://github.com/TheJustinSunPrize/awards/issues/5558) & [PR #5639](https://github.com/TheJustinSunPrize/awards/pull/5639).
15. **Yuan Liao (2026)**, *Fork de soumission Poincaré pour MathDB*, [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3) (branche `mathdb-poincare-v0.1.3`, commit `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568`, `Submission.lean` & `MATHDB_SUBMISSION.md`).
16. **Énoncé gelé MathDB (`YPoincare_poincare_conjecture.lean`)** : [`mathdb-lean/problems`](https://github.com/mathdb-lean/problems/blob/26876961225fa83db241aa0d8b96f920cbc1c780/problems/millennium-poincare/YPoincare_poincare_conjecture.lean) (commit `26876961225fa83db241aa0d8b96f920cbc1c780`).
