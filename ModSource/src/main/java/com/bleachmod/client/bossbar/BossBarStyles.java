package com.bleachmod.client.bossbar;

import java.util.HashMap;
import java.util.Map;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.entity.HollowKind;
import com.bleachmod.entity.NpcKind;

import net.minecraft.resources.Identifier;
import net.minecraft.world.BossEvent;

/**
 * The look of every Bleach boss bar, in one table: boss id to frame family, picture atlas and fill colours. Adding a
 * boss is one {@code add} line (and its art in the generator); an unknown bleachmod boss falls back to its faction's
 * default atlas (a class mask for Hollows) and the vanilla bar colour. Text comes from lang keys named after the id (fragment {@code tools/lang/bossbars.json}):
 * {@code bossbar.bleachmod.name.<id>} (short name, optional), {@code bossbar.bleachmod.title.<id>} (rank, optional) and
 * {@code bossbar.bleachmod.phase.<id>.<n>} (phase n label, n from 2). Phase counts and thresholds come from
 * {@link NpcKind}. Colours follow Design/VFX.md and the colours the mobs already use (NpcMoves, HollowEntity).
 *
 * <p>The texture generator ({@code tools/textures/bossbars.py}) reads the {@code skin(...)} and {@code add(...)} lines of
 * this file for its preview sheet and to know which atlases to draw: keep one call per line, colours as 0x literals.
 */
public final class BossBarStyles {
    public enum Family {
        SOUL, ARRANCAR, HOLLOW
    }

    // Frame families. The pictures are in each boss's atlas, every boss its own silhouette (tools/textures/bossbars.py);
    // a skin holds the text colours and how the layers move. Soul Society: lacquer, white and gold. Arrancar: bone over
    // black void. Hollow: mask bone and red glow. Every atlas has damage rows (cracks, chips, char, frost, drips).
    //                                    name      outline   title     ghost       tick        notch       pip off     anim fps    glow period min    max    pattern scroll  sheen period alpha damage
    static final BarSkin SOUL     = skin(0xFFFFFF, 0x050507, 0xE8C860, 0xE8F2F2F2, 0x50000000, 0xFFF4D27A, 0xFF34343C, 7f, 16f,   2.6f, 0.30f, 0.75f, 0f, 0f,       3.2f, 0.55f, true);
    static final BarSkin ARRANCAR = skin(0xFFFFFF, 0x050507, 0xEEE8D8, 0xE8FFFFFF, 0x50000000, 0xFFF2ECDC, 0xFF5E5A52, 6f, 14f,   2.2f, 0.25f, 0.80f, -6f, -20f,    4.0f, 0.35f, true);
    static final BarSkin HOLLOW   = skin(0xF8EEEE, 0x120305, 0xF29088, 0xE8F4E2DC, 0x50000000, 0xFFE0303A, 0xFF40262A, 8f, 16f,   1.8f, 0.35f, 1.00f, 5f, 18f,      5.0f, 0.30f, true);

    /** One boss: family, atlas name (textures/gui/bossbar/&lt;art&gt;.png), fill top and bottom, ghost (0 = skin's). */
    public record Entry(String id, Family family, String art, int fillTop, int fillBottom, int ghostArgb) {
    }

    private static final Map<String, Entry> TABLE = new HashMap<>();

