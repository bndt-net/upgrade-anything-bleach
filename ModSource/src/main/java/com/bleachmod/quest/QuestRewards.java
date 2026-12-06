package com.bleachmod.quest;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;
import java.util.function.Predicate;

import com.bleachmod.combat.CombatStats;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;

/**
 * Who gets what for a quest: the reward table of {@link QuestBook} is written for a Soul Reaper, and this table swaps
 * the things only a Soul Reaper can use for the same worth on every other path (Design/Quests.md, "Rewards by path").
 * The only place those swaps live.
 *
 * <ul>
 * <li>A Soul Reaper, and a player with no path yet, gets the table as written.</li>
 * <li>A Quincy, a Fullbringer or a Hollow gets the gear of their own discipline instead of the Soul Reaper's (Quincy
 * Uniform for the shihakusho, Shunko Wraps for the Asauchi and so on), and spirit XP for a Tempering Stone, which only
 * feeds a Zanpakuto.</li>
 * <li>A player on another Upgrade Arsenal path ({@link #OTHER_PATH}: Cursed Energy, Nen, Titan...) gets plain gear they
 * can use, and renown instead of spirit XP ({@link #renown}); Kan and the path-neutral items stay the same.</li>
 * </ul>
 * Items without a swap are path-neutral (food, salves, charms' materials, apples, diamonds) and go to everyone as
 * written. Discipline 10 holds: a swap never hands out an earned thing, and nothing earned is ever added (the game test
 * {@code quest_path_rewards} checks it).
 *
 * <p>No Upgrade Arsenal type here: {@code compat.arsenal.QuestLine} fills in {@link #otherPath}, {@link #renown} and
 * {@link #xpPerRenown} when that mod is there.
 */
public final class QuestRewards {
    /** Path code of a player on another mod's path (Upgrade Arsenal's own); never a {@code SoulData.PATH_*}. */
    public static final int OTHER_PATH = -1;
    /** The paths with a column of their own, in table order; Soul Reaper and no path read the table as written. */
    public static final int[] PATHS = {SoulData.PATH_SOUL_REAPER, SoulData.PATH_QUINCY, SoulData.PATH_FULLBRINGER,
            SoulData.PATH_HOLLOW, OTHER_PATH};

    /** Is this player on another mod's path (not Reiatsu)? Set by the pack bridge; nobody is without it. Server only. */
    public static volatile Predicate<ServerPlayer> otherPath = p -> false;
    /** Pays renown on that path ({@code Progress.addRenown}). Set by the pack bridge. Server only. */
    public static volatile BiConsumer<ServerPlayer, Integer> renown = (p, n) -> {
    };
    /** Spirit XP worth one point of renown: the pack bridge sets the number its renown hook uses ({@code PackHooks.RENOWN_TO_XP}). */
    public static volatile double xpPerRenown = 3.0;

    /**
     * What one of the written item becomes on one path, per item written: items, spirit XP, and spirit XP worth that is
     * paid as renown ({@link #xpPerRenown}) on another mod's path.
     */
    public record Swap(List<QuestBook.Reward> items, int xp, int renownWorth) {
    }

    /** Written item id -> path -> its swap. A path that is not listed (Soul Reaper, none) gets the item as written. */
    private static final Map<String, Map<Integer, Swap>> SWAPS = new LinkedHashMap<>();

    private static final int QUINCY = SoulData.PATH_QUINCY, FULLBRINGER = SoulData.PATH_FULLBRINGER, HOLLOW = SoulData.PATH_HOLLOW;

