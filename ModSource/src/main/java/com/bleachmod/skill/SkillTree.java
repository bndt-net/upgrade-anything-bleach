package com.bleachmod.skill;

import static com.bleachmod.skill.SkillBranch.ADJUCHAS;
import static com.bleachmod.skill.SkillBranch.ARRANCAR;
import static com.bleachmod.skill.SkillBranch.ASAUCHI;
import static com.bleachmod.skill.SkillBranch.BANKAI;
import static com.bleachmod.skill.SkillBranch.BEAST;
import static com.bleachmod.skill.SkillBranch.BLUT;
import static com.bleachmod.skill.SkillBranch.CLAD;
import static com.bleachmod.skill.SkillBranch.COMPLETED;
import static com.bleachmod.skill.SkillBranch.FULLBRING;
import static com.bleachmod.skill.SkillBranch.HAKUDA;
import static com.bleachmod.skill.SkillBranch.HOHO;
import static com.bleachmod.skill.SkillBranch.HOLLOW;
import static com.bleachmod.skill.SkillBranch.KIDO;
import static com.bleachmod.skill.SkillBranch.QUINCY;
import static com.bleachmod.skill.SkillBranch.RESURRECCION;
import static com.bleachmod.skill.SkillBranch.SHIKAI;
import static com.bleachmod.skill.SkillBranch.VOLLSTANDIG;
import static com.bleachmod.skill.SkillBranch.ZANJUTSU;
import static com.bleachmod.skill.SkillStat.ARRANCAR_REGEN;
import static com.bleachmod.skill.SkillStat.ARROW_COST;
import static com.bleachmod.skill.SkillStat.ARROW_DAMAGE;
import static com.bleachmod.skill.SkillStat.BALA_COST;
import static com.bleachmod.skill.SkillStat.BLOOD_PRICE;
import static com.bleachmod.skill.SkillStat.BLUT_VENE_DRAIN;
import static com.bleachmod.skill.SkillStat.BRINGER_CHAIN;
import static com.bleachmod.skill.SkillStat.CERO_COST;
import static com.bleachmod.skill.SkillStat.CERO_DAMAGE;
import static com.bleachmod.skill.SkillStat.CLAD_ARMOR;
import static com.bleachmod.skill.SkillStat.DANKU;
import static com.bleachmod.skill.SkillStat.DESCORRER_COOLDOWN;
import static com.bleachmod.skill.SkillStat.DEVOUR_GAIN;
import static com.bleachmod.skill.SkillStat.FLASH_COOLDOWN;
import static com.bleachmod.skill.SkillStat.FLASH_COST;
import static com.bleachmod.skill.SkillStat.FLASH_RANGE;
import static com.bleachmod.skill.SkillStat.FORM_GUARD;
import static com.bleachmod.skill.SkillStat.FORM_MELEE;
import static com.bleachmod.skill.SkillStat.FORM_SPEED;
import static com.bleachmod.skill.SkillStat.FULLBRING_DAMAGE;
import static com.bleachmod.skill.SkillStat.GONZUI;
import static com.bleachmod.skill.SkillStat.HEALTH;
import static com.bleachmod.skill.SkillStat.HIERRO_DRAIN;
import static com.bleachmod.skill.SkillStat.HOLLOW_REGEN;
import static com.bleachmod.skill.SkillStat.IAIDO;
import static com.bleachmod.skill.SkillStat.IMPRINT_GAIN;
import static com.bleachmod.skill.SkillStat.INSTINCT;
import static com.bleachmod.skill.SkillStat.JINZEN_REGEN;
import static com.bleachmod.skill.SkillStat.KNOCKBACK_RESIST;
import static com.bleachmod.skill.SkillStat.LICHT_REGEN_ARROWS;
import static com.bleachmod.skill.SkillStat.MASKED_SPEED;
import static com.bleachmod.skill.SkillStat.MASK_UPKEEP;
import static com.bleachmod.skill.SkillStat.MELEE_KNOCKBACK;
import static com.bleachmod.skill.SkillStat.MINING;
import static com.bleachmod.skill.SkillStat.NONE;
import static com.bleachmod.skill.SkillStat.OWN_FULLBRING;
import static com.bleachmod.skill.SkillStat.REACH;
import static com.bleachmod.skill.SkillStat.REIATSU_MAX;
import static com.bleachmod.skill.SkillStat.REIATSU_REGEN;
import static com.bleachmod.skill.SkillStat.REISHI_GATHER;
import static com.bleachmod.skill.SkillStat.RELEASE_UPKEEP;
import static com.bleachmod.skill.SkillStat.SAFE_FALL;
import static com.bleachmod.skill.SkillStat.SEALED_DAMAGE;
import static com.bleachmod.skill.SkillStat.SEALED_SPEED;
import static com.bleachmod.skill.SkillStat.SEELE_DAMAGE;
import static com.bleachmod.skill.SkillStat.SHUNKO_COST;
import static com.bleachmod.skill.SkillStat.SHUNKO_DAMAGE;
import static com.bleachmod.skill.SkillStat.SOUL_PULL_RANGE;
import static com.bleachmod.skill.SkillStat.SPEED;
import static com.bleachmod.skill.SkillStat.STEP;
import static com.bleachmod.skill.SkillStat.SWEEP;
import static com.bleachmod.skill.SkillStat.SWORD_DAMAGE;
import static com.bleachmod.skill.SkillStat.TECHNIQUE_COOLDOWN;
import static com.bleachmod.skill.SkillStat.TECHNIQUE_COST;
import static com.bleachmod.skill.SkillStat.TECHNIQUE_DAMAGE;
import static com.bleachmod.skill.SkillStat.TOUGHNESS;
import static com.bleachmod.skill.SkillStat.UNARMED_DAMAGE;

