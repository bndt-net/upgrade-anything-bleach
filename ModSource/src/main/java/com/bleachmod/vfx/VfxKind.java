package com.bleachmod.vfx;

/** Every named effect. Sent server to client by ordinal; never reorder, only append. See Design/VFX.md. */
public enum VfxKind {
    RELEASE_SHIKAI,
    RELEASE_BANKAI,
    RELEASE_SEAL,
    MASK_ON,
    MASK_BREAK,
    GETSUGA_IMPACT,
    GETSUGA_BLACK_IMPACT,
    CERO_CHARGE,
    CERO_IMPACT,
    SHUNPO,
    SLASH,
    HOLLOW_PURIFY,
    KONSO,
    IMPRINT_COMPLETE,
    LEVEL_UP,
    GARGANTA_OPEN,
    SENKAIMON_OPEN,
    BOSS_ROAR,
    /** Client-driven (continuous while a form is active); a server call plays a short 2 s burst of it. */
    AURA,
    /** Client-driven (attached to projectiles); a server call plays one short trail segment along the direction. */
    GETSUGA_TRAIL,
    /** Client-driven (attached to projectiles); a server call plays one short beam segment along the direction. */
    CERO_TRAIL,
    /** The slow streak drift around an open Garganta, 2 s long: call again every 40 ticks while the rift stays open. */
    GARGANTA_DRIFT,

    // ---- appended 2026-12-03 (VFX pass 2). See Design/VFX.md "Wiring" for each kind's play() arguments.
    // Zanpakuto
    ICE_DRAGON_TRAIL,
    ICE_IMPACT,
    TSUKISHIRO,
    HAKUREN,
    HAKKA_NO_TOGAME,
    PETAL_CONE,
    PETAL_STORM,
    SENKEI_AURA,
    ZABIMARU_LASH,
    HIKOTSU_TAIHO_CHARGE,
    HIKOTSU_TAIHO_BEAM,
    FLAME_WAVE_TRAIL,
    KYOKUJITSUJIN,
    ZANKA_HEAT,
    SHINSO_EXTEND,
    NAKE_IMPACT,
    BLOOD_MIST_SHIELD,
    RESTRUCTURE,
    HOMONKA_MARK,
    HOMONKA_TRIGGER,
    RAIKOBEN_TRAIL,
    RAIKOBEN_EXPLOSION,
    /**
     * Client-driven while {@code bleachmod:daiguren_hyorinmaru} is held. A server call attaches 2 s of it to the nearest
     * living entity within 2 blocks of the position (e.g. Captain Hitsugaya in phase 2); calling again while it runs
     * extends it without re-opening the wings, so call every 20 to 40 ticks to keep them.
     */
    ICE_WINGS,
    NAME_SLIP,
    // World
    /** Client-driven while in {@code bleachmod:dangai}; a server call plays 2 s of drift around the position. */
    DANGAI_KORYU,
    KOTOTSU_APPROACH,
    CANNON_CHARGE,
    CANNON_FIRE,
    HEALING_SPRING,
    REFORGE,
    // Pressure and paths
    /** Streaks and (for the local player when they are the target) a vignette pulse; see VfxClient.pressure(int). */
    PRESSURE_CRUSH,
    QUINCY_ARROW_TRAIL,
    LICHT_REGEN,
    /** Client-driven for a Quincy in release 2; a server call plays 2 s of it. */
    VOLLSTANDIG_WINGS,
    BLUT_VENE,
    HIRENKYAKU,
    BRINGER_LIGHT,
    BRINGER_BLAST,
    /** Client-driven for a Fullbringer in release 1 or 2; a server call plays 2 s of it. */
    FULLBRING_CLAD,
    RESURRECCION,
    DUEL_START,
    DUEL_END,

    // ---- appended 2026-12-03 (VFX pass 3, requests from other lanes). See Design/VFX.md "New kinds (pass 3)".
    /** The summoning circle's rising Reishi column, 3 s, bursting as the summons arrive. */
    SUMMON_COLUMN,
    /** Shunko: white lightning and wind off the shoulders and back, a gust ahead along the direction. */
    SHUNKO_BURST,
    /** A technique or Reiatsu snuffed out by Sekkiseki: dull grey-violet sparks collapsing inward. */
    SEKKISEKI_FIZZLE,
    /** Client-driven (attached to thrown Bone Spears); a server call plays one short trail segment along the direction. */
    BONE_SPEAR_TRAIL;

    private static final VfxKind[] VALUES = values();

    public static VfxKind byId(int id) {
        return id >= 0 && id < VALUES.length ? VALUES[id] : SLASH;
    }
}
