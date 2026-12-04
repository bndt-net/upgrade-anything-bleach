package com.bleachmod.goods;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * A cup of tea poured from the teapot (Design/Expansion.md 23.1). Hunger, the sip and the empty cup that comes back are
 * the item's food and consumable components; the blend's effect is {@link TeaBlend#apply}. The stewed cup has no
 * blend of its own: it reads {@link GoodsItems#TEA_BLEND} and gives the weaker effect. The first cup of each blend a
 * player drinks fires the quest trigger {@code tea_blend_<blend>}; the blends tasted are kept on the player.
 */
public class TeaDrinkItem extends Item {
    private final @Nullable TeaBlend blend;

    /** {@code blend} null: the stewed cup. */
    public TeaDrinkItem(Properties properties, @Nullable TeaBlend blend) {
        super(properties);
        this.blend = blend;
    }

    private @Nullable TeaBlend blendOf(ItemStack stack) {
        return this.blend != null ? this.blend : TeaBlend.byId(stack.get(GoodsItems.TEA_BLEND.get()));
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        TeaBlend blend = blendOf(stack);
        if (entity instanceof ServerPlayer player && blend != null) {
            blend.apply(player, this.blend != null);
            List<String> tasted = player.getData(GoodsAttachments.TEAS_TASTED);
            if (!tasted.contains(blend.id)) {
                List<String> more = new ArrayList<>(tasted);
                more.add(blend.id);
                player.setData(GoodsAttachments.TEAS_TASTED, List.copyOf(more));
                Quests.trigger(player, QuestEvent.ABILITY, "tea_blend_" + blend.id, 1);
            }
        }
        return super.finishUsingItem(stack, level, entity);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        TeaBlend blend = blendOf(stack);
        if (blend == null) {
            return;
        }
        if (this.blend == null) {
            builder.accept(Component.translatable("tooltip.bleachmod.tea.stewed", Component.translatable(blend.nameKey()))
                    .withStyle(ChatFormatting.GRAY));
        }
        builder.accept(Component.translatable("tooltip.bleachmod.tea." + blend.id + (this.blend == null ? ".bitter" : ""))
                .withStyle(ChatFormatting.AQUA));
    }
}