    static {
        // The nameless Asauchi (chapter 1): each path's first weapon of its own. Quincy: the Spirit Arrow Quiver (cheaper
        // arrows); Fullbringer: Shunko Wraps (the special key on every path); a Hollow fights with its own body, so
        // salves; another path: an iron sword.
        swap("asauchi")
                .on(QUINCY, give("spirit_arrow_quiver", 1))
                .on(FULLBRINGER, give("shunko_wraps", 1))
                .on(HOLLOW, give("healing_salve", 2))
                .on(OTHER_PATH, give("minecraft:iron_sword", 1));
        // The shihakusho (Substitute): the Quincy Uniform, the Arrancar's white clothes, chain for the rest.
        swap("shihakusho_kosode")
                .on(QUINCY, give("quincy_tunic", 1))
                .on(FULLBRINGER, give("minecraft:chainmail_chestplate", 1))
                .on(HOLLOW, give("arrancar_jacket", 1))
                .on(OTHER_PATH, give("minecraft:chainmail_chestplate", 1));
        swap("shihakusho_hakama")
                .on(QUINCY, give("quincy_trousers", 1))
                .on(FULLBRINGER, give("minecraft:chainmail_leggings", 1))
                .on(HOLLOW, give("arrancar_hakama", 1))
                .on(OTHER_PATH, give("minecraft:chainmail_leggings", 1));
        swap("shihakusho_waraji")
                .on(QUINCY, give("quincy_mantle", 1))
                .on(FULLBRINGER, give("minecraft:chainmail_boots", 1))
                .on(HOLLOW, give("healing_salve", 1))
                .on(OTHER_PATH, give("minecraft:chainmail_boots", 1));
        // A Tempering Stone only feeds a bound Zanpakuto, which pays CombatStats.TEMPERING_STONE_XP: the other Bleach
        // paths get that XP straight away, another path a third of it as renown (xpPerRenown).
        int stone = CombatStats.TEMPERING_STONE_XP;
        swap("tempering_stone")
                .on(QUINCY, xp(stone))
                .on(FULLBRINGER, xp(stone))
                .on(HOLLOW, xp(stone))
                .on(OTHER_PATH, renown(stone));
        // Soul Candy refills Reiatsu, which only the Bleach paths have.
        swap("soul_candy").on(OTHER_PATH, give("minecraft:golden_carrot", 1));
    }

    private QuestRewards() {
    }

    // ------------------------------------------------------------------ who is on which path

    /** The reward column of this player: their Bleach path, {@link #OTHER_PATH}, or {@code PATH_NONE}. */
    public static int pathOf(Player player) {
        int path = Progression.path(player);
        if (path != SoulData.PATH_NONE) {
            return path;
        }
        return player instanceof ServerPlayer sp && otherPath.test(sp) ? OTHER_PATH : SoulData.PATH_NONE;
    }

    // ------------------------------------------------------------------ the rewards of one quest on one path

    /** Whether this written item changes with the path. */
    public static boolean swapped(String item) {
        return SWAPS.containsKey(item);
    }

    /** Every swap of the table, by written item id; for the tests. */
    public static Map<String, Map<Integer, Swap>> swaps() {
        return SWAPS;
    }

    /** The written items that are the same for everyone, as written. */
    public static List<QuestBook.Reward> neutral(QuestBook.Quest quest) {
        List<QuestBook.Reward> out = new ArrayList<>();
        for (QuestBook.Reward r : quest.items()) {
            if (!swapped(r.item())) {
                out.add(r);
            }
        }
        return out;
    }

    /** What the written items that change with the path become on {@code path}: items only, merged by id. */
    public static List<QuestBook.Reward> pathItems(QuestBook.Quest quest, int path) {
        Map<String, Integer> out = new LinkedHashMap<>();
        for (QuestBook.Reward r : quest.items()) {
            if (!swapped(r.item())) {
                continue;
            }
            Swap s = swap(r.item(), path);
            if (s == null) {
                out.merge(r.item(), r.count(), Integer::sum);
                continue;
            }
            for (QuestBook.Reward to : s.items()) {
                out.merge(to.item(), to.count() * r.count(), Integer::sum);
            }
        }
        List<QuestBook.Reward> list = new ArrayList<>();
        out.forEach((item, n) -> list.add(new QuestBook.Reward(item, n)));
        return list;
    }

    /** Every item the quest gives on {@code path}: the neutral ones and the path's, merged by id, written order first. */
    public static List<QuestBook.Reward> items(QuestBook.Quest quest, int path) {
        Map<String, Integer> out = new LinkedHashMap<>();
        for (QuestBook.Reward r : neutral(quest)) {
            out.merge(r.item(), r.count(), Integer::sum);
        }
        for (QuestBook.Reward r : pathItems(quest, path)) {
            out.merge(r.item(), r.count(), Integer::sum);
        }
        List<QuestBook.Reward> list = new ArrayList<>();
        out.forEach((item, n) -> list.add(new QuestBook.Reward(item, n)));
        return list;
    }

