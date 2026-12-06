package com.bleachmod.skill;

/**
 * What a skill node changes. {@link Skills#bonus} returns, for a MULT stat, a multiplier (1.0 with no ranks; costs,
 * upkeep and cooldowns go below 1) and, for a FLAT stat, an amount to add (0 with no ranks).
 *
 * <p>HOOK stats belong to other lanes' numbers: they do nothing until the owning lane multiplies (or adds) the value at
 * its call site. The others are run by this lane itself: attributes and the effects in {@link SkillEffects}.
 * COMMON class.
 */
public enum SkillStat {
    // ------------------------------------------------------------------ hooks for other lanes
    /** Maximum Reiatsu (Progression.maxReiatsu). */
    REIATSU_MAX(true, true),
    /** Reiatsu regeneration, not upkeep (Progression.reiatsuPerSecond). Includes Reishi Gathering where it applies. */
    REIATSU_REGEN(true, true),
    /** Upkeep of a released form held in SoulData.release (Shikai, Bankai, Vollständig, Clad, Completed). */
    RELEASE_UPKEEP(true, true),
    /** Hollow Mask upkeep. */
    MASK_UPKEEP(true, true),
    /** Damage of techniques and ability projectiles (sword techniques, Cero, arrows, Fullbring waves). */
    TECHNIQUE_DAMAGE(true, true),
    /** Reiatsu cost of techniques (sword techniques and path specials; not the bow's basic shot, see ARROW_COST). */
    TECHNIQUE_COST(true, true),
    /** Technique cooldowns (sword techniques and path specials; not the flash step). */
    TECHNIQUE_COOLDOWN(true, true),
    /** Reiatsu cost of Shunpo, Hirenkyaku and Bringer Light. */
    FLASH_COST(true, true),
    /** Extra blocks of Shunpo, Hirenkyaku and Bringer Light (flat). */
    FLASH_RANGE(false, true),
    /** Cooldown of Shunpo, Hirenkyaku and Bringer Light. */
    FLASH_COOLDOWN(true, true),
    /** Cero damage (on top of TECHNIQUE_DAMAGE). */
    CERO_DAMAGE(true, true),
    /** Cero Reiatsu cost. */
    CERO_COST(true, true),
    /** Asauchi Imprint gains. */
    IMPRINT_GAIN(true, true),
    /** Heilig Pfeil, Seele Schneider shot and Licht Regen arrow damage (on top of TECHNIQUE_DAMAGE). */
    ARROW_DAMAGE(true, true),
    /** Heilig Pfeil and Seele Schneider shot cost. */
    ARROW_COST(true, true),
    /** Extra Licht Regen arrows per volley (flat). */
    LICHT_REGEN_ARROWS(false, true),
    /** Blut Vene drain per second. */
    BLUT_VENE_DRAIN(true, true),
    /** Extra Bringer Light steps in the air (flat). */
    BRINGER_CHAIN(false, true),
    /** Bringer Blast, blade waves and Soul Pull damage. */
    FULLBRING_DAMAGE(true, true),
    /** Extra blocks of Soul Pull reach (flat). */
    SOUL_PULL_RANGE(false, true),
    /** Shunko Wraps' wind burst damage. */
    SHUNKO_DAMAGE(true, true),
    /** Shunko Wraps' wind burst cost. */
    SHUNKO_COST(true, true),
    /** Hollow path: Reiatsu and health a devoured meal gives back (Devourer). */
    DEVOUR_GAIN(true, true),
    /** Hollow path: Gonzui keystone (above 0 = owned). Its numbers are {@link SkillTree#GONZUI_TICKS} and the two after it. */
    GONZUI(false, true),
    /** Hollow path: Bala cost. */
    BALA_COST(true, true),
    /** Hollow path: Hierro drain per second. */
    HIERRO_DRAIN(true, true),
    /** Hollow path: Descorrer cooldown. */
    DESCORRER_COOLDOWN(true, true),
    /** Hollow path: Gran Rey Cero's blood price (flat health, negative = less). */
    BLOOD_PRICE(false, true),

    // ------------------------------------------------------------------ run by this lane
    SWORD_DAMAGE(true, false),
    IAIDO(true, false),
    UNARMED_DAMAGE(false, false),
    INSTINCT(true, false),
    SEELE_DAMAGE(true, false),
    FORM_MELEE(true, false),
    HOLLOW_REGEN(false, false),
    /** Jinzen: Reiatsu a second while meditating (sneak, stand still, a Zanpakuto or Asauchi in the main hand). */
    JINZEN_REGEN(false, false),
    /** Damage taken while in the path's second release (Bankai, Vollstandig, Completed Fullbring, Resurreccion). */
    FORM_GUARD(true, false),
    /** Sealed Edge: melee blows with the sealed sword (an Asauchi or a sealed Zanpakuto in the main hand, not released). */
    SEALED_DAMAGE(true, false),
    /** Hollow path: health a second after {@link SkillTree#AR_REGEN_DELAY} without being hurt (High-Speed Regeneration). */
    ARRANCAR_REGEN(false, false),
    DANKU(true, false),
    /** Quincy regeneration in Reishi-dense dimensions; folded into REIATSU_REGEN by {@link Skills#bonus}. */
    REISHI_GATHER(true, false),
    // attributes (SkillEffects.ATTRIBUTES)
    SPEED(false, false),
    SAFE_FALL(false, false),
    STEP(false, false),
    SWEEP(false, false),
    REACH(false, false),
    HEALTH(false, false),
    TOUGHNESS(false, false),
    KNOCKBACK_RESIST(false, false),
    MELEE_KNOCKBACK(false, false),
    MINING(false, false),
    MASKED_SPEED(false, false),
    CLAD_ARMOR(false, false),
    /** Own Fullbring: ranks of the node whose effect follows the player's FullbringKind, in a form. */
    OWN_FULLBRING(false, false),
    /** Light Blade: attack speed (fraction) while the sealed sword is in the main hand. */
    SEALED_SPEED(false, false),
    /** Movement speed (fraction) in a release: the node's release condition says which (Bankai Speed, Wings of Light...). */
    FORM_SPEED(false, false),
    /** Keystones and nodes whose effect has no single number. */
    NONE(false, false);

    /** True: a multiplier (1 + sum); false: a flat amount (sum). */
    public final boolean mult;
    /** True: read by another lane through {@link Skills#bonus}. */
    public final boolean hook;

    SkillStat(boolean mult, boolean hook) {
        this.mult = mult;
        this.hook = hook;
    }
}
