package com.bleachmod.net;

/** The player actions bound to keys. Sent client to server by ordinal; never reorder, only append. */
public enum Ability {
    /** Cycle the Zanpakuto: sealed, Shikai, Bankai. */
    RELEASE,
    /** The held weapon's signature attack (Getsuga Tensho, or Cero while masked). */
    SPECIAL,
    /** Flash step. */
    SHUNPO,
    /** Put on or take off the Hollow mask. */
    MASK,
    /** Empowered strikes on or off: melee swings spend Reiatsu and hit harder (the pack's "empowered strike" key). */
    STRIKE,
    /** Guard on or off: Reiatsu wraps the body and cuts damage taken (the pack's "guard" key). */
    GUARD,
    /** Spirit sense on or off: see the spiritual pressure of what is near (the pack's "sight" key). */
    SENSE;

    private static final Ability[] VALUES = values();

    /** The ability with this ordinal, or null for an id this build does not know (a newer client): drop the packet. */
    public static Ability byId(int id) {
        return id >= 0 && id < VALUES.length ? VALUES[id] : null;
    }
}