import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import com.bleachmod.progression.Stage;

/**
 * THE table: every node, its place on the tree screen, its ranks, costs, level gate, prerequisites and effect, and
 * every other number of the skill tree (points curve, reset price, keystone timings). Design/SkillTree.md explains
 * them. Pure data: no Minecraft classes, so the same table serves server, client and the preview script
 * ({@code ModSource/tools/textures/skill_icons.py} reads the {@code add(n(...))} lines below; keep each node on one
 * line in that form). COMMON class.
 *
 * <p>Grid: x / y in node units (the screen spaces them 56 x 54), y = -1 is the row of branch seals, y grows down.
 * Ids are saved in player data: never rename one. A node may move to another branch or change its name, prerequisites
 * and gates; {@link Skills#repair} refunds whatever an old save holds that the table no longer allows.
 */
public final class SkillTree {
    // ------------------------------------------------------------------ points and reset

    /** Points on awakening (any path). Upgrade Arsenal gives level + 1 too. */
    public static final int AWAKEN_POINTS = 1;
    /** Points for each stage above the first (Shikai, Bankai, stage 4 and their path equivalents). */
    public static final int STAGE_POINTS = 2;
    /** A Fullbringer has no stage 4: at this level, with Completed Fullbring, they get its points anyway. */
    public static final int FULLBRING_LAST_POINTS_LEVEL = 40;
    /** Experience levels a reset costs (Upgrade Arsenal's Titan mastery price); free in Creative. */
    public static final int RESPEC_LEVELS = 5;

    // ------------------------------------------------------------------ keystone and effect numbers

    /** Utsusemi: window after a flash step (ticks) and cooldown. */
    public static final int UTSUSEMI_WINDOW = 20;
    public static final int UTSUSEMI_COOLDOWN = 160;
    /** Iaidō: a foe not struck for this long counts as fresh. */
    public static final int IAIDO_FRESH_TICKS = 100;
    /** Ryōte: every Nth blow in a row on the same foe, its bonus and its knockback. */
    public static final int RYOTE_EVERY = 3;
    public static final float RYOTE_BONUS = 0.25f;
    public static final double RYOTE_KNOCKBACK = 0.8;
    /** Sōkotsu: attack charge needed, share dealt again, radius around the target. */
    public static final float SOKOTSU_CHARGE = 0.9f;
    public static final float SOKOTSU_ECHO = 0.4f;
    public static final double SOKOTSU_RADIUS = 2.0;
    /** Second Wind: health share, Regeneration amplifier and length, cooldown. */
    public static final float SECOND_WIND_HEALTH = 0.3f;
    public static final int SECOND_WIND_AMPLIFIER = 1;
    public static final int SECOND_WIND_TICKS = 80;
    public static final int SECOND_WIND_COOLDOWN = 1200;
    /** Reiraku: how often, how far, how long the glow lasts. */
    public static final int REIRAKU_PERIOD = 100;
    public static final double REIRAKU_RADIUS = 24;
    public static final int REIRAKU_GLOW_TICKS = 60;
    /** Kaidō: Reiatsu spent and health healed each second; how far counts as moving (blocks a second). */
    public static final float KAIDO_COST = 6f;
    public static final float KAIDO_HEAL = 1f;
    public static final double KAIDO_STILL = 0.15;
    /** Senka: window after a flash step (ticks) and bonus. */
    public static final int SENKA_WINDOW = 20;
    public static final float SENKA_BONUS = 0.20f;
    /** Shunkō: wind burst damage and cost change. */
    public static final double SHUNKO_DAMAGE_PER = 0.30;
    public static final double SHUNKO_COST_PER = -0.30;
    /** Jinzen: how far counts as standing still (blocks a second); Kaidō uses the same. */
    public static final double JINZEN_STILL = 0.15;
    /** Bankai Burst: radius, damage, how far foes are thrown, cooldown (ticks). */
    public static final double BANKAI_BURST_RADIUS = 5.0;
    public static final float BANKAI_BURST_DAMAGE = 20.8f; // +3 / x1.3 2026-12-05, was 13f; +5 base damage 2026-12-05, was 8f
    public static final double BANKAI_BURST_KNOCKBACK = 1.2;
    public static final int BANKAI_BURST_COOLDOWN = 600;
    /** Inner World (Asauchi keystone): health share, Resistance length and level, cooldown (ticks). */
    public static final float SPIRIT_HEALTH = 0.25f;
    public static final int SPIRIT_TICKS = 100;
    public static final int SPIRIT_AMPLIFIER = 0;
    public static final int SPIRIT_COOLDOWN = 1800;
    /** Call the Name (Shikai keystone): how long after a release (ticks) melee blows deal more, and how much more. */
    public static final int NAME_TICKS = 120;
    public static final float NAME_BONUS = 0.15f;
    /** Hollow Instinct: health share under which it works. */
    public static final float INSTINCT_HEALTH = 0.5f;
    /** Bōsō: health left, Strength and Regeneration length, cooldown. */
    public static final float BOSO_HEALTH = 4f;
    public static final int BOSO_TICKS = 120;
    public static final int BOSO_COOLDOWN = 6000;
    /** Ransōtengai: health share under which knockback is ignored. */
    public static final float RANSOTENGAI_HEALTH = 0.25f;
    /** Dirty Boots: bonus per health point lost, its cap, and how long a loss counts (ticks). */
    public static final float BOOTS_PER_HEALTH = 0.02f;
    public static final float BOOTS_MAX = 0.16f;
    public static final int BOOTS_WINDOW = 200;
    /** Gonzui (Hollow path): how long after a meal (ticks), the melee bonus and the Cero / Bala discount. */
    public static final int GONZUI_TICKS = 160;
    public static final float GONZUI_DAMAGE = 0.10f;
    public static final float GONZUI_COST = 0.20f;
    /** High-Speed Regeneration (Hollow path): ticks without being hurt before it heals. */
    public static final int AR_REGEN_DELAY = 100;
    /** Ginrei Kojaku (Quincy keystone): every Nth Heilig Pfeil in a row on the same foe deals this much more. */
    public static final int KOJAKU_EVERY = 5;
    public static final float KOJAKU_BONUS = 0.10f;
    /** Sklaverei (Quincy keystone, Letzt Stil): entering Vollstandig pulls the Reishi out of the foes around. */
    public static final double SKLAVEREI_RADIUS = 6.0;
    public static final float SKLAVEREI_DAMAGE = 12f; // +3 2026-12-05, was 9f; +5 base damage 2026-12-05, was 4f
    public static final float SKLAVEREI_GAIN = 5f;
    public static final float SKLAVEREI_MAX = 30f;
    /** Cooldown (ticks) of the three release keystones of the other paths (Sklaverei, True Fullbring, Release Roar). */
    public static final int RELEASE_KEY_COOLDOWN = 1200;
    /** Fragment Hunter (Fullbringer keystone): Reiatsu back for each Hollow killed. */
    public static final float HUNT_REIATSU = 8f;
    /** Own Fullbring, per rank in a form: Cross of Scaffold's reach, Brazo Derecha's toughness, Dirty Boots' speed. */
    public static final double OWN_SCAFFOLD_REACH = 0.25;
    public static final double OWN_GIANT_TOUGHNESS = 1.0;
    public static final double OWN_BOOTS_SPEED = 0.04;
    /** True Fullbring (keystone): entering the Completed form heals and shields. */
    public static final float TRUE_HEAL = 4f;
    public static final int TRUE_TICKS = 200;
    /** Ravenous (Hollow keystone): health a Hollow kill gives back while under half health. */
    public static final float RAVENOUS_HEAL = 4f;
    /** Pesquisa (Hollow keystone): every period, foes within the radius glow. */
    public static final int PESQUISA_PERIOD = 100;
    public static final double PESQUISA_RADIUS = 32;
    public static final int PESQUISA_GLOW_TICKS = 60;
    /** Release Roar (Hollow keystone): entering Resurreccion. */
    public static final double ROAR_RADIUS = 6.0;
    public static final float ROAR_DAMAGE = 14f; // +3 2026-12-05, was 11f; +5 base damage 2026-12-05, was 6f
    public static final int ROAR_SLOW_TICKS = 60;

