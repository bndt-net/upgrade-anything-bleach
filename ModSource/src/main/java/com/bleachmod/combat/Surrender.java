package com.bleachmod.combat;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * The Ritual of Surrender (Design/Expansion.md section 8), the only way to give up a sword. Two places for it:
 * <ul>
 * <li>the Shrine of Surrender ({@link SurrenderShrine}): lay the sword on the altar and kneel on the mat in front of it
 * for 10 seconds ({@link SurrenderAltarBlockEntity}); the blank Asauchi is left on the altar;</li>
 * <li>a Reforging Pool: kneel (sneak) on it holding the sword and hold use for 10 seconds; the blank is left in hand.</li>
 * </ul>
 * Either way ({@link #sever}): Imprint and Soul Affinity are gone, all Reiatsu is spent, Weakness for 5 minutes, and
 * {@code Progression.surrenderSword} clears that sword's Shikai and Bankai flags. The pool is found by id
 * ({@code bleachmod:reforging_pool}).
 */
final class Surrender {
    private static final Identifier POOL = BleachMod.id("reforging_pool");
    private static final int SECOND = 20;
    /** Players whose current hold-use is the pool ritual rather than Jinzen. Server side only. */
    private static final Set<UUID> ACTIVE = new HashSet<>();
    /** Last time each player was pointed to a nearby altar (game time), so meditating near one does not spam. */
    private static final Map<UUID, Long> TOLD = new HashMap<>();

    /** True if the player kneels on a Reforging Pool. */
    static boolean atAltar(Player player) {
        Level level = player.level();
        BlockPos feet = player.blockPosition();
        return is(level, feet, POOL) || is(level, feet.below(), POOL);
    }

    private static boolean is(net.minecraft.world.level.BlockGetter level, BlockPos pos, Identifier id) {
        return id.equals(BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos).getBlock()));
    }

    /**
     * Called when a sneak-use with an owned sword is not the pool ritual: if a Surrender Altar stands near, say how the
     * shrine's ritual goes (the player may be trying it). Server side; at most once per
     * {@link CombatStats#SURRENDER_HINT_TICKS}.
     */
    static void hintNearAltar(ServerPlayer player) {
        int r = CombatStats.SURRENDER_HINT_RADIUS;
        BlockPos centre = player.blockPosition();
        boolean near = false;
        for (BlockPos pos : BlockPos.betweenClosed(centre.offset(-r, -2, -r), centre.offset(r, 2, r))) {
            if (player.level().getBlockState(pos).is(CombatBlocks.SURRENDER_ALTAR.get())) {
                near = true;
                break;
            }
        }
        if (!near) {
            return;
        }
        long now = player.level().getGameTime();
        Long last = TOLD.get(player.getUUID());
        if (last != null && now - last < CombatStats.SURRENDER_HINT_TICKS && now >= last) {
            return;
        }
        TOLD.put(player.getUUID(), now);
        player.sendSystemMessage(Component.translatable("message.bleachmod.surrender.use_altar").withStyle(ChatFormatting.GRAY));
    }

    static void forgetPlayer(UUID id) {
        TOLD.remove(id);
    }

    /** Starts the pool ritual if the player kneels on a pool. Returns true if it started (the item use then begins). */
    static boolean begin(Player player) {
        if (!atAltar(player)) {
            return false;
        }
        if (player instanceof ServerPlayer serverPlayer) {
            ACTIVE.add(player.getUUID());
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.begin"));
        }
        return true;
    }

    static boolean active(Player player) {
        return ACTIVE.contains(player.getUUID());
    }

    static void forget(Player player) {
        ACTIVE.remove(player.getUUID());
    }

    /** Called every use tick on the server while the pool ritual runs. */
    static void tick(ServerPlayer player, ItemStack sword, int usedTicks) {
        if (!player.isShiftKeyDown() || !atAltar(player)) {
            player.stopUsingItem();
            forget(player);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.broken"));
            return;
        }
        ServerLevel level = player.level();
        if (usedTicks % SECOND == 0 && usedTicks > 0) {
            int left = (CombatStats.SURRENDER_TICKS - usedTicks + SECOND - 1) / SECOND;
            player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.progress", Math.max(0, left)));
            level.sendParticles(ParticleTypes.SOUL, player.getX(), player.getY() + 1, player.getZ(), 10, 0.5, 0.6, 0.5, 0.02);
            level.playSound(null, player.blockPosition(), SoundEvents.SOUL_ESCAPE.value(), player.getSoundSource(), 0.6f, 0.8f);
        }
        if (usedTicks >= CombatStats.SURRENDER_TICKS) {
            complete(player, sword);
        }
    }

    private static void complete(ServerPlayer player, ItemStack sword) {
        forget(player);
        InteractionHand hand = player.getUsedItemHand();
        player.stopUsingItem();
        if (player.getItemInHand(hand) != sword) {
            return;
        }
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(sword);
        int color = spirit != null ? spirit.color() : Vfx.DEFAULT_COLOR;
        ItemStack blank = new ItemStack(CombatItems.ASAUCHI.get());
        blank.set(CombatComponents.OWNER.get(), player.getUUID());
        blank.set(CombatComponents.IMPRINT.get(), 0);
        player.setItemInHand(hand, blank);
        sever(player, color, player.position().add(0, 1, 0), "message.bleachmod.surrender.done");
    }

    /**
     * What every finished ritual does to the player once the sword is gone: its flags cleared, released state and mask
     * off, all Reiatsu spent, Weakness; the burst of the sword's colour at {@code at}, the sound and {@code message}.
     */
    static void sever(ServerPlayer player, int color, Vec3 at, String message) {
        Progression.surrenderSword(player);
        Progression.set(player, Progression.get(player).withRelease(ZanpakutoItem.SEALED).withMasked(false).withReiatsu(0f));
        player.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, CombatStats.SURRENDER_WEAKNESS_TICKS, 0), player);

        ServerLevel level = player.level();
        Vfx.play(level, at, VfxKind.REFORGE, player.getLookAngle(), 1.5f, color);
        level.playSound(null, BlockPos.containing(at), SoundEvents.BEACON_DEACTIVATE, player.getSoundSource(), 1f, 0.6f);
        player.sendSystemMessage(Component.translatable(message).withStyle(ChatFormatting.DARK_AQUA));
        // The blank Asauchi will become a new spirit, never the one given up; its reveal follows (SpiritRoll).
        SpiritRoll.reroll(player, null);
    }

    private Surrender() {
    }
}
