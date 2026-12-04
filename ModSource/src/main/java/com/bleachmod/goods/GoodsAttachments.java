package com.bleachmod.goods;

import java.util.List;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.CharmData;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.world.item.ItemStack;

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

    /**
     * Gigai Charm: what a dead player keeps until they respawn, by inventory slot, plus the charm slots. On the dead
     * player, saved with them, so it survives a logout or a server stop on the death screen. Not copied on death:
     * {@code GoodsEvents.onClone} reads it from the old body and gives the items back.
     *
     * @param inventory one stack per inventory slot, empty ones included
     */
    public record Kept(List<ItemStack> inventory, CharmData charms) {
        public static final Kept NONE = new Kept(List.of(), CharmData.EMPTY);
        /** A stack that can no longer be read (its item or a component was removed) becomes empty; the rest are kept. */
        static final MapCodec<Kept> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
                ItemStack.OPTIONAL_CODEC.orElse(ItemStack.EMPTY).listOf().optionalFieldOf("inventory", List.of()).forGetter(Kept::inventory),
                CharmData.CODEC.forGetter(Kept::charms)).apply(i, Kept::new));

        public boolean isEmpty() {
            return this.inventory.stream().allMatch(ItemStack::isEmpty) && this.charms.isEmpty();
        }
    }

    public static final Supplier<AttachmentType<Kept>> KEPT_ON_DEATH = REGISTER.register("kept_on_death",
            () -> AttachmentType.builder(() -> Kept.NONE)
                    .serialize(Kept.CODEC, kept -> !kept.isEmpty())
                    .build());

    private GoodsAttachments() {
    }
}