    // ------------------------------------------------------------------ node record

    /** How a node's number reads in the tooltip: a percentage, a plain number, or none (keystones). */
    public enum Fmt { PCT, NUM, NONE }

    /** One effect of a node: {@code perRank} of {@code stat} for each rank. */
    public record Effect(SkillStat stat, double perRank) {
    }

    /**
     * One node. {@code cost} is per rank; {@code requires} lists nodes that need at least one rank; nodes sharing a
     * non-empty {@code group} are alterations (one of them only). {@code minStage} is the path stage it waits for
     * ({@link Stage}, 0 = none; Creative skips it as it skips the level). {@code inRelease} is the sword release (0 sealed,
     * 1 Shikai, 2 Bankai) the node's stats count in, or -1 for always. {@code args} are extra numbers for the description.
     */
    public record Node(String id, SkillBranch branch, int x, int y, int maxRank, int cost, int minLevel, int minStage, int inRelease,
                       List<Effect> effects, List<String> requires, String group, boolean keystone, Fmt fmt,
                       List<String> args) {
        /** Lang key of the name; {@code key() + ".desc"} is the description. */
        public String key() {
            return "skill.bleachmod." + id;
        }

        public int tab() {
            return branch.tab;
        }

        public double perRank() {
            return effects.isEmpty() ? 0 : effects.getFirst().perRank();
        }

        /** Total cost of every rank. */
        public int totalCost() {
            return maxRank * cost;
        }

        /** The node's main number at {@code rank} ranks, signed ("+6%", "-12%", "+0.5"), or "" for none. */
        public String valueAt(int rank) {
            return switch (fmt) {
                case PCT -> signed(perRank() * rank * 100, "%");
                case NUM -> signed(perRank() * rank, "");
                case NONE -> "";
            };
        }

        /** Description arguments: the per-rank number (no sign) then {@link #args}. */
        public Object[] descArgs() {
            List<Object> out = new ArrayList<>();
            if (fmt == Fmt.PCT) {
                out.add(num(Math.abs(perRank() * 100)) + "%");
            } else if (fmt == Fmt.NUM) {
                out.add(num(Math.abs(perRank())));
            }
            out.addAll(args);
            return out.toArray();
        }
    }

