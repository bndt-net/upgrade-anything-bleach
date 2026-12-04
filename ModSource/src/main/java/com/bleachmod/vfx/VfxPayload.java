package com.bleachmod.vfx;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.network.codec.StreamCodec;

/**
 * Server to client: "play effect {@code kind} here". 35 bytes or so; the look is decided entirely on the client.
 *
 * @param caster entity id + 1 of the one the effect is attached to (0 = none): a charge follows its caster's hand and look
 * @param ticks  a charge's wind-up in ticks (0 = the effect's own timing): its release beat lands on this tick
 */
public record VfxPayload(int kind, double x, double y, double z, float dx, float dy, float dz, float scale, int color, int caster,
                         int ticks) implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<VfxPayload> TYPE = new CustomPacketPayload.Type<>(BleachMod.id("vfx"));

    public static final StreamCodec<ByteBuf, VfxPayload> STREAM_CODEC = StreamCodec.of(VfxPayload::write, VfxPayload::read);

    /** A plain effect: not attached, its own timing. */
    public VfxPayload(int kind, double x, double y, double z, float dx, float dy, float dz, float scale, int color) {
        this(kind, x, y, z, dx, dy, dz, scale, color, 0, 0);
    }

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
        ByteBufCodecs.VAR_INT.encode(buf, p.caster);
        ByteBufCodecs.VAR_INT.encode(buf, p.ticks);
    }

    private static VfxPayload read(ByteBuf buf) {
        int kind = ByteBufCodecs.VAR_INT.decode(buf);
        return new VfxPayload(kind, buf.readDouble(), buf.readDouble(), buf.readDouble(),
                buf.readFloat(), buf.readFloat(), buf.readFloat(), buf.readFloat(), buf.readInt(),
                ByteBufCodecs.VAR_INT.decode(buf), ByteBufCodecs.VAR_INT.decode(buf));
    }

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
