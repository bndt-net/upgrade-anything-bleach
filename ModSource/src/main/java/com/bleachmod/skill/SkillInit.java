package com.bleachmod.skill;

import java.util.function.Supplier;

import com.bleachmod.BleachMod;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * The skill tree's common registration: the ranks attachment, the two payloads, and the effect events. Call
 * {@code SkillInit.init(modBus)} from the mod constructor. COMMON class.
 */
public final class SkillInit {
    public static final DeferredRegister<AttachmentType<?>> ATTACHMENTS =
            DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);

    /** A player's ranks. Saved, kept through death, synced to that player only. */
    public static final Supplier<AttachmentType<SkillData>> SKILLS = ATTACHMENTS.register("skills",
            () -> AttachmentType.builder(() -> SkillData.EMPTY)
                    .serialize(SkillData.CODEC.fieldOf("ranks"))
                    .sync((holder, to) -> holder == to, SkillData.STREAM_CODEC)
                    .copyOnDeath()
                    .build());

    public static void init(IEventBus modBus) {
        ATTACHMENTS.register(modBus);
        modBus.addListener(SkillNet::register);
        SkillEffects.register(NeoForge.EVENT_BUS);
    }

    private SkillInit() {
    }
}
