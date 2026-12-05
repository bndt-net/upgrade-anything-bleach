package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import java.util.function.DoubleConsumer;
import java.util.function.IntConsumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.SpiritPressure;
import com.bleachmod.net.Ability;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Runs technique steps a few ticks later on the server thread (Tsukishiro's eruption, petal waves, charges), and the one
 * "charge, then fire" rule every gathered player ability uses ({@link #charge}).
 */
final class Delayed {
    private record Task(long due, Runnable run) {
    }

    /** A wind-up in progress; {@code then} (the technique's quest triggers) runs only if it fires. */
    private static final class Charge {
        @Nullable Runnable then;
    }

    /** The charge sound's pitch is this divided by the wind-up in ticks (30 ticks: 0.7, as Gran Rey Cero always had). */
    private static final float CHARGE_PITCH_TICKS = 21f;
    private static final float CHARGE_PITCH_MIN = 0.7f;
    private static final float CHARGE_PITCH_MAX = 2.0f;
    private static final float CHARGE_VOLUME = 1f;

    private static final List<Task> TASKS = new ArrayList<>();
    private static long tick;
    /** True while a technique's act runs ({@link #beginAct}); a charge started then is remembered in {@link #started}. */
    private static boolean inAct;
    private static @Nullable Charge started;

    /** Runs {@code run} after {@code delay} ticks (0 = at the end of this tick). */
    static void after(int delay, Runnable run) {
        TASKS.add(new Task(tick + Math.max(0, delay), run));
    }

    /** Runs {@code step} {@code count} times: first after {@code delay} ticks, then every {@code interval} ticks. */
    static void repeat(int delay, int interval, int count, IntConsumer step) {
        for (int i = 0; i < count; i++) {
            int index = i;
            after(delay + i * interval, () -> step.accept(index));
        }
    }

    /**
     * A player's wind-up: at the press the charge {@code effect} (in {@code color}, drawn at {@code scale}) and a rising
     * sound; {@code ticks} later {@code fire} runs, so the shot leaves along the look the player has then. The player may
     * move and turn meanwhile. Cancelled, with no refund (cost and cooldown were taken at the press), if by then the player
     * is dead, gone, in another level, Bound or suppressed. Started inside a technique's act, it also carries the
     * technique's quest triggers to the release ({@link #endAct}).
     */
    static void charge(ServerPlayer player, int ticks, VfxKind effect, float scale, int color, Runnable fire) {
        ServerLevel level = player.level();
        // the effect rides the caster's hand and look and is stretched so its release beat lands on the fire tick
        Vfx.charge(level, player, effect, ticks, scale, color);
        float pitch = Math.clamp(CHARGE_PITCH_TICKS / Math.max(1, ticks), CHARGE_PITCH_MIN, CHARGE_PITCH_MAX);
        level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_CHARGE, player.getSoundSource(), CHARGE_VOLUME, pitch);
        Charge charge = new Charge();
        com.bleachmod.anim.Poses.charged(player, ticks); // the body's wind-up pose (anim lane)
        if (inAct) {
            started = charge;
        }
        after(ticks, () -> {
            if (!player.isAlive() || player.isRemoved() || player.level() != level || CombatHooks.bound(player) || SpiritPressure.suppressed(player)) {
                com.bleachmod.anim.Poses.stop(player); // the wind-up pose lets go (anim lane)
                return;
            }
            fire.run();
            if (charge.then != null) {
                charge.then.run();
            }
        });
    }

    /** Called right before a technique's act runs ({@link Techniques#use}, {@link PathTechniques#use}). */
    static void beginAct() {
        inAct = true;
        started = null;
    }

    /**
     * Called right after the act: {@code then} (the quest triggers; null for none) runs when the charge the act started
     * fires, or now if it started none.
     */
    static void endAct(@Nullable Runnable then) {
        Charge charge = started;
        inAct = false;
        started = null;
        if (then == null) {
            return;
        }
        if (charge != null) {
            charge.then = then;
        } else {
            then.run();
        }
    }

    // ================================================================== held charges (the Ceros)

    /** A charge that grows while its key is held ({@link #hold}). */
    private static final class Hold {
        final ServerPlayer player;
        final ServerLevel level;
        final @Nullable Ability key;
        final int slot;
        final ItemStack item;
        final BooleanSupplier keep;
        final @Nullable Runnable during;
        final DoubleConsumer fire;
        final Runnable fizzle;
        final Charge charge = new Charge();
        int ticks;

        Hold(ServerPlayer player, @Nullable Ability key, BooleanSupplier keep, @Nullable Runnable during, DoubleConsumer fire,
             Runnable fizzle) {
            this.player = player;
            this.level = player.level();
            this.key = key;
            this.slot = player.getInventory().getSelectedSlot();
            this.item = player.getMainHandItem().copy();
            this.keep = keep;
            this.during = during;
            this.fire = fire;
            this.fizzle = fizzle;
        }
    }

    /** Each player's held charge (at most one). */
    private static final Map<UUID, Hold> HOLDS = new HashMap<>();
    /** The ability key being handled right now ({@link Abilities#handle}); a held charge started then answers to its release. */
    private static @Nullable Ability pressing;

    /** Set by the key handler around its routing: which key a {@link #hold} started now belongs to (null after). */
    static void pressing(@Nullable Ability key) {
        pressing = key;
    }

    /**
     * A held charge: the charge {@code effect} grows at the hand ({@link Vfx#chargeHold}) for as long as the key that
     * started it is down, up to {@link CombatStats#CERO_HOLD_MAX_TICKS}. On the key's release ({@link #release}) or at the
     * cap, {@code fire} runs with the share charged (0 to 1) along the look the player has then. Let go before
     * {@link CombatStats#CERO_HOLD_MIN_TICKS} and it fizzles ({@code fizzle}: the refund). Dropped with no refund, as a
     * wind-up is, if the player dies, leaves, is Bound or suppressed, changes the held item or slot, or {@code keep} turns
     * false (the mask came off). {@code during} runs every tick while it gathers. Started inside a technique's act, it
     * carries the act's quest triggers to the shot ({@link #endAct}).
     */
    static void hold(ServerPlayer player, VfxKind effect, float scale, int color, BooleanSupplier keep, @Nullable Runnable during,
                     DoubleConsumer fire, Runnable fizzle) {
        ServerLevel level = player.level();
        Hold old = HOLDS.remove(player.getUUID());
        if (old != null) {
            drop(old); // a new press while one gathers: the old one is dropped
        }
        Hold hold = new Hold(player, pressing, keep, during, fire, fizzle);
        HOLDS.put(player.getUUID(), hold);
        Vfx.chargeHold(level, player, effect, CombatStats.CERO_HOLD_MAX_TICKS, scale, color);
        level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_CHARGE, player.getSoundSource(), CHARGE_VOLUME,
                Math.clamp(CHARGE_PITCH_TICKS / CombatStats.CERO_HOLD_MAX_TICKS, CHARGE_PITCH_MIN, CHARGE_PITCH_MAX));
        com.bleachmod.anim.Poses.charged(player, CombatStats.CERO_HOLD_MAX_TICKS); // the body's wind-up pose (anim lane)
        if (inAct) {
            started = hold.charge;
        }
    }

    /** True while this player gathers a charge started by {@code key}: a repeated press of that key must not restart it. */
    static boolean holdingKey(ServerPlayer player, Ability key) {
        Hold hold = HOLDS.get(player.getUUID());
        return hold != null && hold.key == key;
    }

    /**
     * The client says the key that started a charge is up ({@code net.ChargeReleasePayload}): the charge fires (or fizzles)
     * now. A release of another key, or with no charge held, does nothing.
     */
    static void release(ServerPlayer player, Ability key) {
        Hold hold = HOLDS.get(player.getUUID());
        if (hold != null && (hold.key == null || hold.key == key)) {
            HOLDS.remove(player.getUUID());
            finish(hold);
        }
    }

    /** The multiplier on a held Cero's damage, burst and crater for a charged share {@code f} (0 to 1). */
    static float holdPower(double f) {
        return CombatStats.CERO_HOLD_BASE + CombatStats.CERO_HOLD_GAIN * (float) Math.clamp(f, 0.0, 1.0);
    }

    /** Let go or at the cap: fires with the share charged, or fizzles if held too briefly. */
    private static void finish(Hold hold) {
        if (!holding(hold)) {
            drop(hold);
            return;
        }
        com.bleachmod.anim.Poses.stop(hold.player);
        if (hold.ticks < CombatStats.CERO_HOLD_MIN_TICKS) {
            Vfx.chargeEnd(hold.level, hold.player, false);
            hold.player.sendOverlayMessage(net.minecraft.network.chat.Component.translatable("message.bleachmod.cero_fizzled"));
            hold.fizzle.run();
            return;
        }
        Vfx.chargeEnd(hold.level, hold.player, true);
        hold.fire.accept(Math.min(1.0, (double) hold.ticks / CombatStats.CERO_HOLD_MAX_TICKS));
        if (hold.charge.then != null) {
            hold.charge.then.run();
        }
    }

    /** Dropped without a shot or a refund (death, Bound, item changed, mask off). */
    private static void drop(Hold hold) {
        Vfx.chargeEnd(hold.level, hold.player, false);
        com.bleachmod.anim.Poses.stop(hold.player);
    }

    /** Whether a held charge may go on: the player is there, free, holds the same thing and {@code keep} still holds. */
    private static boolean holding(Hold hold) {
        ServerPlayer player = hold.player;
        return player.isAlive() && !player.isRemoved() && player.level() == hold.level && !CombatHooks.bound(player)
                && !SpiritPressure.suppressed(player) && player.getInventory().getSelectedSlot() == hold.slot
                && ItemStack.isSameItem(player.getMainHandItem(), hold.item) && hold.keep.getAsBoolean();
    }

    private static void tickHolds() {
        for (Iterator<Hold> it = HOLDS.values().iterator(); it.hasNext();) {
            Hold hold = it.next();
            if (!holding(hold)) {
                it.remove();
                drop(hold);
                continue;
            }
            hold.ticks++;
            if (hold.during != null) {
                hold.during.run();
            }
            if (hold.ticks >= CombatStats.CERO_HOLD_MAX_TICKS) {
                it.remove();
                finish(hold); // full: it goes by itself (also when no release ever arrives)
            }
        }
    }

    static void onServerTick(ServerTickEvent.Post event) {
        tick++;
        if (!HOLDS.isEmpty()) {
            tickHolds();
        }
        if (TASKS.isEmpty()) {
            return;
        }
        List<Task> due = new ArrayList<>();
        TASKS.removeIf(task -> {
            if (task.due() <= tick) {
                due.add(task);
                return true;
            }
            return false;
        });
        for (Task task : due) {
            task.run().run();
        }
    }

    /** Server stopped: drop pending steps (they hold old-world entities) and restart the counter. */
    static void clear() {
        TASKS.clear();
        HOLDS.clear();
        pressing = null;
        tick = 0;
        inAct = false;
        started = null;
    }

    private Delayed() {
    }
}
