"""Synthesizes every original sound of the mod into assets/bleachmod/sounds/ as mono 44.1 kHz OGG Vorbis.

Run from anywhere:  python ModSource/tools/sounds/synth_sounds.py [name-filter]
Then:               python ModSource/tools/sounds/build_sounds.py   (writes sounds.json and the subtitle fragment)
                    python ModSource/tools/sounds/measure_sounds.py (prints duration / level / brightness / pitch)

Everything here is made from maths: additive glottal voices through moving formants, shaped noise, modal (struck
metal / glass) partials, pitch-dropping sine thumps, comb "mask" resonance and a synthetic convolution tail. Nothing is
downloaded, recorded or sampled (CLAUDE.md rule 5). Each file has its own fixed seed (crc32 of its name), so a re-run
gives the same audio.

Files: sounds/<group>/<name><n>.ogg, referenced in sounds.json as "bleachmod:<group>/<name><n>".
Also copies variant 1 of each sound to Design/sounds_audition/ for the owner to judge by ear.
"""
import shutil
import sys
import zlib
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.interpolate import CubicSpline

SR = 44100
HERE = Path(__file__).resolve().parent
MODSRC = HERE.parent.parent
OUT = MODSRC / "src" / "main" / "resources" / "assets" / "bleachmod" / "sounds"
AUDITION = MODSRC.parent / "Design" / "sounds_audition"
TAU = 2 * np.pi


# ====================================================================== building blocks

def tl(dur):
    return np.arange(int(round(dur * SR))) / SR


def path(t, pts, log=False):
    """Piecewise curve through (seconds, value) points; log=True interpolates in log space (for pitch)."""
    xs = np.array([p[0] for p in pts], float)
    ys = np.array([p[1] for p in pts], float)
    if log:
        return np.exp(np.interp(t, xs, np.log(ys)))
    return np.interp(t, xs, ys)


def drift(n, rate, rng):
    """Smooth random curve, roughly -1..1, turning about `rate` times a second."""
    m = max(4, int(n / SR * rate) + 3)
    xs = np.linspace(0, n, m)
    return np.clip(CubicSpline(xs, rng.uniform(-1, 1, m))(np.arange(n)), -1.5, 1.5)


def sos(kind, f, order=2):
    return signal.butter(order, f, kind, fs=SR, output="sos")


def lp(x, f, order=2):
    return signal.sosfilt(sos("low", f, order), x)


def hp(x, f, order=2):
    return signal.sosfilt(sos("high", f, order), x)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(sos("band", [lo, hi], order), x)


def pad_to(x, n):
    return x[:n] if len(x) >= n else np.pad(x, (0, n - len(x)))


def at(x, t0, n):
    """x placed starting at t0 seconds inside a buffer of n samples."""
    out = np.zeros(n)
    s = int(t0 * SR)
    if s >= n:
        return out
    e = min(n, s + len(x))
    out[s:e] = x[:e - s]
    return out


def norm(x):
    p = np.max(np.abs(x))
    return x / p if p > 0 else x


# ---------------------------------------------------------------- vowels and voices
# Four formants each: (centre Hz, bandwidth Hz, linear gain). Adult-male-ish; `size` scales them down for bigger bodies.
VOWELS = {
    "u": [(300, 90, 1.0), (870, 110, 0.25), (2240, 160, 0.05), (3300, 250, 0.02)],
    "o": [(460, 90, 1.0), (820, 100, 0.6), (2800, 170, 0.07), (3500, 250, 0.03)],
    "uh": [(640, 90, 1.0), (1190, 110, 0.5), (2390, 160, 0.12), (3300, 250, 0.05)],
    "a": [(730, 110, 1.0), (1100, 120, 0.7), (2450, 160, 0.18), (3400, 250, 0.07)],
    "ae": [(860, 130, 1.0), (1750, 150, 0.7), (2700, 200, 0.3), (3700, 260, 0.15)],
    "e": [(530, 90, 1.0), (1850, 120, 0.35), (2500, 160, 0.2), (3500, 250, 0.08)],
    "i": [(300, 80, 1.0), (2300, 140, 0.3), (3000, 180, 0.25), (3700, 250, 0.1)],
    "h": [(650, 220, 0.6), (1250, 260, 0.5), (2600, 320, 0.35), (3600, 420, 0.2)],
}


def vowel_track(tc, pts, size):
    """F, B, G arrays (4 x len(tc)) gliding between the (time, vowel) points."""
    times = [p[0] for p in pts]
    F = np.stack([np.interp(tc, times, [VOWELS[v][i][0] for _, v in pts]) for i in range(4)]) * size
    B = np.stack([np.interp(tc, times, [VOWELS[v][i][1] for _, v in pts]) for i in range(4)]) * size ** 0.5
    G = np.stack([np.interp(tc, times, [VOWELS[v][i][2] for _, v in pts]) for i in range(4)])
    return F, B, G


def formant_env(f, F, B, G):
    """Magnitude of a bank of two-pole resonances at frequency f (broadcast over time)."""
    f = np.maximum(f, 1.0)
    return 0.004 + np.sum(G / np.sqrt(1 + ((f ** 2 - F ** 2) / (f * B)) ** 2), axis=0)


def voice(dur, f0_pts, vowels, rng, size=1.0, tilt=1.0, fmax=10000.0, vib_rate=5.0, vib_depth=0.015,
          jitter=0.01, extra=None, detune=1.0, vib_env=None):
    """Additive glottal voice: harmonics of a gliding f0, each weighted by the moving formant envelope.
    vowels=None gives a flat buzz. extra: list of fixed (F, B, G) resonances added (the bone-mask cavity).
    Returns (signal, phase of the fundamental)."""
    t = tl(dur)
    n = len(t)
    f0 = path(t, f0_pts, log=True) * detune
    vib = np.sin(TAU * vib_rate * t + rng.uniform(0, TAU)) * vib_depth
    if vib_env is not None:
        vib = vib * vib_env
    f0 = f0 * (1 + vib + jitter * drift(n, 14, rng))
    ph = TAU * np.cumsum(f0) / SR
    step = 32
    tc = t[::step]
    f0c = f0[::step]
    if vowels is not None:
        F, B, G = vowel_track(tc, vowels, size)
        if extra:
            F = np.vstack([F] + [np.full((1, len(tc)), e[0]) for e in extra])
            B = np.vstack([B] + [np.full((1, len(tc)), e[1]) for e in extra])
            G = np.vstack([G] + [np.full((1, len(tc)), e[2]) for e in extra])
    nh = int(fmax / max(20.0, f0.min()))
    out = np.zeros(n)
    for k in range(1, nh + 1):
        fk = k * f0c
        a = (1.0 / k ** tilt) * np.clip((fmax - fk) / (0.25 * fmax), 0, 1) * (fk < SR / 2 - 500)
        if vowels is not None:
            a = a * formant_env(fk, F, B, G)
        if a.max() < 2e-4:
            continue
        out += np.interp(t, tc, a) * np.sin(k * ph + rng.uniform(0, TAU))
    return out, ph


def chorus(dur, f0_pts, vowels, rng, detunes, **kw):
    """Several voices on slightly different pitches: a crowd, or one enormous throat."""
    acc = None
    ph0 = None
    for d in detunes:
        v, ph = voice(dur, f0_pts, vowels, rng, detune=d, **kw)
        acc = v if acc is None else acc + v
        ph0 = ph if ph0 is None else ph0
    return acc / len(detunes), ph0


def rasp(x, drive):
    """Waveshaping: soft-clips the peaks, adding the torn edge of a throat."""
    x = norm(x)
    return np.tanh(drive * x) / np.tanh(drive)


def growl(x, ph, depth, rng, rough=0.0, rough_rate=30):
    """Period doubling (half-pitch sidebands) and fluttering roughness: the growl in a throat."""
    n = len(x)
    y = x * (1 + depth * np.sin(ph[:n] / 2 + rng.uniform(0, TAU)))
    if rough:
        y = y * (1 + rough * drift(n, rough_rate, rng))
    return y


# ---------------------------------------------------------------- noise and spectra

def stft_shape(x, fn):
    """Shape x in the STFT domain: fn(T seconds (frames,), F Hz (bins,)) -> magnitude (bins, frames)."""
    f, tt, Z = signal.stft(x, SR, nperseg=1024, noverlap=768)
    Z = Z * fn(tt, f)
    _, y = signal.istft(Z, SR, nperseg=1024, noverlap=768)
    return pad_to(y, len(x))


def band_noise(dur, rng, fc_pts, bw_oct=1.0, bw_pts=None):
    """White noise through a moving log-Gaussian band (centre fc_pts in Hz over seconds)."""
    x = rng.standard_normal(len(tl(dur)))

    def fn(T, F):
        fc = path(T, fc_pts, log=True)
        bw = path(T, bw_pts) if bw_pts else np.full(len(T), bw_oct)
        Fm = np.maximum(F, 10.0)[:, None]
        return np.exp(-0.5 * (np.log2(Fm / fc[None, :]) / bw[None, :]) ** 2)

    return stft_shape(x, fn)


