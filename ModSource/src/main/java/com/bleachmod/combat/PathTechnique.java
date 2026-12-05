package com.bleachmod.combat;

import org.jspecify.annotations.Nullable;

import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

/**
 * Every Quincy, Fullbringer and Hollow technique: quest/lang id, Reiatsu cost, cooldown (ticks), which shared quest
 * counter it also feeds, and what it does (in {@link Quincy}, {@link Fullbring} and {@link Hollow}). Fired through
 * {@link PathTechniques#use}.
 * The quest trigger is {@code ABILITY <id>}; the name is lang key {@code technique.bleachmod.<id>}. Numbers live in
 * {@link PathStats}.
 */
public enum PathTechnique {
    // ------------------------------------------------------------------ Quincy
    HEILIG_PFEIL("heilig_pfeil", PathStats.COST_HEILIG_PFEIL, 0, Tier.NONE, true, Quincy::heiligPfeil, null),
    SEELE_SCHNEIDER_SHOT("seele_schneider", PathStats.COST_HEILIG_PFEIL, 0, Tier.NONE, true, Quincy::seeleShot, Quincy::hasSeeleAmmo),
    LICHT_REGEN("licht_regen", PathStats.COST_LICHT_REGEN, PathStats.COOLDOWN_LICHT_REGEN, Tier.SHIKAI, false, Quincy::lichtRegen, null),
    /** Licht Regen in Vollständig: same id, twice the arrows, counts as a stage-3 special. */
    LICHT_REGEN_VOLLSTANDIG("licht_regen", PathStats.COST_LICHT_REGEN, PathStats.COOLDOWN_LICHT_REGEN, Tier.BANKAI, false,
            Quincy::lichtRegen, null),
    HIRENKYAKU("hirenkyaku", PathStats.COST_HIRENKYAKU, CombatStats.COOLDOWN_SHUNPO, Tier.NONE, false, Quincy::hirenkyaku, Quincy::canHirenkyaku),
    BLUT_VENE("blut_vene", 0f, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Quincy::bluteVeneOn, Quincy::canBlutVene),
    VOLLSTANDIG("vollstandig", PathStats.COST_VOLLSTANDIG, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Quincy::vollstandigOn, null),
    SKLAVEREI("sklaverei", PathStats.COST_SKLAVEREI, PathStats.COOLDOWN_SKLAVEREI, Tier.BANKAI, false, Quincy::sklaverei, null),

    // ------------------------------------------------------------------ Fullbringer
    BRINGER_LIGHT("bringer_light", PathStats.COST_BRINGER_LIGHT, PathStats.COOLDOWN_BRINGER_LIGHT, Tier.NONE, false,
            Fullbring::bringerLight, Fullbring::canBringerLight),
    BRINGER_BLAST("bringer_blast", PathStats.COST_BRINGER_BLAST, PathStats.COOLDOWN_BRINGER_BLAST, Tier.NONE, false, Fullbring::bringerBlast, null),
    /** Clad Fullbring's blade wave: same id, counts as a stage-2 special. */
    BRINGER_BLADE("bringer_blast", PathStats.COST_BRINGER_BLADE, PathStats.COOLDOWN_BRINGER_BLAST, Tier.SHIKAI, false, Fullbring::bringerBlade, null),
    /** Completed Fullbring's piercing wave: same id, counts as a stage-3 special. */
    BRINGER_BLAST_COMPLETED("bringer_blast", PathStats.COST_BRINGER_COMPLETED, PathStats.COOLDOWN_BRINGER_BLAST, Tier.BANKAI, false,
            Fullbring::bringerCompleted, null),
    CLAD_FULLBRING("clad_fullbring", PathStats.COST_CLAD, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Fullbring::cladOn, null),
    COMPLETED_FULLBRING("completed_fullbring", PathStats.COST_COMPLETED, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Fullbring::completedOn, null),
    /** N out of the forms, from stage 1 (reworked 2026-12-05). */
    SOUL_PULL("soul_pull", PathStats.COST_SOUL_PULL, PathStats.COOLDOWN_SOUL_PULL, Tier.NONE, false, Fullbring::soulPull, Fullbring::canSoulPull),

