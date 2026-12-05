package com.bleachmod.client.vfx;

import com.bleachmod.vfx.VfxKind;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.data.AtlasIds;
import net.minecraft.resources.Identifier;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ItemSupplier;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.client.event.ExtractLevelRenderStateEvent;
import net.neoforged.neoforge.client.event.SubmitCustomGeometryEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/**
 * Real 3D ice for Hyorinmaru: solid-looking, translucent, faceted blocks and crystals drawn as box and prism meshes
 * textured with the vanilla ice, packed ice and blue ice sprites from the block atlas.
 * <ul>
 * <li><b>Pieces</b> (a fixed pool): tumbling cube shards and prism splinters that fall, bounce and fade; icicles that fly
 * along their velocity (Guncho Tsurara); crystals that grow out of the ground and break into shards at the end of their
 * life (Sennen Hyoro's closing pillars, its marking stubs, Daiguren's ring of spires, the ice closing over a frozen
 * target, Ryusenka's flower).</li>
 * <li><b>Dragons</b>: the ice dragon (Hyoten Hyakkaso) as a chain of tumbling ice blocks behind a block-built head, and
 * Ryusenka's lance, following a {@code bleachmod:spirit_projectile} on the client (found by entity type id and its
 * display item id, no combat import) or flying on their own for a preview. When the shot goes, every block breaks into
 * cube shards where it is.</li>
 * <li><b>Wings</b>: Daiguren Hyorinmaru's wings as fans of flat crystal feathers and a tail of ice links, on whoever
 * holds {@code bleachmod:daiguren_hyorinmaru} or wherever a server {@link VfxKind#ICE_WINGS} lands.</li>
 * </ul>
 * Drawn in two batches through {@link SubmitCustomGeometryEvent}: the ice itself with the vanilla entity-translucent
 * render type on the block atlas (per-face shading, the world's light at the piece, never below a floor), and a glint
 * batch on the mesh sheet's soft band in the lane's glow type: a diagonal sheen on faces turned toward the sky light and
 * a cold rim on faces seen edge-on. Nothing is allocated per frame; everything is aged on the client tick.
 * <p>Triggered from {@link #onPlay} (the VFX payload, the debug preview) and {@link #onJoin} (projectiles).
 */
public final class VfxIce {
    // ------------------------------------------------------------------------------------------------ shapes
    private static final int BOX = 0;
    private static final int PRISM = 1;

    private static final int ICE = 0;
    private static final int PACKED = 1;
    private static final int BLUE = 2;
    private static final Identifier[] SPRITE_IDS = {Identifier.withDefaultNamespace("block/ice"),
            Identifier.withDefaultNamespace("block/packed_ice"), Identifier.withDefaultNamespace("block/blue_ice")};
    private static final TextureAtlasSprite[] SPRITES = new TextureAtlasSprite[3];

    private static final Identifier SPIRIT_PROJECTILE = Identifier.fromNamespaceAndPath("bleachmod", "spirit_projectile");
    private static final Identifier ICE_DRAGON_ITEM = Identifier.fromNamespaceAndPath("bleachmod", "ice_dragon");
    private static final Identifier RYUSENKA_ITEM = Identifier.fromNamespaceAndPath("bleachmod", "ryusenka");
    private static final Identifier DAIGUREN_ID = Identifier.fromNamespaceAndPath("bleachmod", "daiguren_hyorinmaru");

    /** The light the sheen is computed against: high sky, a little to the south-east. */
    private static final float LX, LY, LZ;

    static {
        float lx = 0.35f, ly = 1f, lz = 0.25f;
        float l = Mth.sqrt(lx * lx + ly * ly + lz * lz);
        LX = lx / l;
        LY = ly / l;
        LZ = lz / l;
    }

    // ------------------------------------------------------------------------------------------------ pools

    private static final class Piece {
        boolean live;
        int shape, sprite, sides;
        /** Position (for a fixed crystal: its base), and last tick's. */
        double x, y, z, xo, yo, zo;
        float vx, vy, vz;
        /** Tumbling: axis, angle now and last tick, spin per tick. */
        float ax, ay, az, ang, angO, spin;
        /** A crystal standing still along (dx, dy, dz) from its base; X hint (qx, qy, qz). */
        boolean fixed;
        /** Flies along its velocity (an icicle). */
        boolean aligned;
        float dx, dy, dz, qx, qy, qz;
        /** Box half extents; prism: hx, hz radii and hy half body length. */
        float hx, hy, hz, tipTop, tipBottom, twist;
        float su, sv;
        float gravity;
        int grow, age, life;
        /** Breaks into small shards at the end instead of fading. */
        boolean shatter;
        int color, light;
    }

    private static final class Dragon {
        boolean live;
        /** The projectile it rides, or null for a preview flying on its own. */
        Entity follow;
        /** Waiting for the projectile's display item to say what it is. */
        boolean pending;
        boolean lance;
        /** 0 follow, 1 straight, 2 helix. */
        int motion;
        double hx, hy, hz, hxo, hyo, hzo;
        float vx, vy, vz;
        double cx, cy, cz;
        float turn;
        final double[] px = new double[PATH];
        final double[] py = new double[PATH];
        final double[] pz = new double[PATH];
        int count;
        int age, life;
        float scale;
        int color, light;

        void push(double x, double y, double z) {
            if (count == PATH) {
                System.arraycopy(px, 1, px, 0, PATH - 1);
                System.arraycopy(py, 1, py, 0, PATH - 1);
                System.arraycopy(pz, 1, pz, 0, PATH - 1);
                count--;
            }
            px[count] = x;
            py[count] = y;
            pz[count] = z;
            count++;
        }
    }

    private static final class Wings {
        boolean live;
        Entity owner;
        int keep, age, fold;
        float scale;
        int color, light;
    }

    private static final int PATH = 64;
    private static final int MAX_SEGMENTS = 32;
    private static final Piece[] PIECES = new Piece[VfxTune.ICE_MAX_PIECES];
    private static final Dragon[] DRAGONS = new Dragon[VfxTune.ICE_MAX_DRAGONS];
    private static final Wings[] WINGS = new Wings[VfxTune.ICE_MAX_WINGS];
    /** A fixed tumbling axis per dragon segment, so the chain turns the same way every frame. */
    private static final float[] SEG_AXIS = new float[MAX_SEGMENTS * 3];

    static {
        for (int i = 0; i < PIECES.length; i++) {
            PIECES[i] = new Piece();
        }
        for (int i = 0; i < DRAGONS.length; i++) {
            DRAGONS[i] = new Dragon();
        }
        for (int i = 0; i < WINGS.length; i++) {
            WINGS[i] = new Wings();
        }
        java.util.Random r = new java.util.Random(0x1CE);
        for (int i = 0; i < MAX_SEGMENTS; i++) {
            float x = (float) r.nextGaussian(), y = (float) r.nextGaussian(), z = (float) r.nextGaussian();
            float l = Math.max(1.0e-4f, Mth.sqrt(x * x + y * y + z * z));
            SEG_AXIS[i * 3] = x / l;
            SEG_AXIS[i * 3 + 1] = y / l;
            SEG_AXIS[i * 3 + 2] = z / l;
        }
    }

    private static final RandomSource RNG = RandomSource.create();
    private static final BlockPos.MutableBlockPos MPOS = new BlockPos.MutableBlockPos();
    private static ClientLevel lastLevel;
    private static int clock;
    private static int cursor;

    // frame state (extract), read by the geometry callbacks of the same frame
    private static double camX, camY, camZ;
    private static float partial;

    // the last dragon that broke (so the server's ICE_IMPACT at the same spot does not burst a second time)
    private static double brokeX, brokeY, brokeZ;
    private static int brokeAt = -100;

    // recent onPlay calls: the same effect from two hooks in one tick plays once
    private static final int RECENT = 8;
    private static final int[] RECENT_KIND = new int[RECENT];
    private static final int[] RECENT_TICK = new int[RECENT];
    private static final double[] RECENT_POS = new double[RECENT * 3];
    private static int recentNext;

    // ================================================================================================ triggers