    private static String signed(double v, String unit) {
        return (v >= 0 ? "+" : "-") + num(Math.abs(v)) + unit;
    }

    /** 2 -> "2", 0.25 -> "0.25", 12.000001 -> "12". */
    public static String num(double v) {
        double r = Math.round(v * 100.0) / 100.0;
        return r == Math.rint(r) ? Long.toString(Math.round(r)) : String.format(Locale.ROOT, "%s", r);
    }

    /**
     * Icons the Artist has not drawn yet ({@code ModSource/tools/textures/skill_icons.py}): the texture each new node or
     * seal borrows meanwhile. Remove an entry once {@code textures/gui/skill/<id>.png} exists. Empty: every icon is drawn.
     */
    private static final Map<String, String> ICON_STAND_IN = Map.of();

    /** The texture name (under {@code textures/gui/skill/}) for a node id or a {@code seal_<branch>} name. */
    public static String icon(String name) {
        return ICON_STAND_IN.getOrDefault(name, name);
    }

    private static String sec(int ticks) {
        return num(ticks / 20.0);
    }

    private static String pct(double v) {
        return num(v * 100) + "%";
    }

    // ------------------------------------------------------------------ the nodes

    private static final Map<String, Node> NODES = new LinkedHashMap<>();
    private static final Map<SkillStat, List<Node>> BY_STAT = new EnumMap<>(SkillStat.class);

