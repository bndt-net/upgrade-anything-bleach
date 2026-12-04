package com.bleachmod.client.hud;

import java.util.Arrays;
import java.util.List;

import com.bleachmod.combat.PathTechnique;
import com.bleachmod.combat.Technique;
import com.bleachmod.net.Ability;
import com.bleachmod.net.CooldownSyncPayload;

import net.minecraft.client.Minecraft;

/**
 * What the server last told this client about its cooldowns ({@link CooldownSyncPayload}), turned into local game
 * times. Display only: the server keeps the real cooldowns and refuses early presses itself.
 */
public final class Cooldowns {
    private static final int ABILITIES = Ability.values().length;
    private static final int TECHNIQUES = Technique.values().length;
    private static final int PATHS = ABILITIES + TECHNIQUES;
    private static final long[] END = new long[PATHS + PathTechnique.values().length];
    private static final int[] TOTAL = new int[END.length];

    /** Client thread: a payload arrived. */
    public static void receive(CooldownSyncPayload payload) {
        long now = now();
        long[] fresh = new long[END.length];
        List<Integer> abilities = payload.abilities();
        for (int i = 0; i < ABILITIES && i < abilities.size(); i++) {
            int left = abilities.get(i);
            fresh[i] = left > 0 ? now + left : 0L;
        }
        readPairs(payload.techniques(), ABILITIES, fresh, now);
        readPairs(payload.paths(), PATHS, fresh, now);
        for (int i = 0; i < END.length; i++) {
            // A cooldown that ends noticeably later than the one we had is a new one: its full length is what is left now.
            if (fresh[i] > END[i] + 1) {
                TOTAL[i] = (int) (fresh[i] - now);
            }
            END[i] = fresh[i];
        }
    }

    private static void readPairs(List<Integer> pairs, int from, long[] fresh, long now) {
        for (int k = 0; k + 1 < pairs.size(); k += 2) {
            int t = pairs.get(k);
            int left = pairs.get(k + 1);
            if (t >= 0 && from + t < fresh.length && left > 0) {
                fresh[from + t] = now + left;
            }
        }
    }

    /** Forget everything (logging in or out). */
    public static void clear() {
        Arrays.fill(END, 0L);
        Arrays.fill(TOTAL, 0);
    }

    public static int ability(Ability ability) {
        return left(ability.ordinal());
    }

    public static int abilityTotal(Ability ability) {
        return TOTAL[ability.ordinal()];
    }

    public static int technique(Technique technique) {
        return left(ABILITIES + technique.ordinal());
    }

    public static int techniqueTotal(Technique technique) {
        return TOTAL[ABILITIES + technique.ordinal()];
    }

    public static int path(PathTechnique technique) {
        return left(PATHS + technique.ordinal());
    }

    public static int pathTotal(PathTechnique technique) {
        return TOTAL[PATHS + technique.ordinal()];
    }

    private static int left(int index) {
        long end = END[index];
        if (end == 0L) {
            return 0;
        }
        long left = end - now();
        return left > 0 ? (int) Math.min(Integer.MAX_VALUE, left) : 0;
    }

    private static long now() {
        Minecraft mc = Minecraft.getInstance();
        return mc.level == null ? 0L : mc.level.getGameTime();
    }

    private Cooldowns() {
    }
}
