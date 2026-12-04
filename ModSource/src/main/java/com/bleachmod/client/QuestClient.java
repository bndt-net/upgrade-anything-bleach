package com.bleachmod.client;

import com.bleachmod.BleachMod;
import com.bleachmod.client.quest.QuestHud;
import com.bleachmod.client.quest.QuestScreen;
import com.bleachmod.client.quest.QuestToast;
import com.bleachmod.quest.QuestBook;
import com.bleachmod.quest.QuestNet;
import com.bleachmod.quest.SoulHandbookItem;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;
import net.neoforged.neoforge.client.network.event.RegisterClientPayloadHandlersEvent;

/** Quest lane client side: the quest book screen, toasts, tracker. */
public final class QuestClient {
    public static void init(IEventBus modBus) {
        SoulHandbookItem.openBook = QuestClient::open;
        modBus.addListener((RegisterClientPayloadHandlersEvent e) ->
                e.register(QuestNet.Completed.TYPE, (payload, ctx) -> onCompleted(payload.quest())));
        modBus.addListener((RegisterGuiLayersEvent e) ->
                e.registerAbove(VanillaGuiLayers.SELECTED_ITEM_NAME, BleachMod.id("quest_tracker"), QuestHud::render));
    }

    public static void open() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && mc.gui.screen() == null) {
            mc.gui.setScreen(new QuestScreen());
            mc.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1f));
        }
    }

    private static void onCompleted(String id) {
        QuestBook.Quest quest = QuestBook.get(id);
        if (quest == null) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        mc.gui.toastManager().addToast(new QuestToast(quest));
        mc.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, 1.2f, 0.6f));
    }

    public static void send(CustomPacketPayload payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.getConnection() != null && mc.getConnection().hasChannel(payload)) {
            ClientPacketDistributor.sendToServer(payload);
        }
    }

    /** An item by registry id, or empty if no lane has registered it (yet). */
    public static ItemStack stack(String itemId, int count) {
        Identifier id = Identifier.tryParse(itemId);
        if (id == null || !BuiltInRegistries.ITEM.containsKey(id)) {
            return ItemStack.EMPTY;
        }
        return new ItemStack(BuiltInRegistries.ITEM.getValue(id), count);
    }

    /** UI text under {@code quest.bleachmod.ui.<key>}. */
    public static String tr(String key, Object... args) {
        return Component.translatable("quest.bleachmod.ui." + key, args).getString();
    }

    /** Handbook Lore and Index text under {@code guide.bleachmod.ui.<key>}. */
    public static String trGuide(String key, Object... args) {
        return Component.translatable("guide.bleachmod.ui." + key, args).getString();
    }

    private QuestClient() {
    }
}
