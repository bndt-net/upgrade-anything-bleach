package com.bleachmod.quest;

import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/** The quest lane's registrations: the per-player quest attachment and the handbook item. */
public final class QuestRegistry {
    static final DeferredRegister<AttachmentType<?>> ATTACHMENTS =
            DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);

    /** Quest progress. Saved, kept through death, synced only to the player it belongs to. */
    public static final Supplier<AttachmentType<QuestData>> DATA = ATTACHMENTS.register("quests",
            () -> AttachmentType.builder(() -> new QuestData())
                    .serialize(QuestData.CODEC)
                    .sync((holder, to) -> holder == to, QuestData.STREAM_CODEC)
                    .copyOnDeath()
                    .build());

    public static final DeferredItem<SoulHandbookItem> SOUL_HANDBOOK = ModTab.add(
            ITEMS.registerItem("soul_handbook", SoulHandbookItem::new, p -> p.stacksTo(1)));

    static void register(IEventBus modBus) {
        ATTACHMENTS.register(modBus);
        ITEMS.register(modBus);
    }

    private QuestRegistry() {
    }
}
