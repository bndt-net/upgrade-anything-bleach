package com.bleachmod.forge;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;

/**
 * Forge tongs. The stations handle tongs used on them (take from hearth or anvil, lay on the anvil, trough quench);
 * this item adds quenching the carried struck piece in a water cauldron, the Reforging Pool, or a water source.
 */
public class ForgeTongsItem extends Item {
    public ForgeTongsItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Player player = context.getPlayer();
        Level level = context.getLevel();
        int water = Forging.quenchWater(level.getBlockState(context.getClickedPos()));
        if (player == null || water == Forging.NO_WATER) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        return Forging.quenchWithTongs((ServerPlayer) player, (ServerLevel) level, context.getClickedPos(), water == Forging.POOL)
                ? InteractionResult.SUCCESS : InteractionResult.FAIL;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        BlockHitResult hit = getPlayerPOVHitResult(level, player, ClipContext.Fluid.SOURCE_ONLY);
        if (hit.getType() != HitResult.Type.BLOCK || !level.getFluidState(hit.getBlockPos()).is(FluidTags.WATER)) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }
        return Forging.quenchWithTongs((ServerPlayer) player, (ServerLevel) level, hit.getBlockPos(), false)
                ? InteractionResult.SUCCESS : InteractionResult.FAIL;
    }
}