    // ------------------------------------------------------------------ Hollow (Design/Paths.md, "Hollow (Arrancar)")
    /** V at stages 1 and 2: the beast's leap. Double cost in the air. */
    HOLLOW_LUNGE("hollow_lunge", PathStats.COST_LUNGE, PathStats.COOLDOWN_LUNGE, Tier.NONE, false, Hollow::lunge, Hollow::canLunge, true),
    REND("rend", PathStats.COST_REND, PathStats.COOLDOWN_REND, Tier.NONE, false, Hollow::rend, Hollow::canClaw),
    /** The red Cero: a stage-2 special that grows with the stage (PathStats.HOLLOW_CERO_*). */
    HOLLOW_CERO("cero", PathStats.COST_HOLLOW_CERO, PathStats.COOLDOWN_HOLLOW_CERO, Tier.SHIKAI, false, Hollow::cero, Hollow::canCero),
    BALA("bala", PathStats.COST_BALA, PathStats.COOLDOWN_BALA, Tier.BANKAI, false, Hollow::bala, Hollow::canClaw),
    /** V from stage 3. Double cost in the air; not while Hierro is on. */
    SONIDO("sonido", PathStats.COST_SONIDO, PathStats.COOLDOWN_SONIDO, Tier.NONE, false, Hollow::sonido, Hollow::canSonido, true),
    HIERRO("hierro", 0f, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Hollow::hierroOn, Hollow::canHierro),
    DESCORRER("descorrer", PathStats.COST_DESCORRER, PathStats.COOLDOWN_DESCORRER, Tier.NONE, false, Hollow::descorrer, Hollow::canDescorrer),
    RESURRECCION("resurreccion", PathStats.COST_RESURRECCION, PathStats.COOLDOWN_TOGGLE, Tier.NONE, false, Hollow::resurreccionOn,
            Hollow::canResurreccion),
    GRAN_REY_CERO("gran_rey_cero", PathStats.COST_GRAN_REY_CERO, PathStats.COOLDOWN_GRAN_REY_CERO, Tier.BANKAI, false, Hollow::granReyCero,
            Hollow::canGranReyCero),

