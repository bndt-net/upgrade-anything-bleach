package com.bleachmod.net;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Client to server: "open my charm screen". No data. */
public record OpenCharmsPayload() implements CustomPacketPayload {
    public static final OpenCharmsPayload INSTANCE = new OpenCharmsPayload();
    public static final CustomPacketPayload.Type<OpenCharmsPayload> TYPE = new CustomPacketPayload.Type<>(BleachMod.id("open_charms"));
    public static final StreamCodec<ByteBuf, OpenCharmsPayload> STREAM_CODEC = StreamCodec.unit(INSTANCE);

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
