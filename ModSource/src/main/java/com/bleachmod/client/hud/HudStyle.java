package com.bleachmod.client.hud;

/** Every tunable number and colour of the Reiatsu HUD and screen effects. Colours are 0xRRGGBB unless named ARGB. */
public final class HudStyle {
    // ---------------------------------------------------------------- placement (GUI units)
    /** Shift of the whole bar from its default spot centred over the hotbar (+x right, +y down). */
    public static final int OFFSET_X = 0;
    public static final int OFFSET_Y = 0;
    /** Width of the bar block; 182 lines it up with the hotbar edges. */
    public static final int WIDTH = 182;
    /** Lowest the bar may sit: keeps it clear of the vanilla XP level number (drawn at guiHeight - 36). */
    public static final int MIN_BOTTOM_GAP = 37;

    // ---------------------------------------------------------------- bar shape (GUI units)
    public static final int BAR_H = 5;      // frame included: 1 border, 3 fill, 1 border
    public static final int XP_GAP = 1;
    public static final int XP_H = 1;
    public static final int TEXT_GAP = 1;   // between the text row and the bar
    /** Divider ticks every this fraction of the bar. */
    public static final float TICK_STEP = 0.1f;

    // ---------------------------------------------------------------- motion (seconds)
    /** Exponential smoothing rate for the shown Reiatsu value (per second). */
    public static final float VALUE_RATE = 9f;
    /** The pale "damage" ghost waits this long, then drains at GHOST_RATE. */
    public static final float GHOST_DELAY = 0.45f;
    public static final float GHOST_RATE = 4f;
    public static final float COLOR_RATE = 7f;
    public static final float LABEL_IN = 0.15f;
    public static final float LABEL_HOLD = 2.6f;
    public static final float LABEL_OUT = 0.7f;
    /** Below this fraction the frame breathes red. */
    public static final float LOW_FRACTION = 0.2f;

    // ---------------------------------------------------------------- colours
    public static final int FRAME_ARGB = 0xE0050608;
    public static final int TRACK_ARGB = 0xB0141A22;
    public static final int TICK_ARGB = 0x50000000;
    public static final int GHOST_ARGB = 0xC0F4FAFF;
    public static final int TEXT = 0xDCEAF6;
    public static final int TEXT_DIM = 0x8EA4B8;
    public static final int LOW = 0xE0303A;

    public static final int FILL_SEALED_TOP = 0xD6F1FF;
    public static final int FILL_SEALED_BOTTOM = 0x86CBF2;
    public static final int FILL_SHIKAI_TOP = 0xF2FBFF;
    public static final int FILL_SHIKAI_BOTTOM = 0x9CD8FF;
    public static final int FILL_BANKAI_TOP = 0x6A0C16;
    public static final int FILL_BANKAI_BOTTOM = 0x0C0204;
    public static final int BANKAI_EDGE = 0xD2192C;
    public static final int MASK_WHITE = 0xF6F2EE;
    public static final int MASK_RED = 0xD4182A;
    /** How far the fill blends towards bone white while masked. */
    public static final float MASK_BLEND = 0.55f;

    public static final int BADGE_BG_ARGB = 0xD0080B10;
    public static final int BADGE_TEXT = 0xFFE08A;
    public static final int XP_FILL = 0xE8C860;
    public static final int XP_TRACK_ARGB = 0x90000000;

    // ---------------------------------------------------------------- side icons (GUI units)
    /** Technique pips: a row starting this far right of the bar's right edge, top aligned with the bar block. */
    public static final int PIPS_OFFSET_X = 4;
    public static final int PIPS_OFFSET_Y = 0;
    /** Pressure icons: a row ending this far left of the bar's left edge. */
    public static final int PRESSURE_OFFSET_X = 4;
    public static final int PRESSURE_OFFSET_Y = 0;
    /** One icon box (frame included) and the space between boxes. The label row sits under the box. */
    public static final int ICON = 9;
    public static final int ICON_GAP = 2;
    /** The white flash on a pip when its cooldown ends (seconds). */
    public static final float READY_FLASH = 0.35f;

    public static final int ICON_READY = 0xDCEAF6;
    public static final int ICON_COOLING = 0x5E6E7E;
    public static final int COOL_SHADE_ARGB = 0xB0000000;
    public static final int KEY_TEXT = 0xFFE08A;
    /** Felt pressure by band 1..3, pressing on others, Sekkiseki suppression. */
    public static final int[] FELT = {0xE8C860, 0xE07A3A, 0xE0303A};
    public static final int PRESSING = 0x9CD8FF;
    public static final int SUPPRESSED = 0x9A9FA6;
    public static final int SUPPRESSED_FRAME_ARGB = 0xE0262A30;
    /** Client mirror of the "pressing on weaker beings" scan: every this many ticks. */
    public static final int PRESSING_SCAN_TICKS = 20;

    // ---------------------------------------------------------------- screen effects
    public static final float PULSE_SECONDS = 0.75f;
    public static final float PULSE_RISE = 0.08f;
    public static final float PULSE_ALPHA = 0.55f;
    /** Vignette depth as a fraction of the shorter screen side. */
    public static final float PULSE_DEPTH = 0.28f;
    public static final int PULSE_SEALED = 0x8FB4D0;
    public static final int PULSE_SHIKAI = 0x9CDCFF;
    public static final int PULSE_BANKAI = 0xA0101C;
    public static final int PULSE_MASK = 0xF2ECE6;

    public static final int MASK_EDGE = 0x9A0E1A;
    public static final float MASK_EDGE_ALPHA = 0.16f;
    public static final float MASK_EDGE_DEPTH = 0.14f;
    public static final float MASK_EDGE_BREATH = 0.05f;
    public static final float MASK_EDGE_RATE = 3f;

    public static int pulseFor(int release) {
        return switch (release) {
            case 1 -> PULSE_SHIKAI;
            case 2 -> PULSE_BANKAI;
            default -> PULSE_SEALED;
        };
    }

    // ---------------------------------------------------------------- helpers
    public static int argb(float alpha, int rgb) {
        int a = Math.round(Math.clamp(alpha, 0f, 1f) * 255f);
        return a << 24 | rgb & 0xFFFFFF;
    }

    /** Multiplies an ARGB colour's alpha. */
    public static int fade(int argb, float k) {
        int a = Math.round((argb >>> 24) * Math.clamp(k, 0f, 1f));
        return a << 24 | argb & 0xFFFFFF;
    }

    public static int lerpRgb(int a, int b, float t) {
        t = Math.clamp(t, 0f, 1f);
        int r = Math.round(((a >> 16) & 0xFF) + (((b >> 16) & 0xFF) - ((a >> 16) & 0xFF)) * t);
        int g = Math.round(((a >> 8) & 0xFF) + (((b >> 8) & 0xFF) - ((a >> 8) & 0xFF)) * t);
        int bl = Math.round((a & 0xFF) + ((b & 0xFF) - (a & 0xFF)) * t);
        return r << 16 | g << 8 | bl;
    }

    private HudStyle() {
    }
}