    static {
        // Zankensoki: the four arts, every path. Each column runs from its basic node (row 0) to its keystone (row 4).
        // Hoho (movement), x -7..-5. Senka (x_senka, an old id) is the Shunpo strike, so it is Hoho's second master node.
        add(n("hh_swift", HOHO, -6, 0, 3, 1, 0, SPEED, 0.03).pct());
        add(n("hh_landing", HOHO, -7, 1, 2, 1, 0, SAFE_FALL, 3).req("hh_swift").num());
        add(n("hh_cost", HOHO, -5, 1, 3, 1, 5, FLASH_COST, -0.08).req("hh_swift").pct());
        add(n("hh_footing", HOHO, -7, 2, 1, 1, 5, STEP, 0.5).req("hh_landing").num());
        add(n("hh_quick", HOHO, -6, 2, 2, 1, 10, FLASH_COOLDOWN, -0.10).req("hh_cost").pct());
        add(n("hh_range", HOHO, -5, 2, 2, 1, 15, FLASH_RANGE, 1).req("hh_cost").num());
        add(n("hh_utsusemi", HOHO, -6, 4, 1, 3, 30, NONE, 0).req("hh_quick").key(sec(UTSUSEMI_WINDOW), sec(UTSUSEMI_COOLDOWN)));
        add(n("x_senka", HOHO, -5, 4, 1, 2, 20, NONE, 0).req("hh_range").key(sec(SENKA_WINDOW), pct(SENKA_BONUS)));

        // Zanjutsu (swordsmanship), x -3..-1
        add(n("zj_basics", ZANJUTSU, -2, 0, 3, 1, 0, SWORD_DAMAGE, 0.02).pct());
        add(n("zj_sweep", ZANJUTSU, -3, 1, 2, 1, 5, SWEEP, 0.15).req("zj_basics").pct());
        add(n("zj_rhythm", ZANJUTSU, -1, 1, 3, 1, 10, TECHNIQUE_COOLDOWN, -0.04).req("zj_basics").pct());
        add(n("zj_iaido", ZANJUTSU, -2, 2, 2, 1, 10, IAIDO, 0.08).req("zj_basics").pct().args(sec(IAIDO_FRESH_TICKS)));
        add(n("zj_reach", ZANJUTSU, -3, 2, 2, 1, 15, REACH, 0.25).req("zj_sweep").num());
        add(n("zj_release", ZANJUTSU, -1, 2, 3, 1, 20, RELEASE_UPKEEP, -0.04).req("zj_rhythm").pct());
        add(n("zj_ryote", ZANJUTSU, -2, 4, 1, 3, 25, NONE, 0).req("zj_iaido").key(num(RYOTE_EVERY), pct(RYOTE_BONUS)));

        // Hakuda (body and bare hands), x 1..3: the body on the left, the fists on the right; Shunko (x_shunko, an old id)
        // is Hakuda wrapped in Kido, the fists' second master node.
        add(n("hk_conditioning", HAKUDA, 2, 0, 4, 1, 0, HEALTH, 1).num());
        add(n("hk_iron", HAKUDA, 1, 1, 3, 1, 5, TOUGHNESS, 1).req("hk_conditioning").num());
        add(n("hk_fist", HAKUDA, 3, 1, 3, 1, 0, UNARMED_DAMAGE, 1).req("hk_conditioning").num());
        add(n("hk_stance", HAKUDA, 1, 2, 2, 1, 10, KNOCKBACK_RESIST, 0.10).req("hk_iron").pct());
        add(n("hk_throw", HAKUDA, 3, 2, 2, 1, 10, MELEE_KNOCKBACK, 0.3).req("hk_fist").num());
        add(n("hk_secondwind", HAKUDA, 1, 3, 1, 2, 15, NONE, 0).req("hk_stance").key(pct(SECOND_WIND_HEALTH), sec(SECOND_WIND_TICKS), sec(SECOND_WIND_COOLDOWN)));
        add(n("hk_sokotsu", HAKUDA, 2, 4, 1, 3, 25, NONE, 0).req("hk_throw").key(pct(SOKOTSU_ECHO), num(SOKOTSU_RADIUS)));
        add(n("x_shunko", HAKUDA, 3, 4, 1, 3, 30, UNARMED_DAMAGE, 1).req("hk_throw").also(SHUNKO_DAMAGE, SHUNKO_DAMAGE_PER).also(SHUNKO_COST, SHUNKO_COST_PER).key(pct(SHUNKO_DAMAGE_PER), pct(-SHUNKO_COST_PER)));

        // Kido (spirit), x 5..7: the Reiatsu itself, then Hado (one incantation, two ways) and Bakudo leading to Kaido
        add(n("kd_pool", KIDO, 6, 0, 3, 1, 0, REIATSU_MAX, 0.04).pct());
        add(n("kd_regen", KIDO, 5, 1, 3, 1, 5, REIATSU_REGEN, 0.04).req("kd_pool").pct());
        add(n("kd_sense", KIDO, 7, 1, 1, 1, 5, NONE, 0).req("kd_pool").key(sec(REIRAKU_PERIOD), num(REIRAKU_RADIUS), sec(REIRAKU_GLOW_TICKS)));
        add(n("kd_hado", KIDO, 6, 2, 3, 1, 10, TECHNIQUE_DAMAGE, 0.04).req("kd_pool").group("kido_way").pct());
        add(n("kd_incant", KIDO, 7, 2, 3, 1, 10, TECHNIQUE_COST, -0.04).req("kd_pool").group("kido_way").pct());
        add(n("kd_danku", KIDO, 7, 3, 2, 1, 20, DANKU, -0.06).req("kd_sense").pct());
        add(n("kd_kaido", KIDO, 6, 4, 1, 3, 25, NONE, 0).req("kd_danku").key(num(KAIDO_COST), num(KAIDO_HEAL)));

        // Soul Reaper tab: the sword's road in three sections, each under its own seal (x = seal - 1 .. seal + 1), each from
        // its root (row 0) to its keystone (row 3), each waiting for its stage. Stats marked .in(r) count only in that
        // release (0 sealed, 1 Shikai, 2 Bankai), so the sections add choice more than power: one release at a time.
        // Asauchi (stage 1), seal x -4. zj_bond keeps its old id (the shared tab's "Zanpakuto Bond"); Skills.repair
        // refunds it to other paths.
        add(n("zj_bond", ASAUCHI, -4, 0, 2, 1, 0, JINZEN_REGEN, 0.5).num());
        add(n("as_bond", ASAUCHI, -5, 1, 3, 1, 0, IMPRINT_GAIN, 0.10).req("zj_bond").pct());
        add(n("as_edge", ASAUCHI, -3, 1, 2, 1, 0, SEALED_DAMAGE, 0.03).req("zj_bond").in(0).pct());
        add(n("as_swift", ASAUCHI, -3, 2, 2, 1, 5, SEALED_SPEED, 0.04).req("as_edge").in(0).pct());
        add(n("as_spirit", ASAUCHI, -4, 3, 1, 3, 8, NONE, 0).req("as_swift").key(pct(SPIRIT_HEALTH), sec(SPIRIT_TICKS), sec(SPIRIT_COOLDOWN)));
        // Shikai (Shikai stage), seal x 0.
        add(n("zp_shikai", SHIKAI, 0, 0, 3, 1, 0, FORM_MELEE, 0.02).stage(Stage.SHIKAI).pct());
        add(n("sk_upkeep", SHIKAI, -1, 1, 2, 1, 0, RELEASE_UPKEEP, -0.04).req("zp_shikai").stage(Stage.SHIKAI).in(1).pct());
        add(n("sk_tech", SHIKAI, 1, 1, 2, 1, 0, TECHNIQUE_DAMAGE, 0.03).req("zp_shikai").stage(Stage.SHIKAI).in(1).pct());
        add(n("sk_shunpo", SHIKAI, -1, 2, 2, 1, 15, FLASH_COST, -0.10).req("sk_upkeep").stage(Stage.SHIKAI).in(1).pct());
        add(n("sk_cost", SHIKAI, 1, 2, 2, 1, 15, TECHNIQUE_COST, -0.04).req("sk_tech").stage(Stage.SHIKAI).in(1).pct());
        add(n("sk_name", SHIKAI, 0, 3, 1, 3, 20, NONE, 0).req("sk_cost").stage(Stage.SHIKAI).key(sec(NAME_TICKS), pct(NAME_BONUS)));
        // Bankai (Bankai stage), seal x 4.
        add(n("zp_bankai", BANKAI, 4, 0, 3, 1, 0, FORM_GUARD, -0.04).stage(Stage.BANKAI).pct());
        add(n("bk_upkeep", BANKAI, 3, 1, 3, 1, 0, RELEASE_UPKEEP, -0.04).req("zp_bankai").stage(Stage.BANKAI).in(2).pct());
        add(n("bk_tech", BANKAI, 5, 1, 2, 1, 0, TECHNIQUE_DAMAGE, 0.03).req("zp_bankai").stage(Stage.BANKAI).in(2).pct());
        add(n("bk_speed", BANKAI, 3, 2, 2, 1, 35, FORM_SPEED, 0.05).req("bk_upkeep").stage(Stage.BANKAI).in(2).pct());
        add(n("zp_burst", BANKAI, 4, 3, 1, 3, 35, NONE, 0).req("bk_tech").stage(Stage.BANKAI).key(num(BANKAI_BURST_RADIUS), num(BANKAI_BURST_DAMAGE), sec(BANKAI_BURST_COOLDOWN)));

        // Visored (branch HOLLOW), x 7..9 (seal 8): not part of the plain Soul Reaper tree. Its seal and nodes only show once the
        // Visored stage is reached (SkillBranch.shownFrom). Left: the Hollow body, middle: the instinct, right: Cero.
        add(n("hl_endure", HOLLOW, 8, 0, 3, 1, 0, MASK_UPKEEP, -0.04).stage(Stage.VISORED).pct());
        add(n("hl_regen", HOLLOW, 7, 1, 2, 1, 0, HOLLOW_REGEN, 0.4).req("hl_endure").stage(Stage.VISORED).num());
        add(n("hl_cero", HOLLOW, 9, 1, 3, 1, 0, CERO_DAMAGE, 0.04).req("hl_endure").stage(Stage.VISORED).pct());
        add(n("hl_speed", HOLLOW, 7, 2, 2, 1, 0, MASKED_SPEED, 0.05).req("hl_regen").stage(Stage.VISORED).pct());
        add(n("hl_instinct", HOLLOW, 8, 2, 2, 1, 0, INSTINCT, 0.04).req("hl_endure").stage(Stage.VISORED).pct().args(pct(INSTINCT_HEALTH)));
        add(n("hl_cero_cost", HOLLOW, 9, 2, 2, 1, 0, CERO_COST, -0.05).req("hl_cero").stage(Stage.VISORED).pct());
        add(n("hl_boso", HOLLOW, 8, 3, 1, 3, 0, NONE, 0).req("hl_instinct").stage(Stage.VISORED).key(num(BOSO_HEALTH), sec(BOSO_TICKS), num(BOSO_COOLDOWN / 1200.0)));

        // The other path tabs: like the Soul Reaper's, sections that follow the path's road, each under its own seal
        // (x = seal - 1 .. seal + 1), each from its root (row 0) to its keystone, each waiting for its stage. .in(2)
        // stats count only in the path's second release (Vollstandig, Completed or True Fullbring, Resurreccion), .in(1)
        // only in Clad. Old ids keep their names; Skills.repair refunds a rank whose new prerequisite or stage is missing.
        // Quincy. Heilig Bogen (stage 1), seal x -4.
        add(n("qc_pfeil", QUINCY, -4, 0, 3, 1, 0, ARROW_COST, -0.10).pct());
        add(n("qc_gather", QUINCY, -5, 1, 2, 1, 10, REISHI_GATHER, 0.05).req("qc_pfeil").pct());
        add(n("qc_licht", QUINCY, -3, 1, 1, 2, 10, LICHT_REGEN_ARROWS, 1).req("qc_pfeil").stage(Stage.SHIKAI).num());
        add(n("qb_hiren", QUINCY, -5, 2, 2, 1, 10, FLASH_COST, -0.08).req("qc_gather").pct());
        add(n("qb_kojaku", QUINCY, -4, 3, 1, 3, 15, NONE, 0).req("qc_licht").stage(Stage.SHIKAI).key(num(KOJAKU_EVERY), pct(KOJAKU_BONUS)));
        // Blut (from Ginrei Kojaku, stage 2), seal x 0.
        add(n("qc_vene", BLUT, 0, 0, 3, 1, 20, BLUT_VENE_DRAIN, -0.10).stage(Stage.SHIKAI).pct());
        add(n("bl_veins", BLUT, -1, 1, 2, 1, 20, HEALTH, 1).req("qc_vene").stage(Stage.SHIKAI).num());
        add(n("qc_arterie", BLUT, 1, 1, 2, 1, 20, ARROW_DAMAGE, 0.04).req("qc_vene").stage(Stage.SHIKAI).pct());
        add(n("bl_anchor", BLUT, -1, 2, 2, 1, 25, KNOCKBACK_RESIST, 0.10).req("bl_veins").stage(Stage.SHIKAI).pct());
        add(n("qc_seele", BLUT, 1, 2, 2, 1, 20, SEELE_DAMAGE, 0.06).req("qc_arterie").stage(Stage.SHIKAI).pct());
        add(n("qc_ransotengai", BLUT, 0, 3, 1, 3, 30, NONE, 0).req("qc_vene").stage(Stage.SHIKAI).key(pct(RANSOTENGAI_HEALTH)));
        // Vollstandig (stage 3; Letzt Stil at stage 4), seal x 4.
        add(n("vs_halo", VOLLSTANDIG, 4, 0, 3, 1, 30, RELEASE_UPKEEP, -0.04).stage(Stage.BANKAI).in(2).pct());
        add(n("vs_absorb", VOLLSTANDIG, 3, 1, 2, 1, 30, TECHNIQUE_COST, -0.04).req("vs_halo").stage(Stage.BANKAI).in(2).pct());
        add(n("vs_wings", VOLLSTANDIG, 5, 1, 2, 1, 30, FORM_SPEED, 0.05).req("vs_halo").stage(Stage.BANKAI).in(2).pct());
        add(n("vs_mantle", VOLLSTANDIG, 3, 2, 2, 1, 35, FORM_GUARD, -0.04).req("vs_absorb").stage(Stage.BANKAI).in(2).pct());
        add(n("vs_sklaverei", VOLLSTANDIG, 4, 3, 1, 3, 40, NONE, 0).req("vs_mantle").stage(Stage.VISORED)
                .key(num(SKLAVEREI_RADIUS), num(SKLAVEREI_DAMAGE), num(SKLAVEREI_GAIN), sec(RELEASE_KEY_COOLDOWN)));

        // Fullbringer. Soul of Matter (stage 1), seal x -4.
        add(n("fb_matter", FULLBRING, -4, 0, 2, 1, 0, MINING, 0.10).pct());
        add(n("fb_bringer", FULLBRING, -5, 1, 2, 1, 5, BRINGER_CHAIN, 1).req("fb_matter").num());
        add(n("fb_blast", FULLBRING, -3, 1, 3, 1, 5, FULLBRING_DAMAGE, 0.04).req("fb_matter").pct());
        add(n("fb_reach", FULLBRING, -3, 2, 2, 1, 15, SOUL_PULL_RANGE, 2).req("fb_blast").num());
        add(n("fs_hunt", FULLBRING, -4, 3, 1, 3, 8, NONE, 0).req("fb_bringer").key(num(HUNT_REIATSU)));
        // Clad (stage 2), seal x 0.
        add(n("fb_clad", CLAD, 0, 0, 2, 1, 10, CLAD_ARMOR, 1).stage(Stage.SHIKAI).num());
        add(n("fc_upkeep", CLAD, -1, 1, 2, 1, 10, RELEASE_UPKEEP, -0.05).req("fb_clad").stage(Stage.SHIKAI).in(1).pct());
        add(n("fb_focus", CLAD, 1, 1, 2, 1, 15, FORM_MELEE, 0.02).req("fb_clad").stage(Stage.SHIKAI).pct());
        add(n("fc_rhythm", CLAD, -1, 2, 2, 1, 15, TECHNIQUE_COOLDOWN, -0.05).req("fc_upkeep").stage(Stage.SHIKAI).in(1).pct());
        add(n("fk_own", CLAD, 1, 2, 2, 1, 20, OWN_FULLBRING, 1).req("fb_focus").stage(Stage.SHIKAI)
                .args(num(OWN_SCAFFOLD_REACH), num(OWN_GIANT_TOUGHNESS), pct(OWN_BOOTS_SPEED)));
        add(n("fb_boots", CLAD, 0, 3, 1, 3, 30, NONE, 0).req("fb_clad").stage(Stage.SHIKAI).key(pct(BOOTS_PER_HEALTH), pct(BOOTS_MAX), sec(BOOTS_WINDOW)));
        // Completed (stage 3; True Fullbring at stage 4), seal x 4.
        add(n("fp_upkeep", COMPLETED, 4, 0, 3, 1, 30, RELEASE_UPKEEP, -0.04).stage(Stage.BANKAI).in(2).pct());
        add(n("fp_cost", COMPLETED, 3, 1, 2, 1, 30, TECHNIQUE_COST, -0.04).req("fp_upkeep").stage(Stage.BANKAI).in(2).pct());
        add(n("fp_speed", COMPLETED, 5, 1, 2, 1, 30, FORM_SPEED, 0.05).req("fp_upkeep").stage(Stage.BANKAI).in(2).pct());
        add(n("fp_guard", COMPLETED, 3, 2, 2, 1, 35, FORM_GUARD, -0.04).req("fp_cost").stage(Stage.BANKAI).in(2).pct());
        add(n("fp_true", COMPLETED, 4, 3, 1, 3, 40, NONE, 0).req("fp_guard").stage(Stage.VISORED).key(num(TRUE_HEAL), sec(TRUE_TICKS), sec(RELEASE_KEY_COOLDOWN)));

        // Hollow path. Hollow (stage 1), seal x -6.
        add(n("ar_devour", BEAST, -6, 0, 2, 1, 0, DEVOUR_GAIN, 0.25).pct());
        add(n("ar_regen", BEAST, -7, 1, 2, 1, 5, ARRANCAR_REGEN, 0.3).req("ar_devour").num().args(sec(AR_REGEN_DELAY)));
        add(n("hb_lunge", BEAST, -5, 1, 2, 1, 5, FLASH_COST, -0.10).req("ar_devour").pct());
        add(n("ar_gonzui", BEAST, -6, 2, 1, 3, 25, GONZUI, 1).req("ar_devour").key(sec(GONZUI_TICKS), pct(GONZUI_DAMAGE), pct(GONZUI_COST)));
        // Adjuchas (stage 2), seal x -2.
        add(n("ar_cero", ADJUCHAS, -2, 0, 3, 1, 10, CERO_DAMAGE, 0.04).stage(Stage.SHIKAI).pct());
        add(n("ar_cero_cost", ADJUCHAS, -3, 1, 2, 1, 10, CERO_COST, -0.05).req("ar_cero").stage(Stage.SHIKAI).pct());
        add(n("ha_hide", ADJUCHAS, -1, 1, 2, 1, 15, HEALTH, 1).req("ar_cero").stage(Stage.SHIKAI).num());
        add(n("ha_ravenous", ADJUCHAS, -2, 2, 1, 3, 20, NONE, 0).req("ar_cero").stage(Stage.SHIKAI).key(num(RAVENOUS_HEAL)));
        // Arrancar (stage 3), seal x 2.
        add(n("ar_hierro", ARRANCAR, 2, 0, 2, 1, 30, HIERRO_DRAIN, -0.10).stage(Stage.BANKAI).pct());
        add(n("ar_bala", ARRANCAR, 1, 1, 2, 1, 30, BALA_COST, -0.05).req("ar_hierro").stage(Stage.BANKAI).pct());
        add(n("ar_descorrer", ARRANCAR, 3, 1, 1, 1, 30, DESCORRER_COOLDOWN, -0.5).req("ar_hierro").stage(Stage.BANKAI).pct());
        add(n("ar_pesquisa", ARRANCAR, 2, 2, 1, 3, 35, NONE, 0).req("ar_hierro").stage(Stage.BANKAI)
                .key(sec(PESQUISA_PERIOD), num(PESQUISA_RADIUS), sec(PESQUISA_GLOW_TICKS)));
        // Resurreccion (stage 4), seal x 6.
        add(n("ar_granrey", RESURRECCION, 6, 0, 1, 1, 40, BLOOD_PRICE, -2).stage(Stage.VISORED).num());
        add(n("hr_upkeep", RESURRECCION, 5, 1, 3, 1, 40, RELEASE_UPKEEP, -0.04).req("ar_granrey").stage(Stage.VISORED).in(2).pct());
        add(n("hr_speed", RESURRECCION, 7, 1, 2, 1, 40, FORM_SPEED, 0.05).req("ar_granrey").stage(Stage.VISORED).in(2).pct());
        add(n("hr_roar", RESURRECCION, 6, 2, 1, 3, 40, NONE, 0).req("ar_granrey").stage(Stage.VISORED)
                .key(num(ROAR_RADIUS), num(ROAR_DAMAGE), sec(ROAR_SLOW_TICKS), sec(RELEASE_KEY_COOLDOWN)));
    }

