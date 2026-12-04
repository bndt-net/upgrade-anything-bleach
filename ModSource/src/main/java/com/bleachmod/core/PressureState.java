package com.bleachmod.core;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

/**
 * Spiritual pressure on one player, computed on the server by {@link SpiritPressure} and synced only to that player.
 * {@code pressed} and {@code suppressed} are live values and never saved; the spirit-sense fields are saved and kept
 * through death (Design/Expansion.md section 2).
 *
 * @param pressed    how hard the player is being pressed right now: 0 none, 1 to 3 the gap bands
 * @param suppressed true while Sekkiseki seals the player's spirit power
 * @param latent     latent Reiatsu of a player who has not awakened, 0 to 10; never falls
 * @param kills      hostile mobs killed towards the next latent point
 * @param nearTicks  ticks spent near a Plus soul or inside a bleachmod structure towards the next latent point
 * @param flags      one-off spirit-sense events, see the FLAG_ constants
 */
public record PressureState(int pressed, boolean suppressed, int latent, int kills, int nearTicks, int flags) {
    /** "You feel something watching you." has been shown. */
    public static final int FLAG_TOLD = 1;
    /** The Soul Reaper's Handbook bonus has been given. */
    public static final int FLAG_HANDBOOK = 1 << 1;

    public static final PressureState NONE = new PressureState(0, false, 0, 0, 0, 0);

    /** Saves only the spirit-sense fields. */
    public static final MapCodec<PressureState> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.INT.optionalFieldOf("latent", 0).forGetter(PressureState::latent),
            Codec.INT.optionalFieldOf("kills", 0).forGetter(PressureState::kills),
            Codec.INT.optionalFieldOf("near_ticks", 0).forGetter(PressureState::nearTicks),
            Codec.INT.optionalFieldOf("flags", 0).forGetter(PressureState::flags)
    ).apply(i, (latent, kills, near, flags) -> new PressureState(0, false, latent, kills, near, flags)));

    public static final StreamCodec<ByteBuf, PressureState> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, PressureState::pressed,
            ByteBufCodecs.BOOL, PressureState::suppressed,
            ByteBufCodecs.VAR_INT, PressureState::latent,
            ByteBufCodecs.VAR_INT, PressureState::kills,
            ByteBufCodecs.VAR_INT, PressureState::nearTicks,
            ByteBufCodecs.VAR_INT, PressureState::flags,
            PressureState::new);

    public PressureState withPressed(int v) {
        return new PressureState(v, suppressed, latent, kills, nearTicks, flags);
    }

    public PressureState withSuppressed(boolean v) {
        return new PressureState(pressed, v, latent, kills, nearTicks, flags);
    }

    public PressureState withLatent(int v) {
        return new PressureState(pressed, suppressed, v, kills, nearTicks, flags);
    }

    public PressureState withKills(int v) {
        return new PressureState(pressed, suppressed, latent, v, nearTicks, flags);
    }

    public PressureState withNearTicks(int v) {
        return new PressureState(pressed, suppressed, latent, kills, v, flags);
    }

    public PressureState withFlag(int flag) {
        return new PressureState(pressed, suppressed, latent, kills, nearTicks, flags | flag);
    }

    public boolean hasFlag(int flag) {
        return (flags & flag) != 0;
    }
}
