"""Measures the mod's own sound files so they can be checked without ears.

Run:  python ModSource/tools/sounds/measure_sounds.py [name-filter] [--envelope]

Per file: channels / rate check, duration, peak dBFS, active RMS dB, spectral centroid, pitch (autocorrelation,
10th / 50th / 90th percentile of voiced frames), and a coarse spectrogram: share of energy per band and the centroid in
each third of the file. Then one summary line per sound. If the vanilla asset index is in the Gradle cache, the ghast
and ravager files are measured too (read locally for comparison only; nothing is copied).
--envelope prints the smoothed spectral peaks of each Hollow wail's middle, to compare with the intended formants.
"""
import glob
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent.parent / "src" / "main" / "resources" / "assets" / "bleachmod" / "sounds"
BANDS = [(20, 150), (150, 500), (500, 1500), (1500, 4000), (4000, 20000)]


def pitch(x, sr):
    fr = 2048
    res = []
    for s in range(0, len(x) - fr, fr // 2):
        w = x[s:s + fr] * np.hanning(fr)
        if np.sqrt(np.mean(w ** 2)) < 0.01:
            continue
        ac = np.fft.irfft(np.abs(np.fft.rfft(w, 2 * fr)) ** 2)[:fr]
        neg = np.where(ac[:int(sr / 30)] < 0)[0]
        if len(neg) == 0:
            continue
        lo, hi = max(neg[0], int(sr / 1500)), int(sr / 30)
        if lo >= hi:
            continue
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] > 0.35 * ac[0]:
            res.append(sr / k)
    return np.percentile(res, [10, 50, 90]) if len(res) >= 3 else None


def centroid(x, sr):
    S = np.abs(np.fft.rfft(x))
    f = np.fft.rfftfreq(len(x), 1 / sr)
    return float((S * f).sum() / max(S.sum(), 1e-12))


def measure(x, sr):
    a = np.abs(x)
    frame = sr // 100
    n = len(x) // frame
    e = np.sqrt(np.mean(x[:n * frame].reshape(n, frame) ** 2, axis=1) + 1e-20)
    act = e[e > e.max() * 0.1]
    S = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / sr)
    bands = [S[(f >= lo) & (f < hi)].sum() / S.sum() for lo, hi in BANDS]
    thirds = [int(centroid(p, sr)) for p in np.array_split(x, 3)]
    return dict(dur=len(x) / sr, peak=20 * np.log10(a.max()), rms=20 * np.log10(np.sqrt(np.mean(act ** 2))),
                cent=centroid(x, sr), f0=pitch(x, sr), bands=bands, thirds=thirds)


def fmt(name, m):
    f0 = "   -   " if m["f0"] is None else "%4d/%4d/%4d" % tuple(m["f0"])
    b = " ".join("%3d" % round(100 * v) for v in m["bands"])
    return (f"{name:32s} {m['dur']:5.2f}s pk{m['peak']:6.1f} rms{m['rms']:6.1f} cent{int(m['cent']):6d} "
            f"f0 {f0:>14s} bands% [{b}] thirds {m['thirds']}")


def vanilla():
    root = Path.home() / ".gradle" / "caches" / "neoformruntime" / "assets"
    idx = sorted(glob.glob(str(root / "indexes" / "*.json")), key=os.path.getmtime)
    if not idx:
        return
    obj = json.loads(Path(idx[-1]).read_text(encoding="utf-8"))["objects"]
    print("\nvanilla, for comparison (as played: pitch factor applied to f0 / centroid):")
    for k, p in [("mob/ghast/moan1", 0.7), ("mob/ghast/moan5", 0.7), ("mob/ghast/scream2", 0.75),
                 ("mob/ravager/roar1", 0.85), ("mob/warden/roar1", 1.0)]:
        h = obj.get(f"minecraft/sounds/{k}.ogg")
        if not h:
            continue
        x, sr = sf.read(root / "objects" / h["hash"][:2] / h["hash"])
        if x.ndim > 1:
            x = x.mean(1)
        m = measure(x, sr)
        m["cent"] *= p
        m["dur"] /= p
        if m["f0"] is not None:
            m["f0"] = m["f0"] * p
        print(fmt(f"{k} @{p}", m))


def envelope(x, sr):
    """Peaks of the smoothed long-term spectrum of the middle half (formant positions)."""
    mid = x[len(x) // 4: 3 * len(x) // 4]
    f, P = signal.welch(mid, sr, nperseg=4096)
    sm = np.convolve(10 * np.log10(P + 1e-20), np.ones(25) / 25, mode="same")
    pk, _ = signal.find_peaks(sm, prominence=2)
    return [(int(f[i]), round(sm[i] - sm.max(), 1)) for i in pk if 150 < f[i] < 5000]


def main(argv):
    flt = next((a for a in argv[1:] if not a.startswith("--")), "")
    groups = defaultdict(list)
    bad = []
    for p in sorted(ROOT.rglob("*.ogg")):
        name = p.relative_to(ROOT).as_posix()[:-4]
        if flt and flt not in name:
            continue
        info = sf.info(p)
        if info.channels != 1 or info.samplerate != 44100 or info.subtype != "VORBIS":
            bad.append(f"{name}: {info.channels} ch, {info.samplerate} Hz, {info.subtype}")
        x, sr = sf.read(p)
        m = measure(x, sr)
        groups[name.rstrip("0123456789")].append(m)
        print(fmt(name, m))
        if "--envelope" in argv and "wail" in name:
            print("   spectral peaks (Hz, dB rel. max):", envelope(x, sr))
    print("\nper sound (mean over variants): duration, centroid, median f0, low<500Hz share, high>4k share")
    for g, ms in groups.items():
        f0s = [m["f0"][1] for m in ms if m["f0"] is not None]
        print(f"{g:32s} {np.mean([m['dur'] for m in ms]):5.2f}s cent{int(np.mean([m['cent'] for m in ms])):6d} "
              f"f0 {int(np.median(f0s)) if f0s else '-':>5} low {np.mean([m['bands'][0] + m['bands'][1] for m in ms]) * 100:4.0f}% "
              f"high {np.mean([m['bands'][4] for m in ms]) * 100:4.0f}%")
    total = sum(p.stat().st_size for p in ROOT.rglob("*.ogg"))
    print(f"\n{sum(1 for _ in ROOT.rglob('*.ogg'))} files, {total / 1024 / 1024:.2f} MB")
    if bad:
        print("NOT mono 44.1 kHz Vorbis:\n  " + "\n  ".join(bad))
    vanilla()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
