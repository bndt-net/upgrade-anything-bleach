package com.bleachmod.vfx;

import java.util.function.Predicate;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * VFX lane entry point. Other lanes only ever call {@link #play}. Common code: it registers the particle types and
 * the payload, and sends; everything visual happens in {@code com.bleachmod.client.vfx} on the client.
 */
public final class Vfx {
    /** Tint for effects that come in several colours (Cero): 0xRRGGBB, or -1 for the effect's own colour. */
    public static final int DEFAULT_COLOR = -1;

    /** Protocol version of {@link VfxPayload}; bump when its fields change. */
    private static final String PROTOCOL = "3";
    /** Scale passed to clients is clamped to this range so a bad caller cannot blow the particle budget. */
    private static final float MIN_SCALE = 0.1f;
    private static final float MAX_SCALE = 8f;

    public static void init(IEventBus modBus) {
        VfxParticles.REGISTER.register(modBus);
        modBus.addListener(Vfx::registerPayloads);
    }

    private static void registerPayloads(RegisterPayloadHandlersEvent event) {
        // The client handler is added by VfxClient through RegisterClientPayloadHandlersEvent.
        event.registrar(PROTOCOL).playToClient(VfxPayload.TYPE, VfxPayload.STREAM_CODEC)
                .playToClient(VfxChargeEnd.TYPE, VfxChargeEnd.STREAM_CODEC);
    }

    /**
     * Shows an effect to every client near {@code position}. Call on the server.
     *
     * @param direction the way the effect faces or travels (need not be normalised); {@link Vec3#ZERO} if it has none
     * @param scale     1 for normal size; bigger mobs and stronger attacks pass more
     * @param color     0xRRGGBB tint, or {@link #DEFAULT_COLOR}
     */
    public static void play(ServerLevel level, Vec3 position, VfxKind kind, Vec3 direction, float scale, int color) {
        play(level, position, kind, direction, scale, color, null);
    }

    /**
     * As {@link #play(ServerLevel, Vec3, VfxKind, Vec3, float, int)}, but only players tracking the chunk who pass
     * {@code audience} are sent it (null = all). For an effect made by a Hollow or Plus soul pass
     * {@code p -> SpiritPressure.perceives.test(p, mob)} so a player who cannot sense the spirit sees nothing.
     */
    public static void play(ServerLevel level, Vec3 position, VfxKind kind, Vec3 direction, float scale, int color,
                            Predicate<ServerPlayer> audience) {
        if (level == null || position == null || kind == null) {
            return;
        }
        Vec3 d = direction == null ? Vec3.ZERO : direction;
        float s = Float.isFinite(scale) ? Math.clamp(scale, MIN_SCALE, MAX_SCALE) : 1f;
        VfxPayload payload = new VfxPayload(kind.ordinal(), position.x, position.y, position.z,
                (float) d.x, (float) d.y, (float) d.z, s, color);
        ChunkPos chunk = ChunkPos.containing(BlockPos.containing(position));
        if (audience == null) {
            // Everyone whose client has this chunk loaded; the client then culls by distance to its camera.
            PacketDistributor.sendToPlayersTrackingChunk(level, chunk, payload);
            return;
        }
        // Same recipients as PacketDistributor.sendToPlayersTrackingChunk, filtered.
        for (ServerPlayer player : level.getChunkSource().chunkMap.getPlayers(chunk, false)) {
            if (audience.test(player)) {
                PacketDistributor.sendToPlayer(player, payload);
            }
        }
    }

    public static void play(ServerLevel level, Vec3 position, VfxKind kind) {
        play(level, position, kind, Vec3.ZERO, 1f, DEFAULT_COLOR);
    }

    /**
     * A wind-up that follows its caster: the client attaches {@code kind} (a charge kind, e.g. {@link VfxKind#CERO_CHARGE},
     * {@link VfxKind#KIDO_CHARGE}) to {@code caster}'s eyes and look for as long as the caster turns and moves, and
     * stretches its build-up so that its release beat (flash and recoil ring) lands {@code ticks} ticks from now, when the
     * server fires. A client that does not see the caster plays it at the caster's eyes along the look. Call on the server.
     */
    public static void charge(ServerLevel level, Entity caster, VfxKind kind, int ticks, float scale, int color) {
        if (level == null || caster == null || kind == null) {
            return;
        }
        Vec3 eye = caster.getEyePosition();
        Vec3 look = caster.getLookAngle();
        float s = Float.isFinite(scale) ? Math.clamp(scale, MIN_SCALE, MAX_SCALE) : 1f;
        VfxPayload payload = new VfxPayload(kind.ordinal(), eye.x, eye.y, eye.z, (float) look.x, (float) look.y, (float) look.z, s,
                color, caster.getId() + 1, Math.clamp(ticks, 0, MAX_CHARGE_TICKS));
        PacketDistributor.sendToPlayersTrackingChunk(level, ChunkPos.containing(BlockPos.containing(eye)), payload);
    }

    /**
     * A wind-up played in place at {@code at} along {@code direction} (a mob's mouth, fingertip or horns), its release beat
     * stretched to land {@code ticks} ticks from now, sent only to players tracking the spot who pass {@code audience}
     * (null = all). Unlike {@link #charge(ServerLevel, Entity, VfxKind, int, float, int)} it does not follow anyone.
     */
    public static void charge(ServerLevel level, Vec3 at, Vec3 direction, VfxKind kind, int ticks, float scale, int color,
                              Predicate<ServerPlayer> audience) {
        if (level == null || at == null || kind == null) {
            return;
        }
        Vec3 d = direction == null || direction.lengthSqr() < 1.0e-8 ? new Vec3(0, 0, 1) : direction.normalize();
        float s = Float.isFinite(scale) ? Math.clamp(scale, MIN_SCALE, MAX_SCALE) : 1f;
        VfxPayload payload = new VfxPayload(kind.ordinal(), at.x, at.y, at.z, (float) d.x, (float) d.y, (float) d.z, s, color, 0,
                Math.clamp(ticks, 1, MAX_CHARGE_TICKS));
        ChunkPos chunk = ChunkPos.containing(BlockPos.containing(at));
        if (audience == null) {
            PacketDistributor.sendToPlayersTrackingChunk(level, chunk, payload);
            return;
        }
        for (ServerPlayer player : level.getChunkSource().chunkMap.getPlayers(chunk, false)) {
            if (audience.test(player)) {
                PacketDistributor.sendToPlayer(player, payload);
            }
        }
    }

    /**
     * A held charge that follows its caster (a Cero held to charge): the client attaches {@code kind} (a charge kind,
     * e.g. {@link VfxKind#CERO_CHARGE}, {@link VfxKind#GRAN_REY_CERO_CHARGE}) to {@code caster}'s hand and look, and its
     * charge level rises from 0 to 1 over {@code maxTicks} (the Cero vortex grows and draws in, the ball brightens), then
     * holds at full. It never fires by itself: end it with {@link #chargeEnd} when the shot fires or the charge is
     * dropped. A caster holding a charge already has that one cancelled. Call on the server.
     */
    public static void chargeHold(ServerLevel level, Entity caster, VfxKind kind, int maxTicks, float scale, int color) {
        if (level == null || caster == null || kind == null) {
            return;
        }
        Vec3 eye = caster.getEyePosition();
        Vec3 look = caster.getLookAngle();
        float s = Float.isFinite(scale) ? Math.clamp(scale, MIN_SCALE, MAX_SCALE) : 1f;
        // a negative wind-up marks a held charge (VfxClient)
        VfxPayload payload = new VfxPayload(kind.ordinal(), eye.x, eye.y, eye.z, (float) look.x, (float) look.y, (float) look.z, s,
                color, caster.getId() + 1, -Math.clamp(maxTicks, 1, MAX_CHARGE_TICKS));
        PacketDistributor.sendToPlayersTrackingChunk(level, ChunkPos.containing(BlockPos.containing(eye)), payload);
    }

    /**
     * Ends {@code caster}'s held charge ({@link #chargeHold}): {@code fired} = true when the shot is fired (the charge
     * plays its release flash and snaps into the shot's beam at once), false when it is cancelled (it fades). Harmless when
     * the caster holds none. Call on the server.
     */
    public static void chargeEnd(ServerLevel level, Entity caster, boolean fired) {
        if (level == null || caster == null) {
            return;
        }
        PacketDistributor.sendToPlayersTrackingChunk(level, ChunkPos.containing(caster.blockPosition()),
                new VfxChargeEnd(caster.getId(), fired));
    }

    /** Longest wind-up a charge is stretched to (ticks). */
    private static final int MAX_CHARGE_TICKS = 200;

    private Vfx() {
    }
}