    /**
     * Plays the ice geometry that goes with {@code kind}, if it has any (every other kind returns at once). Arguments as
     * the VFX payload carries them; {@code follow} is the entity the effect rides (the wearer of wings), or null.
     */
    public static void onPlay(VfxKind kind, double x, double y, double z, float dx, float dy, float dz, float scale, int color,
                              Entity follow) {
        if (kind == null || !isIce(kind)) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return;
        }
        Vec3 cam = mc.gameRenderer.mainCamera().position();
        double ddx = x - cam.x, ddy = y - cam.y, ddz = z - cam.z;
        if (ddx * ddx + ddy * ddy + ddz * ddz > VfxTune.CULL_DISTANCE * VfxTune.CULL_DISTANCE) {
            return;
        }
        if (seenRecently(kind, x, y, z)) {
            return;
        }
        int c = color < 0 ? VfxTune.ICE_CYAN : color;
        float s = scale > 0 ? scale : 1f;
        switch (kind) {
            case ICE_DRAGON_TRAIL, RYUSENKA_TRAIL -> {
                // a projectile's own trail is ridden through onJoin; a call without one flies a short ghost
                if (follow == null) {
                    ghost(kind == VfxKind.RYUSENKA_TRAIL, x, y, z, dx, dy, dz, 1f, c, VfxTune.ICE_GHOST_TICKS);
                }
            }
            case ICE_IMPACT -> impact(x, y, z, dx, dy, dz, s, c);
            case ICE_SHATTER -> blockShatter(x, y, z, c);
            case ICE_ERUPTION -> eruption(x, y, z, s, c);
            case FREEZE_ENCASE -> encase(x, y, z, s, c);
            case SENNEN_HYORO_MARK -> sennenMark(x, y, z, s * 2.5f, c);
            case SENNEN_HYORO_CLOSE -> sennenClose(x, y, z, s * 2f, c);
            case BOSS_SENNEN_HYORO -> sennenClose(x, y, z, s * 5f, c);
            case TSURARA_VOLLEY -> tsurara(x, y, z, dx, dz, c);
            case REL_HYORINMARU -> helixDragon(x, y, z, c);
            case REL_DAIGUREN -> {
                spires(x, y, z, c);
                Entity wearer = follow != null ? follow : nearestLiving(mc.level, x, y, z);
                if (wearer != null) {
                    wings(wearer, VfxTune.ICE_WING_RELEASE_TICKS, 1f, c);
                }
            }
            case ICE_WINGS -> {
                Entity wearer = follow != null ? follow : nearestLiving(mc.level, x, y, z);
                if (wearer != null) {
                    // the wings size themselves to the wearer's height (the server's scale says the same)
                    wings(wearer, VfxTune.CONTINUOUS_PREVIEW_LENGTH, 1f, c);
                }
            }
            default -> {
            }
        }
    }

    private static boolean isIce(VfxKind kind) {
        return switch (kind) {
            case ICE_DRAGON_TRAIL, RYUSENKA_TRAIL, ICE_IMPACT, ICE_SHATTER, ICE_ERUPTION, FREEZE_ENCASE, SENNEN_HYORO_MARK,
                 SENNEN_HYORO_CLOSE, BOSS_SENNEN_HYORO, TSURARA_VOLLEY, REL_HYORINMARU, REL_DAIGUREN, ICE_WINGS -> true;
            default -> false;
        };
    }

    private static boolean seenRecently(VfxKind kind, double x, double y, double z) {
        int k = kind.ordinal();
        for (int i = 0; i < RECENT; i++) {
            if (RECENT_KIND[i] == k && clock - RECENT_TICK[i] <= 1) {
                double ex = RECENT_POS[i * 3] - x, ey = RECENT_POS[i * 3 + 1] - y, ez = RECENT_POS[i * 3 + 2] - z;
                if (ex * ex + ey * ey + ez * ez < 0.75 * 0.75) {
                    return true;
                }
            }
        }
        int i = recentNext;
        recentNext = (recentNext + 1) % RECENT;
        RECENT_KIND[i] = k;
        RECENT_TICK[i] = clock;
        RECENT_POS[i * 3] = x;
        RECENT_POS[i * 3 + 1] = y;
        RECENT_POS[i * 3 + 2] = z;
        return false;
    }

    /**
     * The debug preview ({@code /bleachvfx play}, the screenshot run): the same ice, placed exactly where
     * {@code VfxClient.preview} places the kind's own effect for a wielder at {@code feet} looking along yaw and pitch (so a
     * second hook in the timeline would see the same call and skip it).
     */
    public static void preview(VfxKind kind, Entity wielder, Vec3 feet, float yawDeg, float pitchDeg) {
        if (kind == null || feet == null || !isIce(kind)) {
            return;
        }
        Vec3 look = Vec3.directionFromRotation(pitchDeg, yawDeg);
        float yaw = yawDeg * Mth.DEG_TO_RAD;
        float fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        Vec3 eye = feet.add(0, wielder != null ? wielder.getEyeHeight() : 1.62, 0);
        switch (kind) {
            case ICE_DRAGON_TRAIL, RYUSENKA_TRAIL -> {
                Vec3 at = eye.add(look.scale(2.5)).add(0, -0.3, 0);
                if (seenRecently(kind, at.x, at.y, at.z)) {
                    return;
                }
                ghost(kind == VfxKind.RYUSENKA_TRAIL, at.x, at.y, at.z, (float) look.x * 0.9f, (float) look.y * 0.9f,
                        (float) look.z * 0.9f, 1f, VfxTune.ICE_CYAN, 24);
            }
            case ICE_ERUPTION -> onPlay(kind, feet.x + fx * 5, feet.y, feet.z + fz * 5, fx, 0f, fz, 1f, -1, null);
            case SENNEN_HYORO_MARK, SENNEN_HYORO_CLOSE -> onPlay(kind, feet.x + fx * 7, feet.y, feet.z + fz * 7, 0f, 0f, 0f,
                    kind == VfxKind.SENNEN_HYORO_MARK ? 1.4f : 1.75f, -1, null);
            case TSURARA_VOLLEY -> onPlay(kind, feet.x, feet.y, feet.z, fx, 0f, fz, 1f, -1, null);
            case REL_HYORINMARU, REL_DAIGUREN, ICE_WINGS -> onPlay(kind, feet.x, feet.y, feet.z, 0f, 0f, 0f, 1f, -1, wielder);
            default -> {
                // impacts, shatters and the boss's Sennen Hyoro: a few blocks ahead along the look
                Vec3 at = eye.add(look.scale(4));
                onPlay(kind, at.x, at.y, at.z, (float) look.x, (float) look.y, (float) look.z, 1f, -1, null);
            }
        }
    }

    /**
     * {@code /bleachvfx ice <what>}: dragon, lance, shards, pillars, mark, spires, wings, tsurara, encase, eruption, all.
     * Plays at the local player, as the preview does. Returns false for an unknown name.
     */
    static boolean demo(String what) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) {
            return false;
        }
        Entity p = mc.player;
        Vec3 feet = p.position();
        float yaw = p.getYRot(), pitch = p.getXRot();
        switch (what) {
            case "dragon" -> preview(VfxKind.ICE_DRAGON_TRAIL, p, feet, yaw, 0f);
            case "lance" -> preview(VfxKind.RYUSENKA_TRAIL, p, feet, yaw, 0f);
            case "shards" -> preview(VfxKind.ICE_IMPACT, p, feet, yaw, pitch);
            case "pillars" -> preview(VfxKind.SENNEN_HYORO_CLOSE, p, feet, yaw, pitch);
            case "mark" -> preview(VfxKind.SENNEN_HYORO_MARK, p, feet, yaw, pitch);
            case "spires" -> preview(VfxKind.REL_DAIGUREN, p, feet, yaw, pitch);
            case "coil" -> preview(VfxKind.REL_HYORINMARU, p, feet, yaw, pitch);
            case "wings" -> preview(VfxKind.ICE_WINGS, p, feet, yaw, pitch);
            case "tsurara" -> preview(VfxKind.TSURARA_VOLLEY, p, feet, yaw, pitch);
            case "encase" -> preview(VfxKind.FREEZE_ENCASE, p, feet, yaw, pitch);
            case "eruption" -> preview(VfxKind.ICE_ERUPTION, p, feet, yaw, pitch);
            case "all" -> {
                // a contact sheet: the dragon flying past, pillars ahead, wings on the player, shards to one side
                preview(VfxKind.ICE_DRAGON_TRAIL, p, feet, yaw, 0f);
                preview(VfxKind.SENNEN_HYORO_CLOSE, p, feet, yaw, pitch);
                preview(VfxKind.ICE_WINGS, p, feet, yaw, pitch);
                preview(VfxKind.ICE_SHATTER, p, feet, yaw + 35f, 10f);
                preview(VfxKind.ICE_IMPACT, p, feet, yaw - 35f, 10f);
            }
            default -> {
                return false;
            }
        }
        return true;
    }

    static final String[] DEMOS = {"dragon", "lance", "shards", "pillars", "mark", "spires", "coil", "wings", "tsurara", "encase",
            "eruption", "all"};

    /** A {@code bleachmod:spirit_projectile} entering the client level may be an ice dragon or Ryusenka's lance. */
    public static void onJoin(EntityJoinLevelEvent event) {
        if (!event.getLevel().isClientSide()) {
            return;
        }
        Entity e = event.getEntity();
        if (!(e instanceof ItemSupplier) || !SPIRIT_PROJECTILE.equals(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()))) {
            return;
        }
        // usually the display item comes a tick later; when it is already here, other shots need no slot at all
        ItemStack known = ((ItemSupplier) e).getItem();
        if (!known.isEmpty()) {
            Identifier id = BuiltInRegistries.ITEM.getKey(known.getItem());
            if (!ICE_DRAGON_ITEM.equals(id) && !RYUSENKA_ITEM.equals(id)) {
                return;
            }
        }
        Dragon d = freeDragon();
        if (d == null) {
            return;
        }
        d.live = true;
        d.pending = true;
        d.follow = e;
        d.motion = 0;
        d.count = 0;
        d.age = 0;
        d.life = 20 * 30;
        d.scale = 1f;
        d.color = VfxTune.ICE_CYAN;
        d.lance = false;
        double cy = e.getY() + e.getBbHeight() * 0.5;
        d.hx = d.hxo = e.getX();
        d.hy = d.hyo = cy;
        d.hz = d.hzo = e.getZ();
        d.light = LightCoordsUtil.FULL_BRIGHT;
    }

    // ================================================================================================ effects

    private static void impact(double x, double y, double z, float dx, float dy, float dz, float s, int c) {
        // the dragon that just broke here already threw its shards
        double ex = brokeX - x, ey = brokeY - y, ez = brokeZ - z;
        if (clock - brokeAt <= 3 && ex * ex + ey * ey + ez * ez < 4 * 4) {
            return;
        }
        float l = Mth.sqrt(dx * dx + dy * dy + dz * dz);
        float bx = l > 1e-4f ? -dx / l : 0f, by = l > 1e-4f ? -dy / l : 0f, bz = l > 1e-4f ? -dz / l : 0f;
        burst(x, y, z, 14, 0.3f * Math.min(1.5f, s), 0.12f, 0.2f * Math.min(1.5f, s), 0.4f, c, bx, by, bz, 0.35f);
    }

    /** A block of spirit ice breaking: cube shards out of the block's own volume. */
    private static void blockShatter(double x, double y, double z, int c) {
        for (int i = 0; i < 7; i++) {
            double px = x + (RNG.nextFloat() - 0.5f) * 0.7f, py = y + (RNG.nextFloat() - 0.5f) * 0.7f, pz = z + (RNG.nextFloat() - 0.5f) * 0.7f;
            float ox = (float) (px - x), oy = (float) (py - y), oz = (float) (pz - z);
            float sp = 0.25f + RNG.nextFloat() * 0.35f;
            shard(px, py, pz, ox * sp, oy * sp + 0.12f, oz * sp, 0.09f + RNG.nextFloat() * 0.11f, false, c, RNG.nextFloat() < 0.5f ? ICE : PACKED);
        }
    }

    private static void eruption(double x, double y, double z, float s, int c) {
        float k = Math.clamp(s, 0.5f, 2.5f);
        int n = (int) (8 * k);
        for (int i = 0; i < n; i++) {
            float a = RNG.nextFloat() * Mth.TWO_PI;
            float out = 0.08f + RNG.nextFloat() * 0.12f;
            shard(x + Mth.cos(a) * 0.4, y + 0.2, z + Mth.sin(a) * 0.4, Mth.cos(a) * out, 0.22f + RNG.nextFloat() * 0.2f,
                    Mth.sin(a) * out, 0.1f + RNG.nextFloat() * 0.1f, RNG.nextFloat() < 0.3f, c, randomSprite());
        }
        int stubs = 5;
        float turn = RNG.nextFloat() * Mth.TWO_PI;
        for (int i = 0; i < stubs; i++) {
            float a = turn + Mth.TWO_PI * i / stubs;
            double bx = x + Mth.cos(a) * 0.8 * k, bz = z + Mth.sin(a) * 0.8 * k;
            crystal(bx, groundY(bx, y + 1, bz, y), bz, Mth.cos(a) * 0.55f, 1f, Mth.sin(a) * 0.55f,
                    0.6f * k + RNG.nextFloat() * 0.5f * k, 0.16f * k, 3, 0, 30 + RNG.nextInt(8), true, c, randomSprite());
        }
    }

    /** Ice closing over a frozen target: crystals standing round the body, leaning in, broken after a while. */
    private static void encase(double x, double y, double z, float s, int c) {
        float h = Math.max(0.6f, s * 2f);
        double foot = y - h * 0.5;
        // stand on the ground under the body when it is close (a target just off its feet), else at the feet
        double ground = groundY(x, y, z, foot);
        if (ground <= y && ground >= foot - 1.5) {
            foot = ground;
        }
        float ring = 0.42f * Math.max(1f, s);
        float turn = RNG.nextFloat() * Mth.TWO_PI;
        for (int i = 0; i < 7; i++) {
            float a = turn + Mth.TWO_PI * i / 7;
            double bx = x + Mth.cos(a) * ring, bz = z + Mth.sin(a) * ring;
            crystal(bx, foot - 0.1, bz, -Mth.cos(a) * 0.12f, 1f, -Mth.sin(a) * 0.12f, h * (0.75f + RNG.nextFloat() * 0.4f),
                    0.2f * Math.max(1f, s * 0.8f), 4, i % 3, VfxTune.ICE_ENCASE_TICKS, true, c, i % 2 == 0 ? ICE : PACKED);
        }
        for (int i = 0; i < 4; i++) {
            float a = turn + Mth.TWO_PI * (i + 0.5f) / 4;
            double bx = x + Mth.cos(a) * ring * 1.6, bz = z + Mth.sin(a) * ring * 1.6;
            crystal(bx, foot - 0.1, bz, Mth.cos(a) * 0.6f, 1f, Mth.sin(a) * 0.6f, h * 0.45f, 0.14f, 3, 2,
                    VfxTune.ICE_ENCASE_TICKS - 4, true, c, BLUE);
        }
    }

    /** Sennen Hyoro marked: short stubs of ice round the ring. */
    private static void sennenMark(double x, double y, double z, float radius, int c) {
        int n = 10;
        float turn = RNG.nextFloat() * Mth.TWO_PI;
        for (int i = 0; i < n; i++) {
            float a = turn + Mth.TWO_PI * i / n;
            double bx = x + Mth.cos(a) * radius, bz = z + Mth.sin(a) * radius;
            crystal(bx, groundY(bx, y + 2, bz, y) - 0.05, bz, Mth.cos(a) * 0.4f, 1f, Mth.sin(a) * 0.4f,
                    0.5f + RNG.nextFloat() * 0.5f, 0.15f, 4, i % 3, VfxTune.ICE_MARK_TICKS, true, c, randomSprite());
        }
    }

    /** Sennen Hyoro closing: pillars shoot out of the ground round the spot and lean in until their points meet overhead. */
    private static void sennenClose(double x, double y, double z, float radius, int c) {
        int n = VfxTune.ICE_SENNEN_PILLARS;
        float turn = RNG.nextFloat() * Mth.TWO_PI;
        double apexY = y + radius * 1.25 + 0.6;
        for (int i = 0; i < n; i++) {
            float a = turn + Mth.TWO_PI * i / n;
            double bx = x + Mth.cos(a) * radius, bz = z + Mth.sin(a) * radius;
            double by = groundY(bx, y + 2, bz, y) - 0.35;
            double tx = x - bx, ty = apexY - by, tz = z - bz;
            float len = (float) Math.sqrt(tx * tx + ty * ty + tz * tz) * 0.97f;
            Piece p = crystal(bx, by, bz, (float) tx, (float) ty, (float) tz, len, 0.42f * Math.max(0.8f, radius / 3.5f),
                    VfxTune.ICE_SENNEN_GROW, i % 2, VfxTune.ICE_SENNEN_GROW + VfxTune.ICE_SENNEN_HOLD, true, c,
                    i % 3 == 0 ? BLUE : i % 3 == 1 ? PACKED : ICE);
            if (p != null) {
                p.tipTop = len * 0.22f;
                p.hy = len * 0.39f;
            }
            // two small crystals at each foot
            for (int j = 0; j < 2; j++) {
                float b = a + (j == 0 ? -0.25f : 0.25f);
                double sx = x + Mth.cos(b) * radius * 1.12, sz = z + Mth.sin(b) * radius * 1.12;
                crystal(sx, by + 0.2, sz, Mth.cos(b) * 0.5f, 1f, Mth.sin(b) * 0.5f, 0.7f + RNG.nextFloat() * 0.5f, 0.17f,
                        3, VfxTune.ICE_SENNEN_GROW, VfxTune.ICE_SENNEN_GROW + VfxTune.ICE_SENNEN_HOLD - 4, true, c, randomSprite());
            }
        }
    }

    /** Guncho Tsurara: a narrow fan of icicles thrown along the flat look. */
    private static void tsurara(double x, double y, double z, float dx, float dz, int c) {
        float l = Mth.sqrt(dx * dx + dz * dz);
        if (l < 1e-4f) {
            return;
        }
        float fx = dx / l, fz = dz / l;
        int n = VfxTune.ICE_TSURARA_COUNT;
        for (int i = 0; i < n; i++) {
            float spread = ((float) i / (n - 1) - 0.5f) * 2f * VfxTune.ICE_TSURARA_SPREAD * Mth.DEG_TO_RAD + (RNG.nextFloat() - 0.5f) * 0.06f;
            float cs = Mth.cos(spread), sn = Mth.sin(spread);
            float vx = fx * cs - fz * sn, vz = fx * sn + fz * cs;
            float vy = (RNG.nextFloat() - 0.4f) * 0.12f;
            float back = RNG.nextFloat() * 0.7f;
            Piece p = alloc();
            if (p == null) {
                return;
            }
            reset(p, x + fx * (0.8 - back), y + 1.3 + (RNG.nextFloat() - 0.5f) * 0.4f, z + fz * (0.8 - back), c, randomSprite());
            float sp = VfxTune.ICE_TSURARA_SPEED;
            p.vx = vx * sp;
            p.vy = vy * sp;
            p.vz = vz * sp;
            p.shape = PRISM;
            p.sides = 6;
            p.hx = p.hz = 0.065f;
            p.hy = 0.28f;
            p.tipTop = 0.4f;
            p.tipBottom = 0.1f;
            p.aligned = true;
            p.gravity = 0.006f;
            p.life = VfxTune.ICE_TSURARA_TICKS + RNG.nextInt(3);
            p.shatter = true;
            p.spin = 0.35f;
        }
    }

    /** Daiguren's release: a ring of spires rising round the wielder, one after another, broken when the release is done. */
    private static void spires(double x, double y, double z, int c) {
        int n = VfxTune.ICE_SPIRES;
        float turn = RNG.nextFloat() * Mth.TWO_PI;
        for (int i = 0; i < n; i++) {
            float a = turn + Mth.TWO_PI * i / n;
            double bx = x + Mth.cos(a) * 2.6, bz = z + Mth.sin(a) * 2.6;
            Piece p = crystal(bx, groundY(bx, y + 2, bz, y) - 0.3, bz, Mth.cos(a) * 0.28f, 1f, Mth.sin(a) * 0.28f,
                    1.6f + RNG.nextFloat() * 1.3f, 0.3f, 6, i % 2, 6 + 60, true, c, i % 2 == 0 ? BLUE : ICE);
            if (p != null) {
                p.age = -(i * 2);     // one after another round the ring
            }
        }
    }

    // ------------------------------------------------------------------------------------------------ pieces

    private static int randomSprite() {
        float r = RNG.nextFloat();
        return r < 0.45f ? ICE : r < 0.8f ? PACKED : BLUE;
    }

    private static Piece alloc() {
        int n = PIECES.length;
        for (int k = 0; k < n; k++) {
            int i = (cursor + k) % n;
            if (!PIECES[i].live) {
                cursor = (i + 1) % n;
                return PIECES[i];
            }
        }
        return null;
    }

    private static void reset(Piece p, double x, double y, double z, int color, int sprite) {
        p.live = true;
        p.x = p.xo = x;
        p.y = p.yo = y;
        p.z = p.zo = z;
        p.vx = p.vy = p.vz = 0;
        float ax = (float) RNG.nextGaussian(), ay = (float) RNG.nextGaussian(), az = (float) RNG.nextGaussian();
        float l = Math.max(1e-4f, Mth.sqrt(ax * ax + ay * ay + az * az));
        p.ax = ax / l;
        p.ay = ay / l;
        p.az = az / l;
        p.ang = p.angO = RNG.nextFloat() * Mth.TWO_PI;
        p.spin = (RNG.nextFloat() - 0.5f) * 0.8f;
        p.fixed = false;
        p.aligned = false;
        p.dx = 0;
        p.dy = 1;
        p.dz = 0;
        p.qx = 1;
        p.qy = 0;
        p.qz = 0;
        p.tipTop = p.tipBottom = 0;
        p.twist = RNG.nextFloat() * Mth.TWO_PI;
        p.su = RNG.nextFloat();
        p.sv = RNG.nextFloat();
        p.gravity = VfxTune.ICE_GRAVITY;
        p.grow = 0;
        p.age = 0;
        p.life = VfxTune.ICE_SHARD_LIFE_MIN + RNG.nextInt(VfxTune.ICE_SHARD_LIFE_MAX - VfxTune.ICE_SHARD_LIFE_MIN + 1);
        p.shatter = false;
        p.color = color;
        p.sprite = sprite;
        p.sides = 6;
        p.light = sample(x, y, z);
    }

    /** A loose shard: an irregular cube, or a splinter (a prism pointed at both ends). */
    private static Piece shard(double x, double y, double z, float vx, float vy, float vz, float size, boolean prism, int color, int sprite) {
        Piece p = alloc();
        if (p == null) {
            return null;
        }
        reset(p, x, y, z, color, sprite);
        p.vx = vx;
        p.vy = vy;
        p.vz = vz;
        if (prism) {
            p.shape = PRISM;
            p.sides = RNG.nextFloat() < 0.5f ? 4 : 6;
            p.hx = size * 0.45f;
            p.hz = size * (0.3f + RNG.nextFloat() * 0.2f);
            p.hy = size * (0.8f + RNG.nextFloat() * 0.6f);
            p.tipTop = size * 0.9f;
            p.tipBottom = size * 0.45f;
        } else {
            p.shape = BOX;
            p.hx = size * (0.7f + RNG.nextFloat() * 0.5f);
            p.hy = size * (0.7f + RNG.nextFloat() * 0.5f);
            p.hz = size * (0.7f + RNG.nextFloat() * 0.5f);
        }
        return p;
    }

    /** {@code n} shards thrown from a point: random directions, biased toward (bx, by, bz) by {@code bias}. */
    private static void burst(double x, double y, double z, int n, float speed, float up, float size, float prismChance, int color,
                              float bx, float by, float bz, float bias) {
        for (int i = 0; i < n; i++) {
            float gx = (float) RNG.nextGaussian(), gy = (float) RNG.nextGaussian(), gz = (float) RNG.nextGaussian();
            float l = Math.max(1e-4f, Mth.sqrt(gx * gx + gy * gy + gz * gz));
            float sp = speed * (0.5f + RNG.nextFloat() * 0.6f);
            float vx = (gx / l + bx * bias) * sp, vy = (gy / l + by * bias) * sp + up, vz = (gz / l + bz * bias) * sp;
            shard(x, y, z, vx, vy, vz, size * (0.6f + RNG.nextFloat() * 0.7f), RNG.nextFloat() < prismChance, color, randomSprite());
        }
    }

    /**
     * A crystal growing from (x, y, z) along (dx, dy, dz) to {@code length} over {@code grow} ticks: a prism, flat at the
     * base, two thirds body and a third point. Lives {@code life} ticks, then breaks into shards when {@code shatter}.
     */
    private static Piece crystal(double x, double y, double z, float dx, float dy, float dz, float length, float radius, int grow,
                                 int delay, int life, boolean shatter, int color, int sprite) {
        Piece p = alloc();
        if (p == null) {
            return null;
        }
        reset(p, x, y, z, color, sprite);
        float l = Math.max(1e-4f, Mth.sqrt(dx * dx + dy * dy + dz * dz));
        p.dx = dx / l;
        p.dy = dy / l;
        p.dz = dz / l;
        // any side direction will do: the prism is round enough; pick one off the axis
        float hx = Math.abs(p.dy) < 0.9f ? 0f : 1f, hy = Math.abs(p.dy) < 0.9f ? 1f : 0f;
        p.qx = hx;
        p.qy = hy;
        p.qz = 0f;
        p.fixed = true;
        p.shape = PRISM;
        p.sides = 6;
        p.hx = radius;
        p.hz = radius * (0.8f + RNG.nextFloat() * 0.3f);
        p.hy = length * 0.36f;
        p.tipTop = length * 0.28f;
        p.tipBottom = 0f;
        p.grow = Math.max(1, grow);
        p.age = -Math.max(0, delay);
        p.life = life;
        p.shatter = shatter;
        p.gravity = 0f;
        p.light = sample(x, y + length * 0.5, z);
        return p;
    }

    /** A fixed crystal or a flying icicle breaks: small shards along its length. */
    private static void breakPiece(Piece p) {
        float g = p.fixed ? grown(p, 1f) : 1f;
        float len = (p.hy * 2 + p.tipTop) * g;
        int n = Math.clamp((int) (len * 2.5f), 2, 9);
        float r = Math.max(p.hx, p.hz);
        float ax, ay, az;
        double bx, by, bz;
        if (p.fixed) {
            ax = p.dx;
            ay = p.dy;
            az = p.dz;
            bx = p.x;
            by = p.y;
            bz = p.z;
        } else {
            float l = Math.max(1e-4f, Mth.sqrt(p.vx * p.vx + p.vy * p.vy + p.vz * p.vz));
            ax = p.vx / l;
            ay = p.vy / l;
            az = p.vz / l;
            bx = p.x - ax * len * 0.5;
            by = p.y - ay * len * 0.5;
            bz = p.z - az * len * 0.5;
        }
        for (int i = 0; i < n; i++) {
            float t = (i + 0.5f) / n;
            float ox = (float) RNG.nextGaussian() * 0.09f, oy = (float) RNG.nextGaussian() * 0.06f + 0.06f, oz = (float) RNG.nextGaussian() * 0.09f;
            shard(bx + ax * len * t, by + ay * len * t, bz + az * len * t, ox + p.vx * 0.2f, oy + p.vy * 0.2f, oz + p.vz * 0.2f,
                    Math.max(0.06f, r * (0.45f + RNG.nextFloat() * 0.35f)), RNG.nextFloat() < 0.3f, p.color, p.sprite);
        }
    }

    private static float grown(Piece p, float partialTick) {
        if (!p.fixed) {
            return 1f;
        }
        float t = Math.clamp((p.age + partialTick) / p.grow, 0f, 1f);
        // fast out: ice slamming up
        return 1f - (1f - t) * (1f - t) * (1f - t);
    }

    private static int sample(double x, double y, double z) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level == null) {
            return LightCoordsUtil.FULL_BRIGHT;
        }
        MPOS.set(Mth.floor(x), Mth.floor(y), Mth.floor(z));
        int packed = LightCoordsUtil.getLightCoords(level, MPOS);
        int block = Math.max(LightCoordsUtil.block(packed), VfxTune.ICE_MIN_BLOCK_LIGHT);
        return LightCoordsUtil.pack(block, LightCoordsUtil.sky(packed));
    }

    /** Top of the ground under (x, top, z), searching down to {@code fallback} - 4; {@code fallback} when there is none. */
    private static double groundY(double x, double top, double z, double fallback) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level == null) {
            return fallback;
        }
        int bx = Mth.floor(x), bz = Mth.floor(z);
        for (int y = Mth.floor(top); y >= Mth.floor(fallback) - 4; y--) {
            MPOS.set(bx, y, bz);
            BlockState st = level.getBlockState(MPOS);
            if (st.isAir()) {
                continue;
            }
            VoxelShape shape = st.getCollisionShape(level, MPOS);
            if (!shape.isEmpty()) {
                return y + shape.max(Direction.Axis.Y);
            }
        }
        return fallback;
    }

    /** Top of a solid block at (x, y, z), or NaN when the point is in the open. */
    private static double solidTop(ClientLevel level, double x, double y, double z) {
        MPOS.set(Mth.floor(x), Mth.floor(y), Mth.floor(z));
        BlockState st = level.getBlockState(MPOS);
        if (st.isAir()) {
            return Double.NaN;
        }
        VoxelShape shape = st.getCollisionShape(level, MPOS);
        if (shape.isEmpty()) {
            return Double.NaN;
        }
        double top = MPOS.getY() + shape.max(Direction.Axis.Y);
        return y <= top ? top : Double.NaN;
    }

    private static LivingEntity nearestLiving(ClientLevel level, double x, double y, double z) {
        double r = 2.0;
        LivingEntity best = null;
        double bestD = r * r;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(x - r, y - r, z - r, x + r, y + r, z + r))) {
            double d = e.distanceToSqr(x, y, z);
            if (e.isAlive() && d <= bestD) {
                best = e;
                bestD = d;
            }
        }
        return best;
    }

    // ------------------------------------------------------------------------------------------------ dragons

    private static Dragon freeDragon() {
        for (Dragon d : DRAGONS) {
            if (!d.live) {
                return d;
            }
        }
        return null;
    }

    /** A dragon (or lance) flying on its own along (vx, vy, vz) per tick for {@code ticks}, then breaking. */
    private static void ghost(boolean lance, double x, double y, double z, float vx, float vy, float vz, float scale, int color, int ticks) {
        Dragon d = freeDragon();
        if (d == null) {
            return;
        }
        startDragon(d, lance, x, y, z, scale, color);
        d.motion = 1;
        d.vx = vx;
        d.vy = vy;
        d.vz = vz;
        d.life = ticks;
    }

    /** Hyorinmaru's Shikai: the dragon coils up round the wielder and breaks at the top. */
    private static void helixDragon(double x, double y, double z, int color) {
        Dragon d = freeDragon();
        if (d == null) {
            return;
        }
        startDragon(d, false, x + VfxTune.ICE_COIL_RADIUS, y + 0.3, z, 0.8f, color);
        d.motion = 2;
        d.cx = x;
        d.cy = y + 0.3;
        d.cz = z;
        d.turn = 0f;
        d.life = VfxTune.ICE_COIL_TICKS;
    }

    private static void startDragon(Dragon d, boolean lance, double x, double y, double z, float scale, int color) {
        d.live = true;
        d.pending = false;
        d.follow = null;
        d.lance = lance;
        d.count = 0;
        d.age = 0;
        d.scale = scale;
        d.color = color;
        d.hx = d.hxo = x;
        d.hy = d.hyo = y;
        d.hz = d.hzo = z;
        d.push(x, y, z);
        d.light = sample(x, y, z);
    }

    private static void tickDragon(Minecraft mc, Dragon d) {
        if (d.pending) {
            Entity e = d.follow;
            if (e == null || e.isRemoved() || e.level() != mc.level) {
                d.live = false;
                d.follow = null;
                return;
            }
            ItemStack item = ((ItemSupplier) e).getItem();
            if (item.isEmpty()) {
                if (++d.age > 5) {
                    d.live = false;
                    d.follow = null;
                }
                return;
            }
            Identifier id = BuiltInRegistries.ITEM.getKey(item.getItem());
            if (ICE_DRAGON_ITEM.equals(id) || RYUSENKA_ITEM.equals(id)) {
                double cy = e.getY() + e.getBbHeight() * 0.5;
                startDragon(d, RYUSENKA_ITEM.equals(id), e.getX(), cy, e.getZ(), 1f, VfxTune.ICE_CYAN);
                d.follow = e;
                d.motion = 0;
                d.life = 20 * 30;
            } else {
                d.live = false;
                d.follow = null;
            }
            return;
        }
        d.hxo = d.hx;
        d.hyo = d.hy;
        d.hzo = d.hz;
        d.age++;
        switch (d.motion) {
            case 0 -> {
                Entity e = d.follow;
                if (e == null || e.isRemoved() || e.level() != mc.level || d.age > d.life) {
                    breakDragon(d);
                    return;
                }
                d.hx = e.getX();
                d.hy = e.getY() + e.getBbHeight() * 0.5;
                d.hz = e.getZ();
            }
            case 1 -> {
                if (d.age > d.life) {
                    breakDragon(d);
                    return;
                }
                d.hx += d.vx;
                d.hy += d.vy;
                d.hz += d.vz;
            }
            default -> {
                if (d.age > d.life) {
                    breakDragon(d);
                    return;
                }
                d.turn += VfxTune.ICE_COIL_TURN;
                float r = VfxTune.ICE_COIL_RADIUS * (1f - 0.35f * d.age / (float) d.life);
                d.hx = d.cx + Mth.cos(d.turn) * r;
                d.hy = d.cy + d.age * VfxTune.ICE_COIL_RISE;
                d.hz = d.cz + Mth.sin(d.turn) * r;
            }
        }
        d.push(d.hx, d.hy, d.hz);
        if ((clock & 3) == 0) {
            d.light = sample(d.hx, d.hy, d.hz);
        }
    }

    /** The dragon goes: every block of it breaks into cube shards where it is; the head bursts; the lance leaves a flower. */
    private static void breakDragon(Dragon d) {
        int segs = d.lance ? VfxTune.ICE_LANCE_SEGMENTS : VfxTune.ICE_DRAGON_SEGMENTS;
        float t = clock;
        for (int i = 0; i < segs; i++) {
            if (!segment(d, i, 1f, t)) {
                break;
            }
            float size = segSize(d, i);
            for (int k = 0; k < 2; k++) {
                shard(SX + (RNG.nextFloat() - 0.5f) * size, SY + (RNG.nextFloat() - 0.5f) * size, SZ + (RNG.nextFloat() - 0.5f) * size,
                        (float) RNG.nextGaussian() * 0.08f + TX * 0.12f, 0.06f + RNG.nextFloat() * 0.1f + TY * 0.12f,
                        (float) RNG.nextGaussian() * 0.08f + TZ * 0.12f, size * 0.55f, RNG.nextFloat() < 0.2f, d.color, randomSprite());
            }
        }
        if (d.count > 0) {
            headFrame(d, 1f);
            float s = d.scale;
            burst(HX, HY, HZ, d.lance ? 10 : 14, 0.3f * s, 0.1f, 0.22f * s, 0.35f, d.color, -TX, -TY, -TZ, 0.3f);
            if (d.lance) {
                flower(d, HX, HY, HZ);
            }
            brokeX = HX;
            brokeY = HY;
            brokeZ = HZ;
            brokeAt = clock;
        }
        d.live = false;
        d.follow = null;
    }

    /** Ryusenka's ice flower where the lance lands: petals of ice opening back along the line of flight. */
    private static void flower(Dragon d, double x, double y, double z) {
        int n = VfxTune.ICE_FLOWER_PETALS;
        float s = d.scale;
        for (int i = 0; i < n; i++) {
            float a = Mth.TWO_PI * i / n;
            float ca = Mth.cos(a), sa = Mth.sin(a);
            float dx = -TX * 0.55f + (SIDE_X * ca + UP_X * sa), dy = -TY * 0.55f + (SIDE_Y * ca + UP_Y * sa),
                    dz = -TZ * 0.55f + (SIDE_Z * ca + UP_Z * sa);
            crystal(x, y, z, dx, dy, dz, 1.7f * s, 0.24f * s, 3, 0, VfxTune.ICE_FLOWER_TICKS, true, d.color, i % 2 == 0 ? BLUE : ICE);
        }
        crystal(x, y, z, -TX, -TY, -TZ, 1.1f * s, 0.3f * s, 2, 0, VfxTune.ICE_FLOWER_TICKS, true, d.color, PACKED);
    }

    // scratch: a dragon's head position and frame (tangent T, side, up), and a segment's position and tangent
    private static double HX, HY, HZ, SX, SY, SZ;
    private static float TX, TY, TZ, SIDE_X, SIDE_Y, SIDE_Z, UP_X, UP_Y, UP_Z;

    /** Head position (interpolated) into HX/HY/HZ and its frame into T, SIDE, UP. */
    private static void headFrame(Dragon d, float pt) {
        HX = Mth.lerp(pt, d.hxo, d.hx);
        HY = Mth.lerp(pt, d.hyo, d.hy);
        HZ = Mth.lerp(pt, d.hzo, d.hz);
        // forward: from the newest older point toward the head
        float tx = 0, ty = 0, tz = 1;
        for (int i = d.count - 2; i >= 0; i--) {
            double ex = HX - d.px[i], ey = HY - d.py[i], ez = HZ - d.pz[i];
            double l = Math.sqrt(ex * ex + ey * ey + ez * ez);
            if (l > 0.05) {
                tx = (float) (ex / l);
                ty = (float) (ey / l);
                tz = (float) (ez / l);
                break;
            }
        }
        if (d.count < 2 && d.motion == 1) {
            float l = Mth.sqrt(d.vx * d.vx + d.vy * d.vy + d.vz * d.vz);
            if (l > 1e-4f) {
                tx = d.vx / l;
                ty = d.vy / l;
                tz = d.vz / l;
            }
        }
        frame(tx, ty, tz);
    }

    /** T = the tangent; SIDE = T x world up (or x when T is vertical); UP = SIDE x T. */
    private static void frame(float tx, float ty, float tz) {
        TX = tx;
        TY = ty;
        TZ = tz;
        float sx = -tz, sy = 0, sz = tx;     // T x (0, 1, 0)
        float l = Mth.sqrt(sx * sx + sz * sz);
        if (l < 1e-3f) {
            sx = 1;
            sz = 0;
            l = 1;
        }
        SIDE_X = sx / l;
        SIDE_Y = sy;
        SIDE_Z = sz / l;
        UP_X = SIDE_Y * TZ - SIDE_Z * TY;
        UP_Y = SIDE_Z * TX - SIDE_X * TZ;
        UP_Z = SIDE_X * TY - SIDE_Y * TX;
    }

    private static float segSize(Dragon d, int i) {
        if (d.lance) {
            return d.scale * Mth.lerp((float) i / VfxTune.ICE_LANCE_SEGMENTS, 0.15f, 0.05f);
        }
        float f = (float) i / (VfxTune.ICE_DRAGON_SEGMENTS - 1);
        return d.scale * Mth.lerp((float) Math.pow(f, 0.85), VfxTune.ICE_DRAGON_HEAD * 0.72f, VfxTune.ICE_DRAGON_TAIL);
    }

    /**
     * Segment {@code i} of a dragon: walks back along its path from the head to the segment's distance and sways it off
     * the line (the serpent's coil). Position into SX/SY/SZ, the frame there into T, SIDE, UP. False when the path is not
     * that long yet (the dragon is still coming out).
     */
    private static boolean segment(Dragon d, int i, float pt, float time) {
        float spacing = d.scale * (d.lance ? 0.45f : VfxTune.ICE_DRAGON_SPACING);
        float want = (d.lance ? 1.5f * d.scale : 0.55f * d.scale) + i * spacing;
        double x0 = Mth.lerp(pt, d.hxo, d.hx), y0 = Mth.lerp(pt, d.hyo, d.hy), z0 = Mth.lerp(pt, d.hzo, d.hz);
        float walked = 0;
        for (int k = d.count - 2; k >= 0; k--) {
            double x1 = d.px[k], y1 = d.py[k], z1 = d.pz[k];
            double ex = x0 - x1, ey = y0 - y1, ez = z0 - z1;
            float l = (float) Math.sqrt(ex * ex + ey * ey + ez * ez);
            if (l > 1e-4f && walked + l >= want) {
                float f = (want - walked) / l;
                SX = x0 - ex * f;
                SY = y0 - ey * f;
                SZ = z0 - ez * f;
                frame((float) ex / l, (float) ey / l, (float) ez / l);
                if (!d.lance) {
                    float amp = d.scale * VfxTune.ICE_DRAGON_SWAY * Math.min(1f, i / 4f);
                    float a = time * 0.32f - i * 0.55f, b = time * 0.23f - i * 0.4f;
                    float sw = Mth.sin(a) * amp, up = Mth.cos(b) * amp * 0.5f;
                    SX += SIDE_X * sw + UP_X * up;
                    SY += SIDE_Y * sw + UP_Y * up;
                    SZ += SIDE_Z * sw + UP_Z * up;
                }
                return true;
            }
            walked += l;
            x0 = x1;
            y0 = y1;
            z0 = z1;
        }
        return false;
    }

    // ------------------------------------------------------------------------------------------------ wings

    private static void wings(Entity owner, int keep, float scale, int color) {
        Wings free = null;
        for (Wings w : WINGS) {
            if (w.live && w.owner == owner) {
                w.keep = Math.max(w.keep, keep);
                w.fold = 0;
                return;
            }
            if (!w.live && free == null) {
                free = w;
            }
        }
        if (free == null) {
            return;
        }
        free.live = true;
        free.owner = owner;
        free.keep = keep;
        free.age = 0;
        free.fold = 0;
        free.scale = scale;
        free.color = color;
        free.light = sample(owner.getX(), owner.getY() + 1, owner.getZ());
    }

    private static void tickWings(Minecraft mc, Wings w) {
        Entity e = w.owner;
        if (e == null || e.isRemoved() || e.level() != mc.level) {
            w.live = false;
            w.owner = null;
            return;
        }
        w.age++;
        if (w.fold > 0) {
            if (--w.fold == 0) {
                breakWings(w);
            }
        } else if (--w.keep <= 0) {
            w.fold = VfxTune.ICE_WING_UNFOLD;
        }
        if ((clock & 3) == 0) {
            w.light = sample(e.getX(), e.getY() + 1.2, e.getZ());
        }
    }

    /** Folded wings break: a few shards off every feather. */
    private static void breakWings(Wings w) {
        Entity e = w.owner;
        double s = e.getBbHeight() / 1.8 * w.scale;
        for (int i = 0; i < 2 * VfxTune.ICE_WING_FEATHERS; i++) {
            shard(e.getX() + (RNG.nextFloat() - 0.5f) * 1.4f * s, e.getY() + (0.9 + RNG.nextFloat() * 1.2) * s,
                    e.getZ() + (RNG.nextFloat() - 0.5f) * 1.4f * s, (float) RNG.nextGaussian() * 0.06f, 0.05f,
                    (float) RNG.nextGaussian() * 0.06f, 0.1f, RNG.nextFloat() < 0.5f, w.color, randomSprite());
        }
        w.live = false;
        w.owner = null;
    }

    /** Whoever holds Daiguren Hyorinmaru wears the crystal wings (kept a few ticks at a time). */
    private static void watchHolders(ClientLevel level, Minecraft mc) {
        java.util.List<AbstractClientPlayer> players = level.players();
        for (int i = 0; i < players.size(); i++) {
            AbstractClientPlayer player = players.get(i);
            if (player.isSpectator() || (mc.player != null && player != mc.player && player.isInvisibleTo(mc.player))) {
                continue;
            }
            ItemStack held = player.getMainHandItem();
            if (held.isEmpty() || !DAIGUREN_ID.equals(BuiltInRegistries.ITEM.getKey(held.getItem()))) {
                continue;
            }
            if (player.distanceToSqr(camX, camY, camZ) > VfxTune.CULL_DISTANCE * VfxTune.CULL_DISTANCE) {
                continue;
            }
            wings(player, 6, 1f, VfxTune.ICE_CYAN);
        }
    }

    // ================================================================================================ tick

    public static void tick() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != lastLevel) {
            lastLevel = mc.level;
            clear();
        }
        if (mc.level == null || mc.isPaused() || VfxMoment.frozen()) {
            return;
        }
        clock++;
        ClientLevel level = mc.level;
        for (int i = 0; i < PIECES.length; i++) {
            Piece p = PIECES[i];
            if (p.live) {
                tickPiece(level, p, i);
            }
        }
        for (Dragon d : DRAGONS) {
            if (d.live) {
                tickDragon(mc, d);
            }
        }
        watchHolders(level, mc);
        for (Wings w : WINGS) {
            if (w.live) {
                tickWings(mc, w);
            }
        }
    }

    private static void tickPiece(ClientLevel level, Piece p, int index) {
        p.xo = p.x;
        p.yo = p.y;
        p.zo = p.z;
        p.angO = p.ang;
        p.age++;
        if (p.age >= p.life) {
            if (p.shatter) {
                breakPiece(p);
            }
            p.live = false;
            return;
        }
        if (p.fixed || p.age < 0) {
            return;
        }
        p.vy -= p.gravity;
        p.vx *= VfxTune.ICE_DRAG;
        p.vy *= VfxTune.ICE_DRAG;
        p.vz *= VfxTune.ICE_DRAG;
        p.x += p.vx;
        p.y += p.vy;
        p.z += p.vz;
        p.ang += p.spin;
        if (p.aligned) {
            // an icicle: breaks on the first solid block its point meets
            float l = Math.max(1e-4f, Mth.sqrt(p.vx * p.vx + p.vy * p.vy + p.vz * p.vz));
            float reach = p.hy + p.tipTop;
            double tx = p.x + p.vx / l * reach, ty = p.y + p.vy / l * reach, tz = p.z + p.vz / l * reach;
            if (!Double.isNaN(solidTop(level, tx, ty, tz))) {
                breakPiece(p);
                p.live = false;
                return;
            }
        } else if (p.vy <= 0) {
            float r = p.shape == BOX ? (p.hx + p.hy + p.hz) * 0.3f : (p.hx + p.hz) * 0.6f;
            double top = solidTop(level, p.x, p.y - r, p.z);
            if (!Double.isNaN(top) && p.yo - r >= top - 0.75) {
                p.y = top + r;
                if (p.vy < -0.07f) {
                    p.vy = -p.vy * VfxTune.ICE_BOUNCE;
                    p.spin = p.spin * 0.6f + (RNG.nextFloat() - 0.5f) * 0.25f;
                } else {
                    p.vy = 0;
                    p.spin *= 0.5f;
                }
                p.vx *= VfxTune.ICE_FRICTION;
                p.vz *= VfxTune.ICE_FRICTION;
            }
        }
        if (((clock + index) & 3) == 0) {
            p.light = sample(p.x, p.y, p.z);
        }
    }

    static void clear() {
        for (Piece p : PIECES) {
            p.live = false;
        }
        for (Dragon d : DRAGONS) {
            d.live = false;
            d.follow = null;
        }
        for (Wings w : WINGS) {
            w.live = false;
            w.owner = null;
        }
    }

    /** Live pieces, dragons and wing pairs (for the demo command's line). */
    static int[] counts(int[] out) {
        int p = 0, d = 0, w = 0;
        for (Piece x : PIECES) {
            p += x.live ? 1 : 0;
        }
        for (Dragon x : DRAGONS) {
            d += x.live && !x.pending ? 1 : 0;
        }
        for (Wings x : WINGS) {
            w += x.live ? 1 : 0;
        }
        out[0] = p;
        out[1] = d;
        out[2] = w;
        return out;
    }

    private static boolean anyLive() {
        for (Piece x : PIECES) {
            if (x.live) {
                return true;
            }
        }
        for (Dragon x : DRAGONS) {
            if (x.live && !x.pending) {
                return true;
            }
        }
        for (Wings x : WINGS) {
            if (x.live) {
                return true;
            }
        }
        return false;
    }

    // ================================================================================================ frame

    public static void onExtract(ExtractLevelRenderStateEvent event) {
        Vec3 cam = event.getCamera().position();
        camX = cam.x;
        camY = cam.y;
        camZ = cam.z;
        partial = VfxMoment.frozen() ? 1f : event.getDeltaTracker().getGameTimeDeltaPartialTick(false);
    }

    private static RenderType iceType;
    private static final SubmitNodeCollector.CustomGeometryRenderer ICE_PASS = (pose, buffer) -> draw(buffer, false);
    private static final SubmitNodeCollector.CustomGeometryRenderer GLINT_PASS = (pose, buffer) -> draw(buffer, true);

    public static void onSubmit(SubmitCustomGeometryEvent event) {
        if (!anyLive()) {
            return;
        }
        TextureAtlas atlas = Minecraft.getInstance().getAtlasManager().getAtlasOrThrow(AtlasIds.BLOCKS);
        for (int i = 0; i < SPRITES.length; i++) {
            SPRITES[i] = atlas.getSprite(SPRITE_IDS[i]);
        }
        if (iceType == null) {
            iceType = RenderTypes.entityTranslucent(TextureAtlas.LOCATION_BLOCKS, false);
        }
        PoseStack poseStack = event.getPoseStack();
        SubmitNodeCollector collector = event.getSubmitNodeCollector();
        collector.submitCustomGeometry(poseStack, iceType, ICE_PASS);
        collector.submitCustomGeometry(poseStack, VfxRender.meshGlow(), GLINT_PASS);
    }

    // per-draw state
    private static VertexConsumer buf;
    private static boolean glintPass;

    private static void draw(VertexConsumer b, boolean glint) {
        buf = b;
        glintPass = glint;
        float now = clock + partial;
        for (Piece p : PIECES) {
            if (p.live && p.age >= 0) {
                drawPiece(p, now);
            }
        }
        for (Dragon d : DRAGONS) {
            if (d.live && !d.pending && d.count > 0) {
                drawDragon(d, now);
            }
        }
        Minecraft mc = Minecraft.getInstance();
        boolean firstPerson = mc.options.getCameraType().isFirstPerson();
        for (Wings w : WINGS) {
            if (w.live && !(firstPerson && w.owner == mc.getCameraEntity())) {
                drawWings(w, now);
            }
        }
        buf = null;
    }

    private static boolean far(double x, double y, double z) {
        double dx = x - camX, dy = y - camY, dz = z - camZ;
        return dx * dx + dy * dy + dz * dz > VfxTune.ICE_DRAW_DISTANCE * VfxTune.ICE_DRAW_DISTANCE;
    }

    private static void drawPiece(Piece p, float now) {
        double x = Mth.lerp(partial, p.xo, p.x), y = Mth.lerp(partial, p.yo, p.y), z = Mth.lerp(partial, p.zo, p.z);
        if (far(x, y, z)) {
            return;
        }
        float left = p.life - (p.age + partial);
        float fade = p.shatter ? 1f : Math.clamp(left / VfxTune.ICE_FADE_TICKS, 0f, 1f);
        float shrink = p.shatter ? 1f : 0.55f + 0.45f * fade;
        if (p.fixed) {
            float g = grown(p, partial);
            if (g <= 0.01f) {
                return;
            }
            basisYX(p.dx, p.dy, p.dz, p.qx, p.qy, p.qz);
            float half = p.hy * g;
            prism(x + BY[0] * half, y + BY[1] * half, z + BY[2] * half, p.hx * Math.min(1f, 0.4f + g), p.hz * Math.min(1f, 0.4f + g),
                    half, p.tipTop * g, 0f, p.sides, p.twist, p.sprite, p.color, p.light, fade);
            return;
        }
        if (p.aligned) {
            basisYX(p.vx, p.vy, p.vz, 0f, 1f, 0f);
            rotateAboutY(p.twist + p.spin * now);
        } else {
            axisAngle(p.ax, p.ay, p.az, Mth.lerp(partial, p.angO, p.ang));
        }
        if (p.shape == BOX) {
            box(x, y, z, p.hx * shrink, p.hy * shrink, p.hz * shrink, p.su, p.sv, p.sprite, p.color, p.light, fade);
        } else {
            prism(x, y, z, p.hx * shrink, p.hz * shrink, p.hy * shrink, p.tipTop * shrink, p.tipBottom * shrink, p.sides, p.twist,
                    p.sprite, p.color, p.light, fade);
        }
    }

    private static void drawDragon(Dragon d, float now) {
        headFrame(d, partial);
        if (far(HX, HY, HZ)) {
            return;
        }
        // the head's frame is overwritten by segment(): keep it
        double hx = HX, hy = HY, hz = HZ;
        float tx = TX, ty = TY, tz = TZ, sx = SIDE_X, sy = SIDE_Y, sz = SIDE_Z, ux = UP_X, uy = UP_Y, uz = UP_Z;
        float s = d.scale;
        // emerging: grows in over the first ticks
        float in = Math.min(1f, (d.age + partial) / 4f);
        int segs = d.lance ? VfxTune.ICE_LANCE_SEGMENTS : VfxTune.ICE_DRAGON_SEGMENTS;
        for (int i = 0; i < segs; i++) {
            if (!segment(d, i, partial, now)) {
                break;
            }
            float size = segSize(d, i) * in;
            int a = (i % MAX_SEGMENTS) * 3;
            axisAngle(SEG_AXIS[a], SEG_AXIS[a + 1], SEG_AXIS[a + 2], now * VfxTune.ICE_DRAGON_TUMBLE * (1f + (i % 3) * 0.3f) + i * 1.7f);
            box(SX, SY, SZ, size, size * 0.9f, size, (i * 0.37f) % 1f, (i * 0.61f) % 1f, i % 3 == 0 ? PACKED : ICE, d.color, d.light, 1f);
            if (!d.lance && i >= 1 && i < segs - 3 && i % 2 == 1) {
                // a dorsal crystal on every other block, raked back
                float dx = UP_X - TX * 0.7f, dy = UP_Y - TY * 0.7f, dz = UP_Z - TZ * 0.7f;
                float len = size * 2.2f;
                basisYX(dx, dy, dz, SIDE_X, SIDE_Y, SIDE_Z);
                double bx = SX + UP_X * size * 0.6, by = SY + UP_Y * size * 0.6, bz = SZ + UP_Z * size * 0.6;
                prism(bx + BY[0] * len * 0.3, by + BY[1] * len * 0.3, bz + BY[2] * len * 0.3, size * 0.32f, size * 0.14f,
                        len * 0.3f, len * 0.4f, 0f, 4, 0f, BLUE, d.color, d.light, 1f);
            }
        }
        TX = tx;
        TY = ty;
        TZ = tz;
        SIDE_X = sx;
        SIDE_Y = sy;
        SIDE_Z = sz;
        UP_X = ux;
        UP_Y = uy;
        UP_Z = uz;
        if (d.lance) {
            drawLance(hx, hy, hz, s * in, d, now);
        } else {
            drawHead(hx, hy, hz, s * in, d, now);
        }
    }

    /** Sets the basis from the head frame: X = SIDE, Y = UP, Z = T. */
    private static void headBasis() {
        BX[0] = SIDE_X;
        BX[1] = SIDE_Y;
        BX[2] = SIDE_Z;
        BY[0] = UP_X;
        BY[1] = UP_Y;
        BY[2] = UP_Z;
        BZ[0] = TX;
        BZ[1] = TY;
        BZ[2] = TZ;
    }

    /** A dragon's head built of ice: skull, snout, a jaw that works, two swept horns, two long barbels and a crest. */
    private static void drawHead(double x, double y, double z, float s, Dragon d, float now) {
        float h = VfxTune.ICE_DRAGON_HEAD * s;
        int c = d.color, light = d.light;
        headBasis();
        box(x, y, z, h * 0.75f, h * 0.62f, h * 0.85f, 0.1f, 0.2f, PACKED, c, light, 1f);
        headBasis();
        box(x + TX * h * 1.1 + UP_X * h * 0.05, y + TY * h * 1.1 + UP_Y * h * 0.05, z + TZ * h * 1.1 + UP_Z * h * 0.05,
                h * 0.5f, h * 0.36f, h * 0.65f, 0.5f, 0.4f, ICE, c, light, 1f);
        float open = 0.12f + 0.1f * Mth.sin(now * 0.45f);
        headBasis();
        box(x + TX * h * 0.95 - UP_X * h * (0.5 + open), y + TY * h * 0.95 - UP_Y * h * (0.5 + open),
                z + TZ * h * 0.95 - UP_Z * h * (0.5 + open), h * 0.42f, h * 0.14f, h * 0.65f, 0.3f, 0.7f, ICE, c, light, 1f);
        for (int side = -1; side <= 1; side += 2) {
            // horns: from the back of the skull, swept back and up and a little out
            float dx = -TX + UP_X * 0.75f + SIDE_X * 0.35f * side, dy = -TY + UP_Y * 0.75f + SIDE_Y * 0.35f * side,
                    dz = -TZ + UP_Z * 0.75f + SIDE_Z * 0.35f * side;
            float len = h * 2.4f;
            basisYX(dx, dy, dz, SIDE_X, SIDE_Y, SIDE_Z);
            double bx = x + UP_X * h * 0.45 - TX * h * 0.4 + SIDE_X * h * 0.4 * side;
            double by = y + UP_Y * h * 0.45 - TY * h * 0.4 + SIDE_Y * h * 0.4 * side;
            double bz = z + UP_Z * h * 0.45 - TZ * h * 0.4 + SIDE_Z * h * 0.4 * side;
            prism(bx + BY[0] * len * 0.3, by + BY[1] * len * 0.3, bz + BY[2] * len * 0.3, h * 0.17f, h * 0.17f, len * 0.3f, len * 0.45f,
                    0f, 6, 0f, BLUE, c, light, 1f);
            // barbels: from the snout's sides, trailing back and out, drooping
            float wave = Mth.sin(now * 0.3f + side) * 0.25f;
            float bdx = -TX * 0.8f + SIDE_X * side - UP_X * (0.35f + wave), bdy = -TY * 0.8f + SIDE_Y * side - UP_Y * (0.35f + wave),
                    bdz = -TZ * 0.8f + SIDE_Z * side - UP_Z * (0.35f + wave);
            float blen = h * 2.2f;
            basisYX(bdx, bdy, bdz, UP_X, UP_Y, UP_Z);
            double wx = x + TX * h * 1.5 + SIDE_X * h * 0.45 * side, wy = y + TY * h * 1.5 + SIDE_Y * h * 0.45 * side,
                    wz = z + TZ * h * 1.5 + SIDE_Z * h * 0.45 * side;
            prism(wx + BY[0] * blen * 0.35, wy + BY[1] * blen * 0.35, wz + BY[2] * blen * 0.35, h * 0.06f, h * 0.06f, blen * 0.35f,
                    blen * 0.3f, 0f, 4, 0.4f, ICE, c, light, 1f);
        }
        // a crest of three crystals down the back of the head
        for (int k = 0; k < 3; k++) {
            float dx = UP_X - TX * 0.9f, dy = UP_Y - TY * 0.9f, dz = UP_Z - TZ * 0.9f;
            float len = h * (1.3f - k * 0.3f);
            basisYX(dx, dy, dz, SIDE_X, SIDE_Y, SIDE_Z);
            double bx = x + UP_X * h * 0.5 - TX * h * (0.2 + k * 0.5), by = y + UP_Y * h * 0.5 - TY * h * (0.2 + k * 0.5),
                    bz = z + UP_Z * h * 0.5 - TZ * h * (0.2 + k * 0.5);
            prism(bx + BY[0] * len * 0.3, by + BY[1] * len * 0.3, bz + BY[2] * len * 0.3, h * 0.2f, h * 0.08f, len * 0.3f, len * 0.4f,
                    0f, 4, 0f, ICE, c, light, 1f);
        }
    }

    /** Ryusenka's lance: a long crystal point with four fins at its back. */
    private static void drawLance(double x, double y, double z, float s, Dragon d, float now) {
        int c = d.color, light = d.light;
        float len = VfxTune.ICE_LANCE_LENGTH * s;
        float r = VfxTune.ICE_LANCE_RADIUS * s;
        basisYX(TX, TY, TZ, UP_X, UP_Y, UP_Z);
        rotateAboutY(now * 0.2f);
        float body = len * 0.3f;
        prism(x - TX * body * 0.7, y - TY * body * 0.7, z - TZ * body * 0.7, r, r, body, len * 0.38f, len * 0.08f, 6, 0f, BLUE, c, light, 1f);
        for (int k = 0; k < 4; k++) {
            float a = k * Mth.HALF_PI + now * 0.2f;
            float ox = SIDE_X * Mth.cos(a) + UP_X * Mth.sin(a), oy = SIDE_Y * Mth.cos(a) + UP_Y * Mth.sin(a),
                    oz = SIDE_Z * Mth.cos(a) + UP_Z * Mth.sin(a);
            float fl = len * 0.32f;
            basisYX(-TX + ox * 0.8f, -TY + oy * 0.8f, -TZ + oz * 0.8f, TX, TY, TZ);
            double bx = x - TX * body * 1.5 + ox * r, by = y - TY * body * 1.5 + oy * r, bz = z - TZ * body * 1.5 + oz * r;
            prism(bx + BY[0] * fl * 0.3, by + BY[1] * fl * 0.3, bz + BY[2] * fl * 0.3, r * 0.5f, r * 0.18f, fl * 0.3f, fl * 0.4f, 0f, 4, 0f,
                    ICE, c, light, 1f);
        }
    }

    private static void drawWings(Wings w, float now) {
        Entity e = w.owner;
        double x = Mth.lerp(partial, e.xo, e.getX()), y = Mth.lerp(partial, e.yo, e.getY()), z = Mth.lerp(partial, e.zo, e.getZ());
        if (far(x, y, z)) {
            return;
        }
        float yawDeg = e instanceof LivingEntity le ? Mth.rotLerp(partial, le.yBodyRotO, le.yBodyRot) : e.getYRot();
        float yaw = yawDeg * Mth.DEG_TO_RAD;
        float fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        float rx = -Mth.cos(yaw), rz = -Mth.sin(yaw);
        float s = e.getBbHeight() / 1.8f * w.scale;
        float open = Math.min(1f, (w.age + partial) / VfxTune.ICE_WING_UNFOLD);
        open = 1f - (1f - open) * (1f - open);
        if (w.fold > 0) {
            open *= Math.max(0f, (w.fold - partial) / VfxTune.ICE_WING_UNFOLD);
        }
        if (open <= 0.01f) {
            return;
        }
        int c = w.color, light = w.light;
        int n = VfxTune.ICE_WING_FEATHERS;
        float flap = Mth.sin(now * 0.11f) * 5f * Mth.DEG_TO_RAD;
        for (int side = -1; side <= 1; side += 2) {
            double ox = x + 0 - fx * 0.22 * s + rx * 0.18 * s * side, oy = y + 1.3 * s, oz = z - fz * 0.22 * s + rz * 0.18 * s * side;
            for (int i = 0; i < n; i++) {
                float t = (float) i / (n - 1);
                float th = Mth.lerp(t, 14f, 128f) * Mth.DEG_TO_RAD * (0.3f + 0.7f * open) + flap * (1f - 0.5f * t);
                float ct = Mth.cos(th), st = Mth.sin(th);
                // in the plane of up and the outward side, swept back
                float dx = rx * side * st - fx * 0.45f, dy = ct, dz = rz * side * st - fz * 0.45f;
                float px = rx * side * ct, py = -st, pz = rz * side * ct;     // across the feather, in the wing's plane
                float len = s * Mth.lerp(t, 2.4f, 1.15f) * (0.25f + 0.75f * open);
                basisYX(dx, dy, dz, px, py, pz);
                double bx = ox + BY[0] * 0.12 * s, by = oy + BY[1] * 0.12 * s, bz = oz + BY[2] * 0.12 * s;
                float body = len * 0.36f;
                prism(bx + BY[0] * body, by + BY[1] * body, bz + BY[2] * body, 0.15f * s, 0.045f * s, body, len * 0.28f, 0f, 6, 0f,
                        i % 3 == 0 ? BLUE : i % 3 == 1 ? ICE : PACKED, c, light, 1f);
            }
        }
        // the tail: links of ice from the small of the back down to the ground, swaying
        double tx = x - fx * 0.3 * s, ty = y + 0.95 * s, tz = z - fz * 0.3 * s;
        int links = VfxTune.ICE_TAIL_LINKS;
        for (int k = 0; k < links; k++) {
            float phi = Mth.lerp((float) k / Math.max(1, links - 1), 30f, 62f) * Mth.DEG_TO_RAD;
            float sway = Mth.sin(now * 0.08f + k * 0.6f) * 0.25f;
            float dx = -fx * Mth.cos(phi) + rx * sway, dy = -Mth.sin(phi), dz = -fz * Mth.cos(phi) + rz * sway;
            float len = 0.55f * s * (1f - k * 0.12f) * (0.3f + 0.7f * open);
            float r = 0.14f * s * (1f - k * 0.15f);
            basisYX(dx, dy, dz, rx, 0f, rz);
            boolean last = k == links - 1;
            prism(tx + BY[0] * len * 0.5, ty + BY[1] * len * 0.5, tz + BY[2] * len * 0.5, r, r * 0.8f, len * 0.5f,
                    last ? len * 0.8f : r * 0.4f, r * 0.4f, 6, k * 0.5f, k % 2 == 0 ? ICE : BLUE, c, light, 1f);
            tx += BY[0] * len * 0.92;
            ty += BY[1] * len * 0.92;
            tz += BY[2] * len * 0.92;
        }
    }

    // ================================================================================================ geometry

    // the current basis (columns): a shape's local X, Y and Z in world space
    private static final float[] BX = new float[3];
    private static final float[] BY = new float[3];
    private static final float[] BZ = new float[3];

    /** Basis from an axis-angle rotation (Rodrigues); (ax, ay, az) is unit. */
    private static void axisAngle(float x, float y, float z, float ang) {
        float c = Mth.cos(ang), s = Mth.sin(ang), t = 1f - c;
        BX[0] = c + x * x * t;
        BX[1] = y * x * t + z * s;
        BX[2] = z * x * t - y * s;
        BY[0] = x * y * t - z * s;
        BY[1] = c + y * y * t;
        BY[2] = z * y * t + x * s;
        BZ[0] = x * z * t + y * s;
        BZ[1] = y * z * t - x * s;
        BZ[2] = c + z * z * t;
    }

    /** Y along (dx, dy, dz); X toward the hint, made square to Y; Z = X x Y. */
    private static void basisYX(float dx, float dy, float dz, float hx, float hy, float hz) {
        float l = Mth.sqrt(dx * dx + dy * dy + dz * dz);
        if (l < 1e-5f) {
            dx = 0;
            dy = 1;
            dz = 0;
            l = 1;
        }
        dx /= l;
        dy /= l;
        dz /= l;
        float k = hx * dx + hy * dy + hz * dz;
        float xx = hx - dx * k, xy = hy - dy * k, xz = hz - dz * k;
        float xl = Mth.sqrt(xx * xx + xy * xy + xz * xz);
        if (xl < 1e-4f) {
            // the hint is along the axis: take any square direction
            if (Math.abs(dy) < 0.9f) {
                xx = dz;
                xy = 0;
                xz = -dx;
            } else {
                xx = 1;
                xy = 0;
                xz = 0;
            }
            k = xx * dx + xy * dy + xz * dz;
            xx -= dx * k;
            xy -= dy * k;
            xz -= dz * k;
            xl = Math.max(1e-5f, Mth.sqrt(xx * xx + xy * xy + xz * xz));
        }
        BX[0] = xx / xl;
        BX[1] = xy / xl;
        BX[2] = xz / xl;
        BY[0] = dx;
        BY[1] = dy;
        BY[2] = dz;
        BZ[0] = BX[1] * dz - BX[2] * dy;
        BZ[1] = BX[2] * dx - BX[0] * dz;
        BZ[2] = BX[0] * dy - BX[1] * dx;
    }

    /** Turns the basis's X and Z round its Y by {@code a}. */
    private static void rotateAboutY(float a) {
        float c = Mth.cos(a), s = Mth.sin(a);
        for (int i = 0; i < 3; i++) {
            float x = BX[i], z = BZ[i];
            BX[i] = x * c + z * s;
            BZ[i] = -x * s + z * c;
        }
    }

    // the face being emitted: four corners
    private static final double[] Q = new double[12];
    private static final int MAX_SIDES = 8;
    private static final int MAX_RINGS = 9;
    private static final double[] RING = new double[MAX_RINGS * MAX_SIDES * 3];

    /** A box of half extents (hx, hy, hz) along the current basis, centred on (x, y, z). */
    private static void box(double x, double y, double z, float hx, float hy, float hz, float su, float sv, int sprite, int color,
                            int light, float fade) {
        for (int axis = 0; axis < 3; axis++) {
            for (int sign = -1; sign <= 1; sign += 2) {
                // the face's normal axis n, and the two axes spanning it
                float[] n = axis == 0 ? BX : axis == 1 ? BY : BZ;
                float[] a = axis == 0 ? BY : axis == 1 ? BZ : BX;
                float[] b = axis == 0 ? BZ : axis == 1 ? BX : BY;
                float hn = axis == 0 ? hx : axis == 1 ? hy : hz;
                float ha = axis == 0 ? hy : axis == 1 ? hz : hx;
                float hb = axis == 0 ? hz : axis == 1 ? hx : hy;
                double fx = x + n[0] * hn * sign, fy = y + n[1] * hn * sign, fz = z + n[2] * hn * sign;
                corner(0, fx, fy, fz, a, -ha, b, -hb);
                corner(1, fx, fy, fz, a, ha, b, -hb);
                corner(2, fx, fy, fz, a, ha, b, hb);
                corner(3, fx, fy, fz, a, -ha, b, hb);
                float us = Math.min(1f, ha * 2f), vs = Math.min(1f, hb * 2f);
                float u0 = ((su + axis * 0.31f) % 1f) * (1f - us), v0 = ((sv + (sign + 1) * 0.23f) % 1f) * (1f - vs);
                emit(x, y, z, sprite, u0, u0 + us, v0, v0 + vs, color, light, fade);
            }
        }
    }

    private static void corner(int i, double x, double y, double z, float[] a, float ka, float[] b, float kb) {
        Q[i * 3] = x + a[0] * ka + b[0] * kb;
        Q[i * 3 + 1] = y + a[1] * ka + b[1] * kb;
        Q[i * 3 + 2] = z + a[2] * ka + b[2] * kb;
    }

    /**
     * A crystal prism along the current basis's Y, centred on (x, y, z): {@code sides} faces round an ellipse of radii
     * (rx, rz), body from -half to +half, a point of {@code tipTop} above and {@code tipBottom} below (0: a flat cap).
     */
    private static void prism(double x, double y, double z, float rx, float rz, float half, float tipTop, float tipBottom, int sides,
                              float twist, int sprite, int color, int light, float fade) {
        int n = Math.clamp(sides, 3, MAX_SIDES);
        float r = Math.max(rx, rz);
        int segs = Math.clamp((int) Math.ceil(2f * half / Math.max(0.5f, r * 4f)), 1, MAX_RINGS - 1);
        for (int j = 0; j <= segs; j++) {
            float yy = -half + 2f * half * j / segs;
            for (int k = 0; k < n; k++) {
                float a = twist + Mth.TWO_PI * k / n;
                float lx = rx * Mth.cos(a), lz = rz * Mth.sin(a);
                int o = (j * MAX_SIDES + k) * 3;
                RING[o] = x + BX[0] * lx + BY[0] * yy + BZ[0] * lz;
                RING[o + 1] = y + BX[1] * lx + BY[1] * yy + BZ[1] * lz;
                RING[o + 2] = z + BX[2] * lx + BY[2] * yy + BZ[2] * lz;
            }
        }
        float chord = 2f * r * Mth.sin(Mth.PI / n);
        float us = Math.min(1f, chord), vs = Math.min(1f, 2f * half / segs);
        for (int j = 0; j < segs; j++) {
            for (int k = 0; k < n; k++) {
                int k1 = (k + 1) % n;
                ring(0, j, k);
                ring(1, j, k1);
                ring(2, j + 1, k1);
                ring(3, j + 1, k);
                float u0 = ((k * 0.37f + twist) % 1f) * (1f - us), v0 = ((j * 0.29f + twist * 0.5f) % 1f) * (1f - vs);
                emit(x, y, z, sprite, u0, u0 + us, v0, v0 + vs, color, light, fade);
            }
        }
        cap(x, y, z, segs, n, half, tipTop, sprite, color, light, fade, us);
        cap(x, y, z, 0, n, -half, -tipBottom, sprite, color, light, fade, us);
    }

    private static void ring(int slot, int j, int k) {
        int o = (j * MAX_SIDES + k) * 3;
        Q[slot * 3] = RING[o];
        Q[slot * 3 + 1] = RING[o + 1];
        Q[slot * 3 + 2] = RING[o + 2];
    }

    /** The end of a prism at ring {@code j}: a point {@code tip} along Y from the ring's centre (a flat fan when tip is 0). */
    private static void cap(double x, double y, double z, int j, int n, float at, float tip, int sprite, int color, int light,
                            float fade, float us) {
        float k = at + tip;
        double apx = x + BY[0] * k, apy = y + BY[1] * k, apz = z + BY[2] * k;
        float vs = Math.min(1f, Math.max(0.25f, Math.abs(tip)));
        for (int i = 0; i < n; i++) {
            int i1 = (i + 1) % n;
            ring(0, j, i);
            ring(1, j, i1);
            Q[6] = apx;
            Q[7] = apy;
            Q[8] = apz;
            Q[9] = apx;
            Q[10] = apy;
            Q[11] = apz;
            float u0 = ((i * 0.41f) % 1f) * (1f - us);
            emit(x, y, z, sprite, u0, u0 + us, 0f, vs, color, light, fade);
        }
    }

    private static final float GLINT_V0 = 2 / 256f;
    private static final float GLINT_VM = 16 / 256f;
    private static final float GLINT_V1 = 30 / 256f;

    /**
     * Emits the face in Q (corners 0..3; a triangle repeats its last corner) for the pass being drawn. The normal comes
     * from the corners and is turned away from the shape's centre (cx, cy, cz), so winding never matters (the ice pass is
     * two-sided anyway).
     */
    private static void emit(double cx, double cy, double cz, int sprite, float uA, float uB, float vA, float vB, int color, int light,
                             float fade) {
        double ex1 = Q[6] - Q[0], ey1 = Q[7] - Q[1], ez1 = Q[8] - Q[2];
        double ex2 = Q[9] - Q[3], ey2 = Q[10] - Q[4], ez2 = Q[11] - Q[5];
        double nx = ey1 * ez2 - ez1 * ey2, ny = ez1 * ex2 - ex1 * ez2, nz = ex1 * ey2 - ey1 * ex2;
        double nl = Math.sqrt(nx * nx + ny * ny + nz * nz);
        if (nl < 1e-10) {
            return;
        }
        nx /= nl;
        ny /= nl;
        nz /= nl;
        double fcx = (Q[0] + Q[3] + Q[6] + Q[9]) * 0.25, fcy = (Q[1] + Q[4] + Q[7] + Q[10]) * 0.25, fcz = (Q[2] + Q[5] + Q[8] + Q[11]) * 0.25;
        if ((fcx - cx) * nx + (fcy - cy) * ny + (fcz - cz) * nz < 0) {
            nx = -nx;
            ny = -ny;
            nz = -nz;
        }
        VertexConsumer b = buf;
        if (!glintPass) {
            TextureAtlasSprite s = SPRITES[sprite];
            if (s == null) {
                return;
            }
            int argb = argb(tint(color), VfxTune.ICE_ALPHA * fade);
            float u0 = s.getU(uA), u1 = s.getU(uB), v0 = s.getV(vA), v1 = s.getV(vB);
            float fnx = (float) nx, fny = (float) ny, fnz = (float) nz;
            int ov = OverlayTexture.NO_OVERLAY;
            b.addVertex((float) (Q[0] - camX), (float) (Q[1] - camY), (float) (Q[2] - camZ), argb, u0, v0, ov, light, fnx, fny, fnz);
            b.addVertex((float) (Q[3] - camX), (float) (Q[4] - camY), (float) (Q[5] - camZ), argb, u1, v0, ov, light, fnx, fny, fnz);
            b.addVertex((float) (Q[6] - camX), (float) (Q[7] - camY), (float) (Q[8] - camZ), argb, u1, v1, ov, light, fnx, fny, fnz);
            b.addVertex((float) (Q[9] - camX), (float) (Q[10] - camY), (float) (Q[11] - camZ), argb, u0, v1, ov, light, fnx, fny, fnz);
            return;
        }
        // glint: a Blinn sheen toward the sky light and a cold rim where the face is seen edge-on
        double vx = camX - fcx, vy = camY - fcy, vz = camZ - fcz;
        double vl = Math.sqrt(vx * vx + vy * vy + vz * vz);
        if (vl < 1e-6) {
            return;
        }
        vx /= vl;
        vy /= vl;
        vz /= vl;
        double hx = LX + vx, hy = LY + vy, hz = LZ + vz;
        double hl = Math.sqrt(hx * hx + hy * hy + hz * hz);
        double spec = hl < 1e-6 ? 0 : Math.max(0, (nx * hx + ny * hy + nz * hz) / hl);
        spec = Math.pow(spec, VfxTune.ICE_GLINT_POWER) * VfxTune.ICE_GLINT;
        double ndv = Math.abs(nx * vx + ny * vy + nz * vz);
        double rim = (1 - ndv) * (1 - ndv) * (1 - ndv) * VfxTune.ICE_RIM;
        double k = (spec + rim) * fade;
        if (k < 0.03) {
            return;
        }
        // the rim leans cold cyan, the sheen white
        float w = (float) (spec / Math.max(1e-6, spec + rim));
        int rgb = lerpRgb(VfxTune.ICE_CYAN, 0xFFFFFF, w);
        int argb = argb(rgb, (float) Math.min(1.0, k));
        // lifted off the face so it never fights the ice for depth; the soft band's bright middle runs corner 1 to corner 3
        double off = 0.004;
        double ox = nx * off - camX, oy = ny * off - camY, oz = nz * off - camZ;
        int lt = LightCoordsUtil.FULL_BRIGHT;
        b.addVertex((float) (Q[0] + ox), (float) (Q[1] + oy), (float) (Q[2] + oz)).setUv(0f, GLINT_V0).setColor(argb).setLight(lt);
        b.addVertex((float) (Q[3] + ox), (float) (Q[4] + oy), (float) (Q[5] + oz)).setUv(1f, GLINT_VM).setColor(argb).setLight(lt);
        b.addVertex((float) (Q[6] + ox), (float) (Q[7] + oy), (float) (Q[8] + oz)).setUv(1f, GLINT_V1).setColor(argb).setLight(lt);
        b.addVertex((float) (Q[9] + ox), (float) (Q[10] + oy), (float) (Q[11] + oz)).setUv(0f, GLINT_VM).setColor(argb).setLight(lt);
    }

    private static int tint(int color) {
        return lerpRgb(0xFFFFFF, color, VfxTune.ICE_TINT);
    }

    private static int lerpRgb(int a, int b, float t) {
        int r = (int) Mth.lerp(t, (a >> 16) & 0xFF, (b >> 16) & 0xFF);
        int g = (int) Mth.lerp(t, (a >> 8) & 0xFF, (b >> 8) & 0xFF);
        int bl = (int) Mth.lerp(t, a & 0xFF, b & 0xFF);
        return (r << 16) | (g << 8) | bl;
    }

    private static int argb(int rgb, float a) {
        int ai = (int) (Math.clamp(a, 0f, 1f) * 255f);
        return (ai << 24) | (rgb & 0xFFFFFF);
    }

    private VfxIce() {
    }
}
