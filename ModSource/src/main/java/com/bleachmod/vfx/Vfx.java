package com.bleachmod.vfx;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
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
    private static final String PROTOCOL = "1";
    /** Scale passed to clients is clamped to this range so a bad caller cannot blow the particle budget. */
    private static final float MIN_SCALE = 0.1f;
    private static final float MAX_SCALE = 8f;

    public static void init(IEventBus modBus) {
        VfxParticles.REGISTER.register(modBus);
        modBus.addListener(Vfx::registerPayloads);
    }

    private static void registerPayloads(RegisterPayloadHandlersEvent event) {
        // The client handler is added by VfxClient through RegisterClientPayloadHandlersEvent.
        event.registrar(PROTOCOL).playToClient(VfxPayload.TYPE, VfxPayload.STREAM_CODEC);
    }

    /**
     * Shows an effect to every client near {@code position}. Call on the server.
     *
     * @param direction the way the effect faces or travels (need not be normalised); {@link Vec3#ZERO} if it has none
     * @param scale     1 for normal size; bigger mobs and stronger attacks pass more
     * @param color     0xRRGGBB tint, or {@link #DEFAULT_COLOR}
     */
    public static void play(ServerLevel level, Vec3 position, VfxKind kind, Vec3 direction, float scale, int color) {
        if (level == null || position == null || kind == null) {
            return;
        }
        Vec3 d = direction == null ? Vec3.ZERO : direction;
        float s = Float.isFinite(scale) ? Math.clamp(scale, MIN_SCALE, MAX_SCALE) : 1f;
        VfxPayload payload = new VfxPayload(kind.ordinal(), position.x, position.y, position.z,
                (float) d.x, (float) d.y, (float) d.z, s, color);
        // Everyone whose client has this chunk loaded; the client then culls by distance to its camera.
        PacketDistributor.sendToPlayersTrackingChunk(level, ChunkPos.containing(BlockPos.containing(position)), payload);
    }

    public static void play(ServerLevel level, Vec3 position, VfxKind kind) {
        play(level, position, kind, Vec3.ZERO, 1f, DEFAULT_COLOR);
    }

    private Vfx() {
    }
}