def formant_noise(dur, vowels, rng, size=1.0):
    """Breath / whisper: noise through the moving vowel formants."""
    x = rng.standard_normal(len(tl(dur)))

    def fn(T, F):
        Fm, Bm, Gm = vowel_track(T, vowels, size)
        return formant_env(np.maximum(F, 10.0)[None, :, None], Fm[:, None, :], Bm[:, None, :], Gm[:, None, :])

    return stft_shape(x, fn)


def env(dur, pts, curve=1.0):
    e = path(tl(dur), pts)
    return np.maximum(e, 0) ** curve


def expdecay(dur, tau, t0=0.0):
    t = tl(dur)
    return np.where(t >= t0, np.exp(-(t - t0) / tau), 0.0)


def thump(dur, f_start, f_end, decay, drop=0.05, t0=0.0):
    """Sine whose pitch falls fast from f_start to f_end, decaying: the body of an impact."""
    t = tl(dur)
    tt = np.maximum(t - t0, 0)
    f = f_end + (f_start - f_end) * np.exp(-tt / drop)
    ph = TAU * np.cumsum(f) / SR
    return np.where(t >= t0, np.sin(ph) * np.exp(-tt / decay) * np.minimum(1, tt / 0.002), 0.0)


def modal(dur, freqs, decays, amps, rng, t0=0.0):
    """Struck partials (metal, glass, bone, bell): sum of decaying sines with random phases."""
    t = tl(dur)
    tt = np.maximum(t - t0, 0)
    out = np.zeros(len(t))
    for f, d, a in zip(freqs, decays, amps):
        if f < SR / 2 - 500:
            out += a * np.exp(-tt / d) * np.sin(TAU * f * tt + rng.uniform(0, TAU))
    return np.where(t >= t0, out * np.minimum(1, tt / 0.0008), 0.0)


def scatter(dur, rng, rate_pts, kernels, amp_pts=None):
    """Grains: Poisson events at a rate curve (events/s), each convolved with one of the given short kernels."""
    n = len(tl(dur))
    t = tl(dur)
    rate = path(t, rate_pts)
    prob = np.clip(rate / SR, 0, 1)
    hits = rng.random(n) < prob
    amp = rng.uniform(0.3, 1.0, n) * (rng.choice([-1, 1], n))
    if amp_pts:
        amp = amp * path(t, amp_pts)
    out = np.zeros(n)
    which = rng.integers(0, len(kernels), n)
    for i, k in enumerate(kernels):
        imp = np.where(hits & (which == i), amp, 0.0)
        if imp.any():
            out += signal.fftconvolve(imp, k)[:n]
    return out


def tick_kernel(rng, lo, hi, n_part=2, decay=(0.002, 0.008)):
    """A tiny metallic / glassy tick a few milliseconds long."""
    d = 0.04
    return modal(d, rng.uniform(lo, hi, n_part), rng.uniform(*decay, n_part), rng.uniform(0.5, 1, n_part), rng)


def click_kernel(rng, lo=1000, hi=8000, length=0.004):
    k = rng.standard_normal(int(length * SR)) * np.exp(-np.arange(int(length * SR)) / (length * SR / 4))
    return bp(k, lo, min(hi, SR / 2 - 100))


# ---------------------------------------------------------------- spaces

def comb(x, delay, g):
    """Feedback comb y[n] = x[n] + g y[n-D], computed one delay-length block at a time."""
    D = max(1, int(delay * SR))
    y = x.copy()
    for s in range(D, len(y), D):
        e = min(s + D, len(y))
        y[s:e] += g * y[s - D:e - D]
    return y


def mask(x, size=1.0, g=0.55, wet=0.4, lo=350, hi=5000):
    """The 'inside a bone mask' cavity: three short combs (2-6 ms) blended in, band-limited."""
    n = len(x)
    xp = np.pad(x, (0, int(0.08 * SR)))
    w = sum(comb(xp, d * size, g) for d in (0.0023, 0.0037, 0.0053)) / 3
    w = bp(w, lo, hi)
    xp = xp * (1 - wet) + norm(w) * np.max(np.abs(xp)) * wet
    return xp


def reverb(x, rt, wet, rng, bright=0.35, pre=0.012, er=8):
    """Synthetic convolution tail: decaying noise that darkens with time, plus a few early echoes."""
    m = int((rt * 1.1 + pre) * SR)
    t = np.arange(m) / SR
    noise = rng.standard_normal(m)
    dark = lp(noise, 1200)
    mix = np.exp(-t / (rt * 0.25))
    ir = (noise * bright * mix + dark * 2.0 * (1 - bright * mix)) * 10 ** (-3 * t / rt)
    ir[:int(pre * SR)] = 0
    for _ in range(er):
        ir[int(rng.uniform(pre, pre + 0.05) * SR)] += rng.uniform(-3, 3)
    ir /= np.sqrt(np.sum(ir ** 2))
    y = signal.fftconvolve(x, ir)
    xp = np.pad(x, (0, len(y) - len(x)))
    return xp * (1 - 0.4 * wet) + y * wet


# ---------------------------------------------------------------- finishing

