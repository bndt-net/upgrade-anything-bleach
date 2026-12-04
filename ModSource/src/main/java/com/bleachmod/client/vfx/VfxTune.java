package com.bleachmod.client.vfx;

/**
 * The VFX lane's shared numbers: palette, budgets, distances, easings, camera caps, spirit colours and the swing
 * ribbon. Per-effect timings, counts and sizes are data in {@code tools/vfx/vfx_defs.py} (generated into
 * {@link VfxGraphData}); that generator reads this palette and these budgets, so the two never disagree. Times are in
 * client ticks (20 per second), sizes in blocks (a particle's quad is 2 x size wide).
 */
public final class VfxTune {
    // ------------------------------------------------------------------------------------------------ palette
    // Soul Reaper Reiatsu, Shikai: pale blue to white.
    public static final int SHIKAI_PALE = 0xBFE9FF;
    public static final int SHIKAI_BLUE = 0x6FC8FF;
    public static final int WHITE = 0xFFFFFF;
    // Bankai: black with crimson edge.
    public static final int BANKAI_BLACK = 0x0A0A0E;
    public static final int BANKAI_CRIMSON = 0xC8102E;
    // Hollow power, mask: bone white with red and a sickly yellow eye-glow.
    public static final int HOLLOW_BONE = 0xEDE6D6;
    public static final int HOLLOW_RED = 0xB0181E;
    public static final int HOLLOW_EYE = 0xE3DC3C;
    // Cero.
    public static final int CERO_RED = 0xE0162B;
    public static final int CERO_GREEN = 0x3CFF6A;
    public static final int CERO_BLACK = 0x14080F;
    // Purification, Konso, Soul Society: warm white-gold.
    public static final int PURIFY_WHITE = 0xFFF6E0;
    public static final int PURIFY_GOLD = 0xFFD98A;
    // Garganta, Hueco Mundo: black with teal-purple.
    public static final int GARGANTA_BLACK = 0x050308;
    public static final int GARGANTA_TEAL = 0x2FD6C8;
    public static final int GARGANTA_PURPLE = 0x7A3BD1;
    // Neutral materials (not "meaning" colours: dust, smoke, scorch).
    public static final int DUST = 0xB8AE9F;
    public static final int SMOKE = 0x3A3634;
    public static final int SCORCH = 0x17130F;
    public static final int DEBRIS = 0x4A4440;
    /** Black energy is drawn with this glowing edge (Bankai, Cero Oscuras). */
    public static final int DARK_EDGE = 0xC8102E;
    // Zanpakuto spirits (pass 2). Ice: Hyorinmaru, Sode no Shirayuki.
    public static final int ICE_WHITE = 0xF2FBFF;
    public static final int ICE_CYAN = 0x8FE3FF;
    public static final int ICE_DEEP = 0x2E7FC4;
    // Senbonzakura.
    public static final int SAKURA_PINK = 0xFFA6C9;
    public static final int SAKURA_DEEP = 0xC93A6E;
    // Fire: Ryujin Jakka.
    public static final int FIRE_WHITE = 0xFFF2C0;
    public static final int FIRE_ORANGE = 0xFF7A1A;
    public static final int FIRE_RED = 0xC8240E;
    public static final int FIRE_DARK = 0x2A0A04;
    // Zabimaru, Hikotsu Taiho.
    public static final int ZABIMARU_RED = 0xC8463A;
    public static final int HIKOTSU_RED = 0xE0201A;
    // Shinso.
    public static final int SHINSO_WHITE = 0xE8E8F0;
    // Benihime.
    public static final int BENI_CRIMSON = 0xD0103A;
    public static final int BENI_MIST = 0x8A0A24;
    public static final int HEAL_GOLD = 0xFFE7A0;
    // Suzumebachi.
    public static final int SUZU_GOLD = 0xFFD23A;
    public static final int SUZU_DARK = 0x1C1608;
    // Quincy: blue-white Reishi; Blut Vene veins.
    public static final int QUINCY_BLUE = 0x8FD0FF;
    public static final int QUINCY_WHITE = 0xEAF7FF;
    public static final int BLUT_BLUE = 0x3D66FF;
    // Fullbring: green flash, bone-white clad.
    public static final int FULLBRING_GREEN = 0x5CFF8A;
    public static final int FULLBRING_DARK = 0x0B1A0F;
    // Dangai: the Restrictive Current, the Kototsu.
    public static final int KORYU_PURPLE = 0x6A2FB0;
    public static final int KORYU_DARK = 0x150820;
    public static final int KOTOTSU_LIGHT = 0xF0E8FF;
    // Royal Palace: steam of the hot spring.
    public static final int STEAM = 0xE4EEF2;
    // Pass 3. Daiguren Hyorinmaru's ice flowers: purple diamond petals.
    public static final int ICE_LOTUS = 0xA07CE8;
    // Shunko: white lightning and wind, a cold blue edge.
    public static final int SHUNKO_WHITE = 0xF4F7FF;
    public static final int SHUNKO_BLUE = 0xA6C2FF;
    // Sekkiseki: dull grey-violet, Reiatsu going dead (no glow colour; never white-hot).
    public static final int SEKKI_GREY = 0x7E7888;
    public static final int SEKKI_VIOLET = 0x67548C;
    /** Screen: the pressure vignette colour. */
    public static final int PRESSURE_VIGNETTE = 0x0A0206;
    /**
     * Screen (pass 4): the only thing allowed over the middle of the view is the pulse, this faint and this short
     * (2 ticks = a tenth of a second). Everything else lives in the outer fifth of the screen; see {@link VfxScreen}.
     */
    public static final float PULSE_MAX_ALPHA = 0.22f;
    public static final int PULSE_TICKS = 2;
    /** Strength multiplier of screen treatments at the "subtle" setting (screenEffects = 1). */
    public static final float SCREEN_SUBTLE = 0.5f;
    /** Big-moment pass: the scene may darken by at most this much, and only toward the screen edges. */
    public static final float BIG_DIM_MAX = 0.45f;
    // Pass 4 palette. Zangetsu's wrapping cloth; Tensa Zangetsu's compressed black with its red edge.
    public static final int CLOTH_WHITE = 0xF4F1E6;
    public static final int TENSA_RED = 0xE01230;
    // Senbonzakura: the pale heart of a petal and the steel of the blades.
    public static final int SAKURA_PALE = 0xFFE3EE;
    public static final int BLADE_STEEL = 0xDDE6F2;
    // Zabimaru's bone and Hihio Zabimaru's mane.
    public static final int BONE_WHITE = 0xF1EBDD;
    public static final int MANE_RED = 0x9E1B22;
    // Zanka no Tachi: scorched black and the heat line.
    public static final int ZANKA_CHAR = 0x1A0E08;
    public static final int ZANKA_GLOW = 0xFFB060;
    // Hyorinmaru's water before it freezes.
    public static final int WATER_BLUE = 0x4FA8E8;
    // Kamishini no Yari: the poison's violet tinge on the white blade.
    public static final int SHINSO_VIOLET = 0xB9A8FF;
    // Acid spit / leech bomb trails (creature attacks; not in the spec's table, kept quiet).
    public static final int ACID = 0x8BD13A;
    public static final int LEECH = 0x6E1030;

