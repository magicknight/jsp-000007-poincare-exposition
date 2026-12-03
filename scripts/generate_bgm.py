#!/usr/bin/env python3
"""Generate pure-instrumental neoclassical chamber documentary BGM via Spot TPU YuE2."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

YUE2_TOOLS = Path(os.environ.get("YUE2_TOOLS", "./tools/yue2_audio"))
sys.path.insert(0, str(YUE2_TOOLS.parent))

from yue2_audio.abc_composer import (  # noqa: E402
    check_instrumental_style_warnings,
    format_intro_interlude_abc,
    validate_abc_bars,
)

EXPO_ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = EXPO_ROOT / "build" / "audio"
ABC_PATH = AUDIO_DIR / "poincare_theme.abc"
OUT_OGG = AUDIO_DIR / "poincare_theme.ogg"

STYLE = (
    "purely instrumental neoclassical acoustic grand piano arpeggios, solo violin, "
    "orchestral harp, celesta, bright chamber strings documentary soundtrack, 98 BPM"
)


def build_score() -> str:
    # Strictly bright upper register (c..b' / c'..b') matching YuE2 instrumental anti-bleed discipline!
    # 64 bars total in D minor (K:Dm), L:1/32 -> each bar strictly 32 units, V: Vocal rests only.
    intro_bars = [
        ("Dm", "d'4a4f4a4 d'4f'4a'4f'4"),
        ("Dm/C", "c'4a4f4a4 c'4f'4a'4f'4"),
        ("Bb", "b4f4d4f4 b4d'4f'4d'4"),
        ("A7", "a4^c'4e'4a'4 g'4e'4^c'4a4"),
        ("Dm", "d'4f'4a'4f'4 d'4a4f4a4"),
        ("Gm", "g4b4d'4g'4 d'4b4g4b4"),
        ("C7", "e'4c'4g4c'4 e'4g'4e'4c'4"),
        ("F", "f'4c'4a4c'4 f'4a'4f'4c'4"),
    ]
    phrase_a = [
        ("Dm", "d'4f'4a'4f'4 d'4a4d'4f'4"),
        ("Am", "e'4c'4a4c'4 e'4a'4e'4c'4"),
        ("Bb", "d'4f'4b'4f'4 d'4b4d'4f'4"),
        ("F", "c'4f'4a'4f'4 c'4a4c'4f'4"),
        ("Gm", "b4d'4g'4d'4 b4g4b4d'4"),
        ("Dm/A", "a4d'4f'4d'4 a4f4a4d'4"),
        ("Edim", "g4b4e'4b4 g4e4g4b4"),
        ("A7", "a4^c'4e'4a'4 g'4e'4^c'4a4"),
    ]
    phrase_b = [
        ("Dm", "a'4f'4d'4f'4 a'4d'4f'4d'4"),
        ("C", "g'4e'4c'4e'4 g'4c'4e'4c'4"),
        ("Bb", "f'4d'4b4d'4 f'4b4d'4b4"),
        ("F/A", "c'4f'4a'4f'4 c'4a4f4a4"),
        ("Gm", "b4g'4d'4g'4 b4d'4b4g4"),
        ("Dm", "a'4f'4d'4f'4 d'4a4f4d'4"),
        ("A7", "e'4^c'4a4^c'4 e'4a'4g'4e'4"),
        ("Dm", "d'8a8 d'8f'8"),
    ]
    body_bars = []
    for rep in range(7):
        body_bars.extend(phrase_a if rep % 2 == 0 else phrase_b)

    return format_intro_interlude_abc(
        bpm=98,
        key="Dm",
        intro_bars=intro_bars,
        body_bars=body_bars,
        unit="1/32",
    )


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    warns = check_instrumental_style_warnings(STYLE)
    assert not warns, f"Banned vocal tokens found in style: {warns}"

    abc_text = build_score()
    stats = validate_abc_bars(
        abc_text,
        expected_bars=64,
        expected_bar_units=32,
        require_zero_vocal_notes=True,
    )
    print("ABC validated:", json.dumps(stats))
    ABC_PATH.write_text(abc_text, encoding="utf-8")

    cmd = [
        sys.executable,
        str(YUE2_TOOLS / "yue2_client.py"),
        "single",
        "--id",
        "poincare_exposition_bgm",
        "--abc",
        str(ABC_PATH),
        "--style",
        STYLE,
        "--seed",
        "840777",
        "--min-semantic-tokens",
        "1200",
        "--max-semantic-tokens",
        "2400",
        "--tpu",
        "auto",
        "--loop-start-sec",
        "6.0",
        "--trim-db",
        "-44.0",
        "--out",
        str(OUT_OGG),
    ]
    print("Running YuE2 Spot TPU generation:", " ".join(cmd))
    subprocess.run(cmd, check=True)

    inspect_cmd = [
        sys.executable,
        str(YUE2_TOOLS / "audio_postprocess.py"),
        "inspect",
        str(OUT_OGG),
        "--loop-offset-sec",
        "8.0",
    ]
    res = subprocess.run(inspect_cmd, capture_output=True, text=True, check=True)
    print("Inspect report:", res.stdout)
    (AUDIO_DIR / "bgm_inspect.json").write_text(res.stdout, encoding="utf-8")


if __name__ == "__main__":
    main()
