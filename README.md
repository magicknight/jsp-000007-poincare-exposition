# The Three-Dimensional Poincaré Conjecture and Its 2026 Lean 4 Formalization (Trilingual Edition: EN · 简体中文 · Français)

> **Target Problem**: [Justin Sun Prize `JSP-000007`](https://github.com/TheJustinSunPrize/awards/blob/main/problems/catalog-0001-0100.md#JSP-000007) · [MathDB `#316224`](https://mathdb.com/p/316224/poincare-conjecture)  
> **Release Version**: `v1.0.0` · **Publication Date**: `2026-12-03`  
> **Exposition Author**: `magicknight`  
> **Web Edition (GitHub Pages)**: [English](https://magicknight.github.io/jsp-000007-poincare-exposition/essay.html) · [简体中文](https://magicknight.github.io/jsp-000007-poincare-exposition/essay.zh.html) · [Français](https://magicknight.github.io/jsp-000007-poincare-exposition/essay.fr.html)  
> **Pinned Release**: [`v1.0.0`](https://github.com/magicknight/jsp-000007-poincare-exposition/releases/tag/v1.0.0)  
> **Scope**: Trilingual Exposition & 3D Documentary Package Only (all underlying theorems and Lean 4 proofs are credited to their original authors below)

---

## Overview

This repository presents a **trilingual (English canonical · 简体中文 · Français honoring Henri Poincaré)** mathematical exposition and 3-minute 1080p24 3D narrated documentary covering **Henri Poincaré's 1904 question**, **Richard Hamilton's Ricci flow**, **Grigori Perelman's entropy, surgery, and finite-time extinction proof**, and the **2026 Lean 4 formalization** by Ziyang Qin, Yuan Liao, Ayush Khaitan, and Bennett Chow (`arXiv:2609.33842`, upstream `qinz1yang/differential-geometry`, and the MathDB-verified submission fork `liao9yuan/differential-geometry-mathdb@9f65eaf9`).

### Package Contents & Quick Links

| Artifact | English (Canonical) | 简体中文 (Chinese) | Français (French) |
| :--- | :--- | :--- | :--- |
| **Interactive Web Essay** | [`index.html`](index.html) / [`essay.html`](essay.html) | [`essay.zh.html`](essay.zh.html) | [`essay.fr.html`](essay.fr.html) |
| **Markdown Monograph** | [`ESSAY.md`](ESSAY.md) | [`ESSAY.zh.md`](ESSAY.zh.md) | [`ESSAY.fr.md`](ESSAY.fr.md) |
| **Publication A4 PDF** | [`poincare_exposition.pdf`](release_assets/poincare_exposition.pdf) (13 pp.) | [`poincare_exposition_zh.pdf`](release_assets/poincare_exposition_zh.pdf) (12 pp.) | [`poincare_exposition_fr.pdf`](release_assets/poincare_exposition_fr.pdf) (13 pp.) |
| **Narration Script (15 beats)** | [`VOICEOVER_SCRIPT.md`](VOICEOVER_SCRIPT.md) | [`VOICEOVER_SCRIPT.zh.md`](VOICEOVER_SCRIPT.zh.md) | [`VOICEOVER_SCRIPT.fr.md`](VOICEOVER_SCRIPT.fr.md) |
| **YouTube MLA Dubs (180 s)** | [`audio_mix_en.m4a`](release_assets/audio_mix_en.m4a) | [`audio_mix_zh.m4a`](release_assets/audio_mix_zh.m4a) | [`audio_mix_fr.m4a`](release_assets/audio_mix_fr.m4a) |
| **Subtitles (`.srt`)** | [`subtitles_en.srt`](release_assets/subtitles_en.srt) | [`subtitles_zh.srt`](release_assets/subtitles_zh.srt) | [`subtitles_fr.srt`](release_assets/subtitles_fr.srt) |

Additional deliverables and provenance artifacts:
- **YouTube Clean MLA Master (1080p24, zero burned-in subtitles)**: [`release_assets/poincare_exposition_1080p_youtube_clean.mp4`](release_assets/poincare_exposition_1080p_youtube_clean.mp4) (`31.2 MB`, EN audio + clean bottom margin ready for YouTube Multi-Language Audio & toggleable CC; see [`YOUTUBE_MULTILANG_UPLOAD.md`](YOUTUBE_MULTILANG_UPLOAD.md)).
- **Standalone Hard-Subtitled EN Master**: [`release_assets/poincare_exposition_1080p_narrated.mp4`](release_assets/poincare_exposition_1080p_narrated.mp4) (`30.6 MB`, 1080p24 + EN narration + burned-in EN captions).
- **Bilingual EN+ZH Subtitles**: [`release_assets/subtitles_bilingual_en_zh.srt`](release_assets/subtitles_bilingual_en_zh.srt).
- **Claim Provenance Ledger**: [`CLAIMS.md`](CLAIMS.md) (16 verified claims across `[Proved-Literature]`, `[Formalized-Lean]`, `[MathDB-Record]`, `[Heuristic-Visual]`, `[Exposition-Original]`).
- **3D Plates & QA Logs**: [`figures/`](figures/) · [`qa/`](qa/) · [`inspect_report_narrated.json`](qa/inspect_report_narrated.json) · [`inspect_report_youtube_clean.json`](qa/inspect_report_youtube_clean.json) · [`SHA256SUMS.txt`](release_assets/SHA256SUMS.txt).

---

## Attribution & Epistemic Scope

- **Original Mathematical Authors**: Henri Poincaré (1904), Edwin E. Moise (1952), Stephen Smale (1961), Michael H. Freedman (1982), Richard S. Hamilton (1982, 1993), Grigori Perelman (2002–2003), Tobias H. Colding & William P. Minicozzi II (2005), and the verification monographs of Bruce Kleiner & John Lott (2008) and John W. Morgan & Gang Tian (2007).
- **Lean 4 Formalization Authors**: **Ziyang Qin, Yuan Liao, Ayush Khaitan, and Bennett Chow** (with contributors to [`qinz1yang/differential-geometry`](https://github.com/qinz1yang/differential-geometry) and Mathlib). MathDB `#316224` certified [`liao9yuan/differential-geometry-mathdb`](https://github.com/liao9yuan/differential-geometry-mathdb/tree/mathdb-poincare-v0.1.3) at commit `9f65eaf95b9ff5f1b39cfb2d2d24e51aed891568` (Lean/Mathlib `v4.33.1`, `14,234` project modules) against the frozen target `FtpEvalBench.YPoincare_poincare_conjecture`.
- **Verification Boundaries**: See [`ESSAY.md` §5.4](ESSAY.md#54-axiom-audit-certification-scope-and-boundaries) and [`CLAIMS.md`](CLAIMS.md) for what Lean's kernel certifies (`sorry`-free proofs using `[propext, Classical.choice, Quot.sound]`) versus what relies on human audit of geometric definitions and the Lean TCB. All claims in this exposition were checked directly against the pinned source files and official MathDB / Justin Sun Prize records rather than executing a multi-hour full `lake build` locally.

---

## AI-Assistance Disclosure

In accordance with open scientific and MathDB transparency standards:
- **3D Scene Scripting**: Blender 5.2 Cycles geometric scene scripts ([`scripts/render_3d_assets.py`](scripts/render_3d_assets.py)) were authored with AI coding assistance and visually verified against mathematical specifications.
- **Instrumental Score**: The pure-instrumental background theme was synthesized using `YuE2` ([`scripts/generate_bgm.py`](scripts/generate_bgm.py)) and mixed with procedural harmonic chapter chimes ([`video/mix.py`](video/mix.py)).
- **Trilingual Documentary Narration**: The 15-beat voiceover tracks were synthesized using **Microsoft Edge neural TTS** (`en-US-BrianMultilingualNeural`, `zh-CN-YunyangNeural`, and `fr-FR-YvesNeural`) via [`scripts/generate_voiceover.py`](scripts/generate_voiceover.py) and sidechain-ducked via [`scripts/mux_voiceover.sh`](scripts/mux_voiceover.sh) and [`scripts/mux_multilang.sh`](scripts/mux_multilang.sh).
- **Editorial Verification**: Generative AI tools assisted with editorial drafting, trilingual translation/verification (English, Simplified Chinese, French), and provenance cross-checking; every mathematical equation, theorem name, file path, commit hash, rendered frame, audio excerpt, and PDF page was audited before release.

---

## Reproducibility

```bash
# 1. Render 3D mathematical figures and 72-frame surgery sequence (Blender 5.2 LTS Cycles)
blender --background --python scripts/render_3d_assets.py -- --only all

# 2. Build EN hard-subtitled 1080p24 base video + YouTube subtitle-free base video
bash video/build.sh full
bash video/build.sh youtube

# 3. Synthesize 15-beat aligned neural narration (EN / ZH / FR) & mux masters
python3 scripts/generate_voiceover.py --lang all
bash scripts/mux_voiceover.sh build/audio/narration_en.wav
bash scripts/mux_multilang.sh

# 4. Export all 3 publication PDFs (Playwright Chromium + MathJax 3) and 4 .srt tracks
python3 scripts/export_pdf_and_srt.py
```

> **Note for external contributors**: Full video/audio regeneration uses optional environment overrides for local helper tools (`FFMPEG`, `FFPROBE`, `CINEMATICS_PIPELINE`, `CINEMATICS_TOOLS_DIR`, `FONT_SRC`, and `YUE2_TOOLS`); the 3D Blender script (`scripts/render_3d_assets.py`), voiceover generator (`edge-tts`), and PDF/SRT exporter (`Playwright` + `pymupdf`) run standalone.

---

## Licensing

This repository uses a dual license (see [`LICENSE`](LICENSE)):
- **Exposition Prose, Figures, Subtitles, Audio Mixes, and Video** (`ESSAY*.md`, `CLAIMS.md`, `VOICEOVER_SCRIPT*.md`, `YOUTUBE_MULTILANG_UPLOAD.md`, `essay*.html`, `index.html`, `figures/*`, `qa/*`, `release_assets/*`): **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
- **Source Code & Build Scripts** (`scripts/*`, `video/*`): **Apache License 2.0**.
