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
    /** Pass 12, Acid Spit: the sickly yellow of its glossy crown and the deep bile green of its eaten stain. */
    public static final int ACID_YELLOW = 0xD8E04A;
    public static final int ACID_DEEP = 0x2E4A10;
    public static final int LEECH = 0x6E1030;
    // The Hollow path (Design/VFX.md "Hollow path"): the rusted Chain of Fate of the Encroachment, Hierro's steel sheen.
    public static final int CHAIN_RUST = 0x7C6A5E;
    public static final int HIERRO_STEEL = 0xC9D2DA;
    // Kido (pass 5): Hado white, Shakkaho red, Sokatsui blue fire, Bakudo gold (the combat lane's Arts colours).
    public static final int KIDO_WHITE = 0xE8F4FF;
    public static final int KIDO_RED = 0xFF3A1E;
    public static final int SOKATSUI_BLUE = 0x3C7DFF;
    public static final int BAKUDO_GOLD = 0xFFE27A;
    /** Gran Rey Cero's mottling: near-black blue swirls in the crimson body. */
    public static final int GRAN_REY_SWIRL = 0x10162E;
    /** Pass 6 screen passes (big_moment.fsh flags 16 and 32): how long a release's pressure ripple and an impact's slot last. */
    public static final float RIPPLE_SECONDS = 0.9f;
    public static final float INVERT_SECONDS = 0.15f;
    /** Pass 9: a Cero impact at this scale or larger is a tier-A strike (a Gillian's; the stage-4 Hollow's 1.95). */
    public static final float BIG_CERO_SCALE = 1.9f;
    /** Pass 9: attack lights (VfxLight) under reduced motion are this bright. */
    public static final float LIGHT_REDUCED = 0.55f;
    /** Pass 9: an attack light's radius grows with the effect's scale, but never past this many times its own. */
    public static final float LIGHT_SCALE_MAX = 2.5f;
    /**
     * Cero pass (big_moment.fsh shapes 14 beam and 15 vortex, which ride their effect every frame): a beam is never longer
     * than this (blocks; past it the tail follows the head); a charge vortex in the shooter's own first-person view is this
     * much of its size; a riding shape fades out over this many ticks when its effect ends (a charge cancelled; a vortex
     * that fires snaps shut in the same time); and a riding shape that is not "grand" (a plain Cero, a mob's) only takes a
     * slot while at least this many are free, so mob Ceros never crowd out the Bankai bursts.
     */
    public static final float CERO_BEAM_MAX = 48f;
    public static final float CHARGE_VORTEX_FP = 0.45f;
    public static final int BIG_RIDE_FADE_TICKS = 5;
    public static final int BIG_MINOR_FREE = 2;
    /** Held charges (Vfx.chargeHold): the wind-up loops over its last this many graph ticks while it is held at full. */
    public static final int CHARGE_HOLD_WINDOW = 4;
    /** ... and is dropped when no end message came this many ticks after it reached full. */
    public static final int CHARGE_HOLD_LIMIT = 200;
    // Kido Shakkaho (pass 6): the red ball's palette.
    public static final int SHAKKAHO_RED = 0xFF3A1E;
    /** Zanjutsu steel (pass 6): the sealed blade's grey, matching the combat lane's ZANJUTSU_STEEL tint. */
    public static final int STEEL_GREY = 0xB8C2CC;
    // Pass 8 (mob and boss attacks): fixed accents, and each kind's own colour when the caller passes none (the callers
    // pass the mob's colour, Design/MobAttacks.md).
    public static final int SAND = 0xD8B878;
    public static final int SAND_DARK = 0x7A5C34;
    public static final int BLOOD = 0x9A0E1C;
    public static final int MOB_BONE = 0xE8DFC8;
    public static final int HARRIBEL_YELLOW = 0xF2D23A;
    public static final int BARAGGAN_PURPLE = 0x5A2A7A;
    public static final int KENPACHI_YELLOW = 0xF2E04A;
    public static final int STARRK_BLUE = 0x7FB8FF;
    public static final int DORDONI_GREEN = 0x9FE09F;
    public static final int CIRUCCI_VIOLET = 0xA868E8;
    public static final int NNOITRA_GOLD = 0xE8C547;
    public static final int GRIMMJOW_BLUE = 0x3FA9FF;
    public static final int WHITE_CRIMSON = 0xC0102A;
    public static final int GANTEN_ORANGE = 0xFF8A2A;
    /** ENCROACHMENT: the trial's progress (0 to 1) from which the links circle at the middle and at the last step. */
    public static final float ENCROACH_MID = 0.34f, ENCROACH_LATE = 0.67f;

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

    // ------------------------------------------------------------------------------------------------ ambient Bankai weather (pass 7)
    /**
     * Ambient aura (the weather a Bankai brings: petals, snow, frost haze, embers, black Reiatsu): spawns per second
     * (= per 20-tick cycle) per source at full density. Played in addition to the body aura; see {@link VfxAmbient}.
     */
    public static final int BUDGET_AMBIENT = 140;
    /** At most this many ambient fields run at once (the nearest); the rest are not played. */
    public static final int AMBIENT_MAX_SOURCES = 6;
    /** Fields that may run at full density together; with more in view each gets SHARE / count of it. */
    public static final float AMBIENT_SHARE = 2f;
    /** Full density within this distance of the camera, falling linearly to {@link #AMBIENT_FAR_DENSITY} at the cull distance. */
    public static final double AMBIENT_FULL_DISTANCE = 12;
    public static final float AMBIENT_FAR_DENSITY = 0.3f;
    /** The wielder's own field seen in first person (the space at the eye is also kept clear, {@link #FIELD_CLEAR_FP}). */
    public static final float AMBIENT_FP_DENSITY = 0.6f;
    /** Density under reduced motion (the fast streams, marked reduced, are also dropped). */
    public static final float AMBIENT_REDUCED_DENSITY = 0.6f;
    /** Ticks after the release before the field starts (the release burst reads first), then fade in / out lengths. */
    public static final int AMBIENT_DELAY = 24;
    public static final int AMBIENT_FADE_IN = 22;
    public static final int AMBIENT_FADE_OUT = 20;
    /**
     * Pass 7b, the particle field made to read as weather: by Bankai in {@link VfxWeather} order (Daiguren, Hakka,
     * Kageyoshi, Zanka, Tensa). The field's density and budget times BOOST; a second, wider instance of the same field
     * at OUTER_SCALE (spread, height, size and speed) and OUTER_DENSITY (0 = none: Tensa stays tight on the wielder).
     */
    public static final float[] AMBIENT_BOOST = {1.7f, 1.8f, 1.6f, 1.5f, 1.4f};
    public static final float[] AMBIENT_OUTER_SCALE = {1.9f, 1.8f, 1.75f, 1.7f, 0f};
    public static final float[] AMBIENT_OUTER_DENSITY = {0.8f, 0.8f, 0.7f, 0.6f, 0f};

    /*
     * Pass 7b, the sky and air half of the Bankai weather (VfxWeather), by Bankai in the same order. A wielder's weather
     * is full at the camera within WEATHER_FULL blocks of them and gone at WEATHER_GONE; times the field's fade.
     */
    public static final float WEATHER_FULL = 16f;
    public static final float WEATHER_GONE = 48f;
    /** Option bankaiWeather = 1 (light): sky, fog and snowfall at this fraction. */
    public static final float WEATHER_LIGHT = 0.5f;
    /** The sky's colour (scaled by daylight) and how far toward it the sky goes at full. */
    public static final int[] WEATHER_SKY = {0x8A949F, 0xDDE5EC, 0xF2B4C8, 0xE08646, 0x2C080B};
    public static final float[] WEATHER_SKY_AMOUNT = {0.85f, 0.8f, 0.22f, 0.55f, 0.85f};
    /** How much of the sun, moon and stars is hidden at full (0 none, 1 all). */
    public static final float[] WEATHER_SUN_HIDE = {0.9f, 0.65f, 0f, 0f, 0.8f};
    /** The clouds' colour (scaled by the clouds' own brightness) and how far toward it at full. */
    public static final int[] WEATHER_CLOUD = {0x8E959E, 0xF4F8FC, 0xF6CADA, 0xC07A4C, 0x2A0A0C};
    public static final float[] WEATHER_CLOUD_AMOUNT = {0.8f, 0.7f, 0.3f, 0.5f, 0.85f};
    /** The fog's colour (scaled by daylight) and how far toward it at full. */
    public static final int[] WEATHER_FOG = {0xB4C8DC, 0xEEF3F8, 0xF0C2D2, 0xD48A52, 0x180507};
    public static final float[] WEATHER_FOG_AMOUNT = {0.85f, 0.95f, 0.35f, 0.6f, 0.9f};
    /** Fog start and end at full (blocks); the end closes in geometrically from the view's own (never pushed out). */
    public static final float[] WEATHER_FOG_START = {2f, 0f, 20f, 8f, 2f};
    public static final float[] WEATHER_FOG_END = {36f, 18f, 110f, 64f, 30f};
    /** The wielder's own weather in first person: fog at this strength and never ending nearer than FP_MIN_END. */
    public static final float WEATHER_FP_FOG = 0.55f;
    public static final float WEATHER_FP_MIN_END = 44f;
    /** Snowfall (vanilla snow columns, whatever the biome): share of columns falling at full, and fall speed. */
    public static final float[] WEATHER_SNOW = {1f, 0.45f, 0f, 0f, 0f};
    public static final float[] WEATHER_SNOW_SPEED = {1f, 0.3f, 0f, 0f, 0f};
    /** Snowfall and Zanka's dry ground: full within SNOW_FULL blocks of the wielder (horizontally), none beyond SNOW_EDGE. */
    public static final float WEATHER_SNOW_FULL = 12f;
    public static final float WEATHER_SNOW_EDGE = 20f;
    /** Snow columns are added this many blocks round the camera (at most 15: the weather renderer's table). */
    public static final int WEATHER_SNOW_RANGE = 15;

    /** Field emitter: the share of particles scattered loose over the whole field instead of in a cluster. */
    public static final float FIELD_LOOSE = 0.12f;
    /** The field's anchor chases its wielder by this fraction a tick (lags about a second when running). */
    public static final float FIELD_LAG = 0.06f;
    /** The anchor jumps straight to the wielder beyond this many blocks (teleport, respawn). */
    public static final float FIELD_SNAP = 16f;
    /**
     * The cluster centres shift along the wind by this fraction of the field radius at full gust: negative = upwind, so
     * the drift carries the field across the wielder and stretches it out downwind.
     */
    public static final float FIELD_SKEW = -0.25f;
    /** In first person nothing of a field is spawned within this many blocks (horizontally) of the wielder. */
    public static final float FIELD_CLEAR_FP = 1.8f;
    /** The shared wind: mean heading (radians), and how far a gust lifts (fraction of its push). */
    public static final float WIND_BASE = 0.6f;
    public static final float WIND_LIFT = 0.25f;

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

    // ------------------------------------------------------------------------------------------------ big moments
    // VfxMoment stages every peak beat (a release, the mask, a Cero Oscuras ...) as anticipation, hit and aftermath on
    // top of the effect's own graph. One column per tier: technique, Shikai, mask, Bankai. Bankai must stay clearly the
    // biggest, an ordinary technique the smallest. Times in ticks, sizes in blocks, screen sizes as fractions of its height.
    /** Letterbox bar height (each, fraction of the screen height); 0 = no bars. Never past the outer fifth. */
    public static final float[] MOMENT_BAR = {0f, 0.075f, 0.09f, 0.125f};
    /** Ticks the bars take to slide in (from the start of the wind-up) and out. */
    public static final int MOMENT_BAR_IN = 8, MOMENT_BAR_OUT_TICKS = 10;
    /** Ticks the bars and the name card hold after the hit before they slide out. */
    public static final int[] MOMENT_HOLD = {0, 30, 26, 46};
    /** Hit-stop: ticks the lane's effects stand still right after the hit (client only; the server tick is never touched). */
    public static final int[] MOMENT_HITSTOP = {1, 2, 3, 4};
    /** A bystander's hit-stop is this many ticks shorter, and only within half the moment's radius. */
    public static final int MOMENT_HITSTOP_BYSTANDER_CUT = 2;
    /** Camera shake at the hit (degrees, ticks) and the upward kick that leads it (degrees, ticks). */
    public static final float[] MOMENT_SHAKE = {0.7f, 1.3f, 1.7f, 2.6f};
    public static final int[] MOMENT_SHAKE_TICKS = {10, 14, 18, 28};
    public static final float[] MOMENT_KICK = {0.8f, 1.6f, 2.2f, 3.6f};
    public static final int[] MOMENT_KICK_TICKS = {6, 8, 10, 14};
    /** FOV: the breath held in the wind-up (negative) and the punch out at the hit, for the player it happens to. */
    public static final float[] MOMENT_FOV_IN = {0f, -0.04f, -0.05f, -0.08f};
    public static final float[] MOMENT_FOV_OUT = {0.04f, 0.07f, 0.08f, 0.12f};
    public static final int[] MOMENT_FOV_OUT_TICKS = {8, 12, 14, 22};
    /** The hit's flash: the short centre pulse (capped by PULSE_MAX_ALPHA) and the hard edge flash after it. */
    public static final float[] MOMENT_PULSE = {0.16f, 0.22f, 0.22f, 0.22f};
    public static final float[] MOMENT_EDGE_FLASH = {0.45f, 0.75f, 0.85f, 1f};
    public static final int[] MOMENT_EDGE_FLASH_TICKS = {3, 4, 5, 6};
    /** Wind-up: how dark the border of the view gets just before the hit (the world holding its breath). */
    public static final float[] MOMENT_DIM = {0f, 0.55f, 0.7f, 0.85f};
    /** Aftermath: the border keeps the moment's colour this long while the grade eases back. */
    public static final int[] MOMENT_GRADE_TICKS = {14, 32, 36, 64};
    public static final float[] MOMENT_GRADE = {0.3f, 0.55f, 0.6f, 0.75f};
    /** World: the shock ring thrown along the ground at the hit (radius, life) and the pressure wave through the air. */
    public static final float[] MOMENT_RING = {5f, 7.5f, 8f, 14f};
    public static final int[] MOMENT_RING_LIFE = {12, 16, 18, 26};
    public static final float[] MOMENT_WAVE = {0f, 4.5f, 5f, 10f};
    public static final int[] MOMENT_WAVE_LIFE = {0, 10, 12, 16};
    /** World: the ring drawn in along the ground during a wind-up of at least MOMENT_GATHER_MIN ticks. */
    public static final float[] MOMENT_GATHER_RING = {0f, 4.5f, 4f, 7f};
    public static final int MOMENT_GATHER_MIN = 6;
    /** Bystanders within this many blocks (times the effect scale) feel the camera and screen part, weaker with distance. */
    public static final float[] MOMENT_RADIUS = {16f, 20f, 20f, 32f};
    /** Name card: letter height as a fraction of the screen height (rounded down to whole font pixels). */
    public static final float[] MOMENT_CARD_LABEL = {0f, 0.05f, 0f, 0.1f};
    public static final float[] MOMENT_CARD_NAME = {0f, 0.05f, 0f, 0.075f};
    /** Name card: ticks the command takes to type in, and the slam of the name (it starts this much larger). */
    public static final int MOMENT_CARD_TYPE_TICKS = 8, MOMENT_CARD_SLAM_TICKS = 3;
    public static final float MOMENT_CARD_SLAM = 1.6f;
    /** bigMoments off: what is left is a plain shake and pulse at this fraction of the tier's strength. */
    public static final float MOMENT_PLAIN = 0.6f;
    /** Sounds layered under the effect's own: wind-up rise, the hit (two layers) and the tail. Vanilla or bleachmod ids. */
    public static final String[] MOMENT_SND_RISE = {null, "bleachmod:technique.moment_rise", "bleachmod:technique.pressure_heartbeat",
            "bleachmod:technique.moment_rise"};
    public static final float[] MOMENT_SND_RISE_PITCH = {1f, 1.25f, 0.8f, 0.85f};
    public static final String[] MOMENT_SND_HIT = {"bleachmod:technique.moment_hit", "bleachmod:technique.moment_hit",
            "block.trial_spawner.ominous_activate", "bleachmod:technique.moment_hit"};
    public static final float[] MOMENT_SND_HIT_PITCH = {1.3f, 1.1f, 0.8f, 0.8f};
    public static final String[] MOMENT_SND_HIT2 = {null, "entity.warden.sonic_boom", "bleachmod:technique.moment_hit",
            "item.trident.thunder"};
    public static final float[] MOMENT_SND_HIT2_PITCH = {1f, 1.6f, 0.7f, 0.7f};
    public static final String[] MOMENT_SND_TAIL = {null, "block.beacon.deactivate", "block.beacon.deactivate", "block.beacon.deactivate"};
    public static final float[] MOMENT_SND_TAIL_PITCH = {1f, 0.9f, 0.6f, 0.5f};
    public static final int MOMENT_SND_TAIL_DELAY = 16;
    /** Length of technique.moment_rise at pitch 1 (tools/sounds/synth_sounds.py): it is cued to end on the hit. */
    public static final int MOMENT_RISE_TICKS = 24;

    // ------------------------------------------------------------------------------------------------ watcher
    /** Density multiplier between SECONDARY_DISTANCE and CULL_DISTANCE. */
    public static final float AURA_FAR_DENSITY = 0.35f;
    /** Ticks a player must have been in view before form changes fire effects (login / first sight are silent). */
    public static final int WATCH_GRACE_TICKS = 40;
    /** A Hollow's Resurreccion plates (RESURRECCION_FORM) start this many ticks after its release, when REL_RESURRECCION locks the last wave on. */
    public static final int RESURRECCION_FORM_DELAY = 36;

    // ------------------------------------------------------------------------------------------------ others
    /** Previews and server calls of continuous effects (aura, rift drift) run this long. */
    public static final int CONTINUOUS_PREVIEW_LENGTH = 40;

    // ------------------------------------------------------------------------------------------------ pressure aura
    /**
     * The spiritual-pressure aura (VfxPressure, tools/vfx/vfx_pressure.py): spawns per second per being, the
     * "Continuous" row of Design/VFX.md's budget table (the Overwhelming tier spends all of it).
     */
    public static final int BUDGET_PRESSURE = 12;
    /** Ticks a pressure aura lives past the last call that kept it (the server re-sends every 20, a guard every 40). */
    public static final int PRESSURE_KEEP = 45;
    /** The exponent of Reikaku's aura-size curve (Stances.senseScale), undone to read a call's scale back as a rating. */
    public static final float PRESSURE_SCALE_CURVE = 0.8f;
    /** A call is attached to the living thing within this many blocks of its position (the server sends the feet). */
    public static final double PRESSURE_FIND_RANGE = 1.0;
    /** The body the shell is sized for (a player); a bigger body gets a bigger shell, within the fit. */
    public static final float PRESSURE_BODY_WIDTH = 0.6f, PRESSURE_BODY_HEIGHT = 1.8f;
    public static final float PRESSURE_FIT_MIN = 0.6f, PRESSURE_FIT_MAX = 3f;
    /**
     * The aura shell per tier (0 Faint .. 4 Overwhelming). Height: times the body's height (the quad is half as wide as
     * tall, so the sheet's pixels stay square). Faint and Present use the thin outline (sheet row 0), which closes at
     * 0.78 of the quad; Heavy and up the full shell (row 1, closing at 0.62, tongues to the top) with its hot rim (row 2).
     */
    public static final float[] PRESSURE_SHELL_HEIGHT = {1.3f, 1.4f, 1.7f, 1.9f, 2.1f};
    /** Shell alpha (the back plane; the front plane gets {@link #PRESSURE_FRONT} of it) and the hot rim's alpha. */
    public static final float[] PRESSURE_SHELL_ALPHA = {0.45f, 0.65f, 0.75f, 0.88f, 1f};
    public static final float[] PRESSURE_RIM_ALPHA = {0f, 0f, 0.45f, 0.65f, 0.9f};
    /** The hot rim's colour: the aura's colour this far toward white. */
    public static final float PRESSURE_RIM_WHITE = 0.6f;
    /** Flicker: how much the shell's alpha jumps from frame to frame. */
    public static final float[] PRESSURE_FLICKER = {0f, 0.04f, 0.08f, 0.14f, 0.2f};
    /** Client ticks per flipbook frame (8 frames a loop): the heavier, the faster it licks upward. */
    public static final int[] PRESSURE_FRAME_TICKS = {3, 3, 2, 2, 1};
    /** The front plane (in front of the body, toward the camera) at this share of the back plane's alpha. */
    public static final float PRESSURE_FRONT = 0.35f;
    /** How far in front of and behind the body's middle the two planes stand, times the body's width. */
    public static final float PRESSURE_PLANE_DEPTH = 0.55f;
    /** Ticks the shell takes to fade in, and to fade out once no call keeps it. */
    public static final int PRESSURE_FADE_IN = 6, PRESSURE_FADE_OUT = 8;
    /** A charge on the local player in first person sits this far right of and below the eye (blocks): the hand. */
    public static final float CHARGE_FP_RIGHT = 0.3f, CHARGE_FP_DOWN = 0.32f;
    /** A charge's point: this far along the caster's look from the eyes and this far below them (blocks). */
    public static final float CHARGE_REACH = 0.9f, CHARGE_DROP = 0.2f;

    // ---- the caster's own first-person view (VfxOwnView, 2026-12-05): an effect on or fired by the camera's own player,
    // seen from its eyes, must not cover the screen. Third person and every other viewer keep the full look.
    /**
     * An own charge (Cero, Gran Rey Cero, any aimed charge) sits this far along the look and this far below it, measured
     * square to the look so it stays under the crosshair at any pitch (blocks): held at the mouth, not in the eye; and the
     * whole charge graph is drawn at this share of its size there.
     */
    public static final float OWN_CHARGE_REACH = 1.7f, OWN_CHARGE_DOWN = 0.55f, OWN_CHARGE_SCALE = 0.5f;
    /** ... and its vortex (big_moment shape 15) at this share again (replaces {@link #CHARGE_VORTEX_FP} in own view). */
    public static final float OWN_VORTEX = 0.35f;
    /**
     * Own particles and ribbons: nothing nearer the eye than {@code OWN_NEAR_HIDE} shows, full alpha from
     * {@code OWN_NEAR_FULL} (blocks, smooth between); a particle's half size or a ribbon's half width is never more than
     * {@code OWN_SIZE_FIT} times its distance (about 17 degrees across), so nothing grows over the view.
     */
    public static final float OWN_NEAR_HIDE = 0.5f, OWN_NEAR_FULL = 2.0f, OWN_SIZE_FIT = 0.15f;
    /**
     * Own rings, domes, arcs and helices facing the camera: radius at most {@code OWN_MESH_FIT} times their distance
     * (shrunk with their width), at {@code OWN_MESH_THIN} of their alpha when shrunk; one whose radius would reach the
     * camera from nearer than {@code OWN_MESH_SKIP} blocks is not drawn (a dome around the camera never is). A beam whose
     * axis passes nearer the camera than its glow is not drawn.
     */
    public static final float OWN_MESH_FIT = 0.2f, OWN_MESH_THIN = 0.6f, OWN_MESH_SKIP = 1.0f;
    /**
     * ... a level ring is fitted like that only when its plane is within {@code OWN_RING_PLANE} blocks of the eye; a dome
     * is left out while the camera is within {@code OWN_DOME_CLEAR} of its radius; a beam's glow reaches
     * {@code OWN_BEAM_HALO} times its half width.
     */
    public static final float OWN_RING_PLANE = 0.6f, OWN_DOME_CLEAR = 1.2f, OWN_BEAM_HALO = 2.4f;
    /** ... and a helix is left out while its axis passes nearer the eye than its radius and this (blocks). */
    public static final float OWN_HELIX_CLEAR = 0.6f;
    /** Own screen treatments (an effect's screen and flash layers): at most this long (ticks) and this strong. */
    public static final int OWN_SCREEN_TICKS = 8;
    public static final float OWN_SCREEN_STRENGTH = 0.55f;
    /**
     * An own Cero's beam (big_moment shape 14/16, the held comet beam): its tail starts where the charge was held (this far
     * ahead of where the shot left and this far under the aim, as {@code OWN_CHARGE_REACH} and {@code OWN_CHARGE_DOWN}),
     * so it rises from the orb at the mouth into the head on the crosshair; drawn plain (no Gran Rey ribbons wound round
     * it), its radius at most {@code OWN_BEAM_RADIUS} of its size and never more than {@code OWN_BEAM_FIT} times the
     * head's distance.
     */
    public static final float OWN_BEAM_GAP = OWN_CHARGE_REACH, OWN_BEAM_DROP = OWN_CHARGE_DOWN, OWN_BEAM_RADIUS = 0.2f,
            OWN_BEAM_FIT = 0.06f;
    /** The own beam's radius at most this times the distance of its near end (the orb under the crosshair). */
    public static final float OWN_BEAM_TAIL_FIT = 0.08f;
    /** The own crescent blade (Getsuga in flight): hidden nearer than HIDE times its radius, whole from FULL times. */
    public static final float OWN_BLADE_HIDE = 0.8f, OWN_BLADE_FULL = 2.2f;
    /** A server effect played this close (blocks) to the camera player's feet is that player's own (a borrowed release). */
    public static final float OWN_FEET = 0.6f;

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

    // ------------------------------------------------------------------------------------------------ ice geometry (VfxIce)
    /** Pools: loose and standing ice pieces, dragons (and lances), pairs of crystal wings. Nothing is allocated while playing. */
    public static final int ICE_MAX_PIECES = 320;
    public static final int ICE_MAX_DRAGONS = 8;
    public static final int ICE_MAX_WINGS = 8;
    /** Ice farther than this from the camera is not drawn. */
    public static final double ICE_DRAW_DISTANCE = 64;
    /** Opacity of the ice (times the sprite's own alpha) and how much of the spirit colour tints it (0 = the sprite as it is). */
    public static final float ICE_ALPHA = 0.82f;
    public static final float ICE_TINT = 0.3f;
    /** The ice holds a little light of its own: never drawn below this block light. */
    public static final int ICE_MIN_BLOCK_LIGHT = 8;
    /** Glint: sheen sharpness (Blinn exponent) and strength; cold rim strength on faces seen edge-on. */
    public static final float ICE_GLINT_POWER = 18f;
    public static final float ICE_GLINT = 0.85f;
    public static final float ICE_RIM = 0.35f;
    /** Loose shards: gravity (blocks / tick / tick), air drag per tick, bounce (vertical speed kept), ground friction. */
    public static final float ICE_GRAVITY = 0.045f;
    public static final float ICE_DRAG = 0.98f;
    public static final float ICE_BOUNCE = 0.38f;
    public static final float ICE_FRICTION = 0.72f;
    /** Loose shard life in ticks (random between min and max) and the closing fade. */
    public static final int ICE_SHARD_LIFE_MIN = 34;
    public static final int ICE_SHARD_LIFE_MAX = 56;
    public static final int ICE_FADE_TICKS = 12;
    /** The ice dragon (Hyoten Hyakkaso): body blocks, spacing at scale 1, head and tail half sizes, coil sway, tumble (rad / tick). */
    public static final int ICE_DRAGON_SEGMENTS = 22;
    public static final float ICE_DRAGON_SPACING = 0.5f;
    public static final float ICE_DRAGON_HEAD = 0.5f;
    public static final float ICE_DRAGON_TAIL = 0.12f;
    public static final float ICE_DRAGON_SWAY = 0.38f;
    public static final float ICE_DRAGON_TUMBLE = 0.12f;
    /** A dragon or lance played without a projectile (a server call of the trail kind) flies this many ticks. */
    public static final int ICE_GHOST_TICKS = 12;
    /** Hyorinmaru's Shikai release: the dragon coils up round the wielder (radius, rise and turn per tick, ticks). */
    public static final float ICE_COIL_RADIUS = 1.7f;
    public static final float ICE_COIL_RISE = 0.1f;
    public static final float ICE_COIL_TURN = 0.32f;
    public static final int ICE_COIL_TICKS = 40;
    /** Ryusenka's lance: length and radius at scale 1, trailing blocks; its flower where it lands. */
    public static final float ICE_LANCE_LENGTH = 2.6f;
    public static final float ICE_LANCE_RADIUS = 0.2f;
    public static final int ICE_LANCE_SEGMENTS = 8;
    public static final int ICE_FLOWER_PETALS = 8;
    public static final int ICE_FLOWER_TICKS = 26;
    /** Sennen Hyoro: pillars that slam shut over the spot (count, grow and hold ticks); the marking stubs' life. */
    public static final int ICE_SENNEN_PILLARS = 8;
    public static final int ICE_SENNEN_GROW = 5;
    public static final int ICE_SENNEN_HOLD = 34;
    public static final int ICE_MARK_TICKS = 18;
    /** Ice closing over a frozen target: ticks before it breaks. */
    public static final int ICE_ENCASE_TICKS = 40;
    /** Daiguren's release: spires round the wielder, and how long a release's wings stay. */
    public static final int ICE_SPIRES = 10;
    public static final int ICE_WING_RELEASE_TICKS = 80;
    /** Daiguren's wings: feathers per wing, tail links, unfold (and fold) ticks. */
    public static final int ICE_WING_FEATHERS = 8;
    public static final int ICE_TAIL_LINKS = 5;
    public static final int ICE_WING_UNFOLD = 8;
    /** Guncho Tsurara: icicles per volley, half the fan in degrees, speed (blocks / tick) and flight ticks. */
    public static final int ICE_TSURARA_COUNT = 7;
    public static final float ICE_TSURARA_SPREAD = 18f;
    public static final float ICE_TSURARA_SPEED = 0.95f;
    public static final int ICE_TSURARA_TICKS = 11;

    private VfxTune() {
    }
}
