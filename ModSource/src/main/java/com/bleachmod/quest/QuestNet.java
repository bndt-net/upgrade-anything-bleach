package com.bleachmod.quest;

import com.bleachmod.BleachMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

/**
 * Quest payloads. The quest state itself travels as a synced attachment; these carry only requests and one notice.
 * The client's handler for {@link Completed} is registered in {@code client.QuestClient}. COMMON class.
 */
public final class QuestNet {
    private static final StreamCodec<ByteBuf, String> ID = ByteBufCodecs.stringUtf8(64);

    /** Client to server: "give me the reward of this quest". */
    public record Claim(String quest) implements CustomPacketPayload {
        public static final Type<Claim> TYPE = new Type<>(BleachMod.id("quest_claim"));
        public static final StreamCodec<ByteBuf, Claim> STREAM_CODEC = StreamCodec.composite(ID, Claim::quest, Claim::new);

        @Override
        public Type<Claim> type() {
            return TYPE;
        }
    }

    /** Client to server: "track this quest on my HUD" ("" = none). */
    public record Pin(String quest) implements CustomPacketPayload {
        public static final Type<Pin> TYPE = new Type<>(BleachMod.id("quest_pin"));
        public static final StreamCodec<ByteBuf, Pin> STREAM_CODEC = StreamCodec.composite(ID, Pin::quest, Pin::new);

        @Override
        public Type<Pin> type() {
            return TYPE;
        }
    }

    /** Server to client: "this quest was just completed" (toast and sound). */
    public record Completed(String quest) implements CustomPacketPayload {
        public static final Type<Completed> TYPE = new Type<>(BleachMod.id("quest_completed"));
        public static final StreamCodec<ByteBuf, Completed> STREAM_CODEC = StreamCodec.composite(ID, Completed::quest, Completed::new);

        @Override
        public Type<Completed> type() {
            return TYPE;
        }
    }

    static void register(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(Claim.TYPE, Claim.STREAM_CODEC, Quests::onClaim);
        registrar.playToServer(Pin.TYPE, Pin.STREAM_CODEC, Quests::onPin);
        registrar.playToClient(Completed.TYPE, Completed.STREAM_CODEC);
    }

    private QuestNet() {
    }
}
