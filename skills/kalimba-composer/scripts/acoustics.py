"""Síntese modal. Apenas descritores esparsos, sem áudio gravado."""

import json
import math
from pathlib import Path

DATA = json.loads(
    (Path(__file__).resolve().parents[1] / "assets/acustica.json").read_text(
        encoding="utf8"
    )
)
PROFILES = DATA["profiles"]
# Banco, duração, modos superiores, ruído, ressonância do corpo
COLORS = {
    "acustica": ("acustica", 1, 1, 1, 1),
    "quenia": ("quenia", 1, 1, 1, 1),
    "tanzania": ("tanzania", 1, 1, 1, 1),
    "caixa": ("acustica", 1.08, 0.82, 0.76, 1.14),
    "placa": ("acustica", 1.15, 0.78, 0.78, 0.7),
    "cristal": ("acustica", 0.85, 1.2, 0.86, 0.57),
    "membrana": ("acustica", 1.32, 0.54, 0.67, 1.18),
    "grave": ("tanzania", 1.19, 0.55, 0.78, 1.13),
    "eletrica": ("acustica", 1.08, 1.06, 0.65, 0.52),
    "buzz": ("quenia", 0.94, 1, 1.04, 1.03),
    "feltro": ("acustica", 0.32, 0.20, 0.25, 0.6),
}
ART = {"open": 1, "nail": 1.38, "soft": 0.51, "mute": 0.58, "wah": 0.89, "buzz": 1.1}


def anchor(tag, f):
    return min(PROFILES[tag], key=lambda row: abs(math.log(f / row["hz"])))


def profile_level(tag, row, f):
    """Bridge the measured decay curves for intermediate pitches on a log frequency axis."""
    import numpy as np

    rows = PROFILES[tag]
    i = rows.index(row)
    j = i + (-1 if f < row["hz"] else 1)
    x = np.array(DATA["knots"]) * 0.001

    def levels(r):
        d = r["level"]
        return np.interp(x, list(x[: len(d)]) + [x[len(d) - 1] + 0.20], d + [-86])

    a = levels(row)
    if 0 <= j < len(rows):
        other = rows[j]
        cents = abs(1200 * math.log2(f / row["hz"]))
        span = abs(1200 * math.log2(other["hz"] / row["hz"]))
        frac = min(0.5, cents / span) if span else 0
        a += frac * (levels(other) - a)
    return x, a


def balance(y, sr, stretch, tag, row, f, sustain):
    """Match short-window power smoothly. Do this before expression or deliberate damping."""
    import numpy as np

    # Evaluate the actual sum, so random phase cancellation does not change the decay slope.
    tx, env = profile_level(tag, row, f)
    n = len(y)
    grid = np.arange(0, n + 0.49, sr * stretch * 0.01).round().astype(int)
    if len(grid) < 6:
        return y
    time = (np.arange(len(grid) - 1) + 0.5) * 0.01
    target = np.interp(time + np.maximum(time - 0.075, 0) * (1 / sustain - 1), tx, env)
    sq = np.r_[0.0, np.cumsum(y * y)]

    def measure(p):
        return 10 * np.log10(np.maximum(np.diff(p[grid]) / np.diff(grid), 1e-12))

    def rms5(db):
        return (
            10
            * np.log10(
                np.mean(10 ** (db[:10].reshape(-1, 5) * 0.1), axis=1) + 1e-12
            ).max()
        )

    raw = measure(sq)
    anchor = (
        rms5(raw) - rms5(target) if len(raw) >= 10 else np.median((raw - target)[:5])
    )
    target = target + anchor
    # Keep the texture of individual strikes. Allow a stronger correction only when a partial dies too early.
    delta = np.clip(target - raw, -16, 13)

    def smooth(v, k):
        return np.convolve(np.pad(v, len(k) // 2, mode="edge"), k, mode="valid")

    a = smooth(delta, [0.16, 0.68, 0.16])
    b = smooth(delta, [0.07, 0.16, 0.20, 0.14, 0.20, 0.16, 0.07])
    blend = np.clip((time - 0.065) / 0.13, 0, 1)
    correction = a * (1 - blend) + b * blend
    correction[:4] *= [0.60, 0.83, 0.9, 0.93]
    # Remove residual group-level error without flattening the natural fluctuations.
    ng = len(raw) // 5

    def groups(z):
        return 10 * np.log10(
            np.mean(10 ** (z[: 5 * ng].reshape(ng, 5) * 0.1), axis=1) + 1e-12
        )

    group_error = groups(target) - groups(raw + correction)
    correction += np.interp(time, np.arange(ng) * 0.05 + 0.025, group_error) * 0.91
    correction = np.clip(correction, -19, 14)
    # After the recorded energy has faded, let the modes die away instead of boosting noise.
    correction = np.minimum(
        correction, np.interp(target - anchor, [-78, -62, -43], [0, 3, 14])
    )
    # Several acoustic takes have very different late decay. Preserve the modal tail instead
    # of driving them all to the median after the early part of the note.
    if tag == "acustica":
        correction *= np.interp(time / sustain, [0.28, 1.05], [1, 0])
    y *= np.exp(
        np.interp(np.arange(n), time * sr * stretch, correction) * 0.11512925465
    )
    # The 5 ms attack trim can move the peak across the first pair of windows.
    refine_attack(y, sr * stretch, row, tag)
    actual = groups(measure(np.r_[0.0, np.cumsum(y * y)]))
    desired = groups(target)
    offset = max(actual[:2]) - max(desired[:2])
    trim = np.clip(desired + offset - actual, -1.8, 1.8)
    trim *= np.interp(desired - anchor, [-59, -45], [0, 0.91])
    centers = np.arange(ng) * 0.05 + 0.025
    if tag == "acustica":
        trim *= np.interp(centers / sustain, [0.32, 1.6], [0.9, 0.48])
    y *= np.exp(np.interp(np.arange(n), centers * sr * stretch, trim) * 0.11512925465)
    return y


def brightness(y, sr, stretch, row, f, hard):
    """Shape only the initial contact. Use a symmetric split so the tine stays in phase."""
    import numpy as np
    from scipy.signal import lfilter

    n = int(round(sr * stretch * 0.009))
    m = int(round(sr * stretch * 0.019))
    if len(y) < m or n < 16:
        return
    z = y[:m]
    a = math.exp(-math.tau * 1700 / sr)
    low = lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], z)[::-1])[::-1]
    high = z - low
    w = np.hanning(n)
    b = np.fft.rfft(low[:n] * w, 2048)
    c = np.fft.rfft(high[:n] * w, 2048)
    target = (
        row["brightness"]
        * np.clip(f / row["hz"], 0.72, 1.28) ** 0.48
        * np.clip(hard, 0.45, 1.6) ** 0.43
    )
    weights = np.fft.rfftfreq(2048, 1 / sr) - target
    a0, a1, a2 = (
        weights @ (abs(b) ** 2),
        2 * weights @ np.real(b * c.conj()),
        weights @ (abs(c) ** 2),
    )
    lo, hi = 0.48, 2.0
    for _ in range(9):
        g = 0.5 * (lo + hi)
        if a0 + g * (a1 + g * a2) < 0:
            lo = g
        else:
            hi = g
    z += row["focus"] * (g - 1) * high * np.interp(np.arange(m), [0, n, m], [1, 1, 0])


