package com.bleachmod.compat.arsenal;

import java.util.List;
import java.util.function.BiConsumer;
import java.util.function.BiPredicate;
import java.util.function.ToDoubleFunction;

import com.bleachmod.combat.WorldDamage;
import com.bleachmod.core.Balance;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.skill.Skills;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;

/**
 * The newer Upgrade Arsenal hooks (pack audit 2026-12-04), each linked by reflection and skipped when this Upgrade
 * Arsenal build lacks it, plus the pack-only answers bleachmod gives through its own neutral hooks:
 * <ul>
 * <li>{@code AwakenPaths.renown}: renown Upgrade Arsenal would pay a Reiatsu player becomes spirit XP
 * ({@link #RENOWN_TO_XP}). Rewards only (quests, arcs, veils, towns, training): Upgrade Arsenal keeps kill renown out
 * of this hook, so {@link PackKillXp} goes on paying for kills.</li>
 * <li>{@code AwakenPaths.sightOutput}: what Cursed Sight shows for a Reiatsu player ({@link #sight}).</li>
 * <li>{@code AwakenPaths.skillPoints}: skill points Upgrade Arsenal would give a Reiatsu player (its Awakening Insight)
 * become bonus points in the Bleach skill tree ({@link Progression#addBonusSkillPoints}), with a chat line.</li>
 * <li>{@code Protect.guard}: Upgrade Arsenal's attacks spare this mod's structures as ours do
 * ({@link WorldDamage#protectedStructureAt}).</li>
 * <li>{@code SpiritPressure.outsideRating}: a player with no Bleach role is rated from {@code Scaling.level}
 * ({@link #ratingForLevel}).</li>
 * <li>{@code SpiritPressure.sealedBy}: Bleach powers are sealed in Upgrade Arsenal's Titan form.</li>
 * </ul>
 * Server only. Loaded only by {@link ArsenalBridge}.
 */
final class PackHooks {
    /**
     * Spirit XP per point of renown. Upgrade Arsenal: level n -> n + 1 takes 30 (2n + 1) renown (30 n^2 in all, 0..30).
     * bleachmod: level L -> L + 1 takes 20 + 10 L + 4 L^2 XP (0..50). At the same share of each ladder (n = 0.6 L) the
     * ratio of the two steps is 0.8 at L 5, 1.3 at L 10, 2.4 at L 20, 3.0 at L 25, 3.5 at L 30, 4.6 at L 40; 3.0 matches
     * the middle of both ladders (Bleach 25 / Upgrade Arsenal 15), pays early players a little more and late ones less.
     */
    static final double RENOWN_TO_XP = 3.0;

    /**
     * Cursed Sight scale (Upgrade Arsenal {@code Sight.baseOutput}): a typical sorcerer reads
     * reserve x (floor + (1 - floor) x fill) x (1 + perLevel x level). A Reiatsu player reads the same with their Reiatsu
     * fill and their path worth in its levels ({@link Balance#pathStrength}).
     */
    static final double SIGHT_RESERVE = 120;
    static final double SIGHT_FLOOR = 0.55;
    static final double SIGHT_PER_LEVEL = 0.06;

    /** Lang key of the chat line for skill points from Upgrade Arsenal: amount, points free to spend (tools/lang/compat.json). */
    static final String SKILL_POINTS_GAINED = "message.bleachmod.arsenal_skill_points";

    /** Lang key shown while the Titan form seals Bleach powers (tools/lang/compat.json). */
    static final String TITAN_SEALED = "message.bleachmod.titan_form_sealed";

    private PackHooks() {
    }

    /** The AwakenPaths hooks, under the path id bleachmod registered ({@link PathBridge#ID}). */
    static void awakenHooks(List<String> linked, List<String> missing) {
        BiConsumer<ServerPlayer, Integer> renown = (player, amount) -> {
            if (amount != null && amount > 0) {
                Progression.awardXp(player, (int) Math.round(amount * RENOWN_TO_XP));
            }
        };
        if (call("com.upgradearsenal.AwakenPaths", "renown", new Class<?>[] {String.class, BiConsumer.class}, PathBridge.ID, renown)) {
            linked.add("renown");
        } else {
            missing.add("renown");
        }
        ToDoubleFunction<ServerPlayer> sight = PackHooks::sight;
        (call("com.upgradearsenal.AwakenPaths", "sightOutput", new Class<?>[] {String.class, ToDoubleFunction.class}, PathBridge.ID, sight)
                ? linked : missing).add("sightOutput");
        BiConsumer<ServerPlayer, Integer> skillPoints = PackHooks::skillPoints;
        (call("com.upgradearsenal.AwakenPaths", "skillPoints", new Class<?>[] {String.class, BiConsumer.class}, PathBridge.ID, skillPoints)
                ? linked : missing).add("skillPoints");
    }