    // ------------------------------------------------------------------------------------------------ budget
    /** Max particles one effect instance may spawn, by size class (Design/VFX.md budget table). */
    public static final int BUDGET_SMALL = 20;
    public static final int BUDGET_MEDIUM = 80;
    public static final int BUDGET_LARGE = 200;
    /** Bankai and the other once-a-fight releases (pass 4): still far under the global cap with several at once. */
    public static final int BUDGET_HUGE = 320;
    /** Hard cap on live VFX-lane particles of all effects together (odd number: ParticleLimit is keyed by value). */
    public static final int GLOBAL_PARTICLE_CAP = 2399;
    /** Hard cap on simultaneously running effect timelines; the oldest is dropped. */
    public static final int MAX_INSTANCES = 96;

    // ------------------------------------------------------------------------------------------------ distance
    /** Beyond this the effect is skipped entirely. */
    public static final double CULL_DISTANCE = 48;
    /** Beyond this only primary layers play. */
    public static final double SECONDARY_DISTANCE = 24;

    // Density by the game's particle setting (All / Decreased / Minimal). Minimal also drops secondary layers.
    public static final float DENSITY_ALL = 1f;
    public static final float DENSITY_DECREASED = 0.6f;
    public static final float DENSITY_MINIMAL = 0.35f;

