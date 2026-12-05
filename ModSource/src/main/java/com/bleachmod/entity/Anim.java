package com.bleachmod.entity;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiPredicate;

import com.geckolib.animatable.GeoAnimatable;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;

/**
 * The animation names every mob of this lane uses, the synced action states that pick them, and the fallback rule
 * that keeps a mob animating while its .animation.json is still missing a name (models are being redone).
 *
 * <p>The server only sets a byte (the action) and, for the showcase, a name; the client resolves it to the first name
 * of the fallback chain that its animation file actually has. If none exists, the controller stops (bind pose) instead
 * of asking GeckoLib for a missing animation every frame.
 */
public final class Anim {
    // ------------------------------------------------------------------ names (Design/HollowRoster.md, Design/Factions.md)
    public static final String IDLE = "misc.idle", WALK = "move.walk", FLY = "move.fly";
    public static final String STRIKE = "attack.strike", CAST = "attack.cast", SPECIAL = "attack.special", SLAM = "attack.slam";
    /** A boss's second signature (Design/MobAttacks.md); a model without it plays attack.special. */
    public static final String SPECIAL2 = "attack.special2";
    public static final String HURT = "misc.hurt", ROAR = "misc.roar", DIE = "misc.die", KONSO = "misc.konso";
    public static final String CHALLENGE = "misc.challenge", YIELD = "misc.yield", RELEASE = "misc.release";

    // ------------------------------------------------------------------ synced action states
    public static final byte NONE = 0, A_STRIKE = 1, A_CAST = 2, A_SPECIAL = 3, A_HURT = 4, A_ROAR = 5, A_CHALLENGE = 6,
            A_YIELD = 7, A_RELEASE = 8, A_SLAM = 9, A_SPECIAL2 = 10;

    /** Name played for an action state. */
    public static String nameOf(byte action) {
        return switch (action) {
            case A_STRIKE -> STRIKE;
            case A_CAST -> CAST;
            case A_SPECIAL -> SPECIAL;
            case A_HURT -> HURT;
            case A_ROAR -> ROAR;
            case A_CHALLENGE -> CHALLENGE;
            case A_YIELD -> YIELD;
            case A_RELEASE -> RELEASE;
            case A_SLAM -> SLAM;
            case A_SPECIAL2 -> SPECIAL2;
            default -> IDLE;
        };
    }

    /** Nearest existing animation to try when one is missing. Ends at misc.idle; idle itself has no fallback. */
    private static String fallbackOf(String name) {
        return switch (name) {
            case SPECIAL2 -> SPECIAL;
            case SPECIAL, SLAM -> STRIKE;
            case CAST -> STRIKE;
            case RELEASE -> ROAR;
            case ROAR -> CAST;
            case FLY -> WALK;
            case IDLE -> null;
            default -> IDLE; // walk, strike, hurt, die, konso, challenge, yield, anything unknown
        };
    }

    /**
     * Client hook: does the animation file of this model key contain this animation name? Set by EntityClient;
     * the default (on a server, or before the client is set up) says yes to everything.
     */
    public static volatile BiPredicate<String, String> available = (key, name) -> true;

    private static final Map<String, RawAnimation> LOOPS = new ConcurrentHashMap<>();
    private static final Map<String, RawAnimation> HOLDS = new ConcurrentHashMap<>();

    /** The name actually played for {@code wanted} on this model key, or null if not even misc.idle exists. */
    public static String resolve(String key, String wanted) {
        String name = wanted == null || wanted.isEmpty() ? IDLE : wanted;
        for (int guard = 0; name != null && guard < 8; guard++) {
            if (available.test(key, name)) return name;
            name = fallbackOf(name);
        }
        return null;
    }

    /**
     * Plays {@code wanted} (or its nearest existing fallback). Looped names repeat; others play once and hold.
     * Returns STOP when the model has none of them, so GeckoLib is never asked for a missing animation.
     */
    public static <T extends GeoAnimatable> PlayState play(AnimationTest<T> test, String key, String wanted, boolean loop) {
        String name = resolve(key, wanted);
        if (name == null) return PlayState.STOP;
        boolean loops = loop || name.equals(IDLE) || name.equals(WALK) || name.equals(FLY);
        RawAnimation raw = (loops ? LOOPS : HOLDS).computeIfAbsent(name,
                n -> loops ? RawAnimation.begin().thenLoop(n) : RawAnimation.begin().thenPlayAndHold(n));
        return test.setAndContinue(raw);
    }

    private Anim() {
    }
}