    // ------------------------------------------------------------------ appended 2026-12-04: four powers for every role
    // Soul Reaper, off the sword (Abilities): Kido, the sealed blade's Zanjutsu, Senka, the Counter Stance.
    COUNTER_STANCE("counter_stance", CombatStats.COST_COUNTER, CombatStats.COOLDOWN_COUNTER, Tier.NONE, false, Arts::counterStance, null),
    ZANJUTSU_CUT("zanjutsu_cut", CombatStats.COST_ZANJUTSU_CUT, CombatStats.COOLDOWN_ZANJUTSU_CUT, Tier.NONE, false, Arts::zanjutsuCut, null),
    SENKA("senka", CombatStats.COST_SENKA, CombatStats.COOLDOWN_SENKA, Tier.NONE, false, Arts::senka, Arts::hasSenkaTarget),
    BYAKURAI("byakurai", CombatStats.COST_BYAKURAI, CombatStats.COOLDOWN_BYAKURAI, Tier.NONE, false, Arts::byakurai, null),
    SHAKKAHO("shakkaho", CombatStats.COST_SHAKKAHO, CombatStats.COOLDOWN_SHAKKAHO, Tier.NONE, false, Arts::shakkaho, null),
    SOKATSUI("sokatsui", CombatStats.COST_SOKATSUI, CombatStats.COOLDOWN_SOKATSUI, Tier.NONE, false, Arts::sokatsui, null),
    SAI("sai", CombatStats.COST_SAI, CombatStats.COOLDOWN_SAI, Tier.NONE, false, Arts::sai, Arts::hasSaiTarget),
    HAINAWA("hainawa", CombatStats.COST_HAINAWA, CombatStats.COOLDOWN_HAINAWA, Tier.NONE, false, Arts::hainawa, Arts::hasHainawaTarget),
    RIKUJOKORO("rikujokoro", CombatStats.COST_RIKUJOKORO, CombatStats.COOLDOWN_RIKUJOKORO, Tier.NONE, false, Arts::rikujokoro,
            Arts::hasRikujokoroTarget),
    // Quincy
    PFEIL_BURST("pfeil_burst", PathStats.COST_PFEIL_BURST, PathStats.COOLDOWN_PFEIL_BURST, Tier.NONE, true, Quincy::pfeilBurst, null),
    SEELE_SLASH("seele_slash", PathStats.COST_SEELE_SLASH, PathStats.COOLDOWN_SEELE_SLASH, Tier.NONE, false, Quincy::seeleSlash, null),
    HEIZEN("heizen", PathStats.COST_HEIZEN_ART, PathStats.COOLDOWN_HEIZEN_ART, Tier.NONE, false, Quincy::heizen, null),
    GRITZ("gritz", PathStats.COST_GRITZ_ART, PathStats.COOLDOWN_GRITZ_ART, Tier.NONE, false, Quincy::gritz, Quincy::hasGritzTarget),
    SANKT_ZWINGER("sankt_zwinger", PathStats.COST_SANKT_ZWINGER, PathStats.COOLDOWN_SANKT_ZWINGER, Tier.BANKAI, false, Quincy::sanktZwinger, null),
    // Fullbringer
    DIRTY_BOOTS("dirty_boots", PathStats.COST_DIRTY_BOOTS, PathStats.COOLDOWN_DIRTY_BOOTS, Tier.NONE, false, Fullbring::dirtyBoots, null),
    EL_DIRECTO("el_directo", PathStats.EL_DIRECTO_COST[0], PathStats.COOLDOWN_EL_DIRECTO, Tier.NONE, false, Fullbring::elDirecto, null),
    // The Fullbringer's costs here are the lowest (Clad) ones; a form's move costs by form (Fullbring.cost).
    LA_MUERTE("la_muerte", PathStats.LA_MUERTE_COST[0], PathStats.COOLDOWN_LA_MUERTE, Tier.NONE, false, Fullbring::laMuerte, null),
    // Hollow
    HOLLOW_ROAR("hollow_roar", PathStats.COST_HOLLOW_ROAR, PathStats.COOLDOWN_HOLLOW_ROAR, Tier.NONE, false, Hollow::roar, null),
    ACID_SPIT("acid_spit", PathStats.COST_ACID_SPIT, PathStats.COOLDOWN_ACID_SPIT, Tier.NONE, false, Hollow::acidSpit, null),
    POUNCE("pounce", PathStats.COST_POUNCE, PathStats.COOLDOWN_POUNCE, Tier.NONE, false, Hollow::pounce, Hollow::hasPounceTarget),
    CERO_DOBLE("cero_doble", PathStats.COST_CERO_DOBLE, PathStats.COOLDOWN_CERO_DOBLE, Tier.NONE, false, Hollow::ceroDoble, Hollow::canCero),

    // ------------------------------------------------------------------ appended 2026-12-05: the Fullbrings' own moves
    /** Cross of Scaffold, N in a form: a step with the blade out that cuts what it passes. */
    SCAFFOLD_RUSH("scaffold_rush", PathStats.SCAFFOLD_RUSH_COST[0], PathStats.COOLDOWN_SCAFFOLD_RUSH, Tier.NONE, false, Fullbring::scaffoldRush,
            Fullbring::canScaffoldRush),
    /** Dirty Boots, V in a form: a leap onto the foe in sight and a kick. */
    DIRTY_KICK("dirty_kick", PathStats.DIRTY_KICK_COST[0], PathStats.COOLDOWN_DIRTY_KICK, Tier.NONE, false, Fullbring::dirtyKick,
            Fullbring::hasKickTarget);

    /** Which shared quest counter a technique also fires: none, {@code shikai_special} or {@code bankai_special}. */
    public enum Tier {
        NONE(null), SHIKAI("shikai_special"), BANKAI("bankai_special");

