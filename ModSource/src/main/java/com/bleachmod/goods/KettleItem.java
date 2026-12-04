package com.bleachmod.goods;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.BlockItemStateProperties;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.block.Block;

/** The iron kettle as an item: says how much water it carries and whether it is still hot (Design/Expansion.md 23.1). */
public class KettleItem extends BlockItem {
    public KettleItem(Block block, Properties properties) {
        super(block, properties);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        Integer water = stack.getOrDefault(DataComponents.BLOCK_STATE, BlockItemStateProperties.EMPTY).get(KettleBlock.WATER);
        builder.accept(Component.translatable("tooltip.bleachmod.kettle.water", water == null ? 0 : water, GoodsStats.KETTLE_CAPACITY)
                .withStyle(ChatFormatting.AQUA));
        if (stack.has(GoodsItems.HOT_UNTIL.get())) {
            builder.accept(Component.translatable("tooltip.bleachmod.kettle.hot").withStyle(ChatFormatting.GOLD));
        }
    }
}
