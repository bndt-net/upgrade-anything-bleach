package com.bleachmod.goods;

import java.util.List;

import org.jspecify.annotations.Nullable;
import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemInstance;
import net.minecraft.world.item.ItemStackTemplate;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;

/**
 * A container used a few times over: one use per drink or sweet, counted on the durability bar. The Water Jug does not
 * break when empty: use it on water to refill it. The Sake Gourd and the Candy Jar break on their last use.
 */
public class FlaskItem extends Item {
    public enum Kind {
        WATER_JUG, SAKE_GOURD, CANDY_JAR
    }

    /** Candy Jar: one of these for {@link GoodsStats#CANDY_BUFF_TICKS}, at level I. */
    private static final List<Holder<MobEffect>> CANDY_BUFFS = List.of(MobEffects.SPEED, MobEffects.HASTE, MobEffects.JUMP_BOOST,
            MobEffects.REGENERATION, MobEffects.RESISTANCE, MobEffects.NIGHT_VISION, MobEffects.STRENGTH, MobEffects.FIRE_RESISTANCE);

    private final Kind kind;

    public FlaskItem(Properties properties, Kind kind) {
        super(properties);
        this.kind = kind;
    }

    private static boolean empty(ItemStack stack) {
        return stack.getDamageValue() >= stack.getMaxDamage();
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (this.kind == Kind.WATER_JUG && stack.isDamaged()) {
            BlockHitResult hit = getPlayerPOVHitResult(level, player, ClipContext.Fluid.SOURCE_ONLY);
            if (hit.getType() == HitResult.Type.BLOCK) {
                BlockPos pos = hit.getBlockPos();
                if (level.mayInteract(player, pos) && level.getFluidState(pos).is(FluidTags.WATER)) {
                    level.playSound(player, player.getX(), player.getY(), player.getZ(), SoundEvents.BOTTLE_FILL, SoundSource.NEUTRAL, 1f, 1f);
                    if (!level.isClientSide()) {
                        stack.setDamageValue(0);
                    }
                    return InteractionResult.SUCCESS;
                }
            }
        }
        if (empty(stack)) {
            return InteractionResult.FAIL;
        }
        player.startUsingItem(hand);
        return InteractionResult.CONSUME;
    }

    @Override
    public ItemUseAnimation getUseAnimation(ItemStack stack) {
        return this.kind == Kind.CANDY_JAR ? ItemUseAnimation.EAT : ItemUseAnimation.DRINK;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity user) {
        return Math.round((this.kind == Kind.CANDY_JAR ? GoodsStats.CANDY_SECONDS : GoodsStats.DRINK_SECONDS) * 20);
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (empty(stack)) {
            return stack;
        }
        if (entity instanceof ServerPlayer player) {
            switch (this.kind) {
                case WATER_JUG -> player.removeEffect(MobEffects.HUNGER);
                case SAKE_GOURD -> {
                    player.addEffect(new MobEffectInstance(MobEffects.STRENGTH, GoodsStats.SAKE_STRENGTH_TICKS, 0));
                    GoodsEvents.scheduleNausea(player, GoodsStats.SAKE_STRENGTH_TICKS);
                }
                case CANDY_JAR -> player.addEffect(new MobEffectInstance(
                        CANDY_BUFFS.get(player.getRandom().nextInt(CANDY_BUFFS.size())), GoodsStats.CANDY_BUFF_TICKS, 0));
            }
            level.playSound(null, player.getX(), player.getY(), player.getZ(),
                    this.kind == Kind.CANDY_JAR ? SoundEvents.GENERIC_EAT.value() : SoundEvents.GENERIC_DRINK.value(),
                    SoundSource.PLAYERS, 0.6f, 1f);
            if (!player.hasInfiniteMaterials()) {
                if (this.kind == Kind.WATER_JUG) {
                    stack.setDamageValue(stack.getDamageValue() + 1);
                } else {
                    stack.hurtAndBreak(1, player, entity.getUsedItemHand());
                }
            }
        }
        return stack;
    }

    /**
     * Brewing green tea with the Water Jug (Design/Expansion.md section 11) spends one charge: the jug comes back with
     * one more use gone. The other flasks have no crafting remainder.
     */
    @Override
    public @Nullable ItemStackTemplate getCraftingRemainder(ItemInstance instance) {
        if (this.kind == Kind.WATER_JUG && instance instanceof ItemStack stack && !stack.isEmpty()) {
            ItemStack jug = stack.copyWithCount(1);
            jug.setDamageValue(Math.min(jug.getMaxDamage(), jug.getDamageValue() + 1));
            return ItemStackTemplate.fromNonEmptyStack(jug);
        }
        return super.getCraftingRemainder(instance);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        int left = stack.getMaxDamage() - stack.getDamageValue();
        builder.accept(Component.translatable("tooltip.bleachmod." + this.kind.name().toLowerCase(java.util.Locale.ROOT)).withStyle(ChatFormatting.GRAY));
        builder.accept(Component.translatable("tooltip.bleachmod.uses_left", left, stack.getMaxDamage()).withStyle(ChatFormatting.DARK_GRAY));
    }
}
