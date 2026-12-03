# YouTube Multi-Language Audio (MLA) & Subtitle Upload Guide (`JSP-000007`)

This guide explains how to publish the subtitle-free 1080p24 documentary master as a **single unified YouTube video with 3 selectable audio languages (English, Simplified Chinese, French) and 3 selectable CC subtitle tracks**.

---

## 1. Files to Upload (`release_assets/`)

| Role in YouTube Studio | File | Technical Spec |
| :--- | :--- | :--- |
| **Primary Video Upload (English default)** | `poincare_exposition_1080p_youtube_clean.mp4` | `1920×1080`, `24 fps` H.264, `subs=0` (clean bottom frame), `48 kHz` stereo EN AAC (`-14.5 LUFS`) |
| **Dub Track — Simplified Chinese (`zh-Hans`)** | `audio_mix_zh.m4a` | `180.0 s`, `48 kHz` stereo AAC (`192 kbps`), YuE2 BGM + `zh-CN-YunyangNeural` (`-14.5 LUFS`) |
| **Dub Track — French (`fr`)** | `audio_mix_fr.m4a` | `180.0 s`, `48 kHz` stereo AAC (`192 kbps`), YuE2 BGM + `fr-FR-YvesNeural` (`-14.5 LUFS`) |
| **Dub Track — English (`en`, backup)** | `audio_mix_en.m4a` | `180.0 s`, `48 kHz` stereo AAC (`192 kbps`), already embedded in `youtube_clean.mp4` |
| **Subtitles / CC — English** | `subtitles_en.srt` | 15 calibrated cues (`0:00.6 – 2:59.0`) |
| **Subtitles / CC — Simplified Chinese** | `subtitles_zh.srt` | 15 calibrated cues (`0:00.6 – 2:59.0`) |
| **Subtitles / CC — French** | `subtitles_fr.srt` | 15 calibrated cues (`0:00.6 – 2:59.0`) |

> **Prerequisite**: Custom Multi-Language Audio dub uploads require **Advanced Features** enabled in YouTube Studio (*Settings → Channel → Feature eligibility*). If YouTube creates an automatic AI dub for Chinese or French, delete the automatic dub first before uploading `audio_mix_zh.m4a` / `audio_mix_fr.m4a`.

---

## 2. Step-by-Step YouTube Studio Workflow

1. **Upload primary video**: Upload `poincare_exposition_1080p_youtube_clean.mp4` (original language: **English**). Set visibility (`Unlisted` for MathDB committee preview, or `Public`).
2. **Attach English CC**: In **Subtitles**, upload `subtitles_en.srt` (with timing) for English.
3. **Add Simplified Chinese (`Chinese (Simplified)`)**:
   - Open **Languages** in YouTube Studio → select the video → **Add Language → Chinese (Simplified)**.
   - Paste the localized Title & Description from §3 below.
   - Under **Dub / Audio**, upload `audio_mix_zh.m4a`.
   - Under **Subtitles**, upload `subtitles_zh.srt`.
4. **Add French (`French`)**:
   - Click **Add Language → French**.
   - Paste the localized Title & Description from §3 below.
   - Under **Dub / Audio**, upload `audio_mix_fr.m4a`.
   - Under **Subtitles**, upload `subtitles_fr.srt`.
5. **Verify**: Open the player gear icon (**⚙ → Audio track** and **Subtitles/CC**) to confirm seamless switching across English, 简体中文, and Français with zero subtitle overlap.

---

## 3. Ready-to-Copy Metadata (Titles & Descriptions)

### English (Primary)
- **Title**:
  `How Ricci Flow Solved the Poincaré Conjecture — and 28,773 Lean 4 Files Verified It (JSP-000007)`
