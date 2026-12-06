package com.bleachmod.quest;

import java.util.List;

/**
 * The bosses of the quest line (Design/Quests.md, "Bosses"): which handbook quest is a boss fight, against what. The
 * handbook counts them like any quest (a kill, or a won duel, fires {@code KILL_HOLLOW} or {@code KILL_TIER}); the pack's
 * quest screen draws each as a boss step, with the boss's model, and offers a Trial Seal where a trial can work. One
 * claim per player, in either screen, as for every quest.
 *
 * <p>No Upgrade Arsenal type here; {@code compat.arsenal.QuestLine} registers these with it.
 */
public final class BossLine {
    /** How a boss is met. */
    public enum Fight {
        /** Anywhere: the pack's Trial Seal can call it (a Hollow, which simply dies). */
        TRIAL,
        /** In Las Noches only: a slain Espada returns to its own hall ({@code EspadaReturns}), so no trial calls one. */
        LAS_NOCHES,
        /** A captain's duel in the Seireitei: a captain yields instead of dying, so a trial could never end. */
        DUEL
    }

    /**
     * One boss.
     *
     * @param quest the handbook quest that is the fight
     * @param id    short name ({@code quest.bleachmod.boss.<id>} names it)
     * @param types   entity ids that count as this boss; the first is the one a trial calls and the screen draws
     * @param insight skill points the boss step pays on top of the quest's rewards, as Upgrade Arsenal's boss steps pay
     *                Hunter's Insight ({@link #INSIGHT}; Design/Quests.md, "Rewards against Upgrade Arsenal's lines")
     */
    public record Boss(String quest, String id, List<String> types, Fight fight, int insight) {
        /** The boss id the pack's quest screen knows it by (its boss ids are shared by every mod). */
        public String packId() {
            return "bleachmod_" + id;
        }

        public String nameKey() {
            return "quest.bleachmod.boss." + id;
        }
    }

    /** Lang key of the reason a boss has no trial, per {@link Fight} ({@code ...no_trial.las_noches}, {@code ...no_trial.duel}). */
    public static final String NO_TRIAL = "quest.bleachmod.boss.no_trial.";
    /**
     * Upgrade Arsenal's Awakening Insight: one skill point on whatever path the player uses it on (a Reiatsu player's goes
     * to the Bleach skill tree through {@code AwakenPaths.skillPoints}). Without that mod the handbook pays the points
     * straight into the Bleach skill tree instead ({@link QuestRewards#payInsight}).
     */
    public static final String INSIGHT = "upgradearsenal:awakening_insight";

    private static final List<Boss> ALL = List.of(
            // Hollows (Design/HollowRoster.md): the named ones and each class from Menos Grande up.
            new Boss("the_grand_fisher", "grand_fisher", List.of("bleachmod:grand_fisher"), Fight.TRIAL, 0),
            new Boss("menos_grande", "menos_grande",
                    List.of("bleachmod:gillian", "bleachmod:forest_gillian", "bleachmod:evolving_gillian"), Fight.TRIAL, 0),
            new Boss("hooleer_hunt", "hooleer", List.of("bleachmod:hooleer"), Fight.TRIAL, 0),
            new Boss("runuganga_hunt", "runuganga", List.of("bleachmod:runuganga"), Fight.TRIAL, 0),
            new Boss("adjuchas", "adjuchas", List.of("bleachmod:adjuchas_grimmjow", "bleachmod:adjuchas_shawlong",
                    "bleachmod:adjuchas_yylfordt", "bleachmod:adjuchas_apacci", "bleachmod:adjuchas_sung_sun"), Fight.TRIAL, 1),
            new Boss("vasto_lorde", "vasto_lorde", List.of("bleachmod:vasto_white", "bleachmod:vasto_harribel",
                    "bleachmod:vasto_baraggan", "bleachmod:vasto_ulquiorra"), Fight.TRIAL, 1),
            new Boss("the_other_me", "horned_hollow", List.of("bleachmod:vasto_horned"), Fight.TRIAL, 1),
            // Las Noches (Design/Structures.md): the Privaron outside the walls, the Espada in their halls.
            new Boss("the_privaron", "privaron", List.of("bleachmod:privaron_dordoni", "bleachmod:privaron_cirucci",
                    "bleachmod:privaron_gantenbainne"), Fight.LAS_NOCHES, 1),
            new Boss("sixth_espada", "espada_grimmjow", List.of("bleachmod:espada_grimmjow"), Fight.LAS_NOCHES, 1),
            new Boss("fifth_espada", "espada_nnoitra", List.of("bleachmod:espada_nnoitra"), Fight.LAS_NOCHES, 1),
            new Boss("fourth_espada", "espada_ulquiorra", List.of("bleachmod:espada_ulquiorra"), Fight.LAS_NOCHES, 1),
            new Boss("primera_espada", "espada_starrk", List.of("bleachmod:espada_starrk"), Fight.LAS_NOCHES, 2),
            // The Gotei 13 (Design/Factions.md, "Duels"): Soul Reapers only.
            new Boss("duel_soi_fon", "captain_soi_fon", List.of("bleachmod:captain_soi_fon"), Fight.DUEL, 1),
            new Boss("duel_byakuya", "captain_byakuya", List.of("bleachmod:captain_byakuya"), Fight.DUEL, 1),
            new Boss("duel_hitsugaya", "captain_hitsugaya", List.of("bleachmod:captain_hitsugaya"), Fight.DUEL, 1),
            new Boss("duel_kenpachi", "captain_kenpachi", List.of("bleachmod:captain_kenpachi"), Fight.DUEL, 1),
            new Boss("duel_yamamoto", "captain_yamamoto", List.of("bleachmod:captain_yamamoto"), Fight.DUEL, 2));

    private BossLine() {
    }

    public static List<Boss> all() {
        return ALL;
    }

    /** The boss fought in this handbook quest, or null. */
    public static Boss of(String questId) {
        for (Boss b : ALL) {
            if (b.quest().equals(questId)) {
                return b;
            }
        }
        return null;
    }
}
