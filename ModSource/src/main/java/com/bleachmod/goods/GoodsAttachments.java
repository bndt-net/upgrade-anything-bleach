package com.bleachmod.goods;

import java.util.List;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;

import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/** Player data of the goods. Saved with the player and kept through death; server only. */
public final class GoodsAttachments {
    static final DeferredRegister<AttachmentType<?>> REGISTER = DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);

    /** Tea blends this player has drunk at least once (TeaBlend ids), for the first-cup quest trigger. */
    public static final Supplier<AttachmentType<List<String>>> TEAS_TASTED = REGISTER.register("teas_tasted",
            () -> AttachmentType.<List<String>>builder(() -> List.of())
                    .serialize(Codec.STRING.listOf().fieldOf("blends"))
                    .copyOnDeath()
                    .build());

    private GoodsAttachments() {
    }
}
