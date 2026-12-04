"""The VFX lane's own sounds for the big moments (client/vfx/VfxMoment), made from maths with the shared building
blocks of tools/sounds/synth_sounds.py: nothing downloaded, recorded or sampled (CLAUDE.md rule 5).

    technique.moment_rise  the wind-up: a reverse swell and a rising tone that end hard, cued so the end lands on the hit
    technique.moment_hit   the hit: a deep falling boom, a hard air crack and a pressure "whomp", a long open tail
    technique.sonido       Sonido: a dry crack of split air and a short low thud; no whoosh (Shunpo has the whoosh)
    technique.hierro       Hierro: a dull, damped clang of iron skin (played high and short for a blocked blow)
    technique.devour       a Hollow eating: a short crunch of bone and a low swallow; dry, no wet sounds

Run from anywhere:  python ModSource/tools/vfx/synth_moments.py
Then:               python ModSource/tools/sounds/build_sounds.py   (merges tools/sounds/fragments/vfx.json)
                    python ModSource/tools/build_lang.py             (the subtitles are in tools/lang/vfx.json)

The rise must stay MOMENT_RISE_TICKS long (VfxTune, 24 ticks = 1.2 s at pitch 1): this script prints its length.
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sounds"))
from synth_sounds import (SR, TAU, OUT, band_noise, bp, click_kernel, drift, env, expdecay, finish, hp, lp, modal, norm,  # noqa: E402
                          reverb, scatter, thump, tl)

FRAGMENT = HERE.parent / "sounds" / "fragments" / "vfx.json"
RISE_SECONDS = 1.2


def moment_rise(rng, i):
    """A reverse swell: air rushing in toward the hit, a tone climbing an octave and a half, a sub swelling under it.
    It ends at full strength with a 10 ms cut, so the hit takes over without a gap."""
    dur = RISE_SECONDS
    t = tl(dur)
    rush = band_noise(dur, rng, [(0, 350), (dur * 0.7, 2200), (dur, 7000)], 0.7) * env(dur, [(0, 0.02), (dur, 1)], 3.0)
    f0 = 98 * rng.uniform(0.97, 1.03)
    f = f0 * 2 ** (2.5 * (t / dur) ** 1.6)                      # glissando, faster at the end
    ph = TAU * np.cumsum(f) / SR
    tone = (np.sin(ph) + 0.5 * np.sin(2 * ph + 0.3) + 0.25 * np.sin(3 * ph + 1.1)) * env(dur, [(0, 0.03), (dur, 1)], 2.2)
    trem = 1 + 0.35 * np.sin(TAU * np.cumsum(4 + 18 * (t / dur) ** 2) / SR)   # a flutter that speeds up
    sub = np.sin(TAU * 38 * t) * env(dur, [(0, 0), (dur, 1)], 1.5)
    x = 0.9 * norm(rush) + 0.45 * norm(tone * trem) + 0.5 * sub
    x = reverb(x, 0.8, 0.18, rng, bright=0.5)[:len(t)]
    # keep the full length (the swell starts very quiet): no silence trim, a hard 10 ms end
    return finish(x, -15, fade_in=0.05, fade_out=0.01, trim_db=-90)


def moment_hit(rng, i):
    """The hit of a big moment: a sub boom falling from 90 to 28 Hz, a hard crack of air, a low pressure 'whomp'
    and a wide tail of wind that rolls away."""
    dur = 2.6
    t = tl(dur)
    boom = thump(dur, 90 * rng.uniform(0.95, 1.05), 28, 0.9, 0.08)
    crack = hp(rng.standard_normal(len(t)), 1800) * expdecay(dur, 0.018)
    whomp = lp(rng.standard_normal(len(t)), 220) * expdecay(dur, 0.22) * np.minimum(1, t / 0.006)
    wind = band_noise(dur, rng, [(0, 900), (dur, 250)], 1.2) * (1 + 0.4 * drift(len(t), 5, rng)) \
        * env(dur, [(0, 0), (0.05, 1), (dur, 0)], 1.8)
    x = norm(boom) + 0.55 * norm(crack) + 0.7 * norm(whomp) + 0.35 * norm(wind)
    x = reverb(x, 2.6, 0.35, rng, bright=0.25)
    return finish(x, -11, fade_out=0.5)


def sonido(rng, i):
    """Sonido: the air is cut, not pushed. A hard crack (a few milliseconds of bright noise, then a second smaller
    one), a short low thud under it, and a very small dry room; nothing swells, nothing trails."""
    dur = 0.5
    t = tl(dur)
    crack = hp(rng.standard_normal(len(t)), 2500) * expdecay(dur, 0.006) * np.minimum(1, t / 0.0005)
    snap = hp(rng.standard_normal(len(t)), 3500) * expdecay(dur, 0.004, 0.035 + 0.01 * i)
    thud = thump(dur, 120 * rng.uniform(0.95, 1.05), 45, 0.09, 0.02)
    x = norm(crack) + 0.45 * norm(snap) + 0.7 * norm(thud)
    x = reverb(x, 0.25, 0.12, rng, bright=0.6)[:len(t)]
    return finish(x, -13, fade_out=0.05)


def hierro(rng, i):
    """Hierro: struck iron that is part of a body: low inharmonic partials damped fast, a thud of flesh under it,
    no ring left hanging."""
    dur = 0.8
    t = tl(dur)
    f0 = 180 * rng.uniform(0.96, 1.04)
    ratios = [1.0, 2.32, 3.86, 5.41, 7.2]
    clang = modal(dur, [f0 * r for r in ratios], [0.22, 0.14, 0.09, 0.06, 0.04], [1.0, 0.6, 0.45, 0.3, 0.2], rng)
    hit = bp(rng.standard_normal(len(t)), 800, 4000) * expdecay(dur, 0.01)
    thud = thump(dur, 90, 50, 0.08, 0.03)
    x = norm(clang) + 0.35 * norm(hit) + 0.6 * norm(thud)
    x = lp(x, 5000)
    x = reverb(x, 0.35, 0.15, rng, bright=0.4)[:len(t)]
    return finish(x, -14, fade_out=0.12)


def devour(rng, i):
    """A Hollow eating a soul: a quick crunch of bone (a burst of hard clicks), then a low closed swallow."""
    dur = 0.7
    t = tl(dur)
    kernels = [click_kernel(rng, 600, 5000, 0.006), click_kernel(rng, 1500, 9000, 0.003),
               click_kernel(rng, 300, 2500, 0.01)]
    crunch = scatter(dur, rng, [(0, 0), (0.01, 900), (0.16, 600), (0.24, 0), (dur, 0)], kernels)
    gulp = thump(dur, 160, 70, 0.12, 0.06, t0=0.28) + 0.5 * thump(dur, 110, 60, 0.1, 0.05, t0=0.3)
    breath = band_noise(dur, rng, [(0, 400), (dur, 250)], 1.0) * env(dur, [(0, 0), (0.28, 0), (0.33, 1), (dur, 0)], 2)
    x = norm(crunch) + 0.8 * norm(gulp) + 0.15 * norm(breath)
    x = reverb(x, 0.3, 0.12, rng, bright=0.3)[:len(t)]
    return finish(x, -14, fade_out=0.1)


SOUNDS = [
    ("technique/moment_rise", 2, moment_rise, "Rising tone of a big moment's wind-up"),
    ("technique/moment_hit", 2, moment_hit, "Boom of a big moment's hit"),
    # the Hollow path (Design/VFX.md "Hollow path", Sounds)
    ("technique/sonido", 3, sonido, "Air cracks"),
    ("technique/hierro", 2, hierro, "Iron skin rings"),
    ("technique/devour", 2, devour, "Hollow devours"),
]
SUBTITLES = {"technique.moment_rise": "Spiritual pressure rises", "technique.moment_hit": "Spiritual pressure bursts",
             "technique.sonido": "Air cracks", "technique.hierro": "Iron skin rings", "technique.devour": "Hollow devours"}


def main() -> int:
    fragment = {}
    for name, count, fn, _ in SOUNDS:
        entries = []
        for i in range(count):
            fname = f"{name}{i + 1}"
            rng = np.random.default_rng(zlib.crc32(fname.encode()))
            x = fn(rng, i)
            out = OUT / f"{fname}.ogg"
            out.parent.mkdir(parents=True, exist_ok=True)
            sf.write(out, x.astype(np.float32), SR, format="OGG", subtype="VORBIS")
            print(f"{fname:30s} {len(x) / SR:5.2f}s ({len(x) / SR * 20:4.1f} ticks) peak {np.max(np.abs(x)):.2f}")
            entries.append({"name": f"bleachmod:{fname}"})
        event = name.replace("/", ".")
        fragment[event] = {"subtitle": "subtitles.bleachmod." + event, "sounds": entries}
    FRAGMENT.parent.mkdir(parents=True, exist_ok=True)
    FRAGMENT.write_text(json.dumps(fragment, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {FRAGMENT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