def finish(x, level_db=-16.0, fade_in=0.004, fade_out=0.06, trim_db=-42.0, ceiling=0.93):
    """DC / rumble cut, silence trim, fades, active-RMS normalisation, soft ceiling."""
    x = hp(x, 28)
    frame = 441
    nfr = len(x) // frame
    e = np.sqrt(np.mean(x[:nfr * frame].reshape(nfr, frame) ** 2, axis=1) + 1e-20)
    edb = 20 * np.log10(e / e.max())
    live = np.where(edb > trim_db)[0]
    s, eidx = live[0] * frame, min(len(x), (live[-1] + 2) * frame)
    x = x[s:eidx]
    fi, fo = int(fade_in * SR), min(int(fade_out * SR), len(x) // 3)
    x[:fi] *= np.linspace(0, 1, fi)
    x[-fo:] *= np.linspace(1, 0, fo) ** 1.5
    # active RMS = RMS over 10 ms frames within 20 dB of the loudest
    nfr = len(x) // frame
    e = np.sqrt(np.mean(x[:nfr * frame].reshape(nfr, frame) ** 2, axis=1) + 1e-20)
    act = e[e > e.max() * 0.1]
    rms = np.sqrt(np.mean(act ** 2))
    x = x * (10 ** (level_db / 20) / rms)
    # soft ceiling above 0.7
    k = 0.7
    a = np.abs(x)
    over = a > k
    x[over] = np.sign(x[over]) * (k + (ceiling - k) * np.tanh((a[over] - k) / (ceiling - k)))
    return x


# ====================================================================== Hollow family

MASK_CAVITY = [(1250, 160, 0.8), (2650, 240, 0.6)]  # the narrow boxy resonances of a bone mask


def hollow_wail(rng, i):
    """Ordinary Hollow call: an 'oo-AAH-oo' howl sliding in pitch, doubled an octave below, through the mask,
    with a long echoing ring."""
    dur = rng.uniform(2.2, 2.7)
    b = rng.uniform(138, 158)
    shapes = [
        [(0, b * 0.85), (0.35 * dur, b * 1.7), (0.65 * dur, b * 1.55), (dur, b * 0.8)],  # rise, hold, fall
        [(0, b), (0.25 * dur, b * 1.6), (0.45 * dur, b * 1.25), (0.7 * dur, b * 1.75), (dur, b * 0.9)],  # two humps
        [(0, b * 0.75), (0.55 * dur, b * 1.9), (0.8 * dur, b * 1.8), (dur, b * 1.0)],  # long climb
        [(0, b * 0.8), (0.2 * dur, b * 1.25), (0.6 * dur, b * 1.2), (dur, b * 0.6)],  # low mournful
    ]
    f0 = shapes[i % 4]
    vw = [(0, "u"), (0.3 * dur, "o"), (0.5 * dur, "a"), (0.8 * dur, "o"), (dur, "u")]
    vib_env = path(tl(dur), [(0, 0.2), (dur * 0.4, 1.0), (dur, 1.6)])
    main, ph = voice(dur, f0, vw, rng, size=0.86, tilt=0.7, vib_rate=4.6, vib_depth=0.008, extra=MASK_CAVITY,
                     vib_env=vib_env)
    sub, _ = voice(dur, [(t, f * 0.5) for t, f in f0], vw, rng, size=0.86, tilt=0.9, vib_rate=4.6, vib_depth=0.008,
                   extra=MASK_CAVITY, vib_env=vib_env)
    x = norm(main) + 0.8 * norm(sub)
    x = growl(x, ph, 0.2, rng, rough=0.18)
    x = rasp(x, 3.0)
    br = formant_noise(dur, vw, rng, 0.86)
    x = x + 0.08 * norm(br)
    x = x * env(dur, [(0, 0), (0.18, 1), (0.6 * dur, 0.9), (dur, 0)], 1.3)
    x = mask(x, 1.0, 0.55, 0.35)
    x = reverb(x, 1.7, 0.4, rng)
    return finish(x, -16)


def hollow_hurt(rng, i):
    """A short sharp shriek with a crack of rasp; the same mask and octave double, dry."""
    dur = rng.uniform(0.45, 0.65)
    b = rng.uniform(210, 250)
    f0 = [(0, b), (0.05, b * 1.75), (0.18, b * 1.6), (dur, b * 0.95)]
    vw = [(0, "ae"), (0.15, "a"), (dur, "o")]
    main, ph = voice(dur, f0, vw, rng, size=0.86, tilt=0.7, vib_rate=9, vib_depth=0.02, jitter=0.03,
                     extra=MASK_CAVITY)
    sub, _ = voice(dur, [(t, f * 0.5) for t, f in f0], vw, rng, size=0.86, tilt=1.1, extra=MASK_CAVITY)
    x = norm(main) + 0.45 * norm(sub)
    x = growl(x, ph, 0.3, rng, rough=0.25)
    x = rasp(x, 3.5)
    snap = band_noise(dur, rng, [(0, 2500), (dur, 1500)], 0.8) * expdecay(dur, 0.05)
    x = x + 0.25 * norm(snap)
    x = x * env(dur, [(0, 0), (0.012, 1), (0.25 * dur, 0.85), (dur, 0)], 1.2)
    x = mask(x, 1.0, 0.5, 0.3)
    x = reverb(x, 0.7, 0.2, rng)
    return finish(x, -15, fade_out=0.04)


def stutter(n, rng, start_frac, rate=18):
    """A gate that breaks a sound up: open until start_frac, then chopping ever more."""
    t = np.arange(n) / n
    g = np.ones(n)
    chop = (drift(n, rate * (n / SR), rng) > path(t, [(0, -2), (start_frac, -1.2), (1, 0.4)])).astype(float)
    chop = lp(chop, 60)
    return np.where(t < start_frac, g, np.clip(chop, 0, 1))


def hollow_death(rng, i):
    """A long falling cry that breaks up and dissolves into hiss and crackle."""
    dur = rng.uniform(2.6, 3.0)
    b = rng.uniform(220, 260)
    f0 = [(0, b * 1.2), (0.25, b * 1.4), (0.5 * dur, b * 0.8), (dur, b * 0.3)]
    vw = [(0, "a"), (0.4 * dur, "o"), (dur, "u")]
    main, ph = voice(dur, f0, vw, rng, size=0.86, tilt=0.95, vib_rate=6, vib_depth=0.03, jitter=0.03,
                     extra=MASK_CAVITY)
    sub, _ = voice(dur, [(t, f * 0.5) for t, f in f0], vw, rng, size=0.86, tilt=1.1, extra=MASK_CAVITY)
    x = norm(main) + 0.55 * norm(sub)
    x = growl(x, ph, path(tl(dur), [(0, 0.1), (dur, 0.6)]), rng, rough=0.3)
    x = rasp(x, 2.5)
    n = len(x)
    x = x * stutter(n, rng, 0.45) * env(dur, [(0, 0), (0.06, 1), (0.5 * dur, 0.8), (dur, 0)], 1.4)
    fizz = band_noise(dur, rng, [(0, 3000), (dur, 6000)], 1.2) * env(dur, [(0, 0), (0.4 * dur, 0.1), (0.75 * dur, 0.5), (dur, 0)])
    crack = scatter(dur, rng, [(0, 0), (0.4 * dur, 10), (0.8 * dur, 60), (dur, 5)],
                    [click_kernel(rng, 2000, 9000) for _ in range(3)])
    x = norm(x) + 0.35 * norm(fizz) + 0.25 * norm(crack)
    x = mask(x, 1.0, 0.5, 0.3)
    x = reverb(x, 2.2, 0.45, rng)
    return finish(x, -17, fade_out=0.3)


def hollow_roar(rng, i):
    """A bigger Hollow's roar: lower, torn, an open 'AAAH' with strong period doubling and a snarl of noise."""
    dur = rng.uniform(1.8, 2.3)
    b = rng.uniform(100, 120)
    f0 = [(0, b), (0.25 * dur, b * 1.75), (0.7 * dur, b * 1.55), (dur, b * 0.85)]
    vw = [(0, "o"), (0.2 * dur, "a"), (0.75 * dur, "a"), (dur, "o")]
    main, ph = voice(dur, f0, vw, rng, size=0.8, tilt=0.85, vib_rate=5, vib_depth=0.012, jitter=0.03,
                     extra=MASK_CAVITY)
    sub, _ = voice(dur, [(t, f * 0.5) for t, f in f0], vw, rng, size=0.8, tilt=1.0, extra=MASK_CAVITY)
    x = norm(main) + 0.7 * norm(sub)
    x = growl(x, ph, 0.45, rng, rough=0.35, rough_rate=34)
    x = rasp(x, 4.0)
    sn = formant_noise(dur, vw, rng, 0.8)
    x = x + 0.22 * norm(sn)
    x = x * env(dur, [(0, 0), (0.06, 0.8), (0.3 * dur, 1), (0.75 * dur, 0.9), (dur, 0)], 1.2)
    x = mask(x, 1.1, 0.5, 0.3)
    x = reverb(x, 1.5, 0.35, rng)
    return finish(x, -14)


def hollow_bite(rng, i):
    """Bone jaws snapping shut: two hard clacks, a crunch and a little body."""
    dur = 0.4
    clack = lambda t0: modal(dur, rng.uniform([1700, 2500, 3900], [2000, 2900, 4500]), [0.012, 0.018, 0.01],
                             [1, 0.7, 0.4], rng, t0)
    x = clack(0.0) + 0.8 * clack(rng.uniform(0.025, 0.04))
    crunch = scatter(dur, rng, [(0, 900), (0.08, 300), (0.15, 0)], [click_kernel(rng, 1200, 6000) for _ in range(4)])
    body = thump(dur, 170, 60, 0.07, 0.02)
    x = norm(x) + 0.6 * norm(crunch) + 0.7 * body
    x = reverb(x, 0.35, 0.12, rng)
    return finish(x, -15, fade_out=0.03)


def shrieker_shriek(rng, i):
    """The Shrieker: a piercing 'ee' screech, ring-modulated so it rings like scraped metal, fast trill."""
    dur = rng.uniform(1.0, 1.3)
    b = rng.uniform(560, 640)
    f0 = [(0, b), (0.12, b * 1.6), (0.6 * dur, b * 1.45), (dur, b * 1.1)]
    vw = [(0, "e"), (0.2, "i"), (dur, "e")]
    v, ph = voice(dur, f0, vw, rng, size=0.9, tilt=0.8, fmax=12000, vib_rate=11, vib_depth=0.045, jitter=0.02)
    t = tl(dur)
    ring = np.sin(TAU * np.cumsum(path(t, f0, log=True) * 1.41) / SR)
    x = norm(v) * (0.55 + 0.45 * ring)
    x = rasp(x, 3.0)
    hiss = band_noise(dur, rng, [(0, 4500), (dur, 3500)], 0.6) * (1 + 0.6 * drift(len(t), 40, rng))
    x = x + 0.25 * norm(hiss)
    x = x * env(dur, [(0, 0), (0.03, 1), (0.7 * dur, 0.8), (dur, 0)])
    x = mask(x, 0.6, 0.5, 0.3, 800, 9000)
    x = reverb(x, 1.2, 0.3, rng)
    return finish(x, -17)


# ---------------------------------------------------------------- Menos Grande

MENOS_DETUNE = [0.982, 0.992, 1.0, 1.008, 1.019]


def pipe(x, rng, f=105):
    """Fog-horn pipe: a tuned comb that makes the low drone ring like air in a long tube."""
    y = comb(np.pad(x, (0, int(0.2 * SR))), 1.0 / f, 0.7)
    return lp(norm(y), 2500) * 0.6 + np.pad(norm(x), (0, int(0.2 * SR))) * 0.4


def menos_moan(rng, i):
    """Gillian: an enormous slow 'oooo-ohh' drone, five throats a hair apart (chorus), through a pipe, in open air."""
    dur = rng.uniform(3.4, 4.1)
    b = rng.uniform(42, 50)
    shapes = [
        [(0, b * 0.9), (0.4 * dur, b * 1.15), (dur, b * 0.85)],
        [(0, b), (0.3 * dur, b * 1.25), (0.55 * dur, b * 1.05), (dur, b * 0.8)],
        [(0, b * 0.85), (0.7 * dur, b * 1.2), (dur, b * 0.95)],
        [(0, b * 1.05), (0.5 * dur, b * 0.95), (dur, b * 0.75)],
    ]
    f0 = shapes[i % 4]
    vw = [(0, "u"), (0.45 * dur, "o"), (dur, "u")]
    x, ph = chorus(dur, f0, vw, rng, MENOS_DETUNE, size=0.58, tilt=0.8, fmax=4500, vib_rate=2.2, vib_depth=0.012)
    up, _ = voice(dur, [(t, f * 2) for t, f in f0], vw, rng, size=0.58, tilt=0.9, fmax=5000, vib_rate=2.2)
    x = norm(x) + 0.25 * norm(up)
    x = rasp(x, 1.5)
    x = x * env(dur, [(0, 0), (0.7, 1), (0.65 * dur, 0.95), (dur, 0)], 1.3)
    x = pipe(x, rng, rng.uniform(95, 115))
    x = reverb(x, 2.4, 0.45, rng, bright=0.2)
    return finish(x, -15, fade_out=0.4)


def menos_hurt(rng, i):
    """Gillian hurt: a short heavy bellow, rising and falling, torn."""
    dur = rng.uniform(1.5, 1.9)
    b = rng.uniform(50, 58)
    f0 = [(0, b), (0.15, b * 1.5), (0.5 * dur, b * 1.25), (dur, b * 0.8)]
    vw = [(0, "a"), (0.4 * dur, "o"), (dur, "u")]
    x, ph = chorus(dur, f0, vw, rng, MENOS_DETUNE[1:4], size=0.6, tilt=0.8, fmax=5000, vib_rate=3, jitter=0.025)
    x = growl(x, ph, 0.3, rng, rough=0.2)
    x = rasp(x, 2.8)
    x = x * env(dur, [(0, 0), (0.05, 1), (0.5 * dur, 0.8), (dur, 0)], 1.2)
    x = pipe(x, rng, 100)
    x = reverb(x, 2.4, 0.4, rng, bright=0.2)
    return finish(x, -14)


def menos_death(rng, i):
    """Gillian dies: a moan that sinks for seconds, breaks apart and falls into a ground rumble."""
    dur = rng.uniform(3.8, 4.2)
    b = rng.uniform(55, 62)
    f0 = [(0, b), (0.3 * dur, b * 1.15), (dur, b * 0.45)]
    vw = [(0, "o"), (0.4 * dur, "a"), (0.7 * dur, "o"), (dur, "u")]
    x, ph = chorus(dur, f0, vw, rng, MENOS_DETUNE, size=0.6, tilt=0.8, fmax=4500, vib_rate=2.5, vib_depth=0.02,
                   jitter=0.02)
    x = growl(x, ph, path(tl(dur), [(0, 0.1), (dur, 0.5)]), rng, rough=0.2)
    x = rasp(x, 2.0)
    n = len(x)
    x = x * stutter(n, rng, 0.5, 12) * env(dur, [(0, 0), (0.5, 1), (0.6 * dur, 0.8), (dur, 0)], 1.2)
    rumble = band_noise(dur, rng, [(0, 90), (dur, 60)], 0.8) * env(dur, [(0, 0), (0.4 * dur, 0.2), (0.8 * dur, 1), (dur, 0)])
    x = norm(x) + 0.5 * norm(rumble)
    x = pipe(x, rng, 100)
    x = reverb(x, 2.6, 0.45, rng, bright=0.2)
    return finish(x, -15, fade_out=0.6)


def menos_roar(rng, i):
    """Gillian roar: the drone forced open into a huge 'AAAH', torn with snarl noise."""
    dur = rng.uniform(2.8, 3.2)
    b = rng.uniform(52, 60)
    f0 = [(0, b), (0.3 * dur, b * 1.65), (0.7 * dur, b * 1.5), (dur, b * 0.9)]
    vw = [(0, "o"), (0.25 * dur, "a"), (0.75 * dur, "a"), (dur, "o")]
    x, ph = chorus(dur, f0, vw, rng, MENOS_DETUNE[:4], size=0.62, tilt=0.75, fmax=6000, vib_rate=3, jitter=0.02)
    x = growl(x, ph, 0.35, rng, rough=0.3)
    x = rasp(x, 3.2)
    sn = formant_noise(dur, vw, rng, 0.62)
    x = x + 0.2 * norm(sn)
    x = x * env(dur, [(0, 0), (0.15, 0.9), (0.35 * dur, 1), (0.75 * dur, 0.9), (dur, 0)], 1.2)
    x = pipe(x, rng, 105)
    x = reverb(x, 2.2, 0.4, rng, bright=0.25)
    return finish(x, -13, fade_out=0.3)


def menos_step(rng, i):
    """A Menos footfall: a deep falling thump, a dull crunch of ground and a rolling tail."""
    dur = 1.3
    x = thump(dur, rng.uniform(65, 80), 28, 0.35, 0.06)
    crunch = lp(rng.standard_normal(len(tl(dur))), 400) * expdecay(dur, 0.12)
    roll = band_noise(dur, rng, [(0, 120), (dur, 70)], 0.7) * env(dur, [(0, 0), (0.05, 1), (dur, 0)], 2)
    grit = scatter(dur, rng, [(0, 400), (0.2, 40), (0.5, 0)], [click_kernel(rng, 500, 3000) for _ in range(3)])
    x = norm(x) + 0.5 * norm(crunch) + 0.4 * norm(roll) + 0.12 * norm(grit)
    x = reverb(x, 1.6, 0.3, rng, bright=0.15)
    return finish(x, -14, fade_out=0.3)


def sand_rumble(rng, i):
    """Moving sand: a low grinding rumble with a fine gritty hiss over it."""
    dur = rng.uniform(1.6, 2.0)
    n = len(tl(dur))
    low = band_noise(dur, rng, [(0, 110), (dur, 80)], 0.9) * (1 + 0.5 * drift(n, 6, rng))
    grit = scatter(dur, rng, [(0, 200), (0.5 * dur, 1600), (dur, 300)],
                   [click_kernel(rng, 2000, 7000, 0.002) for _ in range(4)])
    hiss = band_noise(dur, rng, [(0, 3000)], 1.2) * (1 + 0.6 * drift(n, 10, rng))
    x = norm(low) + 0.35 * norm(grit) + 0.15 * norm(hiss)
    x = x * env(dur, [(0, 0), (0.3 * dur, 1), (0.7 * dur, 1), (dur, 0)])
    x = reverb(x, 1.2, 0.2, rng, bright=0.2)
    return finish(x, -16, fade_out=0.3)


def kototsu_roar(rng, i):
    """The Kototsu (a train-sized centipede beast): a low roar with a ringing metal comb, like an engine bellowing."""
    dur = rng.uniform(2.2, 2.6)
    b = rng.uniform(72, 84)
    f0 = [(0, b), (0.3 * dur, b * 1.7), (0.7 * dur, b * 1.5), (dur, b * 0.8)]
    vw = [(0, "o"), (0.25 * dur, "ae"), (0.75 * dur, "a"), (dur, "o")]
    x, ph = chorus(dur, f0, vw, rng, [0.99, 1.0, 1.012], size=0.7, tilt=0.8, fmax=7000, jitter=0.03)
    x = growl(x, ph, 0.4, rng, rough=0.4, rough_rate=45)
    x = rasp(x, 4.0)
    x = x * env(dur, [(0, 0), (0.1, 1), (0.75 * dur, 0.9), (dur, 0)], 1.2)
    xp = np.pad(x, (0, int(0.1 * SR)))
    metal = bp(comb(xp, 0.0041, 0.78), 600, 6000)
    x = norm(xp) * 0.65 + norm(metal) * 0.35
    x = reverb(x, 2.0, 0.35, rng)
    return finish(x, -13, fade_out=0.3)


# ---------------------------------------------------------------- Adjuchas

def adjuchas_growl(rng, i):
    """Adjuchas: animal and close. Variants 1-2 a closed-mouth chest growl, 3-4 an open snarl through teeth."""
    snarl = i >= 2
    if not snarl:
        dur = rng.uniform(1.2, 1.6)
        b = rng.uniform(80, 92)
        f0 = [(0, b * 0.9), (0.3 * dur, b * 1.25), (0.7 * dur, b * 1.1), (dur, b * 0.85)]
        vw = [(0, "u"), (0.4 * dur, "o"), (dur, "u")]
        v, ph = voice(dur, f0, vw, rng, size=0.78, tilt=0.9, fmax=7000, vib_depth=0.0, jitter=0.05)
        x = growl(norm(v), ph, 0.65, rng, rough=0.55, rough_rate=28)
        x = rasp(x, 3.0)
        teeth = hp(formant_noise(dur, vw, rng, 0.78), 700)
        a_env = [(0, 0), (0.08, 0.9), (0.4 * dur, 1), (0.8 * dur, 0.8), (dur, 0)]
    else:
        dur = rng.uniform(0.8, 1.1)
        b = rng.uniform(130, 150)
        f0 = [(0, b), (0.07, b * 1.5), (0.5 * dur, b * 1.3), (dur, b * 0.85)]
        vw = [(0, "a"), (0.15, "ae"), (0.7 * dur, "a"), (dur, "o")]
        v, ph = voice(dur, f0, vw, rng, size=0.8, tilt=0.8, fmax=9000, vib_depth=0.0, jitter=0.05)
        x = growl(norm(v), ph, 0.5, rng, rough=0.45, rough_rate=36)
        x = rasp(x, 4.5)
        teeth = band_noise(dur, rng, [(0, 3000), (dur, 2200)], 0.7) * (1 + 0.7 * drift(len(v), 35, rng)) * 0.35
        a_env = [(0, 0), (0.015, 1), (0.6 * dur, 0.85), (dur, 0)]
    x = norm(x) + norm(teeth) * (0.55 if snarl else 0.3)
    x = x * env(dur, a_env, 1.2)
    x = reverb(x, 0.8, 0.15, rng)
    return finish(x, -14)


# ---------------------------------------------------------------- Vasto Lorde

def cold_shimmer(dur, rng, amp_pts, base=1318.5):
    """A few high pure tones a hair apart, beating slowly: cold spiritual pressure."""
    t = tl(dur)
    out = np.zeros(len(t))
    for r in rng.choice([1.0, 1.335, 1.5, 2.0, 2.67], 3, replace=False):
        f = base * r * rng.uniform(0.99, 1.01)
        out += np.sin(TAU * f * t + rng.uniform(0, TAU)) + 0.8 * np.sin(TAU * (f + rng.uniform(0.8, 2.0)) * t)
    return out * path(t, amp_pts)


def vasto_breath(rng, i):
    """Vasto Lorde idle: a slow, almost human breath, thin and cold, with a faint high shimmer. Sparse."""
    dur = rng.uniform(1.9, 2.4)
    br = formant_noise(dur, [(0, "h"), (dur, "h")], rng, 1.0)
    br = hp(br, 350)
    br = br * env(dur, [(0, 0), (0.45 * dur, 0.55), (0.5 * dur, 0.3), (0.65 * dur, 1), (dur, 0)], 1.5)
    sh = cold_shimmer(dur, rng, [(0, 0), (0.5 * dur, 1), (dur, 0)], rng.uniform(1250, 1400))
    x = norm(br) + 0.06 * norm(sh)
    x = reverb(x, 1.8, 0.35, rng, bright=0.5)
    return finish(x, -21, fade_out=0.3)


def vasto_hurt(rng, i):
    """Vasto Lorde hurt: a clipped, nearly human grunt 'uh', short and dry."""
    dur = rng.uniform(0.3, 0.4)
    b = rng.uniform(115, 135)
    f0 = [(0, b), (0.04, b * 1.25), (dur, b * 0.85)]
    vw = [(0, "uh"), (dur, "o")]
    v, ph = voice(dur, f0, vw, rng, size=1.0, tilt=1.15, fmax=8000, vib_depth=0.0, jitter=0.02)
    x = rasp(v, 1.4) + 0.18 * norm(formant_noise(dur, vw, rng, 1.0))
    x = x * env(dur, [(0, 0), (0.01, 1), (0.4 * dur, 0.7), (dur, 0)], 1.4)
    x = reverb(x, 0.6, 0.15, rng, bright=0.5)
    return finish(x, -17, fade_out=0.03)


def vasto_death(rng, i):
    """Vasto Lorde dies: a quiet falling 'aah' that turns into breath, and cold glassy tones scattering away."""
    dur = rng.uniform(2.6, 3.0)
    b = rng.uniform(115, 125)
    f0 = [(0, b), (0.6 * dur, b * 0.7), (dur, b * 0.6)]
    vw = [(0, "a"), (0.5 * dur, "uh"), (dur, "h")]
    v, _ = voice(dur, f0, vw, rng, size=1.0, tilt=1.1, fmax=8000, vib_rate=5, vib_depth=0.01)
    v = v * env(dur, [(0, 0), (0.05, 1), (0.6 * dur, 0.3), (dur, 0)])
    br = hp(formant_noise(dur, vw, rng, 1.0), 300) * env(dur, [(0, 0.1), (0.5 * dur, 0.6), (0.8 * dur, 0.4), (dur, 0)])
    glass = scatter(dur, rng, [(0, 0), (0.3 * dur, 14), (dur, 2)],
                    [tick_kernel(rng, 2500, 7000, 2, (0.03, 0.12)) for _ in range(4)])
    sh = cold_shimmer(dur, rng, [(0, 0), (0.2 * dur, 1), (dur, 0)])
    x = norm(v) + 0.5 * norm(br) + 0.25 * norm(glass) + 0.06 * norm(sh)
    x = reverb(x, 2.5, 0.4, rng, bright=0.5)
    return finish(x, -18, fade_out=0.4)


def vasto_roar(rng, i):
    """Vasto Lorde roar: a human-shaped shout, controlled, with a low pressure swell and cold shimmer over it."""
    dur = rng.uniform(1.8, 2.2)
    b = rng.uniform(140, 155)
    f0 = [(0, b), (0.2, b * 1.4), (0.6 * dur, b * 1.32), (dur, b * 0.9)]
    vw = [(0, "uh"), (0.15, "a"), (0.8 * dur, "a"), (dur, "o")]
    v, ph = voice(dur, f0, vw, rng, size=1.0, tilt=0.95, fmax=9000, vib_rate=5, vib_depth=0.012)
    sub, _ = voice(dur, [(t, f * 0.5) for t, f in f0], vw, rng, size=1.0, tilt=1.2, fmax=6000)
    x = rasp(norm(v) + 0.25 * norm(sub), 1.8) + 0.15 * norm(formant_noise(dur, vw, rng, 1.0))
    x = x * env(dur, [(0, 0), (0.08, 1), (0.75 * dur, 0.9), (dur, 0)], 1.2)
    t = tl(dur)
    drone = (np.sin(TAU * 48 * t) + 0.6 * np.sin(TAU * 49.3 * t)) * env(dur, [(0, 0), (0.4 * dur, 1), (dur, 0)])
    sh = cold_shimmer(dur, rng, [(0, 0), (0.4 * dur, 1), (dur, 0.3)])
    x = norm(x) + 0.3 * drone + 0.05 * norm(sh)
    x = reverb(x, 2.2, 0.45, rng, bright=0.45)
    return finish(x, -15, fade_out=0.3)


# ====================================================================== techniques

def t_slash(rng, i):
    """Sword arc: a fast air cut sweeping up in pitch, with a faint ring of steel."""
    dur = 0.5
    sw = band_noise(dur, rng, [(0, 600), (0.11, rng.uniform(3200, 4200)), (0.35, 1800)], 0.55)
    sw = sw * env(dur, [(0, 0), (0.09, 1), (0.16, 0.6), (dur, 0)], 1.6)
    ring = modal(dur, np.array([3150, 4720, 6380, 8100]) * rng.uniform(0.92, 1.08), [0.22, 0.16, 0.12, 0.08],
                 [1, 0.6, 0.4, 0.25], rng, 0.08)
    x = norm(sw) + 0.12 * norm(ring)
    x = reverb(x, 0.6, 0.12, rng, bright=0.6)
    return finish(x, -15, fade_out=0.05)


def t_getsuga_launch(rng, i):
    """Getsuga Tensho leaves the blade: a surge of energy buzz and a wide rising crescent of wind."""
    dur = 1.3
    wind = band_noise(dur, rng, [(0, 300), (0.25, 2600), (dur, 1000)], 1.0) * env(dur, [(0, 0), (0.18, 1), (dur, 0)], 1.5)
    buzz, _ = voice(dur, [(0, 70), (0.25, 150), (dur, 95)], None, rng, tilt=1.0, fmax=6000, vib_depth=0.0, jitter=0.02)
    buzz = rasp(buzz, 2.0) * env(dur, [(0, 0), (0.15, 1), (dur, 0)], 1.8)
    crackle = scatter(dur, rng, [(0, 50), (0.2, 300), (dur, 0)], [click_kernel(rng, 3000, 10000) for _ in range(3)])
    th = thump(dur, 140, 50, 0.12, 0.03)
    x = norm(wind) + 0.45 * norm(buzz) + 0.18 * norm(crackle) + 0.5 * th
    x = reverb(x, 1.3, 0.3, rng)
    return finish(x, -14, fade_out=0.2)


def impact(dur, rng, f0, decay, burst_lp, debris_rate, rumble_t):
    """Shared explosion body: a falling thump, a bright burst, debris crackle and a rolling rumble."""
    th = thump(dur, f0, f0 * 0.3, decay, 0.05)
    burst = lp(rng.standard_normal(len(tl(dur))), burst_lp) * expdecay(dur, 0.12)
    deb = scatter(dur, rng, [(0, debris_rate), (dur * 0.6, debris_rate * 0.1), (dur, 0)],
                  [click_kernel(rng, 800, 7000) for _ in range(4)])
    rum = band_noise(dur, rng, [(0, 130), (dur, 60)], 0.8) * expdecay(dur, rumble_t)
    return norm(th) + 0.7 * norm(burst) + 0.25 * norm(deb) + 0.5 * norm(rum)


def t_getsuga_impact(rng, i):
    """Getsuga hits: a heavy boom, a torn burst and falling debris."""
    dur = 1.8
    x = impact(dur, rng, 110, 0.4, 2500, 400, 0.6)
    x = reverb(x, 1.8, 0.35, rng)
    return finish(x, -13, fade_out=0.3)


def ice_tink(rng, lo=2500, hi=10000, n=4, d=(0.02, 0.09)):
    return tick_kernel(rng, lo, hi, n, d)


def t_ice_crack(rng, i):
    """Ice cracking: a run of sharp glassy splits, accelerating, each ringing briefly."""
    dur = 0.9
    n = len(tl(dur))
    x = np.zeros(n)
    times = np.cumsum(rng.uniform(0.03, 0.16, 7)[::-1] * np.linspace(1.4, 0.5, 7))
    for k, t0 in enumerate(times[times < dur - 0.2]):
        hit = at(click_kernel(rng, 2000, 12000, 0.003), t0, n) * rng.uniform(0.5, 1)
        ring = modal(dur, rng.uniform(2500, 9000, 5), rng.uniform(0.02, 0.08, 5), rng.uniform(0.3, 1, 5), rng, t0)
        x += hit * 2 + ring * 0.5
    creak = band_noise(dur, rng, [(0, 900), (dur, 1500)], 0.4) * env(dur, [(0, 0), (0.3, 0.3), (dur, 0)])
    x = norm(x) + 0.1 * norm(creak)
    x = reverb(x, 0.8, 0.25, rng, bright=0.7)
    return finish(x, -16, fade_out=0.1)


def t_ice_freeze(rng, i):
    """Freezing over: a rising crystalline shimmer, thickening crackle and a final settling clink."""
    dur = 1.7
    t = tl(dur)
    shimmer = np.zeros(len(t))
    for f in rng.uniform(2000, 9000, 12):
        shimmer += np.sin(TAU * f * t + rng.uniform(0, TAU)) * (1 + 0.5 * np.sin(TAU * rng.uniform(3, 9) * t))
    shimmer *= env(1.7, [(0, 0), (1.2, 1), (1.4, 0.4), (dur, 0)], 2)
    crackle = scatter(dur, rng, [(0, 20), (1.2, 500), (1.35, 0)], [ice_tink(rng) for _ in range(5)])
    hiss = band_noise(dur, rng, [(0, 5000), (dur, 8000)], 0.7) * env(dur, [(0, 0), (1.2, 1), (dur, 0)])
    clink = modal(dur, rng.uniform(3000, 7000, 4), [0.3, 0.25, 0.2, 0.15], [1, 0.6, 0.5, 0.3], rng, 1.3)
    x = 0.25 * norm(shimmer) + 0.6 * norm(crackle) + 0.2 * norm(hiss) + 0.5 * norm(clink)
    x = reverb(x, 1.2, 0.3, rng, bright=0.7)
    return finish(x, -17, fade_out=0.15)


def t_ice_shatter(rng, i):
    """Ice shattering: a bright burst and a falling spray of shards ringing out."""
    dur = 1.1
    burst = hp(rng.standard_normal(len(tl(dur))), 1500) * expdecay(dur, 0.05)
    body = thump(dur, 220, 80, 0.05, 0.02)
    shards = scatter(dur, rng, [(0, 400), (0.2, 120), (0.8, 10), (dur, 0)],
                     [ice_tink(rng, 2500, 11000, 3, (0.03, 0.2)) for _ in range(6)])
    x = 0.8 * norm(burst) + 0.5 * body + norm(shards)
    x = reverb(x, 1.0, 0.25, rng, bright=0.7)
    return finish(x, -14, fade_out=0.1)


def flame(dur, rng, lo_fc, hi_fc):
    n = len(tl(dur))
    low = band_noise(dur, rng, lo_fc, 1.6) * (1 + 0.6 * drift(n, 7, rng))
    mid = band_noise(dur, rng, hi_fc, 1.0) * (1 + 0.8 * drift(n, 15, rng))
    pops = scatter(dur, rng, [(0, 25), (dur, 25)], [click_kernel(rng, 800, 4000, 0.006) for _ in range(3)])
    return norm(low) + 0.5 * norm(mid) + 0.3 * norm(pops)


def t_flame_roar(rng, i):
    """Fire roaring: low rushing flame with slow turbulence, a brighter lick over it and popping embers."""
    dur = 2.4
    x = flame(dur, rng, [(0, 400), (0.4, 600), (dur, 450)], [(0, 1300), (dur, 1700)])
    rumble = band_noise(dur, rng, [(0, 90)], 0.8)
    x = (x + 0.4 * norm(rumble)) * env(dur, [(0, 0), (0.35, 1), (1.6, 0.9), (dur, 0)])
    x = reverb(x, 1.2, 0.2, rng, bright=0.3)
    return finish(x, -14, fade_out=0.3)


def t_flame_whoosh(rng, i):
    """A gout of flame thrown past: a short swelling rush."""
    dur = 0.9
    x = flame(dur, rng, [(0, 250), (0.3, 900), (dur, 400)], [(0, 900), (0.3, 2200), (dur, 1200)])
    x = x * env(dur, [(0, 0), (0.28, 1), (dur, 0)], 1.6)
    x = reverb(x, 0.8, 0.15, rng, bright=0.3)
    return finish(x, -14, fade_out=0.15)


def t_petal_swarm(rng, i):
    """Senbonzakura: thousands of tiny blades: a dense cloud of bright metallic ticks over a shimmering hiss."""
    dur = 2.4
    n = len(tl(dur))
    ticks = scatter(dur, rng, [(0, 200), (0.6, 4000), (1.8, 3500), (dur, 300)],
                    [tick_kernel(rng, 4000, 11000, 2, (0.002, 0.006)) for _ in range(8)])
    hiss = band_noise(dur, rng, [(0, 6500), (1.0, 8500), (dur, 7000)], 0.5) * (1 + 0.7 * drift(n, 40, rng))
    rush = band_noise(dur, rng, [(0, 1200), (0.8, 2500), (dur, 1500)], 0.8) * (1 + 0.4 * drift(n, 5, rng))
    x = norm(ticks) + 0.35 * norm(hiss) + 0.3 * norm(rush)
    x = x * env(dur, [(0, 0), (0.6, 1), (1.8, 0.9), (dur, 0)], 1.2)
    x = reverb(x, 1.0, 0.2, rng, bright=0.7)
    return finish(x, -16, fade_out=0.3)


def t_chain_lash(rng, i):
    """Whip-chain lash: an accelerating whoosh, a sharp crack, then the links jangling."""
    dur = 1.0
    n = len(tl(dur))
    tc = rng.uniform(0.22, 0.28)
    swish = band_noise(dur, rng, [(0, 400), (tc, 3500), (dur, 2000)], 0.6) * env(dur, [(0, 0), (tc, 1), (tc + 0.03, 0), (dur, 0)], 2)
    crack = at(hp(rng.standard_normal(int(0.004 * SR)), 2000) * np.exp(-np.arange(int(0.004 * SR)) / 40.0), tc, n)
    links = scatter(dur, rng, [(0, 0), (tc, 0), (tc + 0.01, 70), (dur, 5)],
                    [tick_kernel(rng, 1800, 6500, 3, (0.04, 0.12)) for _ in range(5)])
    x = 0.6 * norm(swish) + 1.0 * norm(crack) + 0.5 * norm(links)
    x = reverb(x, 0.7, 0.18, rng, bright=0.6)
    return finish(x, -15, fade_out=0.1)


def t_lance_extend(rng, i):
    """A thrust / lance shooting out: a fast rising swish ending in a bright metallic 'shing'."""
    dur = 0.75
    t = tl(dur)
    te = rng.uniform(0.17, 0.22)
    f = path(t, [(0, 350), (te, 2600), (dur, 2600)], log=True)
    tone = np.sin(TAU * np.cumsum(f) / SR) * env(dur, [(0, 0), (te, 1), (te + 0.05, 0), (dur, 0)])
    sw = band_noise(dur, rng, [(0, 500), (te, 4500), (dur, 3000)], 0.6) * env(dur, [(0, 0), (te, 1), (te + 0.08, 0), (dur, 0)], 1.5)
    shing = modal(dur, np.array([2200, 3400, 5100, 6900]) * rng.uniform(0.9, 1.1), [0.35, 0.25, 0.18, 0.12],
                  [1, 0.7, 0.5, 0.3], rng, te)
    x = 0.3 * norm(tone) + 0.6 * norm(sw) + 0.6 * norm(shing)
    x = reverb(x, 0.8, 0.2, rng, bright=0.6)
    return finish(x, -15, fade_out=0.1)


def t_sting_hit(rng, i):
    """Suzumebachi's sting: a needle-sharp prick, a thin bright ring and a brief wasp buzz."""
    dur = 0.5
    click = at(click_kernel(rng, 3000, 12000, 0.002), 0, len(tl(dur)))
    ring = modal(dur, np.array([2600, 3900, 5800]) * rng.uniform(0.95, 1.05), [0.12, 0.08, 0.05], [1, 0.5, 0.3], rng)
    buzz, _ = voice(dur, [(0, 240), (dur, 200)], None, rng, tilt=0.7, fmax=8000, vib_rate=30, vib_depth=0.03)
    buzz = bp(buzz, 300, 4000) * expdecay(dur, 0.1)
    x = norm(click) + 0.6 * norm(ring) + 0.35 * norm(buzz)
    x = reverb(x, 0.5, 0.12, rng, bright=0.6)
    return finish(x, -15, fade_out=0.05)


def t_homonka_toll(rng, i):
    """Homonka (the death mark completes): one dark, ominous bell toll with a wasp-buzz undertone."""
    dur = 3.0
    f = rng.uniform(170, 196)
    ratios = np.array([0.5, 1.0, 1.19, 1.5, 2.0, 2.51, 2.66, 3.01, 4.07, 5.3])
    decays = np.array([2.6, 2.1, 1.6, 1.4, 1.1, 0.9, 0.8, 0.6, 0.4, 0.3])
    amps = np.array([0.6, 1.0, 0.7, 0.45, 0.5, 0.3, 0.3, 0.2, 0.12, 0.08])
    bell = modal(dur, f * ratios, decays, amps, rng) + modal(dur, f * ratios * 1.003, decays, amps * 0.6, rng)
    strike = at(click_kernel(rng, 500, 5000, 0.006), 0, len(bell))
    buzz, _ = voice(dur, [(0, f / 2), (dur, f / 2)], None, rng, tilt=1.0, fmax=3000, vib_rate=24, vib_depth=0.02)
    buzz = buzz * env(dur, [(0, 0), (0.2, 1), (dur, 0)], 1.5)
    x = norm(bell) + 0.4 * norm(strike) + 0.12 * norm(buzz)
    x = reverb(x, 2.5, 0.35, rng, bright=0.3)
    return finish(x, -15, fade_out=0.5)


def t_missile_launch(rng, i):
    """A missile leaving: an ignition pop, then a rushing rocket roar with a rising whistle, moving away."""
    dur = 1.6
    t = tl(dur)
    pop = thump(dur, 160, 60, 0.06, 0.02) + 0.5 * at(click_kernel(rng, 500, 5000, 0.008), 0, len(t))
    roar = band_noise(dur, rng, [(0, 700), (dur, 1300)], 1.4) * (1 + 0.5 * drift(len(t), 18, rng))
    whistle = np.sin(TAU * np.cumsum(path(t, [(0, 900), (dur, 1700)], log=True)) / SR)
    x = 0.8 * norm(pop) + norm(roar) * env(dur, [(0, 0), (0.08, 1), (dur, 0)], 1.3) + 0.12 * whistle * env(dur, [(0, 0), (0.2, 1), (dur, 0)])
    x = reverb(x, 1.0, 0.2, rng)
    return finish(x, -14, fade_out=0.3)


def t_missile_blast(rng, i):
    """A missile exploding: sharper and brighter than a Getsuga hit, with a long crackling debris tail."""
    dur = 2.4
    x = impact(dur, rng, 90, 0.5, 3500, 900, 1.2)
    x = reverb(x, 2.0, 0.35, rng)
    return finish(x, -13, fade_out=0.4)


def t_cero_charge(rng, i):
    """Cero gathering: a three-voice buzz chord climbing in pitch, its tremolo speeding up, crackling."""
    dur = 1.7
    t = tl(dur)
    acc = 0
    for r in (1.0, 1.5, 2.01):
        v, _ = voice(dur, [(0, 70 * r), (dur, 190 * r)], None, rng, tilt=1.1, fmax=5000, vib_depth=0.004)
        acc = acc + norm(v)
    trem_f = path(t, [(0, 6), (dur, 24)])
    trem = 0.6 + 0.4 * np.sin(TAU * np.cumsum(trem_f) / SR)
    hiss = band_noise(dur, rng, [(0, 2000), (dur, 6000)], 0.6)
    crack = scatter(dur, rng, [(0, 10), (dur, 120)], [click_kernel(rng, 2000, 9000) for _ in range(3)])
    x = rasp(acc, 1.6) * trem + 0.25 * norm(hiss) + 0.2 * norm(crack)
    x = x * env(dur, [(0, 0), (dur * 0.95, 1), (dur, 0)], 1.5)
    x = reverb(x, 0.8, 0.15, rng)
    return finish(x, -15, fade_out=0.04)


def t_cero_fire(rng, i):
    """Cero released: a hard blast, then a torn falling beam-roar with a high whine."""
    dur = 1.5
    t = tl(dur)
    th = thump(dur, 150, 55, 0.15, 0.03)
    beam, _ = voice(dur, [(0, 230), (dur, 140)], None, rng, tilt=0.9, fmax=7000, vib_depth=0.01, jitter=0.03)
    beam = rasp(beam, 3.0) * env(dur, [(0, 0), (0.03, 1), (0.6, 0.8), (dur, 0)], 1.4)
    noise = band_noise(dur, rng, [(0, 2500), (dur, 1200)], 1.0) * env(dur, [(0, 1), (dur, 0)], 2)
    whine = np.sin(TAU * np.cumsum(path(t, [(0, 3200), (dur, 1800)], log=True)) / SR) * env(dur, [(0, 0), (0.05, 1), (dur, 0)], 2)
    x = 0.8 * th + norm(beam) + 0.5 * norm(noise) + 0.08 * whine
    x = reverb(x, 1.0, 0.25, rng)
    return finish(x, -13, fade_out=0.2)


def t_cero_impact(rng, i):
    """Cero lands: an explosion with a ringing energy hum fading in its tail."""
    dur = 1.7
    x = impact(dur, rng, 120, 0.35, 3000, 500, 0.7)
    hum, _ = voice(dur, [(0, 140), (dur, 100)], None, rng, tilt=1.0, fmax=4000, vib_depth=0.01)
    x = x + 0.25 * norm(hum) * expdecay(dur, 0.5)
    x = reverb(x, 1.6, 0.3, rng)
    return finish(x, -13, fade_out=0.3)


def t_shunpo(rng, i):
    """Shunpo / Sonido step: a split-second 'fwip' of air and the lightest tap of a foot."""
    dur = 0.28
    fw = band_noise(dur, rng, [(0, 1200), (0.05, rng.uniform(4500, 6000)), (dur, 3000)], 0.6)
    fw = fw * env(dur, [(0, 0), (0.035, 1), (0.1, 0.25), (dur, 0)], 1.8)
    tap = thump(dur, 110, 70, 0.025, 0.01)
    x = norm(fw) + 0.3 * tap
    return finish(x, -17, fade_out=0.04)


def t_heartbeat(rng, i):
    """Spiritual pressure heartbeat: a deep 'lub-dub' you feel more than hear."""
    dur = 1.0
    d2 = rng.uniform(0.25, 0.3)
    lub = thump(dur, 62, 38, 0.09, 0.03) + 0.4 * lp(rng.standard_normal(len(tl(dur))), 150) * expdecay(dur, 0.05)
    dub = thump(dur, 70, 44, 0.07, 0.03, d2) * 0.75
    x = norm(lub + dub)
    x = reverb(x, 0.6, 0.15, rng, bright=0.1)
    return finish(x, -14, fade_out=0.1)


def t_pressure_drone(rng, i):
    """Spiritual pressure drone: a slow, beating sub-bass swell with a faint high ringing over it."""
    dur = 2.8
    t = tl(dur)
    f = rng.uniform(39, 44)
    x = np.sin(TAU * f * t) + 0.8 * np.sin(TAU * (f + 2.2) * t) + 0.45 * np.sin(TAU * 2 * f * t) + 0.25 * np.sin(TAU * 3.02 * f * t)
    air = band_noise(dur, rng, [(0, 180)], 0.8) * (1 + 0.5 * drift(len(t), 1.5, rng))
    whine = np.sin(TAU * rng.uniform(2300, 2600) * t) * (0.5 + 0.5 * np.sin(TAU * 3.3 * t))
    x = norm(x) + 0.35 * norm(air) + 0.03 * whine
    x = x * env(dur, [(0, 0), (0.9, 1), (1.8, 1), (dur, 0)], 1.2)
    x = reverb(x, 1.5, 0.2, rng, bright=0.1)
    return finish(x, -15, fade_out=0.4)


def t_shikai(rng, i):
    """Shikai release: a reverse-swelling rush and rising tone that blooms into a chime."""
    dur = 2.0
    t = tl(dur)
    tb = 1.45
    swell = band_noise(dur, rng, [(0, 500), (tb, 5500), (dur, 3000)], 0.8) * env(dur, [(0, 0), (tb, 1), (tb + 0.15, 0.2), (dur, 0)], 2.5)
    tone, _ = voice(dur, [(0, 220), (tb, 660), (dur, 660)], None, rng, tilt=1.5, fmax=6000, vib_depth=0.006)
    tone = tone * env(dur, [(0, 0), (tb, 1), (tb + 0.1, 0), (dur, 0)], 2.0)
    ratios = np.array([1, 2.0, 2.76, 4.07, 5.4])
    chime = modal(dur, 880 * rng.uniform(0.95, 1.06) * ratios, [0.6, 0.45, 0.35, 0.25, 0.18], [1, 0.5, 0.4, 0.25, 0.15], rng, tb)
    x = norm(swell) + 0.3 * norm(tone) + 0.6 * norm(chime)
    x = reverb(x, 1.6, 0.35, rng, bright=0.6)
    return finish(x, -15, fade_out=0.3)


def t_bankai(rng, i):
    """Bankai release: a short in-drawn swell, a detonation, a wall of wind and a low drone left hanging."""
    dur = 3.2
    t = tl(dur)
    td = 0.45
    pre = band_noise(dur, rng, [(0, 300), (td, 3000)], 0.9) * env(dur, [(0, 0), (td, 1), (td + 0.02, 0), (dur, 0)], 3)
    boom = at(impact(dur - td, rng, 80, 0.7, 2500, 600, 0.9), td, len(t))
    wind = band_noise(dur, rng, [(0, 400), (dur, 300)], 1.5) * (1 + 0.5 * drift(len(t), 6, rng)) * env(dur, [(0, 0), (td, 0), (td + 0.1, 1), (dur, 0)], 1.5)
    drone = (np.sin(TAU * 41 * t) + 0.7 * np.sin(TAU * 43.1 * t)) * env(dur, [(0, 0), (td, 0), (td + 0.5, 1), (dur, 0)])
    x = 0.5 * norm(pre) + norm(boom) + 0.5 * norm(wind) + 0.35 * drone
    x = reverb(x, 3.0, 0.4, rng)
    return finish(x, -12, fade_out=0.5)


# ====================================================================== the table
# (group/name, variants, builder, one-line description for the audition README)
SOUNDS = [
    ("hollow/wail", 4, hollow_wail, "Ordinary Hollow call: sliding 'oo-AAH-oo' howl, octave-down double, bone-mask cavity, echo tail"),
    ("hollow/hurt", 4, hollow_hurt, "Ordinary Hollow hurt: short torn shriek through the mask"),
    ("hollow/death", 3, hollow_death, "Ordinary Hollow death: long falling cry that stutters apart into hiss and crackle"),
    ("hollow/roar", 3, hollow_roar, "Hollow roar (Adjuchas roar, charge): lower torn 'AAAH', period-doubled"),
    ("hollow/bite", 3, hollow_bite, "Hollow bite: bone jaws clacking shut with a crunch"),
    ("hollow/shriek", 3, shrieker_shriek, "Shrieker: piercing ring-modulated 'ee' screech with a fast trill"),
    ("menos/moan", 4, menos_moan, "Menos Grande call: five-throat low fog-horn drone through a pipe, huge open-air tail"),
    ("menos/hurt", 3, menos_hurt, "Menos hurt: short heavy torn bellow"),
    ("menos/death", 3, menos_death, "Menos death: moan sinking for seconds, breaking up into ground rumble"),
    ("menos/roar", 3, menos_roar, "Menos roar: the drone forced open into an enormous 'AAAH'"),
    ("menos/step", 3, menos_step, "Menos footfall: deep falling thump, crunch and rolling tail"),
    ("menos/sand", 3, sand_rumble, "Moving sand: low grinding rumble with gritty hiss"),
    ("menos/kototsu_roar", 2, kototsu_roar, "Kototsu roar: low engine-like bellow with a ringing metal comb"),
    ("adjuchas/growl", 4, adjuchas_growl, "Adjuchas: 1-2 chest growls, 3-4 open snarls through teeth"),
    ("vasto/breath", 3, vasto_breath, "Vasto Lorde idle: slow thin cold breath, faint high shimmer"),
    ("vasto/hurt", 3, vasto_hurt, "Vasto Lorde hurt: clipped nearly-human grunt"),
    ("vasto/death", 2, vasto_death, "Vasto Lorde death: quiet falling 'aah' into breath, cold glass scattering"),
    ("vasto/roar", 2, vasto_roar, "Vasto Lorde roar: controlled human shout, sub-bass swell, cold shimmer"),
    ("technique/slash", 3, t_slash, "Sword arc: fast rising air cut with a faint steel ring"),
    ("technique/getsuga_launch", 2, t_getsuga_launch, "Getsuga launch: energy buzz surge and rising crescent of wind"),
    ("technique/getsuga_impact", 2, t_getsuga_impact, "Getsuga impact: heavy boom, burst and debris"),
    ("technique/ice_crack", 3, t_ice_crack, "Ice cracking: accelerating glassy splits"),
    ("technique/ice_freeze", 2, t_ice_freeze, "Freezing over: rising crystalline shimmer, crackle, settling clink"),
    ("technique/ice_shatter", 3, t_ice_shatter, "Ice shattering: bright burst and a spray of ringing shards"),
    ("technique/flame_roar", 2, t_flame_roar, "Fire roar: turbulent low rush, bright licks, popping embers"),
    ("technique/flame_whoosh", 3, t_flame_whoosh, "Flame whoosh: short swelling gout of fire"),
    ("technique/petal_swarm", 2, t_petal_swarm, "Petal swarm: thousands of tiny blades, dense metallic tick cloud over a hiss"),
    ("technique/chain_lash", 3, t_chain_lash, "Whip-chain lash: accelerating swish, crack, jangling links"),
    ("technique/lance_extend", 2, t_lance_extend, "Thrust / lance: fast rising swish into a bright metal 'shing'"),
    ("technique/sting_hit", 3, t_sting_hit, "Sting hit: needle prick, thin bright ring, brief wasp buzz"),
    ("technique/homonka_toll", 2, t_homonka_toll, "Homonka: one dark ominous bell toll with a buzzing undertone"),
    ("technique/missile_launch", 2, t_missile_launch, "Missile launch: ignition pop, rocket rush, rising whistle"),
    ("technique/missile_blast", 2, t_missile_blast, "Missile blast: bright explosion with long debris crackle"),
    ("technique/cero_charge", 2, t_cero_charge, "Cero charge: climbing three-voice buzz chord, tremolo speeding up"),
    ("technique/cero_fire", 3, t_cero_fire, "Cero fire: hard blast, torn falling beam-roar, high whine"),
    ("technique/cero_impact", 2, t_cero_impact, "Cero impact: explosion with a ringing energy hum tail"),
    ("technique/shunpo", 4, t_shunpo, "Shunpo / Sonido: split-second air 'fwip' and foot tap"),
    ("technique/pressure_heartbeat", 2, t_heartbeat, "Pressure heartbeat: deep felt 'lub-dub'"),
    ("technique/pressure_drone", 2, t_pressure_drone, "Pressure drone: beating sub-bass swell, faint high ring"),
    ("technique/shikai", 2, t_shikai, "Shikai release: reverse swell and rising tone blooming into a chime"),
    ("technique/bankai", 2, t_bankai, "Bankai release: swell, detonation, wall of wind, hanging low drone"),
]


def main(argv) -> int:
    flt = argv[1] if len(argv) > 1 else ""
    AUDITION.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, count, fn, _ in SOUNDS:
        if flt and flt not in name:
            continue
        for i in range(count):
            fname = f"{name}{i + 1}"
            rng = np.random.default_rng(zlib.crc32(fname.encode()))
            x = fn(rng, i)
            out = OUT / f"{fname}.ogg"
            out.parent.mkdir(parents=True, exist_ok=True)
            sf.write(out, x.astype(np.float32), SR, format="OGG", subtype="VORBIS")
            total += out.stat().st_size
            print(f"{fname:34s} {len(x) / SR:5.2f}s peak {np.max(np.abs(x)):.2f}  {out.stat().st_size // 1024:4d} KB")
            if i == 0:
                shutil.copyfile(out, AUDITION / f"{name.replace('/', '.')}.ogg")
    print(f"total {total / 1024 / 1024:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
