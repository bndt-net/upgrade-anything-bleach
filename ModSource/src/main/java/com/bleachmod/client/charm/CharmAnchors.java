package com.bleachmod.client.charm;

import java.util.LinkedHashMap;
import java.util.Map;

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
    public enum Part { HEAD, BODY, RIGHT_ARM, LEFT_ARM }

    public record Anchor(Part part, float x, float y, float z, float yaw, float pitch, float roll, float scale,
                         String group, float stepX, float stepY, float stepZ, float slimDx, float slimScaleX) {
    }

    private static final Map<Identifier, Anchor> TABLE = new LinkedHashMap<>();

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