    static {
        //   id                          family             art                     fill top  fill bottom
        // Gotei 13 captains (each a katana: division crest on the tsuba, own tassel and motif) and the West Gate's keeper.
        add("captain_soi_fon",          Family.SOUL,       "captain_soi_fon",      0xFFE066, 0xB07A0C);
        add("captain_byakuya",          Family.SOUL,       "captain_byakuya",      0xFFD0E2, 0xD8709C);
        add("captain_hitsugaya",        Family.SOUL,       "captain_hitsugaya",    0xC8F4FF, 0x3A9EDC);
        add("captain_kenpachi",         Family.SOUL,       "captain_kenpachi",     0xFAF07A, 0xB49A10);
        add("captain_yamamoto",         Family.SOUL,       "captain_yamamoto",     0xFFB84A, 0xD4400A);
        add("jidanbo",                  Family.SOUL,       "jidanbo",              0xE8C690, 0x8A5E2C);
        // Espada (rank numeral plaque, own mask remnant) and the Privaron (cracked plaques, three-digit numbers).
        add("espada_grimmjow",          Family.ARRANCAR,   "espada_grimmjow",      0x9AE6FF, 0x1C78D0);
        add("espada_nnoitra",           Family.ARRANCAR,   "espada_nnoitra",       0xF6E27A, 0xA08414);
        add("espada_ulquiorra",         Family.ARRANCAR,   "espada_ulquiorra",     0x62FF8C, 0x0A3018);
        add("espada_starrk",            Family.ARRANCAR,   "espada_starrk",        0xC4D6EE, 0x566E90);
        add("privaron_dordoni",         Family.ARRANCAR,   "privaron_103",         0xC2F4BA, 0x46964E);
        add("privaron_cirucci",         Family.ARRANCAR,   "privaron_105",         0xDEB2FA, 0x7434B4);
        add("privaron_gantenbainne",    Family.ARRANCAR,   "privaron_107",         0xFFAA6A, 0xBC4810);
        // Vasto Lordes (their own masks) and the field bosses (class masks).
        add("vasto_harribel",           Family.HOLLOW,     "vasto_harribel",       0xF6DA60, 0x23A39C);
        add("vasto_baraggan",           Family.HOLLOW,     "vasto_baraggan",       0xC48CF0, 0x48186E);
        add("vasto_ulquiorra",          Family.HOLLOW,     "vasto_ulquiorra",      0x62FF8C, 0x0A3018);
        add("vasto_white",              Family.HOLLOW,     "vasto_white",          0xFFFFFF, 0xA4A4AE, 0xE8E0303A);
        add("vasto_horned",             Family.HOLLOW,     "hollow_horned",        0xF0384A, 0x280006);
        add("grand_fisher",             Family.HOLLOW,     "grand_fisher",         0xECE07A, 0x86761E);
        add("hooleer",                  Family.HOLLOW,     "hooleer",              0xE07C68, 0x6A1C14);
        add("runuganga",                Family.HOLLOW,     "runuganga",            0xEED096, 0x8A6630);
    }

    /** Atlas of a Proving Pit champion without a table line: the arena's own frame (gong, chains, shackle). */
    static final String PIT_ART = "pit_champion";

    private BossBarStyles() {
    }

    private static void add(String id, Family family, String art, int fillTop, int fillBottom) {
        add(id, family, art, fillTop, fillBottom, 0);
    }

    private static void add(String id, Family family, String art, int fillTop, int fillBottom, int ghostArgb) {
        TABLE.put(id, new Entry(id, family, art, fillTop, fillBottom, ghostArgb));
    }

    private static BarSkin skin(int name, int outline, int title, int ghost, int tick, int notch, int pipOff, float animFps,
            float animFpsReleased, float glowPeriod, float glowMin, float glowMax, float patternScroll, float patternScrollReleased,
            float sheenPeriod, float sheenAlpha, boolean damage) {
        return new BarSkin(name, outline, title, ghost, tick, notch, pipOff, animFps, animFpsReleased, glowPeriod, glowMin, glowMax,
                patternScroll, patternScrollReleased, sheenPeriod, sheenAlpha, damage);
    }

    static Identifier texture(String name) {
        return BleachMod.id("textures/gui/bossbar/" + name + ".png");
    }

    /** A boss's atlas (textures/gui/bossbar/&lt;art&gt;.png). */
    static Identifier atlas(String art) {
        return texture(art);
    }

    /** A context badge (textures/gui/bossbar/badge_&lt;context&gt;.png): "pit" or "tide". */
    public static Identifier badge(String context) {
        return texture("badge_" + context);
    }

    // ---------------------------------------------------------------- lookups

