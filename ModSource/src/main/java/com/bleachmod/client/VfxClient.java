package com.bleachmod.client;

import com.bleachmod.client.vfx.BleachParticle;
import com.bleachmod.client.vfx.VfxClientHooks;
import com.bleachmod.client.vfx.VfxTimeline;
import com.bleachmod.client.vfx.VfxTune;
import com.bleachmod.vfx.VfxKind;
import com.bleachmod.vfx.VfxParticles;
import com.bleachmod.vfx.VfxPayload;

import com.bleachmod.BleachMod;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ExtractLevelRenderStateEvent;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.SubmitCustomGeometryEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.network.event.RegisterClientPayloadHandlersEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/** VFX lane client side: particles, auras, trails, camera effects. Client only. */
public final class VfxClient {
    public static void init(IEventBus modBus) {
        VfxClientHooks.registerConfig();
        modBus.addListener((RegisterParticleProvidersEvent event) -> {
            for (var type : new java.util.function.Supplier<?>[] {VfxParticles.WISP, VfxParticles.MOTE, VfxParticles.CRESCENT,
                    VfxParticles.RING, VfxParticles.SHARD, VfxParticles.EMBER, VfxParticles.SPARK, VfxParticles.DUST, VfxParticles.STREAK,
                    VfxParticles.BUTTERFLY, VfxParticles.RIFT, VfxParticles.GLOW, VfxParticles.SHOJI, VfxParticles.SWORD,
                    VfxParticles.SILHOUETTE, VfxParticles.PETAL, VfxParticles.FLAKE, VfxParticles.FLAME, VfxParticles.BOLT,
                    VfxParticles.BURST, VfxParticles.WING, VfxParticles.CREST, VfxParticles.PAPER, VfxParticles.VEIN, VfxParticles.STITCH,
                    VfxParticles.ICEWING}) {
                event.registerSpriteSet((SimpleParticleType) type.get(), BleachParticle.Provider::new);
            }
        });
        modBus.addListener((RegisterRenderPipelinesEvent event) -> VfxClientHooks.registerPipelines(event));
        modBus.addListener((RegisterGuiLayersEvent event) -> event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS,
                BleachMod.id("vfx_screen"), VfxClientHooks::renderScreen));
        modBus.addListener((RegisterClientPayloadHandlersEvent event) -> event.register(VfxPayload.TYPE, (payload, context) -> {
            VfxKind kind = VfxKind.byId(payload.kind());
            // ice wings are worn: a server call attaches them to whoever stands there (Captain Hitsugaya)
            if (kind == VfxKind.ICE_WINGS
                    && VfxClientHooks.attachWings(payload.x(), payload.y(), payload.z(), payload.scale(), payload.color())) {
                return;
            }
            VfxTimeline.play(kind, payload.x(), payload.y(), payload.z(),
                    payload.dx(), payload.dy(), payload.dz(), payload.scale(), payload.color(), null);
        }));
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> VfxClientHooks.tick());
        NeoForge.EVENT_BUS.addListener((EntityJoinLevelEvent event) -> VfxClientHooks.onJoin(event));
        NeoForge.EVENT_BUS.addListener((ViewportEvent.ComputeCameraAngles event) -> VfxClientHooks.onCameraAngles(event));
        NeoForge.EVENT_BUS.addListener((ViewportEvent.ComputeFov event) -> VfxClientHooks.onFov(event));
        NeoForge.EVENT_BUS.addListener((ExtractLevelRenderStateEvent event) -> VfxClientHooks.onExtract(event));
        NeoForge.EVENT_BUS.addListener((SubmitCustomGeometryEvent event) -> VfxClientHooks.onSubmit(event));
        NeoForge.EVENT_BUS.addListener((RenderLevelStageEvent.AfterLevel event) -> VfxClientHooks.onAfterLevel(event));
        NeoForge.EVENT_BUS.addListener((RegisterClientCommandsEvent event) -> VfxClientHooks.registerCommands(event));
    }

    /**
     * Spiritual-pressure vignette on the local player's screen, for the systems lane to call when the local player is
     * under another's pressure: 0 none, 1 heavy, 2 crushing, 3 overwhelming. Persistent until changed (also cleared on a
     * level change). {@code PRESSURE_CRUSH} adds a short pulse on top. Under reducedMotion the vignette does not pulse.
     */
    public static void pressure(int level) {
        VfxClientHooks.pressure(level);
    }

    /**
     * Debug aid for the integrator: plays {@code kind} at the local player as if the server had sent it (form and mask
     * effects attach to the player; impacts, gates and roars appear a few blocks ahead, facing the player's look).
     */
    public static void preview(VfxKind kind) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || kind == null) {
            return;
        }
        Vec3 look = player.getLookAngle();
        float yaw = player.getYRot() * Mth.DEG_TO_RAD;
        Vec3 flat = new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
        Vec3 feet = player.position();
        Vec3 eye = player.getEyePosition();
        Vec3 hand = eye.add(flat.scale(0.5)).add(0, -0.35, 0);
        switch (kind) {
            case RELEASE_SHIKAI, RELEASE_BANKAI, MASK_ON, MASK_BREAK, LEVEL_UP, AURA, SENKEI_AURA, ZANKA_HEAT, ICE_WINGS,
                 VOLLSTANDIG_WINGS, BLUT_VENE, FULLBRING_CLAD, BLOOD_MIST_SHIELD, RESTRUCTURE, PRESSURE_CRUSH, CANNON_CHARGE,
                 CANNON_FIRE, HAKKA_NO_TOGAME, RESURRECCION -> VfxTimeline.playAt(kind, player, -1);
            case RELEASE_SEAL -> VfxTimeline.playAt(kind, player, VfxTune.SHIKAI_BLUE);
            case PETAL_STORM -> VfxTimeline.play(kind, feet.x, feet.y, feet.z, 0f, 0f, 0f, 6f, -1, player);
            case DANGAI_KORYU -> VfxTimeline.play(kind, feet.x, feet.y, feet.z, 0f, 0f, 1f, 1f, -1, player);
            case SHUNPO, HIRENKYAKU, BRINGER_LIGHT -> {
                Vec3 to = flat.scale(6);
                VfxTimeline.play(kind, feet.x, feet.y, feet.z, (float) to.x, (float) to.y, (float) to.z, 1f, -1, null);
            }
            case IMPRINT_COMPLETE, NAME_SLIP -> VfxTimeline.play(kind, hand.x, hand.y, hand.z, 0f, 1f, 0f, 1f, -1, null);
            case ZABIMARU_LASH, SHINSO_EXTEND, HIKOTSU_TAIHO_BEAM -> {
                // the direction's length is the reach
                Vec3 v = look.scale(kind == VfxKind.ZABIMARU_LASH ? 8 : kind == VfxKind.SHINSO_EXTEND ? 16 : 20);
                VfxTimeline.play(kind, hand.x, hand.y, hand.z, (float) v.x, (float) v.y, (float) v.z, 1f, -1, null);
            }
            case CERO_CHARGE, HIKOTSU_TAIHO_CHARGE, PETAL_CONE, LICHT_REGEN -> {
                Vec3 at = eye.add(look.scale(1.2));
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) look.x, (float) look.y, (float) look.z, 1f, -1, null);
            }
            case HAKUREN, KYOKUJITSUJIN, BRINGER_BLAST, DUEL_START, DUEL_END, SHUNKO_BURST -> VfxTimeline.play(kind, feet.x, feet.y, feet.z,
                    (float) flat.x, 0f, (float) flat.z, 1f, -1, null);
            case GETSUGA_TRAIL, CERO_TRAIL, ICE_DRAGON_TRAIL, FLAME_WAVE_TRAIL, RAIKOBEN_TRAIL, QUINCY_ARROW_TRAIL, BONE_SPEAR_TRAIL -> {
                Vec3 at = eye.add(look.scale(1.5));
                Vec3 v = look.scale(1.5);
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) v.x, (float) v.y, (float) v.z, 1f, -1, null);
            }
            case HOLLOW_PURIFY, KONSO, BOSS_ROAR, TSUKISHIRO, HEALING_SPRING, REFORGE, SUMMON_COLUMN, SEKKISEKI_FIZZLE -> {
                Vec3 at = feet.add(flat.scale(5));
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) flat.x, 0f, (float) flat.z, 1f, -1, null);
            }
            case GARGANTA_OPEN, GARGANTA_DRIFT -> {
                Vec3 at = feet.add(flat.scale(6)).add(0, 2, 0);
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) -flat.x, 0f, (float) -flat.z, 1f, -1, null);
            }
            case SENKAIMON_OPEN -> {
                Vec3 at = feet.add(flat.scale(6));
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) -flat.x, 0f, (float) -flat.z, 1f, -1, null);
            }
            case KOTOTSU_APPROACH -> {
                Vec3 at = feet.add(flat.scale(14));
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) -flat.x, 0f, (float) -flat.z, 1f, -1, null);
            }
            case RAIKOBEN_EXPLOSION -> {
                Vec3 at = feet.add(flat.scale(12));
                VfxTimeline.play(kind, at.x, at.y, at.z, 0f, 0f, 0f, 1f, -1, null);
            }
            default -> {
                // impacts: a few blocks ahead, along the look
                Vec3 at = eye.add(look.scale(4));
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) look.x, (float) look.y, (float) look.z, 1f, -1, null);
            }
        }
    }

    private VfxClient() {
    }
}
