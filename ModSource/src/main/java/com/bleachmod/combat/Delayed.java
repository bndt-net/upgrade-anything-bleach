package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntConsumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.SpiritPressure;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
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

    static void onServerTick(ServerTickEvent.Post event) {
        tick++;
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
        tick = 0;
        inAct = false;
        started = null;
    }

    private Delayed() {
    }
}
