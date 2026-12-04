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

    // Frame families. The pictures are in each boss's atlas (tools/textures/bossbars.py): one long plain bar in a thin
    // bevelled frame, told apart by the frame's material, its few pixels of end piece, its inlay and its crest. A skin
    // holds the text colours and how the layers move. Soul Society: black steel, white and gold. Arrancar: white bone
    // and one colour. Hollow: old mask bone, hide and black, red when enraged. Every atlas has damage rows (breaks in
    // the rails as health falls). No sheen: the fill is flat, like vanilla's own bars.
    //                                    name      outline   title     ghost       tick        notch       pip off     anim fps    glow period min    max    pattern scroll  sheen period alpha damage
    static final BarSkin SOUL     = skin(0xFFFFFF, 0x050507, 0xE8C860, 0xF0EEE8D2, 0x66000000, 0xFFF4D27A, 0xFF34343C, 7f, 10f,   2.6f, 0.30f, 0.90f, 0f, 0f,       0f, 0f, true);
    static final BarSkin ARRANCAR = skin(0xFFFFFF, 0x050507, 0xEEE8D8, 0xF0F0EEE2, 0x66000000, 0xFFF2ECDC, 0xFF5E5A52, 6f, 10f,   2.2f, 0.30f, 0.90f, 0f, -14f,     0f, 0f, true);
    static final BarSkin HOLLOW   = skin(0xF8EEEE, 0x120305, 0xF29088, 0xF0F0DCCC, 0x66000000, 0xFFF4E8D0, 0xFF40262A, 8f, 10f,   1.8f, 0.35f, 1.00f, 3f, 12f,      0f, 0f, true);

    /** One boss: family, atlas name (textures/gui/bossbar/&lt;art&gt;.png), fill top and bottom, ghost (0 = skin's). */
    public record Entry(String id, Family family, String art, int fillTop, int fillBottom, int ghostArgb) {
    }

    private static final Map<String, Entry> TABLE = new HashMap<>();

    static {
        //   id                          family             art                     fill top  fill bottom
        // Gotei 13 captains (black steel, the division number on a white plaque) and the West Gate's keeper (gate stone).
        add("captain_soi_fon",          Family.SOUL,       "captain_soi_fon",      0xF2C230, 0x8A5E08);
        add("captain_byakuya",          Family.SOUL,       "captain_byakuya",      0xF07AB0, 0x962858);
        add("captain_hitsugaya",        Family.SOUL,       "captain_hitsugaya",    0x7AD4F8, 0x1E6CB0);
        add("captain_kenpachi",         Family.SOUL,       "captain_kenpachi",     0xF0DC3C, 0x8E7408);
        add("captain_yamamoto",         Family.SOUL,       "captain_yamamoto",     0xFF8A1E, 0xA8260A);
        add("jidanbo",                  Family.SOUL,       "jidanbo",              0xD8A860, 0x7A4E20);
        // Espada (white bone, the rank number on a bone plaque) and the Privaron (three-digit numbers).
        add("espada_grimmjow",          Family.ARRANCAR,   "espada_grimmjow",      0x4CC0F4, 0x0E5CA8);
        add("espada_nnoitra",           Family.ARRANCAR,   "espada_nnoitra",       0xE8CC4A, 0x866A0C);
        add("espada_ulquiorra",         Family.ARRANCAR,   "espada_ulquiorra",     0x3CE070, 0x0A5A24);
        add("espada_starrk",            Family.ARRANCAR,   "espada_starrk",        0x9CB4D8, 0x3C5480);
        add("privaron_dordoni",         Family.ARRANCAR,   "privaron_103",         0x9CE090, 0x2E7E3A);
        add("privaron_cirucci",         Family.ARRANCAR,   "privaron_105",         0xC084F0, 0x5A2298);
        add("privaron_gantenbainne",    Family.ARRANCAR,   "privaron_107",         0xFF8E4A, 0xA63C0C);
        // Vasto Lordes (the Hollow hole for a crest) and the field bosses.
        add("vasto_harribel",           Family.HOLLOW,     "vasto_harribel",       0x3CD0C0, 0x0E6E78);
        add("vasto_baraggan",           Family.HOLLOW,     "vasto_baraggan",       0xA866E0, 0x3C1260);
        add("vasto_ulquiorra",          Family.HOLLOW,     "vasto_ulquiorra",      0x3CE070, 0x0A5A24);
        add("vasto_white",              Family.HOLLOW,     "vasto_white",          0xF4F4F4, 0x9C9CA6, 0xF0E0303A);
        add("vasto_horned",             Family.HOLLOW,     "hollow_horned",        0xE02C3C, 0x5A040C);
        add("grand_fisher",             Family.HOLLOW,     "grand_fisher",         0xD8C850, 0x786614);
        add("hooleer",                  Family.HOLLOW,     "hooleer",              0xE0703C, 0x6A1C10);
        add("runuganga",                Family.HOLLOW,     "runuganga",            0xE8C484, 0x86602A);
    }

    /** Atlas of a Proving Pit champion without a table line: the arena's own frame (iron, bronze, shackle rings). */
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
            case PINK -> new int[] {0xF07AB0, 0x962858};
            case BLUE -> new int[] {0x4CA8F0, 0x144E9C};
            case RED -> new int[] {0xE0303A, 0x6A0A14};
            case GREEN -> new int[] {0x5CD05A, 0x1C6A22};
            case YELLOW -> new int[] {0xF0D050, 0x8A6A0C};
            case PURPLE -> new int[] {0xB07CF0, 0x4A1E8A};
            case WHITE -> new int[] {0xE8E8EE, 0x7C7C88};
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