    /** {@code AwakenPaths.skillPoints}: Upgrade Arsenal's skill points become bonus points in the Bleach skill tree. */
    static void skillPoints(ServerPlayer player, Integer amount) {
        if (amount == null || amount <= 0) {
            return;
        }
        Progression.addBonusSkillPoints(player, amount);
        player.sendSystemMessage(Component.translatable(SKILL_POINTS_GAINED, amount, Math.max(0, Skills.pointsFree(player)))
                .withStyle(ChatFormatting.LIGHT_PURPLE));
    }

    /** {@code Protect.guard}: this mod's structures are protected from Upgrade Arsenal's attacks too. */
    static void guard(List<String> linked, List<String> missing) {
        BiPredicate<ServerLevel, BlockPos> guarded = WorldDamage::protectedStructureAt;
        (call("com.upgradearsenal.Protect", "guard", new Class<?>[] {BiPredicate.class}, guarded) ? linked : missing).add("guard");
    }

    /** A player with no Bleach role is rated from Upgrade Arsenal's level ({@code Scaling.level}). */
    static void outsideRating() {
        SpiritPressure.outsideRating = player -> player instanceof ServerPlayer sp
                ? ratingForLevel(com.upgradearsenal.Scaling.level(sp)) : -1;
    }

    /** Bleach powers are sealed while the player is a Titan ({@code TitanShift.isTransformed}), as Upgrade Arsenal's own are. */
    static void titanSeal() {
        var before = SpiritPressure.sealedBy;
        SpiritPressure.sealedBy = player -> {
            String other = before.apply(player);
            return other != null ? other : com.upgradearsenal.TitanShift.isTransformed(player) ? TITAN_SEALED : null;
        };
    }

    /** Calls a static method by name if the class and method exist. True when it was called. */
    private static boolean call(String className, String method, Class<?>[] types, Object... args) {
        try {
            Class.forName(className, false, PackHooks.class.getClassLoader()).getMethod(method, types).invoke(null, args);
            return true;
        } catch (ReflectiveOperationException | LinkageError e) {
            return false;
        }
    }

    // ------------------------------------------------------------------ the numbers

    /**
     * The pressure rating of a Bleach player whose path is worth {@code level} of Upgrade Arsenal's levels: the lowest
     * spirit level L that reaches it at the highest stage L allows ({@link Stage#LEVEL_REQUIRED}), rated L + 5 per stage
     * as {@link SpiritPressure#playerRating} (no released form). -1 for level 0 (latent Reiatsu only).
     * Upgrade Arsenal level 1 -> 8, 5 -> 20, 10 -> 23, 15 -> 35, 20 -> 48, 25 -> 63, 28 and up -> 70.
     */
    static int ratingForLevel(double level) {
        if (!(level > 0)) {
            return -1;
        }
        int best = -1;
        for (int l = 0; l <= Progression.MAX_LEVEL; l++) {
            int stage = stageAt(l);
            best = l + SpiritPressure.RATING_PER_STAGE * stage;
            if (Balance.pathStrength(l, stage) >= level) {
                return best;
            }
        }
        return best;
    }

    /** The highest stage a spirit level allows (an awakened player is at least stage 1). */
    static int stageAt(int level) {
        int stage = Stage.SOUL_REAPER;
        for (int s = Stage.SOUL_REAPER; s < Stage.LEVEL_REQUIRED.length; s++) {
            if (level >= Stage.LEVEL_REQUIRED[s]) {
                stage = s;
            }
        }
        return stage;
    }

    /**
     * Cursed Sight output of a Reiatsu player: 0 while they hide their pressure (sneaking, a masking item) or it is
     * sealed (Sekkiseki, cuffs, Titan form) or they are not awakened; else Upgrade Arsenal's sorcerer formula with their
     * Reiatsu fill and path worth. Level 0 full: 120; path worth 15: 228; 28: 322.
     */
    static double sight(ServerPlayer player) {
        if (SpiritPressure.hidesPressure(player) || SpiritPressure.rating(player) <= 0) {
            return 0;
        }
        SoulData data = Progression.get(player);
        if (!data.isAwakened()) {
            return 0;
        }
        float max = Progression.maxReiatsu((Player) player);
        double fill = max <= 0 ? 0 : Math.clamp(data.reiatsu() / max, 0.0, 1.0);
        return SIGHT_RESERVE * (SIGHT_FLOOR + (1 - SIGHT_FLOOR) * fill) * (1 + SIGHT_PER_LEVEL * Balance.pathStrength(player));
    }
}