    // ------------------------------------------------------------------ table access

    public static Node get(String id) {
        return NODES.get(id);
    }

    /** Every node, in table order. */
    public static java.util.Collection<Node> all() {
        return Collections.unmodifiableCollection(NODES.values());
    }

    /** Nodes that change {@code stat} (main or extra effect). */
    public static List<Node> byStat(SkillStat stat) {
        return BY_STAT.getOrDefault(stat, List.of());
    }

    /** Nodes drawn on a tab, in table order. */
    public static List<Node> onTab(int tab) {
        List<Node> out = new ArrayList<>();
        for (Node node : NODES.values()) {
            if (node.tab() == tab) {
                out.add(node);
            }
        }
        return out;
    }

    /** The other nodes of a node's alteration group (empty when it has none). */
    public static List<Node> alternatives(Node node) {
        List<Node> out = new ArrayList<>();
        if (node.group().isEmpty()) {
            return out;
        }
        for (Node o : NODES.values()) {
            if (o != node && o.group().equals(node.group())) {
                out.add(o);
            }
        }
        return out;
    }

    // ------------------------------------------------------------------ builder

    private static void add(Builder b) {
        Node node = new Node(b.id, b.branch, b.x, b.y, b.ranks, b.cost, b.level, b.stage, b.release, List.copyOf(b.effects), List.copyOf(b.requires),
                b.group, b.keystone, b.fmt, List.copyOf(b.args));
        if (NODES.put(node.id(), node) != null) {
            throw new IllegalStateException("Duplicate skill node " + node.id());
        }
        for (Effect e : node.effects()) {
            BY_STAT.computeIfAbsent(e.stat(), k -> new ArrayList<>()).add(node);
        }
    }

