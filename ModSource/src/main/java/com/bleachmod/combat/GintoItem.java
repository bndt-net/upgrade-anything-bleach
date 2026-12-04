package com.bleachmod.combat;

import java.util.function.Consumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.ChatFormatting;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Ginto: silver tubes of stored Reishi (Design/Expansion.md section 14). The plain {@code ginto} is the empty base
 * tube; used on a water source with 10+ Reiatsu it becomes {@code ginto_filled}, which the four spell tubes are crafted
 * from. Heizen is cast from the hand, Gritz
 * and Wolke are thrown, Sprenger is placed on the ground five times. Anyone may use them; a non-Quincy gets half the
 * effect ({@link GintoSpell#power}). Sekkiseki binding or suppression stops them.
 */
public class GintoItem extends Item {
    private final @Nullable GintoSpell spell;
    /** The base tube filled with Reishi (the spell tubes are crafted from it). */
    private final boolean filled;

    public GintoItem(Properties properties, @Nullable GintoSpell spell) {
        this(properties, spell, false);
    }

    public GintoItem(Properties properties, @Nullable GintoSpell spell, boolean filled) {
        super(properties);
        this.spell = spell;
        this.filled = filled;
    }

    /** The spell, or null for the empty base tube. */
    public @Nullable GintoSpell spell() {
        return spell;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (spell == null) {
            return filled ? InteractionResult.PASS : fill(level, player, hand);
        }
        if (spell == GintoSpell.SPRENGER) {
            return InteractionResult.PASS;
        }
        ItemStack stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        if (PathTechniques.refuseSuppressed(serverPlayer)) {
            return InteractionResult.FAIL;
        }
        if (spell == GintoSpell.HEIZEN) {
            GintoSpell.heizen(serverPlayer);
        } else {
            Projectiles.shootStack(serverPlayer, stack.copyWithCount(1), 0f, PathStats.GINTO_THROW_SPEED, null, player.getLookAngle());
            level.playSound(null, player.blockPosition(), SoundEvents.SPLASH_POTION_THROW, player.getSoundSource(), 0.6f, 1.2f);
        }
        stack.consume(1, player);
        Quests.trigger(serverPlayer, QuestEvent.ABILITY, "ginto_" + spell.id(), 1);
        return InteractionResult.SUCCESS;
    }

    /**
     * Empty tube aimed at a water source while holding 10+ Reiatsu (not spent): the whole stack becomes filled base
     * tubes. Quincy Ruins chests hold empty tubes, so they are filled the same way.
     */
    private static InteractionResult fill(Level level, Player player, InteractionHand hand) {
        BlockHitResult hit = getPlayerPOVHitResult(level, player, ClipContext.Fluid.SOURCE_ONLY);
        if (hit.getType() != HitResult.Type.BLOCK || !level.getFluidState(hit.getBlockPos()).is(FluidTags.WATER)) {
            return InteractionResult.PASS;
        }
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        if (!player.isCreative() && Progression.get(serverPlayer).reiatsu() < PathStats.GINTO_FILL_MIN_REIATSU) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.ginto.fill_weak"));
            return InteractionResult.FAIL;
        }
        ItemStack stack = player.getItemInHand(hand);
        player.setItemInHand(hand, stack.transmuteCopy(CombatItems.GINTO_FILLED.get()));
        level.playSound(null, player.blockPosition(), SoundEvents.BOTTLE_FILL, player.getSoundSource(), 0.8f, 1.3f);
        return InteractionResult.SUCCESS_SERVER;
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        if (spell != GintoSpell.SPRENGER || context.getClickedFace() != Direction.UP) {
            return spell == GintoSpell.SPRENGER ? InteractionResult.FAIL : InteractionResult.PASS;
        }
        if (!(context.getPlayer() instanceof ServerPlayer player)) {
            return InteractionResult.SUCCESS;
        }
        if (PathTechniques.refuseSuppressed(player)) {
            return InteractionResult.FAIL;
        }
        Vec3 pos = Vec3.atBottomCenterOf(context.getClickedPos().above());
        if (GintoSpell.placeSprenger(player, pos)) {
            context.getItemInHand().consume(1, player);
            Quests.trigger(player, QuestEvent.ABILITY, "ginto_" + spell.id(), 1);
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.FAIL;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        String id = spell == null ? (filled ? "filled" : "empty") : spell.id();
        builder.accept(Component.translatable("tooltip.bleachmod.ginto." + id).withStyle(ChatFormatting.GRAY));
        if (spell != null) {
            builder.accept(Component.translatable("tooltip.bleachmod.ginto_outsider").withStyle(ChatFormatting.DARK_GRAY));
        }
    }
}
