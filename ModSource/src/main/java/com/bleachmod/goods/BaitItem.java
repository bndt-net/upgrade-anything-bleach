package com.bleachmod.goods;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.BlockItemStateProperties;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;

/**
 * The item of a {@link LureBaitBlock} (Design/Expansion.md 23.3). Placing is refused on Peaceful, outside the
 * dimensions where its Hollows exist, and while the player's cooldown for this bait runs; a placed bait starts it.
 */
public class BaitItem extends BlockItem {
    private final LureBaitBlock bait;

    public BaitItem(LureBaitBlock block, Properties properties) {
        super(block, properties);
        this.bait = block;
    }

    @Override
    public InteractionResult place(BlockPlaceContext context) {
        Player player = context.getPlayer();
        Level level = context.getLevel();
        ItemStack stack = context.getItemInHand();
        String refusal = null;
        if (level.getDifficulty() == Difficulty.PEACEFUL) {
            refusal = "message.bleachmod.bait.peaceful";
        } else if (!this.bait.lure().worksIn(level.dimension())) {
            refusal = this.bait.lure() == LureBaitBlock.Lure.KEYED ? "message.bleachmod.bait.wrong_world_keyed" : "message.bleachmod.bait.hueco_only";
        } else if (player != null && player.getCooldowns().isOnCooldown(stack)) {
            refusal = "message.bleachmod.bait.cooldown";
        }
        if (refusal != null) {
            if (player != null && !level.isClientSide()) {
                player.sendOverlayMessage(Component.translatable(refusal).withStyle(ChatFormatting.GRAY));
            }
            return InteractionResult.FAIL;
        }
        InteractionResult result = super.place(context);
        if (result.consumesAction() && player != null && !level.isClientSide()) {
            player.getCooldowns().addCooldown(stack, this.bait.lure().cooldown);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow_bait.placed").withStyle(ChatFormatting.GRAY));
        }
        return result;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        if (this.bait instanceof KeyedBaitBlock) {
            KeyedBaitBlock.Kind kind = stack.getOrDefault(DataComponents.BLOCK_STATE, BlockItemStateProperties.EMPTY).get(KeyedBaitBlock.KIND);
            String who = kind == null || kind == KeyedBaitBlock.Kind.ANY ? "tooltip.bleachmod.bait.any"
                    : "entity.bleachmod." + kind.getSerializedName();
            builder.accept(Component.translatable("tooltip.bleachmod.bait.keyed", Component.translatable(who)).withStyle(ChatFormatting.GOLD));
        }
        builder.accept(Component.translatable("tooltip.bleachmod.bait." + this.bait.lure().name().toLowerCase(java.util.Locale.ROOT))
                .withStyle(ChatFormatting.GRAY));
    }
}
