package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * Sekkiseki Cuffs and the Bound state (Design/Expansion.md section 9.1). The cuffs wind up for 1.5 s (cancelled if the
 * target leaves reach or the cuffs leave the hand), then bind: the {@link CombatEffects#BOUND} effect for 20 s (6 s on a
 * boss). Bound ends early once the target has taken 20 damage. A bound player's forms drop and stay down.
 */
final class Binding {
    private record Pending(int targetId, long due, InteractionHand hand) {
    }

    /** Player UUID to the bind they are winding up. */
    private static final Map<UUID, Pending> PENDING = new HashMap<>();
    /** Bound entity UUID to the damage it has taken since it was bound. */
    private static final Map<UUID, Float> TAKEN = new HashMap<>();

    /** Server stopped: forget wind-ups and bound damage tallies. */
    static void clear() {
        PENDING.clear();
        TAKEN.clear();
    }

    static boolean windingUp(Player player) {
        return PENDING.containsKey(player.getUUID());
    }

    /** Starts the wind-up on {@code target}. Server side. */
    static void begin(ServerPlayer player, LivingEntity target, InteractionHand hand) {
        PENDING.put(player.getUUID(), new Pending(target.getId(), player.level().getGameTime() + CombatStats.CUFFS_WINDUP_TICKS, hand));
        player.sendOverlayMessage(Component.translatable("message.bleachmod.cuffs.winding", target.getDisplayName()));
        player.level().playSound(null, player.blockPosition(), SoundEvents.CHAIN_PLACE, player.getSoundSource(), 1f, 0.8f);
    }

    static boolean inReach(Player player, Entity target) {
        return target.isAlive() && target.level() == player.level() && player.distanceTo(target) <= CombatStats.CUFFS_RANGE;
    }

    /** Every tick for each player: finishes or cancels the wind-up, and keeps a bound player's forms down. */
    static void tick(ServerPlayer player) {
        if (CombatHooks.bound(player)) {
            SoulData data = Progression.get(player);
            if (data.release() != 0 || data.masked()) {
                Progression.set(player, data.withRelease(0).withMasked(false));
                player.sendOverlayMessage(Component.translatable("message.bleachmod.bound"));
            }
        }
        Pending pending = PENDING.get(player.getUUID());
        if (pending == null) {
            return;
        }
        ServerLevel level = player.level();
        Entity target = level.getEntity(pending.targetId());
        ItemStack cuffs = player.getItemInHand(pending.hand());
        if (!(target instanceof LivingEntity living) || !inReach(player, living) || !cuffs.is(CombatItems.SEKKISEKI_CUFFS.get())) {
            PENDING.remove(player.getUUID());
            player.sendOverlayMessage(Component.translatable("message.bleachmod.cuffs.slipped").withStyle(ChatFormatting.GRAY));
            return;
        }
        if (level.getGameTime() < pending.due()) {
            return;
        }
        PENDING.remove(player.getUUID());
        bind(living, player);
        player.getCooldowns().addCooldown(cuffs, CombatStats.CUFFS_COOLDOWN_TICKS);
        cuffs.hurtAndBreak(1, player, pending.hand());
        player.sendOverlayMessage(Component.translatable("message.bleachmod.cuffs.bound", living.getDisplayName()));
    }

    /** Binds the target: Bound for 20 s, 6 s on bosses (Espada, captains, Vasto Lorde). */
    static void bind(LivingEntity target, Entity source) {
        boolean boss = SpiritPressure.isBoss(target) || ModKeys.tierOf(target) >= 4;
        int ticks = boss ? CombatStats.BOUND_BOSS_TICKS : CombatStats.BOUND_TICKS;
        target.addEffect(new MobEffectInstance(CombatEffects.BOUND, ticks), source);
        TAKEN.put(target.getUUID(), 0f);
        if (target instanceof ServerPlayer bound) {
            SoulData data = Progression.get(bound);
            if (data.release() != 0 || data.masked()) {
                Progression.set(bound, data.withRelease(0).withMasked(false));
            }
            bound.sendOverlayMessage(Component.translatable("message.bleachmod.bound").withStyle(ChatFormatting.RED));
        }
        if (target.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.WHITE_ASH, target.getX(), target.getY(0.5), target.getZ(), 30, 0.4, 0.6, 0.4, 0.02);
            level.playSound(null, target.blockPosition(), SoundEvents.CHAIN_BREAK, target.getSoundSource(), 1f, 0.6f);
        }
    }

    /** Damage taken by a bound entity; 20 in all breaks the cuffs' hold. */
    static void onDamaged(LivingEntity victim, float amount) {
        if (amount <= 0 || !CombatHooks.bound(victim)) {
            TAKEN.remove(victim.getUUID());
            return;
        }
        float total = TAKEN.getOrDefault(victim.getUUID(), 0f) + amount;
        if (total >= CombatStats.BOUND_BREAK_DAMAGE) {
            TAKEN.remove(victim.getUUID());
            victim.removeEffect(CombatEffects.BOUND);
            if (victim instanceof ServerPlayer player) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.bound_broken"));
            }
        } else {
            TAKEN.put(victim.getUUID(), total);
        }
    }

    static void forget(Player player) {
        PENDING.remove(player.getUUID());
        TAKEN.remove(player.getUUID());
    }

    private Binding() {
    }
}
