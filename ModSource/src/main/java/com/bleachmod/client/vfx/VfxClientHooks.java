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

    /**
     * Set only by the screenshot run ({@link VfxShots}): while it is set, a failure in this lane's tick or draw hooks is
     * handed to it, every effect is dropped and the game carries on, so one broken effect cannot end the run. In a
     * normal game it is null and failures surface as they always did.
     */
    static java.util.function.Consumer<Throwable> guard;

    /**
     * Dev-only: arms the scripted screenshot run when the JVM property {@code bleachmod.vfxshots=true} is set (pass it
     * through {@code JAVA_TOOL_OPTIONS}) and {@code <game folder>/vfxshots/script.txt} exists. The file alone never arms
     * it, and it stays off when another lane's harness ({@code bleachmod.buildshots}, {@code skillshots},
     * {@code charmshots}) is running in this client. Otherwise nothing is registered and {@link VfxShots} is never loaded.
     */
    public static void armShotsIfAsked() {
        if (net.neoforged.fml.loading.FMLEnvironment.isProduction() || !Boolean.getBoolean("bleachmod.vfxshots")) {
            return;
        }
        for (String other : new String[] {"bleachmod.buildshots", "bleachmod.skillshots", "bleachmod.charmshots"}) {
            if (System.getProperty(other) != null) {
                return;
            }
        }
        java.nio.file.Path script = net.neoforged.fml.loading.FMLPaths.GAMEDIR.get().resolve("vfxshots").resolve("script.txt");
        if (java.nio.file.Files.isRegularFile(script)) {
            VfxShots.arm(script);
        }
    }

    private static void failed(Throwable t) {
        java.util.function.Consumer<Throwable> g = guard;
        dropAll();
        if (g != null) {
            g.accept(t);
        }
    }

    /** Ends every running effect of this lane at once (level change, a failure under the guard, between screenshot jobs). */
    static void dropAll() {
        VfxTimeline.clear();
        VfxWatch.clear();
        VfxTrails.clear();
        VfxSwing.clear();
        VfxCamera.clear();
        VfxMesh.clear();
        VfxScreen.clear();
        VfxBigMoment.clear();
        VfxLight.clear();
        VfxMoment.clear();
        VfxIce.clear();
        VfxPressure.clear();
    }

    /** Once per client tick: run meshes and timelines, then start what the watcher, the trails and swings want this tick. */
    public static void tick() {
        if (guard == null) {
            tickAll();
            return;
        }
        try {
            tickAll();
        } catch (Throwable t) {
            failed(t);
        }
    }

    private static void tickAll() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != lastLevel) {
            // the particle engine drops everything on a level change; so do we
            lastLevel = mc.level;
            dropAll();
        }
        if (mc.level == null || mc.isPaused()) {
            return;
        }
        VfxCamera.tick();
        VfxScreen.tick();
        // a big moment's hit-stop holds the lane's world effects for a few ticks; camera and screen keep moving
        if (!VfxMoment.frozen()) {
            VfxField.tick();
            VfxMesh.tick();
            VfxBigMoment.tick();
            VfxLight.tick();
            VfxTimeline.tick();
            VfxPressure.tick();
        }
        VfxTimeline.afterTick = true;
        try {
            VfxMoment.tick();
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
        if (guard == null) {
            VfxMesh.onExtract(event);
            VfxPressure.onExtract(event);
            return;
        }
        try {
            VfxMesh.onExtract(event);
            VfxPressure.onExtract(event);
        } catch (Throwable t) {
            failed(t);
        }
    }

    public static void onSubmit(SubmitCustomGeometryEvent event) {
        if (guard == null) {
            VfxMesh.onSubmit(event);
            VfxPressure.onSubmit(event);
            return;
        }
        try {
            VfxMesh.onSubmit(event);
            VfxPressure.onSubmit(event);
        } catch (Throwable t) {
            failed(t);
        }
    }

    public static void onAfterLevel(RenderLevelStageEvent.AfterLevel event) {
        // pass 9: the attack lights first (they light the scene), the big moments over them
        if (guard == null) {
            VfxLight.onAfterLevel(event);
            VfxBigMoment.onAfterLevel(event);
            return;
        }
        try {
            VfxLight.onAfterLevel(event);
            VfxBigMoment.onAfterLevel(event);
        } catch (Throwable t) {
            failed(t);
        }
    }

    public static void renderScreen(GuiGraphicsExtractor graphics, DeltaTracker delta) {
        if (guard == null) {
            VfxScreen.render(graphics, delta);
            VfxMoment.render(graphics, delta);
            return;
        }
        try {
            VfxScreen.render(graphics, delta);
            VfxMoment.render(graphics, delta);
        } catch (Throwable t) {
            failed(t);
        }
    }

    public static void registerCommands(RegisterClientCommandsEvent event) {
        VfxCommands.register(event);
    }

    /** A server-called ICE_WINGS: attach to the nearest living entity there (false if none; then play it in place). */
    public static boolean attachWings(double x, double y, double z, float scale, int color) {
        return VfxWatch.serverWings(x, y, z, scale, color);
    }

    /** Plays a travelling effect (a projectile's trail) with no projectile, kept flying for {@code ticks} (the debug preview). */
    public static void playHeld(com.bleachmod.vfx.VfxKind kind, double x, double y, double z, float dx, float dy, float dz, float scale,
                                int color, int ticks) {
        VfxInstance e = VfxTimeline.play(kind, x, y, z, dx, dy, dz, scale, color, null);
        if (e != null) {
            e.hold = true;
            VfxTimeline.keep(e, ticks);
        }
    }

    /**
     * A server's plain AURA with no direction (spiritual pressure: Reikaku, the goggles, a guard, an awakening) as the
     * pressure column of the being standing there ({@link VfxPressure}); false when it cannot be shown that way.
     */
    public static boolean pressureAura(double x, double y, double z, float scale, int color) {
        return VfxPressure.play(x, y, z, scale, color);
    }

    /** A server-called plain Bankai in a spirit's colour plays that sword's own Bankai sequence (captain bosses). */
    public static com.bleachmod.vfx.VfxKind serverRelease(com.bleachmod.vfx.VfxKind kind, int color) {
        return VfxWatch.serverRelease(kind, color);
    }

    /** Sets the persistent spiritual-pressure vignette on the local player's screen (0 = none .. 3 = crushing). */
    public static void pressure(int level) {
        VfxScreen.pressure(level);
    }

    private VfxClientHooks() {
    }
}
