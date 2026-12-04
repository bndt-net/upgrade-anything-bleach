package com.bleachmod.skill;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.handling.IPayloadContext;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

/**
 * The tree's two requests, client to server: buy one rank of a node, and reset the tree. The server checks
 * everything ({@link Skills#buy}, {@link Skills#respec}); the ranks come back through the synced attachment, a refusal
 * as an overlay message. COMMON class.
 */
public final class SkillNet {
    /** Buy one rank of {@code node}. */
    public record Buy(String node) implements CustomPacketPayload {
        public static final Type<Buy> TYPE = new Type<>(BleachMod.id("skill_buy"));
        public static final StreamCodec<ByteBuf, Buy> STREAM_CODEC = ByteBufCodecs.stringUtf8(64).map(Buy::new, Buy::node);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    /** Reset the whole tree (the screen asks for a confirming second click first). */
    public record Respec() implements CustomPacketPayload {
        public static final Respec INSTANCE = new Respec();
        public static final Type<Respec> TYPE = new Type<>(BleachMod.id("skill_respec"));
        public static final StreamCodec<ByteBuf, Respec> STREAM_CODEC = StreamCodec.unit(INSTANCE);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    static void register(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(Buy.TYPE, Buy.STREAM_CODEC, SkillNet::onBuy);
        registrar.playToServer(Respec.TYPE, Respec.STREAM_CODEC, SkillNet::onRespec);
    }

    private static void onBuy(Buy payload, IPayloadContext context) {
        if (context.player() instanceof ServerPlayer player && player.isAlive() && !player.isSpectator()) {
            refuse(player, Skills.buy(player, payload.node()));
        }
    }

    private static void onRespec(Respec payload, IPayloadContext context) {
        if (context.player() instanceof ServerPlayer player && player.isAlive() && !player.isSpectator()) {
            refuse(player, Skills.respec(player));
        }
    }

    private static void refuse(ServerPlayer player, Component why) {
        if (why != null) {
            player.sendOverlayMessage(why.copy().withStyle(net.minecraft.ChatFormatting.RED));
        }
    }

    private SkillNet() {
    }
}
