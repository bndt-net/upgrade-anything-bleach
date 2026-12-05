package com.bleachmod.net;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/**
 * Client to server: "the player let go of the ability key that started a held charge" (a Cero held to charge). The
 * server ends the charge, if that key's charge is running; it also ends it by itself at the cap.
 */
public record ChargeReleasePayload(int ability) implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<ChargeReleasePayload> TYPE =
            new CustomPacketPayload.Type<>(BleachMod.id("charge_release"));

    public static final StreamCodec<ByteBuf, ChargeReleasePayload> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, ChargeReleasePayload::ability,
            ChargeReleasePayload::new);

    public ChargeReleasePayload(Ability ability) {
        this(ability.ordinal());
    }

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
