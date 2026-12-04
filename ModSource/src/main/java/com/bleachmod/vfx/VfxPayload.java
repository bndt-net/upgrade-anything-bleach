package com.bleachmod.vfx;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Server to client: "play effect {@code kind} here". 33 bytes or so; the look is decided entirely on the client. */
public record VfxPayload(int kind, double x, double y, double z, float dx, float dy, float dz, float scale, int color)
        implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<VfxPayload> TYPE = new CustomPacketPayload.Type<>(BleachMod.id("vfx"));

    public static final StreamCodec<ByteBuf, VfxPayload> STREAM_CODEC = StreamCodec.of(VfxPayload::write, VfxPayload::read);

    private static void write(ByteBuf buf, VfxPayload p) {
        ByteBufCodecs.VAR_INT.encode(buf, p.kind);
        buf.writeDouble(p.x);
        buf.writeDouble(p.y);
        buf.writeDouble(p.z);
        buf.writeFloat(p.dx);
        buf.writeFloat(p.dy);
        buf.writeFloat(p.dz);
        buf.writeFloat(p.scale);
        buf.writeInt(p.color);
    }

    private static VfxPayload read(ByteBuf buf) {
        int kind = ByteBufCodecs.VAR_INT.decode(buf);
        return new VfxPayload(kind, buf.readDouble(), buf.readDouble(), buf.readDouble(),
                buf.readFloat(), buf.readFloat(), buf.readFloat(), buf.readFloat(), buf.readInt());
    }

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
