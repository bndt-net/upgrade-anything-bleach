package com.bleachmod.forge;

import java.util.function.Consumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.forge.ForgeComponents.Workpiece;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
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

/**
 * A piece of spirit steel on its way through heat, hammer and quench. Its progress is the {@link Workpiece} component.
 * Sneak-use in the air on a cold tsuba blank picks the tsuba shape. Use on quench water (Quench Trough, water cauldron,
 * Reforging Pool, or a water source) finishes a struck piece, or dyes a hilt wrap blank with the dye in the other hand.
 */
public class WorkpieceItem extends Item {
    public enum Kind {
        TEMPER, TSUBA, WRAP, MENUKI, PICKAXE, AXE, SHOVEL, HOE, ASAUCHI;

        /** A hilt wrap is not heated or struck: it goes straight to the dye. */
        public boolean needsHeat() {
            return this != WRAP;
        }

        /** Temper plates, fittings and the Asauchi need a kindled Great Forge (12.1); steel tools do not. */
        public boolean needsGreatForge() {
            return this == TEMPER || this == TSUBA || this == WRAP || this == MENUKI || this == ASAUCHI;
        }

        public int strikes() {
            return this == ASAUCHI ? ForgeStats.ASAUCHI_STRIKES : ForgeStats.STRIKES;
        }

        public int quenchTicks() {
            return this == ASAUCHI ? ForgeStats.ASAUCHI_QUENCH_TICKS : ForgeStats.QUENCH_TICKS;
        }
    }

    private final Kind kind;
    private final int tier;

    public WorkpieceItem(Properties properties, Kind kind, int tier) {
        super(properties);
        this.kind = kind;
        this.tier = tier;
    }

    public Kind kind() {
        return this.kind;
    }

    public int tier() {
        return this.tier;
    }

    /** The Asauchi and tier IV-V billets must be struck at white heat (bellows). */
    public boolean needsWhiteHeat() {
        return this.kind == Kind.ASAUCHI || (this.kind == Kind.TEMPER && this.tier >= ForgeStats.WHITE_HEAT_MIN_TIER);
    }

    public static Workpiece state(ItemStack stack) {
        Workpiece w = stack.get(ForgeComponents.WORKPIECE.get());
        return w != null ? w : Workpiece.EMPTY;
    }

    /** Glows (enchantment shimmer) while hot or struck; the server clears the stage when it cools. */
    @Override
    public boolean isFoil(ItemStack stack) {
        return state(stack).stage() != Workpiece.COLD || super.isFoil(stack);
    }

    /** A piece that has cooled in an inventory goes back to cold (a struck piece keeps its strikes: reheat and quench). */
    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, @Nullable EquipmentSlot slot) {
        Workpiece w = state(stack);
        if (w.stage() != Workpiece.COLD && level.getGameTime() >= w.until()) {
            stack.set(ForgeComponents.WORKPIECE.get(), w.cooled());
            level.playSound(null, owner.blockPosition(), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.3f, 1.6f);
        }
    }

    /** Sneak-use in the air on a cold tsuba blank: next shape. Otherwise, aimed at water: quench. */
    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (this.kind == Kind.TSUBA && player.isShiftKeyDown()) {
            Workpiece w = state(stack);
            if (w.stage() != Workpiece.COLD || w.strikes() > 0) {
                return InteractionResult.PASS;
            }
            if (!level.isClientSide()) {
                int shape = (w.shape() + 1) % ForgeStats.TSUBA_KEYS.length;
                stack.set(ForgeComponents.WORKPIECE.get(), w.withShape(shape));
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.tsuba_shape",
                        Component.translatable("tsuba.bleachmod." + ForgeStats.TSUBA_KEYS[shape])));
                level.playSound(null, player.blockPosition(), SoundEvents.SMITHING_TABLE_USE, SoundSource.PLAYERS, 0.5f, 1.4f);
            }
            return InteractionResult.SUCCESS;
        }
        BlockHitResult hit = getPlayerPOVHitResult(level, player, ClipContext.Fluid.SOURCE_ONLY);
        if (hit.getType() != HitResult.Type.BLOCK || !level.getFluidState(hit.getBlockPos()).is(FluidTags.WATER)) {
            return InteractionResult.PASS;
        }
        return quench(level, player, hand, hit.getBlockPos(), false);
    }

    /** Used on a Quench Trough, a water cauldron or the Reforging Pool. */
    @Override
    public InteractionResult useOn(UseOnContext context) {
        Player player = context.getPlayer();
        if (player == null) {
            return InteractionResult.PASS;
        }
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        int water = Forging.quenchWater(level.getBlockState(pos));
        if (water == Forging.NO_WATER) {
            return InteractionResult.PASS;
        }
        return quench(level, player, context.getHand(), pos, water == Forging.POOL);
    }

    private InteractionResult quench(Level level, Player player, InteractionHand hand, BlockPos pos, boolean pool) {
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        return Forging.quench((ServerPlayer) player, (ServerLevel) level, hand, pos, pool) ? InteractionResult.SUCCESS : InteractionResult.FAIL;
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, TooltipDisplay display, Consumer<Component> builder,
            TooltipFlag flag) {
        Workpiece w = state(stack);
        if (this.kind == Kind.TSUBA) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.shape",
                    Component.translatable("tsuba.bleachmod." + ForgeStats.TSUBA_KEYS[Math.floorMod(w.shape(), 4)])).withStyle(ChatFormatting.GRAY));
        }
        if (!this.kind.needsHeat()) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.wrap_hint").withStyle(ChatFormatting.DARK_GRAY));
            return;
        }
        if (w.strikes() > 0) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.strikes", w.strikes(), this.kind.strikes(), w.perfect(), w.good())
                    .withStyle(ChatFormatting.GRAY));
        }
        if (w.white() && w.stage() != Workpiece.COLD) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.white").withStyle(ChatFormatting.WHITE));
        }
        if (w.sure()) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.sure").withStyle(ChatFormatting.LIGHT_PURPLE));
        }
        if (this.kind == Kind.ASAUCHI) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.needs_ember").withStyle(ChatFormatting.DARK_GRAY));
        }
        if (needsWhiteHeat()) {
            builder.accept(Component.translatable("tooltip.bleachmod.forge.needs_white").withStyle(ChatFormatting.DARK_GRAY));
        }
        switch (w.stage()) {
            case Workpiece.HOT -> builder.accept(Component.translatable("tooltip.bleachmod.forge.hot").withStyle(ChatFormatting.GOLD));
            case Workpiece.STRUCK -> builder.accept(Component.translatable("tooltip.bleachmod.forge.struck").withStyle(ChatFormatting.GOLD));
            default -> builder.accept(Component.translatable(w.strikes() >= this.kind.strikes() ? "tooltip.bleachmod.forge.struck_cold"
                    : "tooltip.bleachmod.forge.cold").withStyle(ChatFormatting.DARK_GRAY));
        }
    }
}