def refine_attack(y, clock, row, tag):
    """Follow 5 ms pressure measurements, with matched energy over the first 50 ms."""
    import numpy as np

    grid = np.rint(np.arange(16) * 0.005 * clock).astype(int)
    if grid[-1] >= len(y):
        return
    end = grid[-1]
    before = np.sum(y[: grid[10]] ** 2)
    p = np.diff(np.r_[0.0, np.cumsum(y[:end] ** 2)][grid]) / np.diff(grid)
    delta = np.asarray(row["attack"]) - 10 * np.log10(p + 1e-16)
    g = np.clip(delta - np.median(delta), -6, 6)
    g *= np.interp(np.arange(15), [0, 2, 12, 14], [0.91, 1.03, 0.96, 0]) * (
        0.62 if tag == "acustica" else 1.0
    )
    y[:end] *= np.exp(
        np.interp(np.arange(end), (grid[:-1] + grid[1:]) * 0.5, g) * 0.11512925465
    )
    trim = np.sqrt((before + 1e-12) / (np.sum(y[: grid[10]] ** 2) + 1e-12))
    y[:end] *= np.interp(np.arange(end), [0, grid[10], end], [trim, trim, 1])


def contact(y, clock, row):
    """Match the envelope of the finger leaving the tine, before the slower power follower."""
    import numpy as np

    grid = np.rint(np.arange(16) * 0.002 * clock).astype(int)
    if grid[-1] >= len(y) or grid[1] < 3:
        return
    p = np.diff(np.r_[0.0, np.cumsum(y[: grid[-1]] ** 2)][grid]) / np.diff(grid)
    actual = 10 * np.log10(p + 1e-16)
    delta = np.asarray(row["contact"]) - actual
    delta = np.clip(delta - np.median(delta[2:]), -10, 8)
    gain = np.convolve(np.pad(delta, 1, mode="edge"), [0.13, 0.74, 0.13], mode="valid")
    gain *= np.interp(np.arange(15), [0, 3, 9, 14], [0.92, 0.77, 0.46, 0])
    y[: grid[-1]] *= np.exp(
        np.interp(np.arange(grid[-1]), (grid[:-1] + grid[1:]) * 0.5, gain)
        * 0.11512925465
    )


