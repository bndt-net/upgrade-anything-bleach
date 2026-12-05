package com.bleachmod.net;

import java.util.function.BiConsumer;

import com.bleachmod.charm.Charms;

import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.handling.IPayloadContext;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

public final class Net {
    /** Set by the combat lane: what to do when a player presses an ability key. Runs on the server thread. */
    public static BiConsumer<ServerPlayer, Ability> abilityHandler = (player, ability) -> { };
    /** Set by the combat lane: what to do when a player lets go of the key holding a charge. Runs on the server thread. */
    public static BiConsumer<ServerPlayer, Ability> chargeReleaseHandler = (player, ability) -> { };

    public static void register(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1");
        registrar.playToServer(AbilityKeyPayload.TYPE, AbilityKeyPayload.STREAM_CODEC, Net::onAbilityKey);
        registrar.playToServer(ChargeReleasePayload.TYPE, ChargeReleasePayload.STREAM_CODEC, Net::onChargeRelease);
        registrar.playToServer(OpenCharmsPayload.TYPE, OpenCharmsPayload.STREAM_CODEC, Net::onOpenCharms);
        registrar.playToServer(CharmClickPayload.TYPE, CharmClickPayload.STREAM_CODEC, Net::onCharmClick);
        registrar.playToClient(CooldownSyncPayload.TYPE, CooldownSyncPayload.STREAM_CODEC); // handler: client.HudClient
    }

    private static void onAbilityKey(AbilityKeyPayload payload, IPayloadContext context) {
        Ability ability = Ability.byId(payload.ability());
        if (ability != null && context.player() instanceof ServerPlayer player && player.isAlive() && !player.isSpectator()) {
            KeySet.set(player, payload.second());
            abilityHandler.accept(player, ability);
        }
    }

    private static void onChargeRelease(ChargeReleasePayload payload, IPayloadContext context) {
        Ability ability = Ability.byId(payload.ability());
        if (ability != null && context.player() instanceof ServerPlayer player) {
            chargeReleaseHandler.accept(player, ability);
        }
    }

    private static void onOpenCharms(OpenCharmsPayload payload, IPayloadContext context) {
        if (context.player() instanceof ServerPlayer player) {
            Charms.open(player);
        }
    }

    /** Every check (index range, open menu, carried stack, alive, spectator) is in {@link Charms}. */
    private static void onCharmClick(CharmClickPayload payload, IPayloadContext context) {
        if (context.player() instanceof ServerPlayer player) {
            switch (payload.action()) {
                case CharmClickPayload.CLICK -> Charms.clickSlot(player, payload.index(), false);
                case CharmClickPayload.SHIFT_CLICK -> Charms.clickSlot(player, payload.index(), true);
                case CharmClickPayload.EQUIP -> Charms.equipFromInventory(player, payload.index());
                default -> { }
            }
        }
    }

    private Net() {
    }
}