    // ------------------------------------------------------------------------------------------------ easing
    public static final int LINEAR = 0;
    public static final int OUT_CUBIC = 1;
    public static final int IN_CUBIC = 2;
    public static final int SMOOTH = 3;
    public static final int OUT_BACK = 4;
    public static final int OUT_QUART = 5;

    /** The shared easing curves. {@code t} in 0..1. */
    public static float ease(int type, float t) {
        t = t < 0f ? 0f : t > 1f ? 1f : t;
        switch (type) {
            case OUT_CUBIC: {
                float u = 1f - t;
                return 1f - u * u * u;
            }
            case IN_CUBIC:
                return t * t * t;
            case SMOOTH:
                return t * t * (3f - 2f * t);
            case OUT_BACK: {
                float c1 = 1.70158f;
                float c3 = c1 + 1f;
                float u = t - 1f;
                return 1f + c3 * u * u * u + c1 * u * u;
            }
            case OUT_QUART: {
                float u = 1f - t;
                return 1f - u * u * u * u;
            }
            default:
                return t;
        }
    }

    // ------------------------------------------------------------------------------------------------ camera
    /** Total shake never exceeds this many degrees, however many effects stack. */
    public static final float SHAKE_MAX = 3f;
    public static final float FOV_GETSUGA = 0.05f;
    public static final int FOV_GETSUGA_TICKS = 9;
    public static final float FOV_MAX = 0.15f;

    // ------------------------------------------------------------------------------------------------ watcher
    /** Density multiplier between SECONDARY_DISTANCE and CULL_DISTANCE. */
    public static final float AURA_FAR_DENSITY = 0.35f;
    /** Ticks a player must have been in view before form changes fire effects (login / first sight are silent). */
    public static final int WATCH_GRACE_TICKS = 40;

    // ------------------------------------------------------------------------------------------------ others
    /** Previews and server calls of continuous effects (aura, rift drift) run this long. */
    public static final int CONTINUOUS_PREVIEW_LENGTH = 40;

    // ---- spirit colours: the tint of auras, swing ribbons and release effects, keyed by the sword's
    // bleachmod:spirit component (copied from the combat lane's ZanpakutoSpirit table; the VFX lane reads the id only).
    /** Colour of a Zanpakuto spirit id, or -1 when unknown. */
    public static int spiritColor(String spirit) {
        if (spirit == null) {
            return -1;
        }
        return switch (spirit) {
            case "zangetsu" -> 0x9FE6FF;
            case "hyorinmaru" -> 0x7FD8FF;
            case "sode_no_shirayuki" -> 0xF2FBFF;
            case "senbonzakura" -> 0xFFA6C9;
            case "zabimaru" -> 0xC8463A;
            case "ryujin_jakka" -> 0xFF7A1A;
            case "shinso" -> 0xE8E8F0;
            case "benihime" -> 0xD0103A;
            case "suzumebachi" -> 0xFFD23A;
            default -> -1;
        };
    }

    private static final String[] SPIRITS = {"zangetsu", "hyorinmaru", "sode_no_shirayuki", "senbonzakura", "zabimaru", "ryujin_jakka",
            "shinso", "benihime", "suzumebachi"};

    /** The spirit whose colour is exactly {@code color}, or null. */
    public static String spiritOfColor(int color) {
        if (color < 0) {
            return null;
        }
        for (String s : SPIRITS) {
            if (spiritColor(s) == (color & 0xFFFFFF)) {
                return s;
            }
        }
        return null;
    }

    // ---- swing ribbon (Shikai / Bankai): the blade tip traced in front of the body
    /** Distance from the chest to the blade tip. */
    public static final float SWING_REACH = 1.45f;
    /** Tilt of the swing plane from horizontal, degrees (right-high to left-low). */
    public static final float SWING_TILT = 35f;
    public static final float SWING_WIDTH = 0.16f;
    /** Ticks each sampled point lives: the trail length. */
    public static final float SWING_POINT_LIFE = 5f;
    public static final float SWING_ALPHA = 0.9f;
    /** Watched players farther than this get no swing ribbon. */
    public static final double SWING_DISTANCE = 32;

    private VfxTune() {
    }
}