def stereo(wave, sr, voice, f):
    """Orthogonal mid/side pair from the new oscillators, preserving an exact mono fold-down."""
    import numpy as np

    row = anchor(COLORS[voice][0], f)
    rho = row["corr"]
    if rho >= 0.999:
        return np.column_stack((wave, wave))
    shift = max(1, int(round(0.25 * sr / f)))
    if shift >= len(wave):
        return np.column_stack((wave, wave))
    side = np.zeros_like(wave)
    side[shift:] = wave[:-shift]
    n = min(sr // 3, len(wave))
    energy = np.sum(wave[:n] ** 2)
    side -= wave * (np.sum(side[:n] * wave[:n]) / max(1e-14, energy))
    ratio = (1 - rho) / (1 + rho)
    side *= min(1.25, np.sqrt(ratio * energy / max(1e-14, np.sum(side[:n] ** 2))))
    return np.column_stack((wave + side, wave - side)) / np.sqrt(1 + ratio)


def pluck(f, v, voice, stroke, sr, rng, gate=None, sustain=1.0):
    import numpy as np
    from scipy.signal import sosfilt

    tag, stretch, metal, noise, body = COLORS[voice]
    row = anchor(tag, f)
    # Inside the sampled range the level curves already account for the register.
    bounds = PROFILES[tag]
    nearest_limit = min(bounds[-1]["hz"], max(bounds[0]["hz"], f))
    stretch *= min(1.32, max(0.39, (nearest_limit / f) ** 0.65))
    if stroke == "mute":
        stretch *= 0.14
    hard = ART[stroke] * (0.45 + 0.73 * v)
    if not 0.6 <= sustain <= 1.5:
        raise ValueError("Sustentação fora de 0,6 a 1,5")
    duration = min(
        7.9,
        stretch * (0.075 + 3.145 * sustain),
        max(0.19, gate + 0.055) if gate is not None else 8,
    )
    t = np.arange(max(2, int(sr * duration))) / sr
    time = t / stretch
    time += np.maximum(time - 0.075, 0) * (1 / sustain - 1)

    def curve(env, stop=None):
        u = time[:stop]
        if len(env) == len(DATA["times"]) and env[-1] > -60:
            # A ringing mode can extend beyond the last analysis point.
            return 10 ** (
                0.05
                * np.interp(u, DATA["times"] + [2.98, 3.20], env + [env[-1] - 13, -94])
            )
        xs = DATA["times"][: len(env)] + [DATA["times"][len(env) - 1] * 1.21 + 0.055]
        return 10 ** (0.05 * np.interp(u, xs, env + [-92]))

    y = np.zeros_like(t)
    for i, (r, levels) in enumerate(row["modes"]):
        h = f * r
        if i and tag != "acustica" and (r < 0.91 or 1.09 < r < 1.65):
            h *= min(1.075, max(0.93, (row["hz"] / f) ** 0.55))
        if h >= sr * 0.46:
            continue
        phase = 0 if not i else rng.uniform(0, math.tau)
        gain = (
            1
            if not i
            else (metal * hard if r > 1.65 else body) * rng.uniform(0.94, 1.06)
        )
        if i and r < 1.65:
            gain *= 0.95
        if not i:
            drift = np.interp(time, DATA["times"], row["drift"])
            phase = np.cumsum(np.exp2(drift / 1200) - 1) * math.tau * f / sr
        y += gain * np.sin(math.tau * h * t + phase) * curve(levels)
    # Independent noise sources, shaped by parametric bandpass filters.
    bank = DATA["filters"].get(str(sr))
    if bank is None:
        raise ValueError("Taxa de síntese prevista em 44100, 48000 ou 96000 Hz")
    for j, levels in enumerate(row["noise"]):
        end = (
            DATA["times"][len(levels) - 1] * 1.21 + 0.055
            if len(levels) < len(DATA["times"])
            else 3.22
        )
        stop = int(time.searchsorted(end))
        white = rng.standard_normal(stop + 512)
        band = sosfilt(bank[j], white)[512:]
        shape = curve(levels, stop)
        if tag != "acustica":
            shape *= 0.96 + 0.04 * np.exp(-time[:stop] / 0.045)
        y[:stop] += band * shape * noise * hard
    y *= 1 - np.exp(-2700 * t)
    brightness(y, sr, stretch, row, f, hard)
    contact(y, sr * stretch, row)
    y = balance(y, sr, stretch, tag, row, f, sustain)
    if stroke == "wah" or voice == "membrana":
        y *= 0.83 + 0.17 * np.cos(math.tau * 4.8 * t)
    if stroke == "buzz" or voice == "buzz":
        y += (
            0.13
            * rng.standard_normal(len(t))
            * np.exp(-8 * time)
            * np.maximum(0, np.sin(math.tau * f * t)) ** 3
        )
    if gate is not None:
        y *= np.exp(-150 * np.maximum(0, t - gate))
    y *= np.clip((t[-1] - t) / 0.023, 0, 1)
    # Moderate the contrast between quiet and very rich tines, without flattening velocity.
    strength = np.sqrt(np.mean(y[: int(0.11 * sr)] ** 2))
    gain = (0.46 / max(0.12, strength)) ** 0.87
    return (y * gain * v**1.18 * (440 / max(f, 150)) ** 0.14).astype("float32")