        final @Nullable String questId;

        Tier(@Nullable String questId) {
            this.questId = questId;
        }
    }

    private final String id;
    private final float cost;
    private final int cooldown;
    final Tier tier;
    /** An arrow shot: free while Sklaverei lasts, refused during Blut Vene. */
    final boolean arrow;
    final Technique.Act act;
    final Technique.@Nullable Check check;
    /** Costs {@link PathStats#HOLLOW_AIR_COST_MULTIPLIER} times as much when used in the air (Lunge, Sonído). */
    final boolean airCost;

    PathTechnique(String id, float cost, int cooldown, Tier tier, boolean arrow, Technique.Act act, Technique.@Nullable Check check) {
        this(id, cost, cooldown, tier, arrow, act, check, false);
    }

    PathTechnique(String id, float cost, int cooldown, Tier tier, boolean arrow, Technique.Act act, Technique.@Nullable Check check,
                  boolean airCost) {
        this.airCost = airCost;
        this.id = id;
        this.cost = cost;
        this.cooldown = cooldown;
        this.tier = tier;
        this.arrow = arrow;
        this.act = act;
        this.check = check;
    }

    public String id() {
        return id;
    }

    public float cost() {
        return cost;
    }

    public int cooldown() {
        return cooldown;
    }

    public String nameKey() {
        return "technique.bleachmod." + id;
    }

    /**
     * The path whose technique this is ({@code SoulData.PATH_QUINCY}, {@code PATH_FULLBRINGER}, {@code PATH_HOLLOW}, or
     * {@code PATH_SOUL_REAPER} for the Kido and the other arts off the sword).
     */
    public int path() {
        return switch (this) {
            case COUNTER_STANCE, ZANJUTSU_CUT, SENKA, BYAKURAI, SHAKKAHO, SOKATSUI, SAI, HAINAWA, RIKUJOKORO -> SoulData.PATH_SOUL_REAPER;
            case PFEIL_BURST, SEELE_SLASH, HEIZEN, GRITZ, SANKT_ZWINGER -> SoulData.PATH_QUINCY;
            case DIRTY_BOOTS, EL_DIRECTO, LA_MUERTE, SCAFFOLD_RUSH, DIRTY_KICK -> SoulData.PATH_FULLBRINGER;
            case HOLLOW_ROAR, ACID_SPIT, POUNCE, CERO_DOBLE -> SoulData.PATH_HOLLOW;
            default -> ordinal() <= SKLAVEREI.ordinal() ? SoulData.PATH_QUINCY
                    : ordinal() <= SOUL_PULL.ordinal() ? SoulData.PATH_FULLBRINGER : SoulData.PATH_HOLLOW;
        };
    }

    /** The lowest stage at which the path's keys offer it outside Creative (Abilities, Quincy.key, Fullbring.key, Hollow.key). */
    public int stage() {
        return switch (this) {
            case LICHT_REGEN, BRINGER_BLADE, CLAD_FULLBRING, EL_DIRECTO, LA_MUERTE, SCAFFOLD_RUSH, DIRTY_KICK, HOLLOW_CERO, POUNCE, SHAKKAHO,
                    HAINAWA -> Stage.SHIKAI;
            case LICHT_REGEN_VOLLSTANDIG, VOLLSTANDIG, BRINGER_BLAST_COMPLETED, COMPLETED_FULLBRING, BALA, SONIDO, HIERRO, DESCORRER, SOKATSUI,
                    RIKUJOKORO, SANKT_ZWINGER, CERO_DOBLE -> Stage.BANKAI;
            case SKLAVEREI, RESURRECCION, GRAN_REY_CERO -> Stage.VISORED;
            default -> Stage.SOUL_REAPER;
        };
    }

    /** The spirit level it needs outside Creative (Blut Vene), else 0. */
    public int minLevel() {
        return this == BLUT_VENE ? PathStats.BLUT_VENE_LEVEL : 0;
    }
}