    public static @Nullable Entry entry(String id) {
        return TABLE.get(id);
    }

    public static BarSkin skin(Family family) {
        return switch (family) {
            case SOUL -> SOUL;
            case ARRANCAR -> ARRANCAR;
            case HOLLOW -> HOLLOW;
        };
    }

    /** The faction of a bleachmod mob id without a table line. */
    public static Family familyOf(String id) {
        Entry e = TABLE.get(id);
        if (e != null) return e.family();
        NpcKind n = NpcKind.byId(id);
        if (n != null) {
            return switch (n.role) {
                case CAPTAIN, SOUL_REAPER, GATEKEEPER -> Family.SOUL;
                case ARRANCAR, ESPADA -> Family.ARRANCAR;
                default -> Family.HOLLOW;
            };
        }
        return Family.HOLLOW;
    }

    /**
     * The style for a boss id; unknown ids get their family's default atlas (a class mask for Hollows, the arena frame
     * for a Proving Pit champion: {@code context} "pit") and the bar's vanilla colour.
     */
    public static BarStyle style(String id, BossEvent.BossBarColor colour, @Nullable String context) {
        Entry e = TABLE.get(id);
        if (e != null) {
            return new BarStyle(skin(e.family()), atlas(e.art()), e.fillTop(), e.fillBottom(), e.ghostArgb());
        }
        Family f = familyOf(id);
        int[] fill = vanillaFill(colour);
        String art = "pit".equals(context) ? PIT_ART : fallbackArt(id, f);
        return new BarStyle(skin(f), atlas(art), fill[0], fill[1], 0);
    }

    /** Atlases for bosses without a table line (the generator draws every one of these). */
    static String fallbackArt(String id, Family f) {
        HollowKind h = HollowKind.byId(id);
        if (h != null) {
            return switch (h.tier) {
                case 2 -> "hollow_menos";
                case 3 -> "hollow_adjuchas";
                case 4 -> "hollow_horned";
                default -> "hollow_small";
            };
        }
        return switch (f) {
            case SOUL -> "soul";
            case ARRANCAR -> "arrancar";
            case HOLLOW -> "hollow_small";
        };
    }

    /** Fill top and bottom for a bar's vanilla colour (used by the fallback). */
    static int[] vanillaFill(BossEvent.BossBarColor colour) {
        return switch (colour) {
            case PINK -> new int[] {0xFFB0E0, 0xC04A96};
            case BLUE -> new int[] {0x9CDCFF, 0x2A78C8};
            case RED -> new int[] {0xFF6A6A, 0x8A0E18};
            case GREEN -> new int[] {0x9AF08A, 0x2A8A30};
            case YELLOW -> new int[] {0xFFE680, 0xB08A10};
            case PURPLE -> new int[] {0xD0A0FF, 0x5A2A9A};
            case WHITE -> new int[] {0xFFFFFF, 0x9A9AA4};
        };
    }

    // ---------------------------------------------------------------- phases (from the NPC table)

    /** Number of phases of a boss id (1 when it has none). */
    public static int phases(String id) {
        NpcKind n = NpcKind.byId(id);
        return n == null ? 1 : n.phases();
    }

    /** Health shares where phases 2 and 3 begin. */
    public static float[] marks(String id) {
        NpcKind n = NpcKind.byId(id);
        if (n == null || n.phases() < 2) return new float[0];
        return n.phases() >= 3 ? new float[] {n.phase2At, n.phase3At} : new float[] {n.phase2At};
    }

    // ---------------------------------------------------------------- lang keys

    public static String nameKey(String id) {
        return "bossbar.bleachmod.name." + id;
    }

    public static String titleKey(String id) {
        return "bossbar.bleachmod.title." + id;
    }

    public static String phaseKey(String id, int phase) {
        return "bossbar.bleachmod.phase." + id + "." + phase;
    }

    public static String familyTitleKey(Family f) {
        return "bossbar.bleachmod.title.family." + f.name().toLowerCase(java.util.Locale.ROOT);
    }
}
