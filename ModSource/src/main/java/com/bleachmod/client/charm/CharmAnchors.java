package com.bleachmod.client.charm;

import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

import com.bleachmod.BleachMod;

import net.minecraft.resources.Identifier;

/**
 * Where each equipped charm sits on the player's body: the one table of worn-charm anchors (tune here).
 *
 * <p>Units are player-model pixels in the space of the named body part (the part's pivot is the origin; +X is the
 * player's left, +Y is DOWN, -Z is the front). The anchor point is where the centre (8, 8, 8) of the charm's
 * {@code models/item/<id>_worn.json} lands. A worn model faces -Z (north) and is built at one model unit per player
 * pixel, so {@code scale} 1 is life size. Rotations are degrees, applied yaw (Y), then pitch (X), then roll (Z):
 * yaw +90 turns the charm's face toward the player's right, -90 toward the left, 180 to the back.
 *
 * <p>When two equipped charms share a {@code group}, the n-th one (0-based) is moved by n times the step.
 * {@code slimDx} / {@code slimScaleX} adjust arm anchors for the slim (3-pixel) arm.
 *
 * <p>The rows are also read by {@code ModSource/tools/models/items/generate_worn.py} for its preview, so keep one
 * {@code row(...)} call per line with plain float literals.
 */
public final class CharmAnchors {
    public enum Part { HEAD, BODY, RIGHT_ARM, LEFT_ARM, RIGHT_LEG, LEFT_LEG }

    public record Anchor(Part part, float x, float y, float z, float yaw, float pitch, float roll, float scale,
                         String group, float stepX, float stepY, float stepZ, float slimDx, float slimScaleX) {
    }

    private static final Map<Identifier, Anchor> TABLE = new LinkedHashMap<>();
    private static final Set<Identifier> PAIRED = new HashSet<>();

    /** Any charm in {@code #bleachmod:charms} without a row: hangs at the right hip, rendered from its item model. */
    public static final Anchor DEFAULT =
            new Anchor(Part.BODY, -2.6f, 10.2f, -2.4f, 15f, 0f, 0f, 0.45f, "right_hip", 2.6f, 0f, 0f, 0f, 1f);

