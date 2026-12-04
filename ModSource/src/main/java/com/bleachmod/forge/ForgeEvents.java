package com.bleachmod.forge;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.forge.ForgeComponents.Forged;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/** Event handlers of the forge. Registered in {@link ForgeInit}. */
public final class ForgeEvents {
    private static final Identifier TEMPER_ID = BleachMod.id("forge_temper");
    private static final Identifier TSUBA_ARMOR_ID = BleachMod.id("forge_tsuba_armor");
    private static final Identifier TSUBA_SPEED_ID = BleachMod.id("forge_tsuba_speed");

    /**
     * Hammer on the Forge Anvil: a strike, never a block break. Cancelled on both sides (the client then neither starts
     * breaking nor calls the block's attack; the server ignores the break). Judged on the server only.
     */
    static void onLeftClickBlock(PlayerInteractEvent.LeftClickBlock event) {
        Player player = event.getEntity();
        Level level = event.getLevel();
        // Only a loaded anvil is struck instead of mined; an empty anvil breaks normally (the piece is synced to the client).
        if (!Forging.isHammer(player.getMainHandItem()) || !(level.getBlockEntity(event.getPos()) instanceof ForgeAnvilBlockEntity anvil)
                || anvil.piece().isEmpty()) {
            return;
        }
        event.setCanceled(true);
        if (event.getAction() == PlayerInteractEvent.LeftClickBlock.Action.START && player instanceof ServerPlayer serverPlayer
                && level instanceof ServerLevel serverLevel) {
            anvil.strike(serverPlayer, serverLevel);
        }
    }

    /** Temper and tsuba bonuses on a sword (anything in {@code #bleachmod:zanpakuto}, the Asauchi included). */
    static void onItemAttributes(ItemAttributeModifierEvent event) {
        ItemStack stack = event.getItemStack();
        if (!stack.is(ModKeys.ZANPAKUTO)) {
            return;
        }
        Forged f = stack.get(ForgeComponents.FORGED.get());
        if (f == null) {
            return;
        }
        float damage = ForgeStats.TEMPER_DAMAGE * f.temper() + f.bonus();
        if (damage > 0f) {
            event.addModifier(Attributes.ATTACK_DAMAGE, new AttributeModifier(TEMPER_ID, damage, AttributeModifier.Operation.ADD_VALUE),
                    EquipmentSlotGroup.MAINHAND);
        }
        float m = ForgeHooks.fittingMultiplier(f.tsubaQuality());
        if (f.tsuba() == ForgeStats.TSUBA_ROUND) {
            event.addModifier(Attributes.ARMOR, new AttributeModifier(TSUBA_ARMOR_ID, ForgeStats.TSUBA_ROUND_ARMOR * m,
                    AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND);
        } else if (f.tsuba() == ForgeStats.TSUBA_PETAL) {
            event.addModifier(Attributes.ATTACK_SPEED, new AttributeModifier(TSUBA_SPEED_ID, ForgeStats.TSUBA_PETAL_SPEED * m,
                    AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL), EquipmentSlotGroup.MAINHAND);
        }
    }

    /** Masterwork spirit steel tools mine 15% faster. */
    static void onBreakSpeed(PlayerEvent.BreakSpeed event) {
        ItemStack tool = event.getEntity().getMainHandItem();
        if (ForgeItems.isSpiritSteelTool(tool) && tool.getOrDefault(ForgeComponents.QUALITY.get(), ForgeStats.SOUND) == ForgeStats.MASTERWORK) {
            event.setNewSpeed(event.getNewSpeed() * ForgeStats.MASTERWORK_TOOL_BONUS);
        }
    }

    static void onTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        Integer quality = stack.get(ForgeComponents.QUALITY.get());
        if (quality != null) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.forge.quality", Forging.qualityName(quality)));
        }
        Integer imprint = stack.get(ForgeComponents.IMPRINT_BONUS.get());
        if (imprint != null) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.forge.forged_asauchi", imprint).withStyle(ChatFormatting.DARK_AQUA));
        }
        Forged f = stack.get(ForgeComponents.FORGED.get());
        if (f == null || !stack.is(ModKeys.ZANPAKUTO)) {
            return;
        }
        if (f.temper() > 0) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.forge.temper", f.temper(), ForgeStats.MAX_TEMPER)
                    .withStyle(ChatFormatting.AQUA));
        }
        if (f.tsuba() >= 0) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.forge.sword_tsuba",
                    Component.translatable("tsuba.bleachmod." + ForgeStats.TSUBA_KEYS[Math.clamp(f.tsuba(), 0, 3)]),
                    Forging.qualityName(f.tsubaQuality())).withStyle(ChatFormatting.GRAY));
        }
        if (f.wrap() >= 0) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.forge.sword_wrap",
                    Component.literal("■").withColor(f.wrap())).withStyle(ChatFormatting.GRAY));
        }
        if (f.menuki() >= 0) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.forge.sword_menuki", Forging.qualityName(f.menuki()))
                    .withStyle(ChatFormatting.GRAY));
        }
    }

    private ForgeEvents() {
    }
}
