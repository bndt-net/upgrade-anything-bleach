package com.bleachmod.anim;

import org.jspecify.annotations.Nullable;

/**
 * What a player's body is doing for a moment: the small id sent in {@link PosePayload}. The look of each one (the angles
 * of the wind-up, the peak and the follow-through, and their timing) lives on the client in
 * {@code com.bleachmod.client.anim.PoseTable}, under {@link #key()}.
 *
 * <p>The ticks sent with a pose are how long its first frame is held: the wind-up of a charge, the window of the
 * counter stance, the planted stance of a release. 0 means the table's own hold. {@link #NONE} ends whatever is playing
 * (a cancelled charge).
 */
public enum Pose {
    NONE("none"),
    /** One palm thrust forward, the other hand bracing its wrist (Cero, blasts); fires with a thrust and a recoil. */
    CHARGE_PALM("charge_palm"),
    /** Blade raised overhead in both hands; fires with a downward cut. */
    CHARGE_BLADE_HIGH("charge_blade_high"),
    /** Blade drawn back at the hip; fires with a thrust. */
    CHARGE_BLADE_LOW("charge_blade_low"),
    /** A quick overhead cut (Getsuga Tensho, waves sent down the blade). */
    CUT_DOWN("cut_down"),
    /** A wide horizontal sweep. */
    CUT_SWEEP("cut_sweep"),
    /** A lunging thrust. */
    THRUST("thrust"),
    /** Hado: two fingers forward. */
    HADO("hado"),
    /** Bakudo: both palms together, then apart. */
    BAKUDO("bakudo"),
    /** A heavy punch: fist drawn back, then driven forward. */
    PUNCH("punch"),
    /** A raised foot slammed down (Dirty Boots). */
    STOMP("stomp"),
    /** Arms thrown back, chest and head forward. */
    ROAR("roar"),
    /** A wide two-handed claw sweep. */
    REND("rend"),
    /** The body pitched forward, arms reaching (Pounce, Lunge). */
    POUNCE("pounce"),
    /** Head thrown forward, the shot from the mouth (Cero Doble, Acid Spit). */
    CERO_MOUTH("cero_mouth"),
    /** Blade held across the body. */
    COUNTER("counter"),
    /** The flash-step lean: body pitched forward, arms trailing. */
    FLASH("flash"),
    /** A planted stance with the weapon held out while a release plays. */
    RELEASE("release");

    private static final Pose[] VALUES = values();

    private final String key;

    Pose(String key) {
        this.key = key;
    }

    /** The row of the client's pose table. */
    public String key() {
        return this.key;
    }

    public static @Nullable Pose byId(int id) {
        return id >= 0 && id < VALUES.length ? VALUES[id] : null;
    }

    /**
     * The pose a move of this kind holds while it gathers: a blade cut or sweep gathers with the blade raised or drawn
     * back, a thrust drawn back, a Kido or a blast with the palm out. The rest hold their own first frame.
     */
    public Pose charged() {
        return switch (this) {
            case CUT_DOWN, RELEASE -> CHARGE_BLADE_HIGH;
            case CUT_SWEEP, THRUST, COUNTER -> CHARGE_BLADE_LOW;
            case HADO, BAKUDO, FLASH, NONE -> CHARGE_PALM;
            default -> this;
        };
    }
}
