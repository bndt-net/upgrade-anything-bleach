package com.bleachmod.client.look;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.SoulData;

import net.minecraft.resources.Identifier;

/**
 * The stage look: the one table of which solid pieces a player wears for their path, stage and release, and where each
 * piece sits on the body (tune here).
 *
 * <p>Pieces. Units are player-model pixels in the space of the named body part (the part's pivot is the origin; +X is
 * the player's LEFT, +Y is DOWN, -Z is the front). {@code x, y, z} is where the centre (8, 8, 8) of the piece's model
 * {@code models/item/look/<id>.json} lands; every piece is modelled around the centre of its body part, one model unit
 * per player pixel, so the anchors are simply the part centres. {@code px, py, pz} is the point, relative to the
 * anchor, that the piece grows out of and shrinks into during a change of look (its root on the body).
 * {@code slimDx} / {@code slimScaleX} fit arm pieces to the slim (3-pixel) arm. Flags: {@link #HEADWEAR} pieces are
 * left out under a helmet or any head item; {@link #SHEATHED} pieces are left out while the Sealed Blade is in the main
 * hand (the hilt leaves the empty scabbard).
 *
 * <p>Looks. The first row whose path, stage ({@link #ANY} matches all) and release ({@link #ANY} matches all) fit the
 * player wins, so put the release rows first. A path with no row draws nothing. Adding another role is adding rows
 * here and pieces to {@code ModSource/tools/looks/gen_looks.py}.
 *
 * <p>{@code ModSource/tools/looks/preview_looks.py} reads both tables for its pictures, so keep one {@code piece(...)} or
 * {@code look(...)} call per line with plain literals.
 */
public final class LookPieces {
    public enum Part { HEAD, BODY, RIGHT_ARM, LEFT_ARM, RIGHT_LEG, LEFT_LEG }

    public static final int NONE = 0;
    /** Drawn on the head: left out when a helmet or a head item is worn, or the Visored mask is on. */
    public static final int HEADWEAR = 1;
    /** The hilt in the scabbard: left out while the Sealed Blade is in the main hand. */
    public static final int SHEATHED = 2;
    /** Matches any stage or any release in a look row. */
    public static final int ANY = -1;

    public record Piece(String id, Part part, float x, float y, float z, float px, float py, float pz,
                        float slimDx, float slimScaleX, int flags) {
        /** {@code bleachmod:item/look/<id>}: the standalone model of this piece. */
        public Identifier model() {
            return BleachMod.id("item/look/" + this.id);
        }

        public boolean has(int flag) {
            return (this.flags & flag) != 0;
        }
    }

    /** One look: the pieces a player of this path, stage and release wears. {@code name} is for logs and pictures. */
    public record Look(String name, int path, int stage, int release, List<Piece> pieces) {
        boolean matches(int path, int stage, int release) {
            return this.path == path && (this.stage == ANY || this.stage == stage)
                    && (this.release == ANY || this.release == release);
        }
    }

    private static final Map<String, Piece> PIECES = new LinkedHashMap<>();
    private static final List<Look> LOOKS = new ArrayList<>();