- **Description**:
  ```text
  In 1904, Henri Poincaré constructed his homology sphere and asked whether every closed, simply connected 3-manifold is homeomorphic to S³. Nearly a century later, Grigori Perelman—building on Richard Hamilton's Ricci flow program—proved it via W-entropy monotonicity, κ-non-collapsing, controlled surgery across ε-necks, and Colding–Minicozzi finite-time extinction.

  In autumn 2026, Ziyang Qin, Yuan Liao, Ayush Khaitan, and Bennett Chow formalized the complete proof in Lean 4 without sorry (arXiv:2609.33842, qinz1yang/differential-geometry, and MathDB-verified fork liao9yuan@9f65eaf9), earning the inaugural Justin Sun Prize × MathDB Lean award (JSP-000007 / MathDB #316224).

  Full Trilingual Monograph (EN / 简体中文 / Français), PDFs, Claims Ledger & Scripts:
  Release v1.0.0: https://github.com/magicknight/jsp-000007-poincare-exposition/releases/tag/v1.0.0
  Web Essay (EN/ZH/FR): https://magicknight.github.io/jsp-000007-poincare-exposition/

  Audio Tracks: English (default) · 简体中文 (Switch via ⚙ Audio Track) · Français (Switch via ⚙ Audio Track)
  AI Disclosure: 3D scenes scripted for Blender 5.2 Cycles, pure-instrumental theme synthesized with YuE2, and trilingual narration generated via Microsoft Edge neural TTS (en-US-BrianMultilingualNeural, zh-CN-YunyangNeural, fr-FR-YvesNeural).
  ```

### 简体中文 (`Chinese (Simplified)`)
- **标题**：
  `里奇流如何攻克庞加莱猜想——以及 28,773 个 Lean 4 文件的机器内核验证（JSP-000007）`
- **简介**：
  ```text
  1904 年，昂利·庞加莱构造出与三维球面同调群完全一致、基本群却高达 120 阶的反例，并提出著名的三维庞加莱猜想。近百年后，格里戈里·佩雷尔曼在理查德·汉密尔顿里奇流纲领的基础上，借助 W-熵单调性、κ-非坍缩定理、ε-颈可控手术与有限时间熄灭完成了完整证明。

  2026 年秋，Ziyang Qin、Yuan Liao、Ayush Khaitan 与 Bennett Chow 在 Lean 4 中完成零 sorry 形式化证明（arXiv:2609.33842 及 MathDB 认证分支 liao9yuan@9f65eaf9），斩获首届孙宇晨奖 × MathDB 试点 Lean 大奖（JSP-000007 / MathDB #316224）。

  点击播放器右下角齿轮 ⚙「音轨 / 字幕」可切换 简体中文 / English / Français 完整配音与字幕。
  完整三语长文、PDF、溯源账本与复现脚本：
  Release v1.0.0: https://github.com/magicknight/jsp-000007-poincare-exposition/releases/tag/v1.0.0
  Web Essay (EN/ZH/FR): https://magicknight.github.io/jsp-000007-poincare-exposition/
  ```

### Français (`French`)
- **Titre** :
  `Comment le flot de Ricci a résolu la conjecture de Poincaré — et ses 28 773 fichiers Lean 4 (JSP-000007)`
- **Description** :
  ```text
  En 1904, Henri Poincaré construisit sa sphère d'homologie et demanda si toute variété fermée et simplement connexe de dimension 3 est homéomorphe à S³. Près d'un siècle plus tard, Grigori Perelman — prolongeant le programme du flot de Ricci de Richard Hamilton — apporta la démonstration complète grâce à l'entropie W, au κ-non-effondrement, à la chirurgie contrôlée et à l'extinction en temps fini.

  À l'automne 2026, Ziyang Qin, Yuan Liao, Ayush Khaitan et Bennett Chow ont formalisé l'intégralité de la preuve en Lean 4 sans sorry (arXiv:2609.33842 et fork vérifié par MathDB liao9yuan@9f65eaf9), remportant le prix pilote inaugural Justin Sun Prize × MathDB (JSP-000007 / MathDB #316224).

  Changez de langue via l'icône ⚙ (Piste audio / Sous-titres) : Français · English · 简体中文.
  Exposé complet trilingue, PDFs, registre des sources et scripts :
  Release v1.0.0: https://github.com/magicknight/jsp-000007-poincare-exposition/releases/tag/v1.0.0
  Web Essay (EN/ZH/FR): https://magicknight.github.io/jsp-000007-poincare-exposition/
  ```
