package com.bleachmod.client.vfx;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.multiplayer.ClientLevel;
import net.neoforged.neoforge.client.event.ExtractLevelRenderStateEvent;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.SubmitCustomGeometryEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/** The VFX package's entry points for {@link com.bleachmod.client.VfxClient}; keeps the rest package-private. */
public final class VfxClientHooks {
    private static ClientLevel lastLevel;

    public static void registerConfig() {
        VfxConfig.register();
    }

    /** Once per client tick: run meshes and timelines, then start what the watcher, the trails and swings want this tick. */
    public static void tick() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != lastLevel) {
            // the particle engine drops everything on a level change; so do we
            lastLevel = mc.level;
            VfxTimeline.clear();
            VfxWatch.clear();
            VfxTrails.clear();
            VfxSwing.clear();
            VfxCamera.clear();
            VfxMesh.clear();
            VfxScreen.clear();
            VfxBigMoment.clear();
        }
        if (mc.level == null || mc.isPaused()) {
            return;
        }
        VfxCamera.tick();
        VfxScreen.tick();
        VfxMesh.tick();
        VfxBigMoment.tick();
        VfxTimeline.tick();
        VfxTimeline.afterTick = true;
        try {
            VfxWatch.tick(mc);
            VfxTrails.tick(mc);
            VfxSwing.tick(mc);
        } finally {
            VfxTimeline.afterTick = false;
        }
    }

    public static void onJoin(EntityJoinLevelEvent event) {
        VfxTrails.onJoin(event);
    }

    public static void onCameraAngles(ViewportEvent.ComputeCameraAngles event) {
        VfxCamera.onCameraAngles(event);
    }

    public static void onFov(ViewportEvent.ComputeFov event) {
        VfxCamera.onFov(event);
    }

    public static void registerPipelines(RegisterRenderPipelinesEvent event) {
        VfxRender.register(event);
    }

    public static void onExtract(ExtractLevelRenderStateEvent event) {
        VfxMesh.onExtract(event);
    }

    public static void onSubmit(SubmitCustomGeometryEvent event) {
        VfxMesh.onSubmit(event);
    }

    public static void onAfterLevel(RenderLevelStageEvent.AfterLevel event) {
        VfxBigMoment.onAfterLevel(event);
    }

    public static void renderScreen(GuiGraphicsExtractor graphics, DeltaTracker delta) {
        VfxScreen.render(graphics, delta);
    }

    public static void registerCommands(RegisterClientCommandsEvent event) {
        VfxCommands.register(event);
    }

    /** A server-called ICE_WINGS: attach to the nearest living entity there (false if none; then play it in place). */
    public static boolean attachWings(double x, double y, double z, float scale, int color) {
        return VfxWatch.serverWings(x, y, z, scale, color);
    }

    /** Sets the persistent spiritual-pressure vignette on the local player's screen (0 = none .. 3 = crushing). */
    public static void pressure(int level) {
        VfxScreen.pressure(level);
    }

    private VfxClientHooks() {
    }
}
