package com.bleachmod.combat;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.common.CommonHooks;
import net.neoforged.neoforge.common.damagesource.DamageContainer;

/**
 * The Training Dummy (Design/Expansion.md section 16): an armour stand of hay that never breaks. Each hit shows its
 * damage and the damage per second over the last 5 s above it (as its name). Techniques work on it. Every 5 hits
 * give the hitter 1 Imprint (Bokken hits count twice), at most 50 a day per player. Punch it while sneaking with an
 * empty hand to pick it up. The damage shown is after the attacker's multipliers (mask, charms, forged fittings:
 * the incoming-damage event is fired) but before armour, since a dummy has none of its own.
 */
public class TrainingDummy extends ArmorStand {
    /** Imprint earned on dummies per player: [day, earned today, hits toward the next point]. In memory only. */
    private static final Map<UUID, long[]> EARNED = new HashMap<>();

    private record Hit(long at, float amount) {
    }

    private final Deque<Hit> hits = new ArrayDeque<>();
    private long lastHitAt = Long.MIN_VALUE;

    public TrainingDummy(EntityType<? extends TrainingDummy> type, Level level) {
        super(type, level);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
        if (isRemoved()) {
            return false;
        }
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            // /kill and the void.
            kill(level, source.getEntity());
            return false;
        }
        if (source.getEntity() == null || isInvulnerableTo(level, source)) {
            // Fire, falls, explosions without an attacker: a dummy shrugs them off.
            return false;
        }
        if (source.getDirectEntity() instanceof Player player && player.isShiftKeyDown() && player.getMainHandItem().isEmpty()) {
            pickUp(level, player);
            return true;
        }
        DamageContainer container = new DamageContainer(source, damage);
        if (CommonHooks.onEntityIncomingDamage(this, container)) {
            return false;
        }
        float amount = Math.max(0f, container.getNewDamage());
        record(level, amount);
        level.broadcastEntityEvent(this, (byte) 32);
        if (source.getEntity() instanceof ServerPlayer player) {
            train(player, source);
        }
        return true;
    }

    private void pickUp(ServerLevel level, Player player) {
        ItemStack item = new ItemStack(CombatItems.TRAINING_DUMMY.get());
        if (!player.getInventory().add(item)) {
            spawnAtLocation(level, item);
        }
        level.playSound(null, getX(), getY(), getZ(), SoundEvents.ARMOR_STAND_BREAK, getSoundSource(), 1f, 1f);
        discard();
    }

    /** Shows the hit and the DPS of the last 5 s as the dummy's name. */
    private void record(ServerLevel level, float amount) {
        long now = level.getGameTime();
        hits.addLast(new Hit(now, amount));
        prune(now);
        float total = 0f;
        for (Hit hit : hits) {
            total += hit.amount();
        }
        long span = Math.max(20L, Math.min(CombatStats.DUMMY_DPS_WINDOW_TICKS, now - hits.getFirst().at() + 1));
        float dps = total * 20f / span;
        lastHitAt = now;
        setCustomName(Component.translatable("entity.bleachmod.training_dummy.readout",
                Component.literal(String.format(Locale.ROOT, "%.1f", amount)).withStyle(ChatFormatting.RED),
                Component.literal(String.format(Locale.ROOT, "%.1f", dps)).withStyle(ChatFormatting.GOLD)));
        setCustomNameVisible(true);
    }

    private void prune(long now) {
        while (!hits.isEmpty() && now - hits.getFirst().at() >= CombatStats.DUMMY_DPS_WINDOW_TICKS) {
            hits.removeFirst();
        }
    }

    /** Bond for the sword in hand (melee only) and Imprint every 5 hits, capped per day. */
    private void train(ServerPlayer player, DamageSource source) {
        boolean melee = source.getDirectEntity() == player && !Techniques.dealing;
        ItemStack held = player.getMainHandItem();
        int weight = melee && held.is(CombatItems.BOKKEN.get()) ? CombatStats.BOKKEN_TRAINING_MULTIPLIER : 1;
        if (melee) {
            Bond.addHits(held, weight);
        }
        long day = player.level().getGameTime() / CombatStats.TICKS_PER_DAY;
        long[] earned = EARNED.computeIfAbsent(player.getUUID(), id -> new long[3]);
        if (earned[0] != day) {
            earned[0] = day;
            earned[1] = 0;
            earned[2] = 0;
        }
        if (earned[1] >= CombatStats.DUMMY_IMPRINT_DAILY_CAP) {
            return;
        }
        earned[2] += weight;
        while (earned[2] >= CombatStats.DUMMY_HITS_PER_IMPRINT && earned[1] < CombatStats.DUMMY_IMPRINT_DAILY_CAP) {
            earned[2] -= CombatStats.DUMMY_HITS_PER_IMPRINT;
            earned[1]++;
            Imprint.add(player, 1);
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (level() instanceof ServerLevel level && tickCount % 10 == 0 && hasCustomName()
                && level.getGameTime() - lastHitAt > CombatStats.DUMMY_DPS_WINDOW_TICKS) {
            hits.clear();
            setCustomName(null);
            setCustomNameVisible(false);
        }
    }

    @Override
    public ItemStack getPickResult() {
        return new ItemStack(CombatItems.TRAINING_DUMMY.get());
    }
}
