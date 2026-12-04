package com.bleachmod.net;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Client to server: "the player pressed an ability key". The server decides what, if anything, happens. */
public record AbilityKeyPayload(int ability) implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<AbilityKeyPayload> TYPE =
            new CustomPacketPayload.Type<>(BleachMod.id("ability_key"));

    public static final StreamCodec<ByteBuf, AbilityKeyPayload> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, AbilityKeyPayload::ability,
            AbilityKeyPayload::new);

    public AbilityKeyPayload(Ability ability) {
        this(ability.ordinal());
    }

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