    static {
        //   id                     part            x      y       z      yaw    pitch  roll  scale  group             stepX  stepY  stepZ  slimDx slimScaleX
        row("substitute_badge",    Part.BODY,      -3.1f,  10f,    -2.17f, 8f,     0f,     0f,     0.6f,   "right_hip",      0f,    0f,    0f,    0f,    1f);
        row("reishi_ward",         Part.BODY,      3.1f,   9.9f,   -2.1f,  -6f,    0f,     0f,     0.75f,  "left_hip",       0f,    0f,    0f,    0f,    1f);
        row("gigai_charm",         Part.BODY,      0f,     10.2f,  2.1f,   180f,   0f,     0f,     0.8f,   "back_hip",       0f,    0f,    0f,    0f,    1f);
        row("omamori",             Part.BODY,      1.5f,   10.2f,  -2.24f, 0f,     0f,     0f,     0.75f,  "left_hip_inner", 0f,    0f,    0f,    0f,    1f);
        row("chappy_keychain",     Part.BODY,      -1.45f, 10.3f,  -2.25f, 0f,     0f,     0f,     0.7f,   "right_hip_inner", 0f,    0f,    0f,    0f,    1f);
        row("fang_necklace",       Part.BODY,      0f,     0f,     -2f,    0f,     0f,     0f,     1f,     "collar",         0f,    0f,    -0.15f, 0f,    1f);
        row("bone_charm",          Part.BODY,      0f,     0f,     -2f,    0f,     0f,     0f,     1f,     "neck",           -2.4f, 0f,    -0.1f, 0f,    1f);
        row("sekkiseki_pendant",   Part.BODY,      0f,     0f,     -2f,    0f,     0f,     0f,     1f,     "neck",           -2.4f, 0f,    -0.1f, 0f,    1f);
        row("hogyoku",             Part.BODY,      0f,     7.2f,   -2f,    0f,     0f,     0f,     1f,     "sternum",        0f,    0f,    0f,    0f,    1f);
        row("limiter_seal",        Part.BODY,      2.5f,   3.8f,   -2f,    0f,     0f,     0f,     0.8f,   "chest_left",     0f,    0f,    0f,    0f,    1f);
        row("soul_chain_link",     Part.BODY,      0f,     10f,    -2f,    0f,     0f,     0f,     1f,     "belly",          0f,    0f,    0f,    0f,    1f);
        row("espada_sigil_6",      Part.BODY,      2.6f,   3.2f,   2f,     180f,   0f,     0f,     0.65f,  "back",           -2.6f, 0f,    0f,    0f,    1f);
        row("espada_sigil_5",      Part.BODY,      2.6f,   3.2f,   2f,     180f,   0f,     0f,     0.65f,  "back",           -2.6f, 0f,    0f,    0f,    1f);
        row("espada_sigil_4",      Part.BODY,      2.6f,   3.2f,   2f,     180f,   0f,     0f,     0.65f,  "back",           -2.6f, 0f,    0f,    0f,    1f);
        row("espada_sigil_1",      Part.BODY,      2.6f,   3.2f,   2f,     180f,   0f,     0f,     0.65f,  "back",           -2.6f, 0f,    0f,    0f,    1f);
        row("lieutenants_badge",   Part.LEFT_ARM,  1f,     2.6f,   0f,     -90f,   0f,     0f,     1f,     "left_upper_arm", 0f,    2.4f,  0f,    -0.5f, 0.78f);
        row("quincy_cross",        Part.LEFT_ARM,  1f,     7.4f,   0f,     -90f,   0f,     0f,     1f,     "left_wrist",     0f,    -2.4f, 0f,    -0.5f, 0.78f);
        row("fullbring_focus",     Part.RIGHT_ARM, -1f,    7.4f,   0f,     90f,    0f,     0f,     1f,     "right_wrist",    0f,    -2.4f, 0f,    0.5f,  0.78f);
        row("hell_butterfly",      Part.RIGHT_ARM, -1f,    -2f,    0f,     0f,     0f,     0f,     1.25f,  "right_shoulder", 0f,    0f,    0f,    0.5f,  1f);
        row("kenpachi_eyepatch",   Part.HEAD,      0f,     -4f,    0f,     0f,     0f,     0f,     1f,     "eye",            0f,    0f,    0f,    0f,    1f);
        row("mask_fragment_charm", Part.HEAD,      0f,     -4f,    0f,     0f,     0f,     0f,     1f,     "face_left",      0f,    0f,    0f,    0f,    1f);
        row("kenpachi_bells",      Part.HEAD,      0f,     -4f,    0f,     0f,     0f,     0f,     1f,     "head_top",       0f,    0f,    0f,    0f,    1f);
        row("squad_four_satchel",  Part.BODY,      2.6f,   10.3f,  -2f,    0f,     0f,     0f,     1f,     "left_hip_bag",   0f,    0f,    0f,    0f,    1f);
        row("grand_fisher_lure",   Part.BODY,      -3.5f,  10.2f,  -2f,    0f,     0f,     0f,     1f,     "right_hip_lure",   0f,    0f,    0f,    0f,    1f);
        row("vasto_horn",          Part.BODY,      2.3f,   10f,    2f,     180f,   0f,     0f,     0.85f,  "back_left_hip",   0f,    0f,    0f,    0f,    1f);
        row("runuganga_heart",     Part.BODY,      0f,     0f,     -2f,    0f,     0f,     0f,     1f,     "neck",           -2.4f, 0f,    -0.1f, 0f,    1f);
        row("vasto_wing_bone",     Part.BODY,      -2f,    3f,     2f,     180f,   0f,     0f,     0.75f,  "back_right",     0f,    0f,    0f,    0f,    1f);
        row("privaron_number_103", Part.BODY,      -2.2f,  3.6f,   -2f,    0f,     0f,     0f,     0.7f,   "chest_right",    0f,    1.8f,  0f,    0f,    1f);
        row("privaron_number_105", Part.BODY,      -2.2f,  3.6f,   -2f,    0f,     0f,     0f,     0.7f,   "chest_right",    0f,    1.8f,  0f,    0f,    1f);
        row("privaron_number_107", Part.BODY,      -2.2f,  3.6f,   -2f,    0f,     0f,     0f,     0.7f,   "chest_right",    0f,    1.8f,  0f,    0f,    1f);
        row("vasto_crown_shard",   Part.HEAD,      0f,     -4f,    0f,     0f,     0f,     0f,     1f,     "crown",          0f,    0f,    0f,    0f,    1f);
        row("vasto_shark_tooth",   Part.HEAD,      0f,     -4f,    0f,     0f,     0f,     0f,     1f,     "ear_left",       0f,    0f,    0f,    0f,    1f);
        row("vasto_pale_mask",     Part.HEAD,      0f,     -4f,    0f,     0f,     0f,     0f,     1f,     "head_right",     0f,    0f,    0f,    0f,    1f);
        row("reiatsu_weights",     Part.LEFT_LEG,  0f,     7.4f,   0f,     0f,     0f,     0f,     1f,     "left_shin",    0f,    0f,    0f,    0f,    1f);
        // drawn a second time on the opposite limb (a symmetric model: no mirroring of the mesh needed)
        pair("reiatsu_weights");
    }

