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
    MASK;

    private static final Ability[] VALUES = values();

    public static Ability byId(int id) {
        return id >= 0 && id < VALUES.length ? VALUES[id] : RELEASE;
    }
}
