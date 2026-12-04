package com.bleachmod.anim;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/**
 * Server to the player and everyone tracking them: "player {@code entityId} is doing {@code pose} (a {@link Pose}
 * ordinal), its first frame held {@code ticks} (0: the pose's own), at {@code strength} (1 normal)". About 7 bytes.
 * Drawing only: nothing on the client changes what the move does or when it lands.
 */
public record PosePayload(int entityId, int pose, int ticks, float strength) implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<PosePayload> TYPE = new CustomPacketPayload.Type<>(BleachMod.id("pose"));

    public static final StreamCodec<ByteBuf, PosePayload> STREAM_CODEC = StreamCodec.of(PosePayload::write, PosePayload::read);

    private static void write(ByteBuf buf, PosePayload p) {
        ByteBufCodecs.VAR_INT.encode(buf, p.entityId);
        ByteBufCodecs.VAR_INT.encode(buf, p.pose);
        ByteBufCodecs.VAR_INT.encode(buf, p.ticks);
        buf.writeFloat(p.strength);
    }

    private static PosePayload read(ByteBuf buf) {
        return new PosePayload(ByteBufCodecs.VAR_INT.decode(buf), ByteBufCodecs.VAR_INT.decode(buf),
                ByteBufCodecs.VAR_INT.decode(buf), buf.readFloat());
    }

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
