# Narration & Voiceover Script (`JSP-000007` · 180s Documentary)

> **Purpose**: Read aloud at a calm, authoritative scientific documentary pace (`~130–145` words/minute; every beat below is calibrated to `125–146` WPM) matching the exact visual beats of `video/index.html` and `video/subs.json`.  
> In the released narrated master (`poincare_exposition_1080p_narrated.mp4`), the 15 beats below are synthesized using **Microsoft Edge neural TTS (`en-US-BrianMultilingualNeural`)** via `scripts/generate_voiceover.py` (`48000` Hz stereo, beat-aligned to `build/audio/narration_timing.json`) and muxed with `build/out/bgm_bed.wav` via `bash scripts/mux_voiceover.sh build/audio/narration_en.wav`.

---

### Act I · The 1904 Question (0:00 – 0:28)

- **[0:00 – 0:11]** *(Visual: Hopf fibration of $S^3$ + $\Sigma^3$ badge)*  
  "In nineteen-oh-four, Poincaré found a loophole in his earlier guess. His homology sphere matched every homology group of S-three, yet its fundamental group had order one-twenty."
- **[0:11 – 0:22]** *(Visual: Crystal $S^2$ vs $T^2$ lasso test)*  
  "Homology misses that twist because it is abelian. Test simple connectivity with a lasso: every loop on a sphere shrinks, while loops on a torus snag."
- **[0:22 – 0:28]** *(Visual: 1904 question lock-in)*  
  "Poincaré asked: if every loop in a closed three-manifold contracts, must it be S-three?"

---

### Act II · Why Dimension Three Was Last & Ricci Flow (0:28 – 0:58)

- **[0:28 – 0:40]** *(Visual: Dimension timeline + Moise bridge)*  
  "Surprisingly, higher dimensions fell first: Smale solved five and up in sixty-one, Freedman solved topological four in eighty-two, while Moise gave three-manifolds unique smooth atlases for geometry."
- **[0:40 – 0:51]** *(Visual: Ricci flow smoothing 3 stages)*  
  "In nineteen eighty-two, Richard Hamilton turned geometry into heat diffusion. Under Ricci flow, positively curved bumps shrink and flatten smoothly toward uniform round curvature."
- **[0:51 – 0:58]** *(Visual: DeTurck + Hamilton–Ivey pinching cone)*  
  "With DeTurck's parabolic gauge, Hamilton–Ivey pinching forces high-curvature blowup limits in three dimensions to have nonnegative curvature."

---

### Act III · Perelman's Revolution & Surgery (0:58 – 1:34)

- **[0:58 – 1:10]** *(Visual: $\mathcal{W}$-entropy curve + $\kappa$-non-collapsing)*  
  "Yet thin necks could still pinch off or collapse. In two thousand two, Grigori Perelman introduced monotonic W-entropy, proving uniform kappa-non-collapsing and ruling out collapsed cigars."
- **[1:10 – 1:22]** *(Visual: 3D Blender neck-pinch & surgery sequence Phase 1–2)*  
  "Perelman showed every high-curvature region resembles a sphere, cap, or epsilon-neck. Before a neck blows up, surgery slices across a two-sphere and glues smooth three-ball caps."
- **[1:22 – 1:34]** *(Visual: 3D sequence Phase 3 relaxation)*  
  "Each surgical cut removes a strictly positive quantum of volume, so surgeries never accumulate in finite time, while separated pieces relax toward constant positive curvature."

---

### Act IV · Finite-Time Extinction (1:34 – 2:02)

- **[1:34 – 1:48]** *(Visual: Shrinking spheres + Sweepout width $W(t)$ curve)*  
  "For simply connected manifolds, Perelman added a sharper finale. Measuring minimal two-sphere sweepouts via the Colding–Minicozzi width W of t, a negative Gauss–Bonnet drift of minus four pi forces rapid decay."
- **[1:48 – 2:02]** *(Visual: $W(t) \to 0$ & backward reconstruction)*  
  "In finite time, W of t hits zero and the flow vanishes into the empty manifold. Tracing finitely many two-sphere surgeries backward reconstructs a connected sum of spherical factors, proving M homeomorphic to S-three."

---

### Act V · The 2026 Lean 4 Formalization (2:02 – 2:40)

- **[2:02 – 2:16]** *(Visual: Lean Crystal Tower + upstream & MathDB library breakdown)*  
  "Two decades after Kleiner–Lott and Morgan–Tian, a second milestone arrived in autumn twenty twenty-six. Qin, Liao, Khaitan, and Chow formalized the full proof in Lean four, expanding to over twenty-eight thousand source files."
- **[2:16 – 2:29]** *(Visual: `Poincare.lean` 5-step walkthrough)*  
  "Inside Poincare-dot-lean, five modular steps connect Moise smoothing and controlled Ricci-flow extinction to S-three, while MathDB's verified fork bridges that theorem directly to the frozen homotopy-sphere statement."
- **[2:29 – 2:40]** *(Visual: `#print axioms` green certification badge)*  
  "Lean's kernel checks the entire proof tree with zero sorry, resting solely on standard propext, Classical-dot-choice, and Quot-dot-sound, alongside human-audited geometric definitions."

---

### Act VI · Finale (2:40 – 3:00)

- **[2:40 – 3:00]** *(Visual: Luminous $S^3$ finale & JSP × MathDB citation)*  
  "On November twenty-fifth, twenty twenty-six, The Justin Sun Prize and MathDB recognized this formalization with their inaugural pilot award. From Poincaré's homology sphere to Ricci flow with surgery, a century-old riddle about three-dimensional space now stands kernel-verified down to Lean's classical axioms."
