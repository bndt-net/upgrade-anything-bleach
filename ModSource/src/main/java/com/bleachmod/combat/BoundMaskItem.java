package com.bleachmod.combat;

import java.util.List;
import java.util.function.Consumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.item.component.TooltipDisplay;

/**
 * The Hollow's own mask as an item. RETIRED for play on 2026-12-05 (owner: a Hollow is born with its mask): nothing
 * hands it out, no key asks for it, and one found in a survival inventory removes itself. It stays registered as a
 * Creative tool. It used to be the path's carried item (Design/Paths.md, "Becoming a Hollow, and its items").
 * One item with two looks: the whole mask ("Bound Mask") at stages 1 and 2, the jaw fragment ("Mask Remnant") from
 * stage 3, picked by the first flag of {@code minecraft:custom_model_data}, which the holder's stage sets while the
 * mask is in their inventory. Never worn on the head. In Creative, held in the main hand, it lends the Hollow keys
 * ({@link Unbound#lends}).
 */
public class BoundMaskItem extends Item {
    private static final CustomModelData REMNANT = new CustomModelData(List.of(), List.of(true), List.of(), List.of());

    public BoundMaskItem(Properties properties) {
        super(properties);
    }

    /** True if this stack shows the remnant (jaw fragment) look. */
    public static boolean remnant(ItemStack stack) {
        CustomModelData data = stack.get(DataComponents.CUSTOM_MODEL_DATA);
        return data != null && Boolean.TRUE.equals(data.getBoolean(0));
    }

    /** The look a Hollow of this stage's mask has: the remnant once the mask has broken (stage 3, Arrancar). */
    static boolean remnantFor(SoulData data) {
        return data.isHollow() && data.stage() >= Stage.BANKAI;
    }

    /** Sets the stack's look for its holder. Returns true if it changed. */
    static boolean match(ItemStack stack, SoulData holder) {
        boolean want = remnantFor(holder);
        if (remnant(stack) == want) {
            return false;
        }
        if (want) {
            stack.set(DataComponents.CUSTOM_MODEL_DATA, REMNANT);
        } else {
            stack.remove(DataComponents.CUSTOM_MODEL_DATA);
        }
        return true;
    }

    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, @Nullable EquipmentSlot slot) {
        if (owner instanceof Player player && player.tickCount % 20 == 0) {
            if (!player.isCreative()) {
                // Retired 2026-12-05: a Hollow is born with its mask and needs no item. A mask left in an inventory by an
                // older save goes; in Creative it stays as the tool that lends the Hollow keys (Unbound.lends).
                stack.setCount(0);
                return;
            }
            match(stack, Progression.get(player));
        }
    }

    @Override
    public Component getName(ItemStack stack) {
        return remnant(stack) ? Component.translatable(getDescriptionId() + ".remnant") : super.getName(stack);
    }

    @Override
    public boolean canFitInsideContainerItems() {
        return false;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable(remnant(stack) ? "tooltip.bleachmod.bound_mask.remnant" : "tooltip.bleachmod.bound_mask")
                .withStyle(ChatFormatting.GRAY));
    }
}
