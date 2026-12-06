package com.bleachmod.client;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.BleachProjectile;
import com.bleachmod.combat.CombatEntities;
import com.bleachmod.combat.HollowSensePayload;
import com.bleachmod.combat.ProjectileKind;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;

import org.joml.Quaternionf;
import org.joml.Vector3f;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.ArmorStandRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.renderer.entity.state.ArmorStandRenderState;
import net.minecraft.client.renderer.entity.state.ThrownItemRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.network.event.RegisterClientPayloadHandlersEvent;

/** Combat lane client side: projectile renderers and the Substitute Badge's Hollow sense marker. */
public final class CombatClient {
    /** Projectiles are drawn as their display item, flat, facing the camera, larger than a snowball and unlit. */
    private static final float PROJECTILE_SCALE = 1.75f;

    // ------------------------------------------------------------------ Hollow sense marker (Design/Expansion.md section 3)

    /** The marker disappears if the server has said nothing for this long (it updates once a second). */
    private static final long SENSE_TIMEOUT_MS = 2500;
    /** Distance of the marker from the screen edge. */
    private static final int EDGE_MARGIN = 14;
    /** Pixel size of one skull cell, by band: near, mid, far. */
    private static final int[] CELL = {3, 2, 1};
    /** Colour by Hollow class 1..4: white, yellow, orange, red. */
    private static final int[] TIER_COLOR = {0xFFF2F2F2, 0xFFF2E040, 0xFFF29030, 0xFFE02828};
    private static final int SHADOW = 0xA0000000;
    /** The skull, 7 x 7: 1 = bone, 2 = eye or nose hole. */
    private static final int[][] SKULL = {
            {0, 1, 1, 1, 1, 1, 0},
            {1, 1, 1, 1, 1, 1, 1},
            {1, 2, 2, 1, 2, 2, 1},
            {1, 2, 2, 1, 2, 2, 1},
            {1, 1, 1, 2, 1, 1, 1},
            {0, 1, 1, 1, 1, 1, 0},
            {0, 1, 0, 1, 0, 1, 0}};

    private static int senseBand = HollowSensePayload.NONE;
    private static int senseTier;
    private static float senseYaw;
    private static long senseAt;

    public static void init(IEventBus modBus) {
        if (SpiritRollShots.DIR != null) { // development only: pictures of the Zanpakuto roll's reveal
            net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(
                    (net.neoforged.neoforge.client.event.ClientTickEvent.Post event) -> SpiritRollShots.tick());
        }
        modBus.addListener(CombatClient::renderers);
        modBus.addListener((RegisterClientPayloadHandlersEvent event) -> event.register(HollowSensePayload.TYPE, (payload, context) -> {
            senseBand = payload.band();
            senseTier = payload.tier();
            senseYaw = payload.yaw();
            senseAt = System.currentTimeMillis();
        }));
        // above every layer, so the hotbar, the pack's HUD cluster and the boss bars never paint over the skull at the edge
        modBus.addListener((RegisterGuiLayersEvent event) ->
                event.registerAboveAll(BleachMod.id("hollow_sense"), CombatClient::renderSense));
    }

