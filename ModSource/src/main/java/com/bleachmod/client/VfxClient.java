package com.bleachmod.client;

import com.bleachmod.client.vfx.BleachParticle;
import com.bleachmod.client.vfx.VfxClientHooks;
import com.bleachmod.client.vfx.VfxTimeline;
import com.bleachmod.client.vfx.VfxTune;
import com.bleachmod.vfx.VfxKind;
import com.bleachmod.vfx.VfxParticles;
import com.bleachmod.vfx.VfxChargeEnd;
import com.bleachmod.vfx.VfxPayload;

import com.bleachmod.BleachMod;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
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
                    VfxParticles.ICEWING, VfxParticles.PETAL2, VfxParticles.BLADE, VfxParticles.SEGMENT, VfxParticles.HITMARK,
                    VfxParticles.HOLLOWMARK, VfxParticles.MOBMARK, VfxParticles.ACID}) {
                event.registerSpriteSet((SimpleParticleType) type.get(), BleachParticle.Provider::new);
            }
        });
        modBus.addListener((RegisterRenderPipelinesEvent event) -> VfxClientHooks.registerPipelines(event));
        modBus.addListener((RegisterGuiLayersEvent event) -> event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS,
                BleachMod.id("vfx_screen"), VfxClientHooks::renderScreen));
        modBus.addListener((RegisterClientPayloadHandlersEvent event) -> event.register(VfxChargeEnd.TYPE,
                (payload, context) -> VfxTimeline.endCharge(payload.caster(), payload.fired())));
        modBus.addListener((RegisterClientPayloadHandlersEvent event) -> event.register(VfxPayload.TYPE, (payload, context) -> {
            VfxKind kind = VfxKind.byId(payload.kind());
            if (payload.ticks() < 0) {
                // a held charge (Vfx.chargeHold): it builds over -ticks and holds until Vfx.chargeEnd
                Minecraft mc = Minecraft.getInstance();
                Entity caster = payload.caster() > 0 && mc.level != null ? mc.level.getEntity(payload.caster() - 1) : null;
                VfxTimeline.playChargeHeld(kind, caster, payload.x(), payload.y(), payload.z(), payload.dx(), payload.dy(),
                        payload.dz(), payload.scale(), payload.color(), -payload.ticks());
                return;
            }
            if (payload.ticks() > 0) {
                // a charge (Vfx.charge): attached to its caster's hand and look, its wind-up stretched to the server's
                Minecraft mc = Minecraft.getInstance();
                Entity caster = payload.caster() > 0 && mc.level != null ? mc.level.getEntity(payload.caster() - 1) : null;
                VfxTimeline.playCharge(kind, caster, payload.x(), payload.y(), payload.z(), payload.dx(), payload.dy(), payload.dz(),
                        payload.scale(), payload.color(), payload.ticks());
                return;
            }
            serverPlay(kind, payload.x(), payload.y(), payload.z(), payload.dx(), payload.dy(), payload.dz(), payload.scale(),
                    payload.color());
        }));
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> VfxClientHooks.tick());
        NeoForge.EVENT_BUS.addListener((EntityJoinLevelEvent event) -> VfxClientHooks.onJoin(event));
        NeoForge.EVENT_BUS.addListener((ViewportEvent.ComputeCameraAngles event) -> VfxClientHooks.onCameraAngles(event));
        NeoForge.EVENT_BUS.addListener((ViewportEvent.ComputeFov event) -> VfxClientHooks.onFov(event));
        NeoForge.EVENT_BUS.addListener((ExtractLevelRenderStateEvent event) -> VfxClientHooks.onExtract(event));
        NeoForge.EVENT_BUS.addListener((SubmitCustomGeometryEvent event) -> VfxClientHooks.onSubmit(event));
        NeoForge.EVENT_BUS.addListener((RenderLevelStageEvent.AfterLevel event) -> VfxClientHooks.onAfterLevel(event));
        NeoForge.EVENT_BUS.addListener((RegisterClientCommandsEvent event) -> VfxClientHooks.registerCommands(event));
        // The weather a Bankai brings, sky and air half (pass 7b, client/vfx/VfxWeather): sky, clouds, fog, snowfall.
        NeoForge.EVENT_BUS.addListener((ExtractLevelRenderStateEvent event) -> com.bleachmod.client.vfx.VfxWeather.onExtract(event));
        NeoForge.EVENT_BUS.addListener((ViewportEvent.ComputeFogColor event) -> com.bleachmod.client.vfx.VfxWeather.onFogColor(event));
        NeoForge.EVENT_BUS.addListener((ViewportEvent.RenderFog event) -> com.bleachmod.client.vfx.VfxWeather.onFog(event));
        // The Quincy bow's charge: motes, glow, the light round the archer, the release (client/vfx/VfxBowCharge, VfxBowLight).
        modBus.addListener((RegisterRenderPipelinesEvent event) -> com.bleachmod.client.vfx.VfxBowLight.registerPipelines(event));
        modBus.addListener((RegisterGuiLayersEvent event) -> event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS,
                BleachMod.id("bow_charge"), com.bleachmod.client.vfx.VfxBowCharge::renderScreen));
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> com.bleachmod.client.vfx.VfxBowCharge.tick());
        NeoForge.EVENT_BUS.addListener((RenderLevelStageEvent.AfterLevel event) -> com.bleachmod.client.vfx.VfxBowLight.onAfterLevel(event));
        // Real 3D ice for Hyorinmaru (client/vfx/VfxIce): shards, pillars, the dragon on its projectile, Daiguren's wings.
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> com.bleachmod.client.vfx.VfxIce.tick());
        NeoForge.EVENT_BUS.addListener((EntityJoinLevelEvent event) -> com.bleachmod.client.vfx.VfxIce.onJoin(event));
        NeoForge.EVENT_BUS.addListener((ExtractLevelRenderStateEvent event) -> com.bleachmod.client.vfx.VfxIce.onExtract(event));
        NeoForge.EVENT_BUS.addListener((SubmitCustomGeometryEvent event) -> com.bleachmod.client.vfx.VfxIce.onSubmit(event));
        // Dev only: the scripted screenshot run, armed by <game folder>/vfxshots/script.txt (see client/vfx/VfxShots).
        VfxClientHooks.armShotsIfAsked();
    }

    /**
     * What a plain {@code Vfx.play} from the server does on this client (not a charge). Public so the screenshot run can
     * stand in for the server.
     */
    public static void serverPlay(VfxKind kind, double x, double y, double z, float dx, float dy, float dz, float scale, int color) {
        if (kind == null) {
            return;
        }
        // Hyorinmaru's moves also get real 3D ice (client/vfx/VfxIce); every other kind returns at once
        com.bleachmod.client.vfx.VfxIce.onPlay(VfxClientHooks.serverRelease(kind, color), x, y, z, dx, dy, dz, scale, color, null);
        // ice wings are worn: a server call attaches them to whoever stands there (Captain Hitsugaya)
        if (kind == VfxKind.ICE_WINGS && VfxClientHooks.attachWings(x, y, z, scale, color)) {
            return;
        }
        // a plain AURA with no direction is spiritual pressure (Reikaku, the goggles, a guard, an awakening): its own
        // rising column, one per being, kept alive by the next call (client/vfx/VfxPressure), not the Shikai flame aura
        if (kind == VfxKind.AURA && dx == 0f && dy == 0f && dz == 0f && VfxClientHooks.pressureAura(x, y, z, scale, color)) {
            return;
        }
        // a plain Bankai sent in a spirit's colour (captain bosses) plays that sword's own Bankai
        kind = VfxClientHooks.serverRelease(kind, color);
        VfxTimeline.play(kind, x, y, z, dx, dy, dz, scale, color, null);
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
        preview(kind, player, player.position(), player.getYRot(), player.getXRot());
    }

    /**
     * As {@link #preview(VfxKind)} for any stand-in wielder (the screenshot run uses an armour stand): the effect plays as
     * if {@code wielder}, or when that is null somebody standing at {@code feet}, had caused it while looking along the
     * given yaw and pitch (degrees, as an entity's rotation).
     */
    public static void preview(VfxKind kind, Entity wielder, Vec3 feet, float yawDeg, float pitchDeg) {
        if (kind == null || feet == null) {
            return;
        }
        com.bleachmod.client.vfx.VfxIce.preview(kind, wielder, feet, yawDeg, pitchDeg);
        Entity player = wielder;
        Vec3 look = Vec3.directionFromRotation(pitchDeg, yawDeg);
        float yaw = yawDeg * Mth.DEG_TO_RAD;
        Vec3 flat = new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
        Vec3 eye = feet.add(0, wielder != null ? wielder.getEyeHeight() : 1.62, 0);
        Vec3 hand = eye.add(flat.scale(0.5)).add(0, -0.35, 0);
        switch (kind) {
            case RELEASE_SHIKAI, RELEASE_BANKAI, MASK_ON, MASK_BREAK, LEVEL_UP, AURA, SENKEI_AURA, ZANKA_HEAT, ICE_WINGS,
                 VOLLSTANDIG_WINGS, BLUT_VENE, FULLBRING_CLAD, BLOOD_MIST_SHIELD, RESTRUCTURE, PRESSURE_CRUSH, CANNON_CHARGE,
                 CANNON_FIRE, HAKKA_NO_TOGAME, RESURRECCION, REL_ZANGETSU, REL_TENSA_ZANGETSU, REL_SENBONZAKURA, REL_KAGEYOSHI,
                 REL_HYORINMARU, REL_DAIGUREN, REL_SHIRAYUKI, REL_HAKKA, REL_ZABIMARU, REL_HIHIO_ZABIMARU, REL_RYUJIN_JAKKA, REL_ZANKA,
                 REL_SHINSO, REL_KAMISHINI, REL_BENIHIME, REL_BENIHIME_ARATAME, REL_SUZUMEBACHI, REL_JAKUHO_RAIKOBEN, REL_QUINCY,
                 REL_VOLLSTANDIG, REL_FULLBRING, REL_FULLBRING_COMPLETE, REL_RESURRECCION, RESURRECCION_FORM, HIERRO_ON -> VfxTimeline.play(kind, feet.x, feet.y, feet.z, 0f, 0f, 0f, 1f,
                         -1, player);
            case RELEASE_SEAL -> VfxTimeline.play(kind, feet.x, feet.y, feet.z, 0f, 0f, 0f, 1f, VfxTune.SHIKAI_BLUE, player);
            case PETAL_STORM -> VfxTimeline.play(kind, feet.x, feet.y, feet.z, 0f, 0f, 0f, 6f, -1, player);
            case DANGAI_KORYU -> VfxTimeline.play(kind, feet.x, feet.y, feet.z, 0f, 0f, 1f, 1f, -1, player);
            case SHUNPO, HIRENKYAKU, BRINGER_LIGHT, HOLLOW_LUNGE, SONIDO -> {
                Vec3 to = flat.scale(6);
                VfxTimeline.play(kind, feet.x, feet.y, feet.z, (float) to.x, (float) to.y, (float) to.z, 1f, -1, null);
            }
            case FLASH_STING -> {
                // chest height, as the combat lane plays it
                Vec3 to = flat.scale(6);
                VfxTimeline.play(kind, feet.x, feet.y + 1, feet.z, (float) to.x, (float) to.y, (float) to.z, 1f, -1, null);
            }
            case IMPRINT_COMPLETE, NAME_SLIP -> VfxTimeline.play(kind, hand.x, hand.y, hand.z, 0f, 1f, 0f, 1f, -1, null);
            case ZABIMARU_LASH, SHINSO_EXTEND, HIKOTSU_TAIHO_BEAM, KAMISHINI_EXTEND -> {
                // the direction's length is the reach
                Vec3 v = look.scale(kind == VfxKind.ZABIMARU_LASH ? 8 : kind == VfxKind.SHINSO_EXTEND ? 16
                        : kind == VfxKind.KAMISHINI_EXTEND ? 30 : 20);
                VfxTimeline.play(kind, hand.x, hand.y, hand.z, (float) v.x, (float) v.y, (float) v.z, 1f, -1, null);
            }
            case CERO_CHARGE, HIKOTSU_TAIHO_CHARGE, PETAL_CONE, LICHT_REGEN, RAIKOBEN_LAUNCH, GRAN_REY_CERO_CHARGE -> {
                Vec3 at = eye.add(look.scale(1.2));
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) look.x, (float) look.y, (float) look.z, 1f, -1, null);
            }
            case HAKUREN, KYOKUJITSUJIN, BRINGER_BLAST, DUEL_START, DUEL_END, SHUNKO_BURST, SENKEI_CAST -> VfxTimeline.play(kind, feet.x,
                    feet.y, feet.z, (float) flat.x, 0f, (float) flat.z, 1f, -1, null);
            case GETSUGA_TRAIL, CERO_TRAIL, ICE_DRAGON_TRAIL, FLAME_WAVE_TRAIL, RAIKOBEN_TRAIL, QUINCY_ARROW_TRAIL, BONE_SPEAR_TRAIL,
                 GETSUGA_BLACK_TRAIL, RYUSENKA_TRAIL, HIKOTSU_TRAIL, NAKE_TRAIL, BALA_TRAIL, GRAN_REY_CERO_TRAIL, ACID_TRAIL -> {
                // a flying segment: it starts ahead of the player and travels along the look for a second
                Vec3 at = eye.add(look.scale(2.5)).add(0, -0.3, 0);
                Vec3 v = look.scale(0.9);
                VfxClientHooks.playHeld(kind, at.x, at.y, at.z, (float) v.x, (float) v.y, (float) v.z, 1f, -1, 24);
            }
            case HOLLOW_PURIFY, KONSO, BOSS_ROAR, TSUKISHIRO, HEALING_SPRING, REFORGE, SUMMON_COLUMN, SEKKISEKI_FIZZLE, TERRAIN_DEBRIS,
                 TERRAIN_SCORCH, TERRAIN_FROST, TERRAIN_CUT, TERRAIN_DUST, ICE_ERUPTION, FROST_SPREAD, SCORCH_EMBERS, PETAL_SETTLE -> {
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
            // pass 12: the spit leaves a mouth at eye height; the gob lands five blocks ahead, falling along the look
            case ACID_MUZZLE -> VfxTimeline.play(kind, eye.x, eye.y - 0.2, eye.z, (float) look.x, (float) look.y, (float) look.z, 1f,
                    -1, null);
            case ACID_SPLASH -> {
                Vec3 at = feet.add(flat.scale(5)).add(0, 0.2, 0);
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) flat.x, -0.4f, (float) flat.z, 1f, -1, null);
            }
            case REND -> VfxTimeline.play(kind, feet.x, feet.y + 1.2, feet.z, (float) flat.x, 0f, (float) flat.z, 1f, -1, null);
            case DEVOUR -> {
                // a kill four blocks ahead, eaten into the chest
                Vec3 at = feet.add(flat.scale(4)).add(0, 0.8, 0);
                Vec3 to = feet.add(0, 1.2, 0).subtract(at);
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) to.x, (float) to.y, (float) to.z, 1f, -1, null);
            }
            case ENCROACHMENT -> VfxTimeline.play(kind, feet.x, feet.y + 1.2, feet.z, 0f, 0.5f, 0f, 1f, -1, null);
            case GRAN_REY_CERO_IMPACT -> {
                Vec3 at = feet.add(flat.scale(10));
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) flat.x, 0f, (float) flat.z, 1f, -1, null);
            }
            case RAIKOBEN_EXPLOSION -> {
                Vec3 at = feet.add(flat.scale(12));
                VfxTimeline.play(kind, at.x, at.y, at.z, 0f, 0f, 0f, 1f, -1, null);
            }
            // pass 5: the charges ride the wielder over a one-second wind-up, as Delayed.charge plays them
            case GETSUGA_CHARGE, ICE_CHARGE, FIRE_CHARGE, REISHI_CHARGE, BRINGER_CHARGE, KIDO_CHARGE, RAIKOBEN_CHARGE ->
                    VfxTimeline.playCharge(kind, player, eye.x, eye.y, eye.z, (float) look.x, (float) look.y, (float) look.z, 1f, -1, 20);
            case KIDO_BYAKURAI, KIDO_ROPE, EL_DIRECTO -> {
                Vec3 v = kind == VfxKind.EL_DIRECTO ? look : look.scale(kind == VfxKind.KIDO_BYAKURAI ? 24 : 8);
                VfxTimeline.play(kind, eye.x, eye.y, eye.z, (float) v.x, (float) v.y, (float) v.z, 1f, -1, null);
            }
            case SOKATSUI_WAVE -> VfxTimeline.play(kind, feet.x, feet.y, feet.z, (float) flat.x, 0f, (float) flat.z, 1f, -1, null);
            case HOLLOW_ROAR, CERO_DOBLE_OPEN -> {
                Vec3 at = kind == VfxKind.CERO_DOBLE_OPEN ? eye.add(look.scale(0.6)) : eye;
                VfxTimeline.play(kind, at.x, at.y, at.z, (float) look.x, (float) look.y, (float) look.z, 1f, -1, null);
            }
            case KIDO_BIND, QUINCY_CAGE -> {
                Vec3 at = feet.add(flat.scale(4)).add(0, 0.9, 0);
                VfxTimeline.play(kind, at.x, at.y, at.z, 0f, 0f, 0f, 0.9f, -1, null);
            }
            case ZWINGER_MARK, DIRTY_BOOTS, LA_MUERTE -> {
                Vec3 at = feet.add(flat.scale(kind == VfxKind.DIRTY_BOOTS ? 0 : 7));
                VfxTimeline.play(kind, at.x, at.y, at.z, 0f, 0f, 0f, 1.4f, -1, null);
            }
            // pass 6
            case COUNTER_GUARD, TSURARA_VOLLEY, SHUNKO_STRIKE -> VfxTimeline.play(kind, feet.x, feet.y, feet.z, (float) flat.x, 0f,
                    (float) flat.z, kind == VfxKind.SHUNKO_STRIKE ? 1.2f : 1f, -1, null);
            case ZANJUTSU_CUT, WHIP_SWEEP -> VfxTimeline.play(kind, feet.x, feet.y + 1.1, feet.z, (float) look.x, (float) look.y,
                    (float) look.z, kind == VfxKind.WHIP_SWEEP ? 2f : 1.1f, -1, null);
            case SENKA_STRIKE, RUSHING_CUT -> {
                Vec3 to = flat.scale(6);
                VfxTimeline.play(kind, feet.x, feet.y, feet.z, (float) to.x, (float) to.y, (float) to.z, 1f, -1, null);
            }
            case SHIRAFUNE_BLADE, EXTENDING_SWEEP, TENCHI_KAIJIN_CUT -> {
                Vec3 v = look.scale(kind == VfxKind.SHIRAFUNE_BLADE ? 14 : kind == VfxKind.EXTENDING_SWEEP ? 10 : 16);
                VfxTimeline.play(kind, eye.x, eye.y, eye.z, (float) v.x, (float) v.y, (float) v.z, 1f, -1, null);
            }
            case SENNEN_HYORO_MARK, SENNEN_HYORO_CLOSE, GOKEI_SPHERE, JOKAKU_ENJO -> {
                Vec3 at = kind == VfxKind.JOKAKU_ENJO ? feet : feet.add(flat.scale(7));
                float s = switch (kind) {
                    case SENNEN_HYORO_MARK -> 1.4f;
                    case SENNEN_HYORO_CLOSE -> 1.75f;
                    case GOKEI_SPHERE -> 3f;
                    default -> 2f;
                };
                VfxTimeline.play(kind, at.x, at.y, at.z, 0f, 0f, 0f, s, -1, null);
            }
            case HIGA_ZEKKO -> {
                Vec3 at = feet.add(flat.scale(7)).add(0, 1, 0);
                VfxTimeline.play(kind, at.x, at.y, at.z, 0f, 0f, 0f, 0.8f, -1, null);
            }
            case ZWINGER_PULSE -> {
                Vec3 at = feet.add(flat.scale(7)).add(0, 4, 0);
                VfxTimeline.play(kind, at.x, at.y, at.z, 0f, -1f, 0f, 1.4f, -1, null);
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