    /** How many of the written items change with the path (the pack's screen shows this number on its "path" line). */
    public static int pathUnits(QuestBook.Quest quest) {
        int n = 0;
        for (QuestBook.Reward r : quest.items()) {
            if (swapped(r.item())) {
                n += r.count();
            }
        }
        return n;
    }

    /** Spirit XP on {@code path}: the quest's, plus what swaps pay in XP. None on another mod's path (renown instead). */
    public static int xp(QuestBook.Quest quest, int path) {
        if (path == OTHER_PATH) {
            return 0;
        }
        int xp = quest.xp();
        for (QuestBook.Reward r : quest.items()) {
            Swap s = swap(r.item(), path);
            if (s != null) {
                xp += s.xp() * r.count();
            }
        }
        return xp;
    }

    /** Renown on {@code path}: only on another mod's path, the quest's spirit XP and the swaps' worth turned into renown. */
    public static int renown(QuestBook.Quest quest, int path) {
        if (path != OTHER_PATH) {
            return 0;
        }
        double xp = quest.xp();
        for (QuestBook.Reward r : quest.items()) {
            Swap s = swap(r.item(), path);
            if (s != null) {
                xp += s.renownWorth() * r.count();
            }
        }
        return (int) Math.round(xp / xpPerRenown);
    }

    /** Pays the quest's spirit XP or renown for this player's path. The caller has recorded the claim. */
    static void payGrowth(ServerPlayer player, QuestBook.Quest quest, int path) {
        int xp = xp(quest, path);
        if (xp > 0) {
            Progression.awardXp(player, xp);
        }
        int r = renown(quest, path);
        if (r > 0) {
            renown.accept(player, r);
        }
    }

    /** Skill points a boss quest pays ({@link BossLine.Boss#insight}), 0 for any other quest. */
    public static int insight(QuestBook.Quest quest) {
        BossLine.Boss boss = BossLine.of(quest.id());
        return boss == null ? 0 : Math.max(0, boss.insight());
    }

    /**
     * Pays a boss quest's skill points where the handbook pays the claim itself (its own Claim, or a reward handed over by
     * {@link PackQuests#reconcile}): Upgrade Arsenal's Awakening Insight when that mod is there (it works on every path),
     * else bonus points in the Bleach skill tree. In the pack's quest screen the step pays the Insight itself
     * ({@code compat.arsenal.QuestLine}), so {@link PackQuests#paid} never calls this. The caller has recorded the claim.
     */
    static void payInsight(ServerPlayer player, QuestBook.Quest quest) {
        int n = insight(quest);
        if (n <= 0) {
            return;
        }
        Identifier id = Identifier.parse(BossLine.INSIGHT);
        if (BuiltInRegistries.ITEM.containsKey(id)) {
            Quests.giveAll(player, quest, List.of(new QuestBook.Reward(BossLine.INSIGHT, n)));
        } else {
            Progression.addBonusSkillPoints(player, n);
        }
    }

    // ------------------------------------------------------------------ building the table

    private static Swap swap(String item, int path) {
        Map<Integer, Swap> row = SWAPS.get(item);
        return row == null ? null : row.get(path);
    }

    private static Row swap(String item) {
        Map<Integer, Swap> row = new LinkedHashMap<>();
        SWAPS.put(QuestBook.itemId(item), row);
        return new Row(row);
    }

    private static Swap give(String item, int count) {
        return new Swap(List.of(new QuestBook.Reward(QuestBook.itemId(item), count)), 0, 0);
    }

    private static Swap xp(int amount) {
        return new Swap(List.of(), amount, 0);
    }

    /** Spirit XP worth, paid as renown at {@link #xpPerRenown}. */
    private static Swap renown(int xpWorth) {
        return new Swap(List.of(), 0, xpWorth);
    }

    private record Row(Map<Integer, Swap> row) {
        Row on(int path, Swap swap) {
            row.put(path, swap);
            return this;
        }
    }
}
