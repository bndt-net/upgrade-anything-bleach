package com.bleachmod.vfx;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/**
 * Server to client: "the held charge of this entity ends" ({@link Vfx#chargeEnd}): {@code fired} snaps it into its release
 * beat, otherwise it fades.
 *
 * @param caster entity id of the one holding the charge
 */
public record VfxChargeEnd(int caster, boolean fired) implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<VfxChargeEnd> TYPE = new CustomPacketPayload.Type<>(BleachMod.id("vfx_charge_end"));

    public static final StreamCodec<ByteBuf, VfxChargeEnd> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, VfxChargeEnd::caster,
            ByteBufCodecs.BOOL, VfxChargeEnd::fired,
            VfxChargeEnd::new);

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
