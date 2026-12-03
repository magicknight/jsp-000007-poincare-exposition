"""Mix YuE2 pure-instrumental documentary BGM + subtle procedural harmonic chimes synced to events.json."""
import json
import os
import sys
import numpy as np

SHARED_TOOLS = os.environ.get("CINEMATICS_TOOLS_DIR", "")
if SHARED_TOOLS and SHARED_TOOLS not in sys.path:
    sys.path.insert(0, SHARED_TOOLS)

from cinematics.audio_mixer import (  # noqa: E402
    SR,
    add_stereo,
    env_points,
    load_stereo,
    lp_stereo,
    peak_cap,
    write_mix_wav,
)

STAGE = os.path.dirname(os.path.abspath(__file__))


def make_crystal_chime(freq_hz: float, dur_sec: float = 1.6) -> np.ndarray:
    """Synthesize a clean, delicate documentary glass-harmonic transition chime."""
    n = int(round(dur_sec * SR))
    t = np.arange(n, dtype=np.float32) / SR
    env = np.exp(-t * 3.4) * np.minimum(1.0, t / 0.015)
    sig = (
        0.58 * np.sin(2.0 * np.pi * freq_hz * t)
        + 0.26 * np.sin(2.0 * np.pi * (freq_hz * 2.0) * t)
        + 0.12 * np.sin(2.0 * np.pi * (freq_hz * 3.0) * t)
    ) * env
    # Subtle stereo shimmer
    l = (sig * (1.0 + 0.06 * np.sin(2.0 * np.pi * 1.8 * t))).astype(np.float32)
    r = (sig * (1.0 - 0.06 * np.sin(2.0 * np.pi * 1.8 * t))).astype(np.float32)
    return np.column_stack([l, r])


def build_seamless_180s_bed(bgm: np.ndarray, total_samples: int, loop_offset_sec: float = 8.0) -> np.ndarray:
    """Keep 0:00..loop_offset_sec untouched, then crossfade-tile the loop body across 180s."""
    offset = int(round(loop_offset_sec * SR))
    if len(bgm) <= offset + SR:
        # Fallback simple tile with 2s crossfade
        offset = min(len(bgm) // 4, int(4.0 * SR))

    out = np.zeros((total_samples, 2), dtype=np.float32)
    first_len = min(len(bgm), total_samples)
    out[:first_len] = bgm[:first_len]

    if first_len >= total_samples:
        return out

    loop_seg = bgm[offset:].copy()
    xfade = min(int(round(2.0 * SR)), len(loop_seg) // 4)
    cursor = first_len - xfade

    while cursor < total_samples:
        rem = total_samples - cursor
        take = min(len(loop_seg), rem)
        # Equal-power crossfade over first xfade samples
        cf_len = min(xfade, take)
        fade = np.linspace(0.0, 1.0, cf_len, dtype=np.float32)[:, None]
        out[cursor : cursor + cf_len] = (
            out[cursor : cursor + cf_len] * np.sqrt(1.0 - fade)
            + loop_seg[:cf_len] * np.sqrt(fade)
        )
        if take > cf_len:
            out[cursor + cf_len : cursor + take] = loop_seg[cf_len:take]
        if cursor + take >= total_samples:
            break
        cursor += len(loop_seg) - xfade

    return out


def main() -> None:
    with open(os.path.join(STAGE, "events.json"), "r", encoding="utf-8") as f:
        ev_doc = json.load(f)

    dur = float(ev_doc.get("dur", 180.0))
    n = int(round(dur * SR))

    bgm_path = os.path.join(STAGE, "audio", "poincare_theme.ogg")
    bgm_raw = load_stereo(bgm_path)
    bed = build_seamless_180s_bed(bgm_raw, n, loop_offset_sec=8.0)
    bed_lp = lp_stereo(bed, 3200.0)

    # Gentle tonal breathing & subtle act-boundary dips (never zero-black silence, keeps rich ambience)
    gain_env = env_points(
        n,
        [
            (0.00, 0.00),
            (0.80, 0.56),
            (27.60, 0.56),
            (28.00, 0.44),
            (28.60, 0.56),
            (57.80, 0.56),
            (58.20, 0.46),
            (58.80, 0.60),
            (69.50, 0.64),  # Surgery sequence swell
            (93.50, 0.62),
            (94.00, 0.48),
            (95.00, 0.58),
            (121.60, 0.58),
            (122.00, 0.46),
            (123.00, 0.58),
            (149.20, 0.62), # Axiom seal highlight
            (160.50, 0.66), # Finale lift
            (175.50, 0.60),
            (180.00, 0.00),
        ],
    )[:, None]

    tone_mix = env_points(
        n,
        [
            (0.00, 0.30),
            (10.80, 0.70),
            (69.50, 0.92),
            (94.00, 0.78),
            (122.00, 0.88),
            (160.50, 0.95),
            (180.00, 0.50),
        ],
    )[:, None]

    buf = (bed_lp * (1.0 - tone_mix) + bed * tone_mix) * gain_env

    # Delicate musical harmonic chimes on chapter beats
    chimes = {
        "act_open": (587.33, 0.14),     # D5
        "lasso_beat": (659.25, 0.12),   # E5
        "act_dim": (698.46, 0.14),      # F5
        "ricci_beat": (783.99, 0.12),   # G5
        "act_perelman": (880.00, 0.15), # A5
        "surgery_start": (587.33, 0.16),
        "surgery_cut": (1046.50, 0.14), # C6
        "act_extinction": (880.00, 0.14),
        "act_lean": (1174.66, 0.15),    # D6
        "lean_code": (880.00, 0.10),
        "axiom_seal": (1318.51, 0.18),  # E6 radiant seal
        "act_finale": (1174.66, 0.16),
    }
    for e in ev_doc.get("ev", []):
        kind = str(e.get("type", ""))
        if kind in chimes:
            freq, gain = chimes[kind]
            add_stereo(buf, make_crystal_chime(freq, 1.8), float(e["t"]), gain=gain, pan=0.0)

    # Full-band master mix for standalone viewing
    buf, pk = peak_cap(buf, ceiling=0.75)
    out_wav = write_mix_wav(os.path.join(STAGE, "out", "mix.wav"), buf, sr=SR)
    print(f"Wrote {out_wav}: shape={buf.shape}, peak={pk:.4f}")

    # Voiceover-ready bed (-6 dB) saved for optional human narration muxing
    bed_vo = buf * 0.50
    vo_wav = write_mix_wav(os.path.join(STAGE, "out", "bgm_bed.wav"), bed_vo, sr=SR)
    print(f"Wrote voiceover bed {vo_wav}")


if __name__ == "__main__":
    main()
