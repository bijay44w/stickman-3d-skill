"""sfx.py: Free zero-dependency procedural sound effects synthesizer (numpy + wave) for story/sfx.json.
Synthesizes crisp, broadcast-ready 48 kHz mono SFX cues (siren, tire_screech, crash, explosion, jet_flyby,
helicopter, whoosh, pop, alarm, horn, splash, ding) and mixes them cleanly under speech."""
import json, os, wave
import numpy as np

SR = 48000


def _env(n, a=0.01, d=0.08):
    e = np.ones(n, dtype=np.float32)
    na = min(n, max(1, int(a * SR)))
    nd = min(n, max(1, int(d * SR)))
    e[:na] = np.linspace(0.0, 1.0, na, dtype=np.float32)
    e[-nd:] = np.linspace(1.0, 0.0, nd, dtype=np.float32)
    return e


def _lp(x, alpha=0.12):
    out = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = acc + alpha * (x[i] - acc)
        out[i] = acc
    return out


def synth(kind, dur=1.0, seed=1):
    rng = np.random.default_rng(seed)
    n = max(int(SR * 0.08), int(SR * dur))
    t = np.arange(n, dtype=np.float32) / SR
    if kind == "siren":
        freq = 780.0 + 260.0 * np.sin(2 * np.pi * 2.1 * t)
        ph = 2 * np.pi * np.cumsum(freq) / SR
        y = 0.45 * np.sin(ph) + 0.15 * np.sin(2 * ph)
        return y * _env(n, 0.05, 0.12)
    if kind == "tire_screech":
        nz = rng.normal(0, 1, n).astype(np.float32)
        y = 0.25 * np.sin(2 * np.pi * (1250 + 180 * np.sin(2 * np.pi * 7 * t)) * t) + 0.18 * (nz - _lp(nz, 0.25))
        return y * _env(n, 0.02, 0.18)
    if kind in ("crash", "explosion"):
        nz = rng.normal(0, 1, n).astype(np.float32)
        boom = np.sin(2 * np.pi * (110 * np.exp(-t * 4.5) + 32) * t) * np.exp(-t * 3.0)
        rumble = _lp(nz, 0.08 if kind == "explosion" else 0.18) * np.exp(-t * (2.2 if kind == "explosion" else 4.0))
        return np.clip(0.8 * boom + 0.75 * rumble, -1.0, 1.0) * _env(n, 0.005, 0.15)
    if kind == "jet_flyby":
        nz = rng.normal(0, 1, n).astype(np.float32)
        pan_env = np.exp(-((t - dur * 0.5) / max(0.15, dur * 0.22)) ** 2)
        doppler = 240.0 * (1.25 - 0.55 * (t / max(0.1, dur)))
        return (0.5 * _lp(nz, 0.16) + 0.22 * np.sin(2 * np.pi * np.cumsum(doppler) / SR)) * pan_env * _env(n, 0.05, 0.1)
    if kind == "helicopter":
        nz = rng.normal(0, 1, n).astype(np.float32)
        chop = 0.5 + 0.5 * np.sin(2 * np.pi * 14.0 * t)
        return _lp(nz, 0.10) * chop * 0.65 * _env(n, 0.08, 0.15)
    if kind == "whoosh":
        nz = rng.normal(0, 1, n).astype(np.float32)
        return _lp(nz, 0.20) * np.sin(np.pi * np.clip(t / max(0.08, dur), 0, 1)) ** 1.6 * 0.7
    if kind == "pop":
        f = 420.0 * np.exp(-t * 35.0) + 120.0
        return 0.7 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28.0)
    if kind == "alarm":
        beeps = ((t * 4.0) % 1.0 < 0.5).astype(np.float32)
        return 0.5 * np.sin(2 * np.pi * 980.0 * t) * beeps * _env(n, 0.01, 0.05)
    if kind == "horn":
        return 0.45 * (np.sin(2 * np.pi * 392.0 * t) + 0.7 * np.sin(2 * np.pi * 493.88 * t)) * _env(n, 0.02, 0.06)
    if kind == "splash":
        nz = rng.normal(0, 1, n).astype(np.float32)
        return (nz - _lp(nz, 0.06)) * np.exp(-t * 3.5) * 0.6
    if kind == "ding":
        return 0.6 * (np.sin(2 * np.pi * 1046.5 * t) + 0.4 * np.sin(2 * np.pi * 2093.0 * t)) * np.exp(-t * 4.2)
    return 0.35 * np.sin(2 * np.pi * 440.0 * t) * _env(n, 0.01, 0.05)


def build_sfx_track(story_dir, total_dur):
    """If story/sfx.json exists, render story/sfx.wav of length `total_dur` seconds and return its path, else None."""
    p = os.path.join(story_dir, "sfx.json")
    if not os.path.exists(p):
        return None
    cues = json.load(open(p, encoding="utf-8")).get("cues", [])
    if not cues:
        return None
    buf = np.zeros(int(total_dur * SR) + SR, dtype=np.float32)
    for i, c in enumerate(cues):
        t0 = max(0.0, float(c["t"]))
        d = (float(c["t_end"]) - t0) if c.get("t_end") is not None else {
            "pop": 0.14, "ding": 0.65, "whoosh": 0.45, "horn": 0.55, "crash": 0.9,
            "explosion": 1.4, "splash": 0.9, "tire_screech": 1.1, "jet_flyby": 1.8,
        }.get(c["kind"], 1.4)
        y = synth(c["kind"], max(0.1, d), seed=i + 1) * float(c.get("vol", 0.55)) * 0.45
        idx = int(t0 * SR)
        end = min(len(buf), idx + len(y))
        if end > idx:
            buf[idx:end] += y[:end - idx]
    buf = np.clip(buf[:int(total_dur * SR)], -0.95, 0.95)
    out = os.path.join(story_dir, "sfx.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767.0).astype(np.int16).tobytes())
    return out
