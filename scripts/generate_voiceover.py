#!/usr/bin/env python3
"""Generate 15-beat aligned trilingual neural narration (EN / ZH / FR) using edge-tts.

Supports --lang {en,zh,fr,all}:
  - en: VOICEOVER_SCRIPT.md     -> en-US-BrianMultilingualNeural -> build/audio/narration_en.wav
  - zh: VOICEOVER_SCRIPT.zh.md  -> zh-CN-YunyangNeural           -> build/audio/narration_zh.wav
  - fr: VOICEOVER_SCRIPT.fr.md  -> fr-FR-YvesNeural              -> build/audio/narration_fr.wav

Each beat is trimmed safely in numpy, rate-adapted only when exceeding its exact visual slot,
and placed onto a 180.000 s 48 kHz stereo PCM timeline with zero overlap.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import re
import shutil
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path

import edge_tts
import numpy as np

EXPO_ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = EXPO_ROOT / "build" / "audio"
BEATS_ROOT = AUDIO_DIR / "beats"
FFMPEG = Path(os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg")

SR = 48000
TOTAL_SEC = 180.0


@dataclass(frozen=True)
class LangConfig:
    code: str
    script_name: str
    voice: str
    base_rate_pct: int
    replacements: tuple[tuple[str, str], ...]


LANG_CONFIGS: dict[str, LangConfig] = {
    "en": LangConfig(
        code="en",
        script_name="VOICEOVER_SCRIPT.md",
        voice="en-US-BrianMultilingualNeural",
        base_rate_pct=8,
        replacements=(
            ("nineteen-oh-four", "nineteen oh four"),
            ("S-three", "S three"),
            ("one-twenty", "one twenty"),
            ("three-manifolds", "three manifolds"),
            ("three-dimensional", "three dimensional"),
            ("three-ball", "three ball"),
            ("two-sphere", "two sphere"),
            ("epsilon-neck", "epsilon neck"),
            ("kappa-non-collapsing", "kappa non-collapsing"),
            ("W-entropy", "W entropy"),
            ("Poincare-dot-lean", "Poincaré dot lean"),
            ("Classical-dot-choice", "Classical dot choice"),
            ("Quot-dot-sound", "Quot dot sound"),
            ("propext", "prop-ext"),
            ("Colding–Minicozzi", "Colding Minicozzi"),
            ("Hamilton–Ivey", "Hamilton Ivey"),
            ("Kleiner–Lott", "Kleiner Lott"),
            ("Morgan–Tian", "Morgan Tian"),
        ),
    ),
    "zh": LangConfig(
        code="zh",
        script_name="VOICEOVER_SCRIPT.zh.md",
        voice="zh-CN-YunyangNeural",
        base_rate_pct=6,
        replacements=(
            ("W-熵", "W 熵"),
            ("Poincare.lean", "Poincaré dot lean"),
            ("Classical.choice", "Classical dot choice"),
            ("Quot.sound", "Quot dot sound"),
            ("propext", "prop-ext"),
            ("Hamilton–Ivey", "Hamilton Ivey"),
            ("Colding–Minicozzi", "Colding Minicozzi"),
        ),
    ),
    "fr": LangConfig(
        code="fr",
        script_name="VOICEOVER_SCRIPT.fr.md",
        voice="fr-FR-YvesNeural",
        base_rate_pct=8,
        replacements=(
            ("Hamilton-Ivey", "Hamilton Ivey"),
            ("Hamilton–Ivey", "Hamilton Ivey"),
            ("Colding-Minicozzi", "Colding Minicozzi"),
            ("Colding–Minicozzi", "Colding Minicozzi"),
            ("Kleiner-Lott", "Kleiner Lott"),
            ("Morgan-Tian", "Morgan Tian"),
            ("Poincare point lean", "Poincaré point lean"),
            ("Classical.choice", "Classical point choice"),
            ("Quot.sound", "Quot point sound"),
            ("propext", "prop-ext"),
            ("trois-variétés", "trois variétés"),
            ("S trois", "S trois"),
        ),
    ),
}

# Exact target time windows [t_start, t_end] synced to video/subs.json & video/index.html
BEAT_SLOTS: list[tuple[str, float, float]] = [
    ("c1", 0.5, 10.6),
    ("c2", 11.0, 21.2),
    ("c3", 21.5, 27.8),
    ("c4", 28.4, 39.8),
    ("c5", 40.4, 50.6),
    ("c6", 50.9, 58.0),
    ("c7", 58.7, 69.5),
    ("c8", 70.0, 81.6),
    ("c9", 82.0, 93.8),
    ("c10", 94.5, 108.0),
    ("c11", 108.5, 121.8),
    ("c12", 122.5, 135.5),
    ("c13", 136.0, 149.0),
    ("c14", 149.5, 160.4),
    ("c15", 161.2, 179.0),
]


def parse_voiceover_beats(md_path: Path) -> list[str]:
    """Extract the 15 quoted narration beats in order from a VOICEOVER_SCRIPT markdown file."""
    text = md_path.read_text(encoding="utf-8")
    pattern = re.compile(r'^\s*-\s*\*\*\[\d+:\d+\s*[–-]\s*\d+:\d+\]\*\*.*?\n\s*"([^"]+)"', re.MULTILINE)
    beats = [m.group(1).strip() for m in pattern.finditer(text)]
    if len(beats) != len(BEAT_SLOTS):
        raise RuntimeError(f"Expected {len(BEAT_SLOTS)} beats in {md_path}, found {len(beats)}")
    return beats


def normalize_for_tts(raw: str, replacements: tuple[tuple[str, str], ...]) -> str:
    """Apply language-specific pronunciation normalization for mathematical/Lean tokens."""
    out = raw
    for src, dst in replacements:
        out = out.replace(src, dst)
    return out


def decode_mp3_to_stereo_f32(mp3_path: Path, wav_path: Path) -> np.ndarray:
    """Decode TTS MP3 to 48 kHz stereo float32 array via static ffmpeg."""
    cmd = [
        str(FFMPEG),
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(mp3_path),
        "-ar",
        str(SR),
        "-ac",
        "2",
        "-c:a",
        "pcm_s16le",
        str(wav_path),
    ]
    subprocess.run(cmd, check=True)
    with wave.open(str(wav_path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return samples.reshape(-1, 2)


def trim_silence_safe(audio: np.ndarray, threshold_db: float = -48.0, pad_ms: float = 25.0) -> np.ndarray:
    """Trim leading and trailing silence while preserving a gentle pad around consonants."""
    if len(audio) == 0:
        return audio
    mono_abs = np.max(np.abs(audio), axis=1)
    thresh = 10.0 ** (threshold_db / 20.0)
    active = np.flatnonzero(mono_abs > thresh)
    if len(active) == 0:
        return audio
    pad = int(round(pad_ms * 0.001 * SR))
    i0 = max(0, int(active[0]) - pad)
    i1 = min(len(audio), int(active[-1]) + pad + 1)
    trimmed = audio[i0:i1].copy()
    fade_len = min(int(0.012 * SR), len(trimmed) // 6)
    if fade_len > 1:
        trimmed[:fade_len] *= np.linspace(0.0, 1.0, fade_len, dtype=np.float32)[:, None]
        trimmed[-fade_len:] *= np.linspace(1.0, 0.0, fade_len, dtype=np.float32)[:, None]
    return trimmed


async def synth_one(text: str, voice: str, rate_pct: int, out_mp3: Path) -> None:
    rate_str = f"{rate_pct:+d}%"
    comm = edge_tts.Communicate(text, voice=voice, rate=rate_str)
    await comm.save(str(out_mp3))


def write_wav_stereo_16(path: Path, buf: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(buf, -1.0, 1.0)
    pcm = (clipped * 32767.0).round().astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


async def build_language_track(cfg: LangConfig) -> None:
    script_md = EXPO_ROOT / cfg.script_name
    beats_dir = BEATS_ROOT / cfg.code
    out_wav = AUDIO_DIR / f"narration_{cfg.code}.wav"
    timing_json = AUDIO_DIR / f"narration_timing_{cfg.code}.json"

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    beats_dir.mkdir(parents=True, exist_ok=True)

    raw_beats = parse_voiceover_beats(script_md)
    total_samples = int(round(TOTAL_SEC * SR))
    master = np.zeros((total_samples, 2), dtype=np.float32)

    records: list[dict[str, object]] = []
    target_rms = 0.14

    print(f"=== Synthesizing [{cfg.code}] ({cfg.voice}) from {cfg.script_name} ===")
    for (beat_id, t_start, t_end), raw_text in zip(BEAT_SLOTS, raw_beats):
        tts_text = normalize_for_tts(raw_text, cfg.replacements)
        max_dur = (t_end - t_start) - 0.25
        if max_dur <= 1.0:
            raise ValueError(f"Slot {beat_id} too short: {t_end - t_start:.2f}s")

        rate_pct = cfg.base_rate_pct
        chosen_audio: np.ndarray | None = None
        for _attempt in range(5):
            mp3_path = beats_dir / f"{beat_id}_r{rate_pct:+d}.mp3"
            wav_path = beats_dir / f"{beat_id}_r{rate_pct:+d}.wav"
            await synth_one(tts_text, cfg.voice, rate_pct, mp3_path)
            raw_audio = decode_mp3_to_stereo_f32(mp3_path, wav_path)
            trimmed = trim_silence_safe(raw_audio)
            dur_sec = len(trimmed) / SR
            if dur_sec <= max_dur:
                chosen_audio = trimmed
                break
            needed_pct = int(math.ceil((dur_sec * (1.0 + rate_pct / 100.0) / max_dur - 1.0) * 100.0)) + 3
            rate_pct = min(22, max(rate_pct + 4, needed_pct))
            chosen_audio = trimmed

        assert chosen_audio is not None
        dur_sec = len(chosen_audio) / SR
        margin_sec = (t_end - t_start) - dur_sec
        if margin_sec < 0.20:
            raise RuntimeError(
                f"[{cfg.code}] Beat {beat_id} exceeded slot ({dur_sec:.2f}s vs {t_end - t_start:.2f}s) even at {rate_pct:+d}%"
            )

        rms = float(np.sqrt(np.mean(chosen_audio ** 2)))
        if rms > 1e-5:
            chosen_audio = chosen_audio * (target_rms / rms)

        s0 = int(round(t_start * SR))
        s1 = s0 + len(chosen_audio)
        if s1 > total_samples:
            raise RuntimeError(f"[{cfg.code}] Beat {beat_id} overruns 180.0s timeline")
        master[s0:s1] += chosen_audio

        rec = {
            "id": beat_id,
            "t_start": t_start,
            "t_end": t_end,
            "slot_dur_sec": round(t_end - t_start, 3),
            "audio_dur_sec": round(dur_sec, 3),
            "margin_sec": round(margin_sec, 3),
            "rate": f"{rate_pct:+d}%",
            "raw_text": raw_text,
            "tts_text": tts_text,
        }
        records.append(rec)
        print(
            f"[{cfg.code}:{beat_id}] {t_start:5.1f}s -> {t_start + dur_sec:5.2f}s "
            f"(slot end {t_end:5.1f}s, margin {margin_sec:4.2f}s, rate {rate_pct:+d}%)"
        )

    peak = float(np.max(np.abs(master)))
    max_peak = 10.0 ** (-1.0 / 20.0)
    if peak > max_peak and peak > 0:
        master *= max_peak / peak

    write_wav_stereo_16(out_wav, master)
    summary = {
        "lang": cfg.code,
        "voice": cfg.voice,
        "sample_rate": SR,
        "channels": 2,
        "duration_sec": TOTAL_SEC,
        "peak_dbfs": round(20.0 * math.log10(max(1e-9, float(np.max(np.abs(master))))), 2),
        "min_margin_sec": min(r["margin_sec"] for r in records),
        "beats": records,
    }
    payload = json.dumps(summary, indent=2, ensure_ascii=False) + "\n"
    timing_json.write_text(payload, encoding="utf-8")
    if cfg.code == "en":
        (AUDIO_DIR / "narration_timing.json").write_text(payload, encoding="utf-8")
    print(f"Wrote {out_wav} ({TOTAL_SEC:.1f}s) and {timing_json} (min margin {summary['min_margin_sec']}s)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=["en", "zh", "fr", "all"], default="en")
    args = parser.parse_args()

    targets = ["en", "zh", "fr"] if args.lang == "all" else [args.lang]

    async def runner() -> None:
        for code in targets:
            await build_language_track(LANG_CONFIGS[code])

    asyncio.run(runner())


if __name__ == "__main__":
    main()
