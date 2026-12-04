package com.bleachmod.net;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/**
 * Client to server: a click in the inventory's charm column. Only says what was clicked; the server checks the index,
 * the carried stack and the charm rules itself ({@code charm.Charms.clickSlot / equipFromInventory}).
 *
 * @param action {@link #CLICK}, {@link #SHIFT_CLICK} (both: {@code index} is a charm slot) or {@link #EQUIP}
 *               ({@code index} is a slot of the inventory menu holding a charm)
 */
public record CharmClickPayload(int action, int index) implements CustomPacketPayload {
    public static final int CLICK = 0;
    public static final int SHIFT_CLICK = 1;
    public static final int EQUIP = 2;

    public static final CustomPacketPayload.Type<CharmClickPayload> TYPE = new CustomPacketPayload.Type<>(BleachMod.id("charm_click"));
    public static final StreamCodec<ByteBuf, CharmClickPayload> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, CharmClickPayload::action,
            ByteBufCodecs.VAR_INT, CharmClickPayload::index,
            CharmClickPayload::new);

    @Override
    public CustomPacketPayload.Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
