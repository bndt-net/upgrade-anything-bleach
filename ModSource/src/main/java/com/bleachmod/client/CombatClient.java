package com.bleachmod.client;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatEntities;
import com.bleachmod.combat.HollowSensePayload;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.entity.ArmorStandRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.renderer.entity.state.ArmorStandRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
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
        modBus.addListener(CombatClient::renderers);
        modBus.addListener((RegisterClientPayloadHandlersEvent event) -> event.register(HollowSensePayload.TYPE, (payload, context) -> {
            senseBand = payload.band();
            senseTier = payload.tier();
            senseYaw = payload.yaw();
            senseAt = System.currentTimeMillis();
        }));
        modBus.addListener((RegisterGuiLayersEvent event) ->
                event.registerAbove(VanillaGuiLayers.CROSSHAIR, BleachMod.id("hollow_sense"), CombatClient::renderSense));
    }

    private static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(CombatEntities.PROJECTILE.get(), context -> new ThrownItemRenderer<>(context, PROJECTILE_SCALE, true));
        // The Training Dummy is an armour stand: the vanilla model, with a hay-and-cloth skin in the armour stand's layout.
        event.registerEntityRenderer(CombatEntities.TRAINING_DUMMY.get(), DummyRenderer::new);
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