    static {
        //     id                part             x      y      z      px     py     pz     slimDx slimScaleX flags
        // Hollow: head (anchor = head centre)
        piece("mask_full",      Part.HEAD,       0f,    -4f,   0f,    0f,    0f,    -4.5f, 0f,    1f,    HEADWEAR);
        piece("beast_horns",    Part.HEAD,       0f,    -4f,   0f,    0f,    -2.5f, -2.5f, 0f,    1f,    HEADWEAR);
        piece("beast_jaw",      Part.HEAD,       0f,    -4f,   0f,    0f,    4.5f,  -4.5f, 0f,    1f,    HEADWEAR);
        piece("jaw_remnant",    Part.HEAD,       0f,    -4f,   0f,    2.8f,  3.5f,  -4.5f, 0f,    1f,    HEADWEAR);
        piece("half_helm",      Part.HEAD,       0f,    -4f,   0f,    2.5f,  -3.5f, -2f,   0f,    1f,    HEADWEAR);
        piece("res_helm",       Part.HEAD,       0f,    -4f,   0f,    0f,    -4f,   0f,    0f,    1f,    HEADWEAR);
        // Hollow: body (anchor = body centre)
        piece("chain_of_fate",  Part.BODY,       0f,    6f,    0f,    0f,    -1.5f, -2.5f, 0f,    1f,    NONE);
        piece("back_spines",    Part.BODY,       0f,    6f,    0f,    0f,    0f,    2.3f,  0f,    1f,    NONE);
        piece("beast_tail",     Part.BODY,       0f,    6f,    0f,    0f,    5f,    2.4f,  0f,    1f,    NONE);
        piece("sheath",         Part.BODY,       0f,    6f,    0f,    4.5f,  2.2f,  -3.4f, 0f,    1f,    NONE);
        piece("sheath_hilt",    Part.BODY,       0f,    6f,    0f,    4.5f,  2.2f,  -3.4f, 0f,    1f,    SHEATHED);
        piece("res_ribs",       Part.BODY,       0f,    6f,    0f,    0f,    -1f,   -2.4f, 0f,    1f,    NONE);
        piece("res_spine",      Part.BODY,       0f,    6f,    0f,    0f,    0f,    2.4f,  0f,    1f,    NONE);
        piece("res_tail",       Part.BODY,       0f,    6f,    0f,    0f,    5f,    2.4f,  0f,    1f,    NONE);
        // Hollow: arms (anchor = arm centre; the slim arm is half a pixel narrower on the outside)
        piece("spikes_l",       Part.LEFT_ARM,   1f,    4f,    0f,    0f,    -6f,   0f,    -0.5f, 0.78f, NONE);
        piece("spikes_r",       Part.RIGHT_ARM,  -1f,   4f,    0f,    0f,    -6f,   0f,    0.5f,  0.78f, NONE);
        piece("gauntlet_l",     Part.LEFT_ARM,   1f,    4f,    0f,    0f,    3f,    0f,    -0.5f, 0.78f, NONE);
        piece("gauntlet_r",     Part.RIGHT_ARM,  -1f,   4f,    0f,    0f,    3f,    0f,    0.5f,  0.78f, NONE);
        piece("res_pauldron_l", Part.LEFT_ARM,   1f,    4f,    0f,    0f,    -6f,   0f,    -0.5f, 0.78f, NONE);
        piece("res_pauldron_r", Part.RIGHT_ARM,  -1f,   4f,    0f,    0f,    -6f,   0f,    0.5f,  0.78f, NONE);
        piece("res_blade_l",    Part.LEFT_ARM,   1f,    4f,    0f,    2.4f,  3f,    0f,    -0.5f, 0.78f, NONE);
        piece("res_blade_r",    Part.RIGHT_ARM,  -1f,   4f,    0f,    -2.4f, 3f,    0f,    0.5f,  0.78f, NONE);
        // Hollow: legs (anchor = leg centre)
        piece("res_shin_l",     Part.LEFT_LEG,   0f,    6f,    0f,    0f,    2f,    -2.4f, 0f,    1f,    NONE);
        piece("res_shin_r",     Part.RIGHT_LEG,  0f,    6f,    0f,    0f,    2f,    -2.4f, 0f,    1f,    NONE);

        //    name              path                    stage  release  pieces
        look("Resurreccion",    SoulData.PATH_HOLLOW,   ANY,   2,       "res_helm", "jaw_remnant", "res_ribs", "res_spine", "res_tail", "res_pauldron_l", "res_pauldron_r", "res_blade_l", "res_blade_r", "res_shin_l", "res_shin_r");
        look("Hollow",          SoulData.PATH_HOLLOW,   1,     ANY,     "mask_full", "chain_of_fate");
        look("Adjuchas",        SoulData.PATH_HOLLOW,   2,     ANY,     "mask_full", "beast_horns", "beast_jaw", "spikes_l", "spikes_r", "gauntlet_l", "gauntlet_r", "back_spines", "beast_tail");
        look("Arrancar",        SoulData.PATH_HOLLOW,   3,     ANY,     "jaw_remnant", "sheath", "sheath_hilt");
        look("Arrancar IV",     SoulData.PATH_HOLLOW,   4,     ANY,     "jaw_remnant", "half_helm", "sheath", "sheath_hilt");
    }

    private static void piece(String id, Part part, float x, float y, float z, float px, float py, float pz,
                              float slimDx, float slimScaleX, int flags) {
        PIECES.put(id, new Piece(id, part, x, y, z, px, py, pz, slimDx, slimScaleX, flags));
    }

    private static void look(String name, int path, int stage, int release, String... ids) {
        List<Piece> pieces = new ArrayList<>(ids.length);
        for (String id : ids) {
            Piece p = PIECES.get(id);
            if (p == null) {
                throw new IllegalStateException("stage look " + name + ": no piece " + id);
            }
            pieces.add(p);
        }
        LOOKS.add(new Look(name, path, stage, release, List.copyOf(pieces)));
    }

    /** The look for this player data, or null when their path, stage and release have none (nothing is drawn). */
    public static @Nullable Look find(SoulData data) {
        if (!data.isAwakened() || data.isUndecided()) {
            return null;
        }
        for (Look look : LOOKS) {
            if (look.matches(data.path(), data.stage(), data.release())) {
                return look;
            }
        }
        return null;
    }

    /** Every piece, in table order (each has a standalone model). */
    public static Iterable<Piece> pieces() {
        return PIECES.values();
    }

    private LookPieces() {
    }
}
