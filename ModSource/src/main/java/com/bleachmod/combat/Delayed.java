package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntConsumer;

import net.neoforged.neoforge.event.tick.ServerTickEvent;

/** Runs technique steps a few ticks later on the server thread (Tsukishiro's eruption, petal waves, charges). */
final class Delayed {
    private record Task(long due, Runnable run) {
    }

    private static final List<Task> TASKS = new ArrayList<>();
    private static long tick;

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
    }

    private Delayed() {
    }
}
