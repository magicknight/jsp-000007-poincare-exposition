# Script de narration française (`JSP-000007` · Documentaire de 180 s)

> **Objet** : Voix off scientifique posée en français (`~130–145` mots/minute), synchronisée exactement sur les 15 séquences visuelles de `video/index.html` et `video/subs.json`.  
> Dans la piste multilingue publiée (`audio_mix_fr.m4a`), les 15 séquences ci-dessous sont synthétisées avec **Microsoft Edge neural TTS (`fr-FR-YvesNeural`)** via `scripts/generate_voiceover.py --lang fr` (`48000` Hz stéréo) et mixées avec `build/out/bgm_bed.wav`.

---

### Acte I · La question de 1904 (0:00 – 0:28)

- **[0:00 – 0:11]** *(Visuel : fibration de Hopf de $S^3$ + $\Sigma^3$)*  
  "En dix-neuf cent quatre, Poincaré découvrit une faille dans sa conjecture. Sa sphère d'homologie imitait l'homologie de S trois, mais son groupe fondamental atteignait l'ordre cent vingt."
- **[0:11 – 0:22]** *(Visuel : test du lasso sur $S^2$ et $T^2$)*  
  "L'homologie manque cette torsion car elle est abélienne. Testons la simple connexité au lasso : sur une sphère tout lacet se contracte, sur un tore il reste accroché."
- **[0:22 – 0:28]** *(Visuel : énoncé de 1904)*  
  "Poincaré demanda : si toute boucle d'une variété fermée de dimension trois se rétracte, est-elle S trois ?"

---

### Acte II · Pourquoi la dimension 3 fut la dernière & Flot de Ricci (0:28 – 0:58)

- **[0:28 – 0:40]** *(Visuel : chronologie des dimensions + pont de Moise)*  
  "Fait paradoxal, les hautes dimensions tombèrent d'abord : Smale résolut cinq et plus en soixante et un, Freedman la quatre topologique, et Moise donna aux trois-variétés leurs structures lisses."
- **[0:40 – 0:51]** *(Visuel : lissage en trois étapes par flot de Ricci)*  
  "En mille neuf cent quatre-vingt-deux, Richard Hamilton transforma la géométrie en diffusion thermique. Sous le flot de Ricci, les bosses de courbure positive s'aplatissent régulièrement."
- **[0:51 – 0:58]** *(Visuel : jauge de DeTurck + cône de pincement de Hamilton–Ivey)*  
  "Avec la jauge de DeTurck, l'estimation de Hamilton-Ivey force les limites d'explosion tridimensionnelles à devenir de courbure positive ou nulle."

---

### Acte III · Révolution de Perelman & Chirurgie (0:58 – 1:34)

- **[0:58 – 1:10]** *(Visuel : courbe d'entropie $\mathcal{W}$ + $\kappa$-non-effondrement)*  
  "Pourtant des cols pouvaient s'effondrer. En deux mille deux, Grigori Perelman introduisit l'entropie W monotone, prouva le non-effondrement kappa et élimina les solitons cigares."
- **[1:10 – 1:22]** *(Visuel : séquence 3D Blender Phases 1–2)*  
  "Perelman montra que toute zone de forte courbure ressemble à une sphère, une calotte ou un col epsilon. Avant l'explosion, la chirurgie tranche le col et greffe des boules lisses."
- **[1:22 – 1:34]** *(Visuel : séquence 3D Phase 3 relaxation)*  
  "Chaque chirurgie retire un volume strictement positif, empêchant toute accumulation en temps fini, tandis que les composantes séparées se relaxent vers la courbure sphérique."

---

### Acte IV · Extinction en temps fini (1:34 – 2:02)

- **[1:34 – 1:48]** *(Visuel : sphères rétrécissantes + courbe $W(t)$)*  
  "Pour les variétés simplement connexes, Perelman offrit un final saisissant. En mesurant la largeur de balayage de Colding-Minicozzi, une dérive de Gauss-Bonnet de moins quatre pi accélère le déclin."
- **[1:48 – 2:02]** *(Visuel : $W(t) \to 0$ + reconstruction rétrograde)*  
  "En temps fini, W atteint zéro et l'espace s'évanouit en la variété vide. Remonter un nombre fini de chirurgies sphériques reconstruit une somme de sphères, prouvant M homéomorphe à S trois."

---

### Acte V · La formalisation Lean 4 de 2026 (2:02 – 2:40)

- **[2:02 – 2:16]** *(Visuel : tour de cristal Lean + décomposition des modules)*  
  "Vingt ans après Kleiner-Lott et Morgan-Tian, un second jalon surgit à l'automne deux mille vingt-six. Qin, Liao, Khaitan et Chow formalisèrent toute la preuve en Lean quatre sur vingt-huit mille fichiers."
- **[2:16 – 2:29]** *(Visuel : parcours de `Poincare.lean` en 5 étapes)*  
  "Dans Poincare point lean, cinq étapes relient le lissage de Moise et l'extinction contrôlée à S trois, tandis que le fork vérifié par MathDB prouve la cible gelée d'homotopie."
- **[2:29 – 2:40]** *(Visuel : sceau vert `#print axioms`)*  
  "Le noyau de Lean valide tout l'arbre sans sorry, sur les seuls axiomes propext, Classical.choice et Quot.sound, avec des définitions géométriques relues par des experts."

---

### Acte VI · Finale (2:40 – 3:00)

- **[2:40 – 3:00]** *(Visuel : finale $S^3$ + citation JSP × MathDB)*  
  "Le vingt-cinq novembre deux mille vingt-six, le Justin Sun Prize et MathDB ont couronné cette formalisation de leur prix pilote inaugural. De la sphère d'homologie au flot de Ricci avec chirurgie, une énigme centenaire repose désormais sur la vérification du noyau Lean."