    private static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(CombatEntities.PROJECTILE.get(), ProjectileRenderer::new);
        // The Training Dummy is an armour stand: the vanilla model, with a hay-and-cloth skin in the armour stand's layout.
        event.registerEntityRenderer(CombatEntities.TRAINING_DUMMY.get(), DummyRenderer::new);
        // The Hollow's soul meal is only its server-sent soul-fire particles.
        event.registerEntityRenderer(CombatEntities.HOLLOW_SOUL.get(), net.minecraft.client.renderer.entity.NoopRenderer::new);
    }

    /**
     * The projectile's display item, drawn at {@link #PROJECTILE_SCALE} times the shot's own synced size; the long kinds
     * ({@link #aimOf}) pointed along their flight.
     */
    private static final class ProjectileRenderer extends ThrownItemRenderer<BleachProjectile> {
        ProjectileRenderer(EntityRendererProvider.Context context) {
            super(context, PROJECTILE_SCALE, true);
        }

        @Override
        public ThrownItemRenderState createRenderState() {
            return new SizedState();
        }

        @Override
        public void extractRenderState(BleachProjectile entity, ThrownItemRenderState state, float partialTicks) {
            super.extractRenderState(entity, state, partialTicks);
            if (state instanceof SizedState sized) {
                // Every Cero's sprite is drawn a fifth larger than its size says (owner request 2026-12-04: "a bit
                // bigger"); the hit box, blast and crater still go by size() alone.
                sized.size = entity.size() * (isCero(entity.kind()) ? CERO_SPRITE_SCALE : 1f);
                sized.aim = aimOf(entity.kind());
                Vec3 v = entity.getDeltaMovement();
                if (v.lengthSqr() < 1.0e-6) {
                    v = entity.position().subtract(entity.xo, entity.yo, entity.zo);
                }
                sized.vx = (float) v.x;
                sized.vy = (float) v.y;
                sized.vz = (float) v.z;
            }
        }

        @Override
        public void submit(ThrownItemRenderState state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
            float size = state instanceof SizedState sized ? sized.size : 1f;
            poseStack.pushPose();
            poseStack.scale(size, size, size);
            if (state instanceof SizedState sized && sized.aim != AIM_NONE) {
                aim(sized, poseStack, camera);
            }
            super.submit(state, poseStack, collector, camera);
            poseStack.popPose();
        }
    }

    private static final class SizedState extends ThrownItemRenderState {
        float size = 1f;
        int aim = AIM_NONE;
        float vx, vy, vz;
    }

    // ------------------------------------------------------------------ pointing long projectiles along their flight

    /** Camera-facing as before: round shots, blasts and the crescents (wide across their path, not long along it). */
    private static final int AIM_NONE = 0;
    /** Long along the path (arrows, spears, bolts, missiles): the sprite's point follows the flight on screen. */
    private static final int AIM_ARROW = 1;
    /** Like an arrow, but never upside down (the dragons: mirrored instead of turned over when flying leftward). */
    private static final int AIM_UPRIGHT = 2;
    /** The sprites of the long kinds point up-right, along the texture's diagonal. */
    private static final float SPRITE_POINT = Mth.PI / 4f;
    /** A generated item's ground transform puts the sprite's middle this far up (2/16), before PROJECTILE_SCALE. */
    private static final float SPRITE_MIDDLE = 2f / 16f;
    /** Shortest look of a shot flying straight at or away from the camera, as a share of its length. */
    private static final float MIN_FORESHORTEN = 0.5f;
    private static final Quaternionf SCRATCH_Q = new Quaternionf();
    private static final Vector3f SCRATCH_V = new Vector3f();
    private static final Vector3f SCRATCH_P = new Vector3f();

    /** How much larger than its size a Cero's sprite is drawn. Drawing only. */
    private static final float CERO_SPRITE_SCALE = 1.2f;

    private static boolean isCero(ProjectileKind kind) {
        return kind == ProjectileKind.CERO || kind == ProjectileKind.CERO_GREEN || kind == ProjectileKind.CERO_BLACK
                || kind == ProjectileKind.GRAN_REY_CERO;
    }

    private static int aimOf(ProjectileKind kind) {
        return switch (kind) {
            case HEILIG_PFEIL, SEELE_SCHNEIDER, BALA, LUZ_DE_LA_LUNA, BONE_SPEAR, HIKOTSU_TAIHO, RAIKOBEN_MISSILE -> AIM_ARROW;
            case ICE_DRAGON, RYUSENKA -> AIM_UPRIGHT;
            default -> AIM_NONE;
        };
    }

    /**
     * A velocity-aligned billboard: still facing the camera (ThrownItemRenderer turns it by the camera's orientation),
     * but rolled so the sprite's point runs along the shot's motion as it appears on screen, and shortened along that
     * line as the shot turns toward or away from the eye. Pushed as cam * E * cam^-1, so the renderer's own camera turn
     * leaves cam * E: E acts in the camera-facing plane (x right, y up, z toward the eye).
     */
    private static void aim(SizedState s, PoseStack poseStack, CameraRenderState camera) {
        Quaternionf inverse = SCRATCH_Q.set(camera.orientation).conjugate();
        Vector3f v = inverse.transform(SCRATCH_V.set(s.vx, s.vy, s.vz));
        Vector3f p = inverse.transform(SCRATCH_P.set((float) (s.x - camera.pos.x), (float) (s.y - camera.pos.y),
                (float) (s.z - camera.pos.z)));
        float ahead = -p.z;
        float speed = v.length();
        if (ahead < 0.05f || speed < 1.0e-4f) {
            return;
        }
        // screen direction of the motion: d(p.xy / ahead) / dt, up to a positive factor
        float sx = v.x * ahead + p.x * v.z;
        float sy = v.y * ahead + p.y * v.z;
        float angle = sx * sx + sy * sy < 1.0e-10f ? Mth.HALF_PI : (float) Mth.atan2(sy, sx);
        float side = p.length() < 1.0e-4f ? 1f : SCRATCH_P.set(p).normalize().cross(v).length() / speed;
        float length = Math.max(MIN_FORESHORTEN, side);
        boolean mirror = s.aim == AIM_UPRIGHT && Mth.cos(angle) < 0f;
        float pivot = SPRITE_MIDDLE * PROJECTILE_SCALE;
        poseStack.rotate(camera.orientation);
        poseStack.translate(0f, pivot, 0f);
        poseStack.rotate(Axis.ZP, angle);
        poseStack.scale(length, mirror ? -1f : 1f, 1f);
        poseStack.rotate(Axis.ZP, -SPRITE_POINT);
        poseStack.translate(0f, -pivot, 0f);
        poseStack.rotate(SCRATCH_Q.set(camera.orientation).conjugate());
    }

    /** The armour stand renderer with the Training Dummy's own texture. */
    private static final class DummyRenderer extends ArmorStandRenderer {
        private static final Identifier SKIN = BleachMod.id("textures/entity/training_dummy.png");

        DummyRenderer(EntityRendererProvider.Context context) {
            super(context);
        }

        @Override
        public Identifier getTextureLocation(ArmorStandRenderState state) {
            return SKIN;
        }
    }

    /** A small skull on the edge of the screen, in the direction of the nearest Hollow, sized by distance band. */
    private static void renderSense(GuiGraphicsExtractor g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (senseBand == HollowSensePayload.NONE || mc.player == null || mc.gui.screen() != null || mc.gui.hud.isHidden()
                || System.currentTimeMillis() - senseAt > SENSE_TIMEOUT_MS) {
            return;
        }
        float relative = Mth.wrapDegrees(senseYaw - mc.player.getYRot()) * Mth.DEG_TO_RAD;
        int width = g.guiWidth();
        int height = g.guiHeight();
        float rx = width / 2f - EDGE_MARGIN;
        float ry = height / 2f - EDGE_MARGIN;
        // Ahead is up, right is right; pushed out to the screen's edge rectangle.
        float sx = Mth.sin(relative);
        float sy = -Mth.cos(relative);
        float scale = Math.min(rx / Math.max(Math.abs(sx), 1.0E-3f), ry / Math.max(Math.abs(sy), 1.0E-3f));
        int cx = Math.round(width / 2f + sx * scale);
        int cy = Math.round(height / 2f + sy * scale);
        int cell = CELL[Math.clamp(senseBand, 0, CELL.length - 1)];
        int color = TIER_COLOR[Math.clamp(senseTier, 1, TIER_COLOR.length) - 1];
        int x0 = cx - SKULL[0].length * cell / 2;
        int y0 = cy - SKULL.length * cell / 2;
        g.fill(x0 - 1, y0 - 1, x0 + SKULL[0].length * cell + 1, y0 + SKULL.length * cell + 1, SHADOW);
        for (int row = 0; row < SKULL.length; row++) {
            for (int col = 0; col < SKULL[row].length; col++) {
                if (SKULL[row][col] == 1) {
                    int x = x0 + col * cell;
                    int y = y0 + row * cell;
                    g.fill(x, y, x + cell, y + cell, color);
                }
            }
        }
    }

    private CombatClient() {
    }
}
