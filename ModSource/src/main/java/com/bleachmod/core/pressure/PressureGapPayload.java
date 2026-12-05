package com.bleachmod.core.pressure;

import java.util.List;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/**
 * Server to one player: which spirit beings near them outrank them, and by how much. Sent by {@link PressureIndicator}
 * only when the list changes. COMMON class: nothing client-only here; the client handler is in {@code client.HudClient}.
 *
 * <p>{@code feltTier}: the gap tier (1..4, see {@code SpiritPressure.gapTier}) of the strongest being currently weighing
 * on this player, 0 when nothing is. {@code yours}: this player's own rating as the server reckons it (the HUD sets a
 * goggles reading against it). {@code marks}: flat pairs (entity id, code) where {@code code & TIER_MASK} is the gap
 * tier and {@link #TARGETS_YOU} is set when that mob is targeting this player.
 */
public record PressureGapPayload(int feltTier, int yours, List<Integer> marks) implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<PressureGapPayload> TYPE =
            new CustomPacketPayload.Type<>(BleachMod.id("pressure_gap"));

    public static final int TIER_MASK = 7;
    public static final int TARGETS_YOU = 8;

    public static final StreamCodec<ByteBuf, PressureGapPayload> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, PressureGapPayload::feltTier,
            ByteBufCodecs.VAR_INT, PressureGapPayload::yours,
            ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list(PressureIndicator.MAX_MARKS * 2)), PressureGapPayload::marks,
            PressureGapPayload::new);

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
