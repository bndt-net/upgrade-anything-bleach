package com.bleachmod.combat;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/**
 * Server to one client: the Substitute Badge's Hollow sense (Design/Expansion.md section 3). {@code band} is
 * {@link #NONE}, {@link #NEAR}, {@link #MID} or {@link #FAR}; {@code tier} the Hollow class 1 to 4; {@code yaw} the
 * world direction to the Hollow in degrees, in the same convention as an entity's yaw (0 = +Z, 90 = -X).
 * The client handler is registered in {@code client.CombatClient}. COMMON class.
 */
public record HollowSensePayload(int band, int tier, float yaw) implements CustomPacketPayload {
    public static final int NONE = -1;
    public static final int NEAR = 0;
    public static final int MID = 1;
    public static final int FAR = 2;

    public static final Type<HollowSensePayload> TYPE = new Type<>(BleachMod.id("hollow_sense"));
    public static final StreamCodec<ByteBuf, HollowSensePayload> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, HollowSensePayload::band,
            ByteBufCodecs.VAR_INT, HollowSensePayload::tier,
            ByteBufCodecs.FLOAT, HollowSensePayload::yaw,
            HollowSensePayload::new);

    @Override
    public Type<HollowSensePayload> type() {
        return TYPE;
    }
}