    /** Marks a limb charm to be drawn on both limbs of the pair (weights on both ankles). */
    private static void pair(String id) {
        PAIRED.add(BleachMod.id(id));
    }

    /** True if this charm is also drawn, mirrored, on the opposite limb ({@link #mirror(Anchor)}). */
    public static boolean paired(Identifier itemId) {
        return PAIRED.contains(itemId);
    }

    /**
     * The same anchor on the opposite limb: the part swapped left/right, x, yaw, roll, stepX and slimDx negated, and
     * "left"/"right" swapped in the group name. The mesh itself is not mirrored, so use it for symmetric models only.
     */
    public static Anchor mirror(Anchor a) {
        Part part = switch (a.part()) {
            case RIGHT_ARM -> Part.LEFT_ARM;
            case LEFT_ARM -> Part.RIGHT_ARM;
            case RIGHT_LEG -> Part.LEFT_LEG;
            case LEFT_LEG -> Part.RIGHT_LEG;
            default -> a.part();
        };
        String group = a.group().contains("left") ? a.group().replace("left", "right")
                : a.group().replace("right", "left");
        return new Anchor(part, -a.x(), a.y(), a.z(), -a.yaw(), a.pitch(), -a.roll(), a.scale(), group,
                -a.stepX(), a.stepY(), a.stepZ(), -a.slimDx(), a.slimScaleX());
    }

    private static void row(String id, Part part, float x, float y, float z, float yaw, float pitch, float roll, float scale,
                            String group, float stepX, float stepY, float stepZ, float slimDx, float slimScaleX) {
        TABLE.put(BleachMod.id(id),
                new Anchor(part, x, y, z, yaw, pitch, roll, scale, group, stepX, stepY, stepZ, slimDx, slimScaleX));
    }

    /** The anchor for this charm item id, or null if it has no worn model (use {@link #DEFAULT}). */
    public static Anchor get(Identifier itemId) {
        return TABLE.get(itemId);
    }

    /** Item ids that have a generated {@code <id>_worn} model, in table order. */
    public static Iterable<Identifier> wornIds() {
        return TABLE.keySet();
    }

    /** {@code bleachmod:item/<id>_worn}: the worn model's id. */
    public static Identifier wornModel(Identifier itemId) {
        return itemId.withPath(path -> "item/" + path + "_worn");
    }

    private CharmAnchors() {
    }
}