    private static Builder n(String id, SkillBranch branch, int x, int y, int ranks, int cost, int level, SkillStat stat, double per) {
        return new Builder(id, branch, x, y, ranks, cost, level, stat, per);
    }

    private static final class Builder {
        final String id;
        final SkillBranch branch;
        final int x, y, ranks, cost, level;
        final List<Effect> effects = new ArrayList<>();
        final List<String> requires = new ArrayList<>();
        final List<String> args = new ArrayList<>();
        String group = "";
        int stage;
        int release = -1;
        boolean keystone;
        Fmt fmt = Fmt.NONE;

        Builder(String id, SkillBranch branch, int x, int y, int ranks, int cost, int level, SkillStat stat, double per) {
            this.id = id;
            this.branch = branch;
            this.x = x;
            this.y = y;
            this.ranks = ranks;
            this.cost = cost;
            this.level = level;
            if (stat != NONE) {
                effects.add(new Effect(stat, per));
            }
        }

        Builder req(String... ids) {
            requires.addAll(List.of(ids));
            return this;
        }

        Builder group(String g) {
            group = g;
            return this;
        }

        /** The path stage the node waits for ({@link Stage}). */
        Builder stage(int s) {
            stage = s;
            return this;
        }

        /** The sword release the node's stats count in (0 sealed, 1 Shikai, 2 Bankai). */
        Builder in(int r) {
            release = r;
            return this;
        }

        Builder also(SkillStat stat, double per) {
            effects.add(new Effect(stat, per));
            return this;
        }

        Builder pct() {
            fmt = Fmt.PCT;
            return this;
        }

        Builder num() {
            fmt = Fmt.NUM;
            return this;
        }

        Builder args(String... a) {
            args.addAll(List.of(a));
            return this;
        }

        /** A keystone; its numbers are passed to the description. */
        Builder key(String... a) {
            keystone = true;
            args.addAll(List.of(a));
            return this;
        }
    }

    private SkillTree() {
    }
}
