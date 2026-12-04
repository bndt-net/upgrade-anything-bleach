package com.bleachmod.combat;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Soul Forge Hammer (Design/Expansion.md section 9.3). Used on the Reforging Pool block with your own Asauchi in the
 * other hand: +60 Imprint. A grown Zanpakuto has no Imprint left to fill, so it gives 60 spirit XP instead (as the
 * Tempering Stone does). Once per real hour per player; 16 uses.
 */
public class SoulForgeHammerItem extends ArtifactItem {
    private static final Identifier REFORGING_POOL = BleachMod.id("reforging_pool");
    private static final int SPARK_COLOR = 0xFFB060;

    public SoulForgeHammerItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        Player player = context.getPlayer();
        if (player == null || !REFORGING_POOL.equals(BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos).getBlock()))) {
            return InteractionResult.PASS;
        }
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        InteractionHand hand = context.getHand();
        InteractionHand other = hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
        ItemStack sword = player.getItemInHand(other);
        boolean asauchi = sword.is(CombatItems.ASAUCHI.get());
        boolean grown = ZanpakutoItem.formOf(sword) >= 0;
        if ((!asauchi && !grown) || !Imprint.isOwner(sword, player)) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.hammer.need_sword"));
            return InteractionResult.FAIL;
        }
        long now = System.currentTimeMillis();
        long last = player.getData(CombatAttachments.HAMMER_USED);
        if (!player.isCreative() && last > 0 && now >= last && now - last < CombatStats.HAMMER_WAIT_MILLIS) {
            long minutes = (CombatStats.HAMMER_WAIT_MILLIS - (now - last) + 59_999L) / 60_000L;
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.hammer.wait", minutes));
            return InteractionResult.FAIL;
        }
        player.setData(CombatAttachments.HAMMER_USED, now);
        if (asauchi) {
            Imprint.addToStack(serverPlayer, sword, CombatStats.HAMMER_IMPRINT);
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.hammer.imprint", CombatStats.HAMMER_IMPRINT));
        } else {
            Progression.awardXp(serverPlayer, CombatStats.HAMMER_SWORD_XP);
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.hammer.xp", CombatStats.HAMMER_SWORD_XP));
        }
        context.getItemInHand().hurtAndBreak(1, player, hand);
        level.playSound(null, pos, SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.9f, 1.1f);
        level.playSound(null, pos, SoundEvents.SMITHING_TABLE_USE, SoundSource.BLOCKS, 1f, 0.9f);
        Vfx.play(serverPlayer.level(), Vec3.atCenterOf(pos).add(0, 0.6, 0), VfxKind.REFORGE, new Vec3(0, 1, 0), 0.6f, SPARK_COLOR);
        return InteractionResult.SUCCESS_SERVER;
    }
}
