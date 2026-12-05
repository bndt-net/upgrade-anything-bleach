package com.bleachmod.combat;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/**
 * Server to one client: what the Reiatsu Goggles read off the living thing the wearer looks at (Design/MobAttacks.md
 * section 6, "Readout"). {@code entity} is the being's network id, or {@link #NOTHING} when the wearer looks at
 * nothing or took the goggles off; {@code rating} its true spiritual pressure; {@code word} the class word, -1 for no
 * pressure, else 0 Faint, 1 Present, 2 Heavy, 3 Crushing, 4 Overwhelming; {@code hidden} true while the being is
 * hiding or sealing its pressure. Computed by {@link Goggles}; drawn by {@code client.hud.GogglesHud}. COMMON class.
 */
public record GogglesReadPayload(int entity, int rating, int word, boolean hidden) implements CustomPacketPayload {
    public static final int NOTHING = -1;
    public static final int WORDS = 5;
    public static final GogglesReadPayload NONE = new GogglesReadPayload(NOTHING, 0, -1, false);

    public static final Type<GogglesReadPayload> TYPE = new Type<>(BleachMod.id("goggles_read"));
    public static final StreamCodec<ByteBuf, GogglesReadPayload> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, GogglesReadPayload::entity,
            ByteBufCodecs.VAR_INT, GogglesReadPayload::rating,
            ByteBufCodecs.VAR_INT, GogglesReadPayload::word,
            ByteBufCodecs.BOOL, GogglesReadPayload::hidden,
            GogglesReadPayload::new);

    @Override
    public Type<GogglesReadPayload> type() {
        return TYPE;
    }
}
