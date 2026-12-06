package com.bleachmod.skill;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

import com.bleachmod.combat.Paths;
import com.bleachmod.combat.Unbound;
import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.skill.SkillTree.Effect;
import com.bleachmod.skill.SkillTree.Node;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Player;

/**
 * The skill tree's public face: points, ranks, the one read-only hook other lanes call ({@link #bonus}), and the
 * server's checks for buying and resetting. Everything that changes ranks runs on the server; the client reads the
 * synced attachment through the same methods. COMMON class.
 */
public final class Skills {
    /** Why a node cannot take another rank right now ({@code NONE}: it can). Checked in this order. */
    public enum Lock { NONE, MAXED, NOT_AWAKENED, WRONG_PATH, RIVAL, REQUIRES, STAGE, LEVEL, POINTS }

    // ------------------------------------------------------------------ data

    public static SkillData get(Player player) {
        return player.getData(SkillInit.SKILLS);
    }

    static void set(Player player, SkillData data) {
        if (!data.equals(get(player))) {
            player.setData(SkillInit.SKILLS, data);
        }
    }

    /** The player's rank in a node, clamped to the table's maximum (0 for unknown ids). */
    public static int rank(Player player, String id) {
        return rank(get(player), id);
    }

    static int rank(SkillData data, String id) {
        Node node = SkillTree.get(id);
        return node == null ? 0 : Math.min(node.maxRank(), data.rank(id));
    }

    // ------------------------------------------------------------------ points

    /**
     * Points earned: a pure function of the saved spirit level, stage and path, plus the bonus points from outside that
     * formula ({@link SoulData#bonusSkillPoints}, the pack's Awakening Insight) (Design/SkillTree.md, "Points").
     */
    public static int pointsEarned(Player player) {
        SoulData soul = Progression.get(player);
        if (!soul.isAwakened() && Unbound.active(player)) {
            // Creative without the awakening: the points an awakened soul of this level would have, so the tree can
            // be tried; they still have to be spent in order (owner report 2026-12-05).
            return SkillTree.AWAKEN_POINTS + Math.max(0, soul.level()) + Math.max(0, soul.bonusSkillPoints());
        }
        return pointsEarned(soul);
    }

    /** The level formula ({@link #levelPoints}) plus the bonus points. 0 before the awakening. */
    public static int pointsEarned(SoulData data) {
        if (!data.isAwakened()) {
            return 0;
        }
        return levelPoints(data) + Math.max(0, data.bonusSkillPoints());
    }

    /** Points from spirit level, stage and path alone (57 at most on a four-stage path); 0 before the awakening. */
    public static int levelPoints(SoulData data) {
        if (!data.isAwakened()) {
            return 0;
        }
        int stage = Math.clamp(data.stage(), Stage.SOUL_REAPER, Stage.VISORED);
        int points = SkillTree.AWAKEN_POINTS + Math.max(0, data.level()) + SkillTree.STAGE_POINTS * (stage - Stage.SOUL_REAPER);
        if (Progression.effectivePath(data) == SoulData.PATH_FULLBRINGER && stage >= Stage.BANKAI
                && data.level() >= SkillTree.FULLBRING_LAST_POINTS_LEVEL) {
            points += SkillTree.STAGE_POINTS; // Fullbring has no stage 4
        }
        return points;
    }

    public static int pointsSpent(Player player) {
        return pointsSpent(get(player));
    }

    public static int pointsSpent(SkillData data) {
        int spent = 0;
        for (var e : data.ranks().entrySet()) {
            Node node = SkillTree.get(e.getKey());
            if (node != null) {
                spent += Math.min(node.maxRank(), Math.max(0, e.getValue())) * node.cost();
            }
        }
        return spent;
    }

    /** Free points; negative only for ranks bought before 2026-12-05, when Creative cost nothing (a reset clears it). */
    public static int pointsFree(Player player) {
        return pointsEarned(player) - pointsSpent(player);
    }

    // ------------------------------------------------------------------ effects

    /** True while the node's effects apply: it has ranks and the player is awakened on its path, or in Creative. */
    public static boolean active(Player player, Node node) {
        if (rank(player, node.id()) <= 0) {
            return false;
        }
        if (Unbound.active(player)) {
            return true;
        }
        SoulData soul = Progression.get(player);
        return soul.isAwakened() && node.branch().openTo(Progression.effectivePath(soul));
    }

    /**
     * THE hook for other lanes: a multiplier for a MULT stat (1.0 with no ranks; costs, upkeep and cooldowns go below 1),
     * or an amount to add for a FLAT stat (0 with no ranks). Safe and cheap on either side, every hit.
     */
    public static float bonus(Player player, SkillStat stat) {
        List<Node> nodes = SkillTree.byStat(stat);
        boolean gather = stat == SkillStat.REIATSU_REGEN && inReishiAir(player);
        if (nodes.isEmpty() && !gather) {
            return stat.mult ? 1f : 0f;
        }
        SkillData data = get(player);
        if (data.isEmpty()) {
            return stat.mult ? 1f : 0f;
        }
        double sum = sum(player, data, nodes, stat);
        if (gather) {
            sum += sum(player, data, SkillTree.byStat(SkillStat.REISHI_GATHER), SkillStat.REISHI_GATHER);
        }
        return stat.mult ? (float) Math.clamp(1.0 + sum, 0.1, 10.0) : (float) sum;
    }

    private static double sum(Player player, SkillData data, List<Node> nodes, SkillStat stat) {
        if (nodes.isEmpty()) {
            return 0;
        }
        boolean creative = Unbound.active(player);
        SoulData soul = Progression.get(player);
        int path = Progression.effectivePath(soul);
        double sum = 0;
        for (Node node : nodes) {
            int r = rank(data, node.id());
            if (r <= 0 || !(creative || soul.isAwakened() && node.branch().openTo(path))) {
                continue;
            }
            if (node.inRelease() >= 0 && soul.release() != node.inRelease()) {
                continue; // a Shikai or Bankai node counts only in that release, an Asauchi blade node only sealed
            }
            for (Effect e : node.effects()) {
                if (e.stat() == stat) {
                    sum += e.perRank() * r;
                }
            }
        }
        return sum;
    }

    /** Reishi Gathering works where the air is dense with Reishi: Hueco Mundo and Soul Society. */
    private static boolean inReishiAir(Player player) {
        var dim = player.level().dimension();
        return dim == ModKeys.HUECO_MUNDO || dim == ModKeys.SOUL_SOCIETY;
    }

    /** Shorthand: does the player have this keystone (or node) working? */
    static boolean has(Player player, String id) {
        Node node = SkillTree.get(id);
        return node != null && active(player, node);
    }

    // ------------------------------------------------------------------ hooks for other systems

    /** Wipes every rank and every modifier the tree gave, free (for systems that strip a player's Bleach powers). */
    public static void reset(ServerPlayer player) {
        set(player, SkillData.EMPTY);
        SkillEffects.refresh(player);
    }

    /**
     * Refunds what a save holds that the tree no longer allows (run on login; Design/SkillTree.md, "Old saves"). Every
     * rank stays unless: its node needs a prerequisite with no rank (prerequisites changed on 2026-12-05); or, outside
     * Creative, its node belongs to another path's branch (Jinzen, once the shared "Zanpakuto Bond", is the Soul
     * Reaper's now) or waits for a stage the player has not reached (the Visored nodes used to wait for level 40 only).
     * Repeated until nothing changes, since a refunded node can strand the nodes after it. Removed ids (Devour) already
     * count for nothing. The points come back by themselves: they are counted from the ranks. Returns the points refunded.
     */
    public static int repair(ServerPlayer player) {
        SkillData data = get(player);
        if (data.isEmpty()) {
            return 0;
        }
        boolean creative = Unbound.active(player);
        SoulData soul = Progression.get(player);
        int path = Progression.effectivePath(soul);
        Map<String, Integer> ranks = new HashMap<>(data.ranks());
        boolean changed = true;
        while (changed) {
            changed = false;
            for (Node node : SkillTree.all()) {
                if (ranks.getOrDefault(node.id(), 0) <= 0) {
                    continue;
                }
                boolean keep = node.requires().stream().allMatch(r -> ranks.getOrDefault(r, 0) > 0)
                        && (creative || soul.isAwakened() && node.branch().openTo(path) && soul.stage() >= node.minStage());
                if (!keep) {
                    ranks.remove(node.id());
                    changed = true;
                }
            }
        }
        SkillData next = new SkillData(ranks);
        int refunded = pointsSpent(data) - pointsSpent(next);
        if (refunded > 0) {
            set(player, next);
            player.sendSystemMessage(Component.translatable("skill.bleachmod.repair.done", refunded).withStyle(ChatFormatting.LIGHT_PURPLE));
        }
        return refunded;
    }

    /** Call right after a Shunpo, Hirenkyaku or Bringer Light moved the player (Utsusemi and Senka start here). */
    public static void onFlashStep(ServerPlayer player) {
        SkillEffects.flashStepped(player);
    }

    // ------------------------------------------------------------------ buying (server checks; the client mirrors them)

    /**
     * The tree belongs to an awakened soul: nobody else may open it, buy in it or reset it. In Creative it is open to
     * anyone (owner request 2026-12-04: every attack in Creative; {@link Unbound}).
     */
    public static boolean available(Player player) {
        return Progression.get(player).isAwakened() || Unbound.active(player);
    }

    /**
     * Why {@code node} cannot take another rank now, or {@link Lock#NONE}. Creative opens every tab whatever the path,
     * stage (the node's stage gate, {@link Lock#STAGE}), level or awakening, but still needs the prerequisites, honours the alternative lock and costs points
     * (owner report 2026-12-05: Creative let any node be bought out of order and drove the points negative). Outside
     * Creative a player who has not awakened learns nothing, and an awakened player with no discipline yet
     * ({@code effectivePath} none) can learn the shared arts and no path's branch. Ranks bought in Creative work outside
     * it only where {@link #active} says so (awakened, on the node's path).
     */
    public static Lock lock(Player player, Node node) {
        SkillData data = get(player);
        int have = rank(data, node.id());
        if (have >= node.maxRank()) {
            return Lock.MAXED;
        }
        boolean creative = Unbound.active(player);
        SoulData soul = Progression.get(player);
        if (!creative && !soul.isAwakened()) {
            return Lock.NOT_AWAKENED;
        }
        if (!creative && !node.branch().openTo(Progression.effectivePath(soul))) {
            return Lock.WRONG_PATH;
        }
        if (have == 0 && rival(data, node) != null) {
            return Lock.RIVAL;
        }
        for (String req : node.requires()) {
            if (rank(data, req) <= 0) {
                return Lock.REQUIRES;
            }
        }
        if (!creative && soul.stage() < node.minStage()) {
            return Lock.STAGE;
        }
        if (!creative && soul.level() < node.minLevel()) {
            return Lock.LEVEL;
        }
        if (pointsEarned(player) - pointsSpent(data) < node.cost()) {
            return Lock.POINTS;
        }
        return Lock.NONE;
    }

    /** The node of the same alteration group that already has ranks, or null. */
    public static Node rival(SkillData data, Node node) {
        for (Node other : SkillTree.alternatives(node)) {
            if (rank(data, other.id()) > 0) {
                return other;
            }
        }
        return null;
    }

    /** The first prerequisite without a rank, or null. */
    public static Node missingRequirement(SkillData data, Node node) {
        for (String req : node.requires()) {
            if (rank(data, req) <= 0) {
                return SkillTree.get(req);
            }
        }
        return null;
    }

    /** The message for a lock, as the screen's tooltip and the server's refusal both say it. */
    public static Component lockMessage(Player player, Node node, Lock lock) {
        SkillData data = get(player);
        return switch (lock) {
            case NONE -> Component.translatable("skill.bleachmod.state.open");
            case MAXED -> Component.translatable("skill.bleachmod.state.maxed");
            case NOT_AWAKENED -> Component.translatable("skill.bleachmod.state.not_awakened");
            case WRONG_PATH -> Component.translatable("skill.bleachmod.state.wrong_path",
                    Component.translatable(Progression.pathKey(node.branch().path)));
            case RIVAL -> {
                Node rival = rival(data, node);
                yield Component.translatable("skill.bleachmod.state.rival",
                        rival == null ? Component.literal("?") : Component.translatable(rival.key()));
            }
            case REQUIRES -> {
                Node req = missingRequirement(data, node);
                yield Component.translatable("skill.bleachmod.state.requires",
                        req == null ? Component.literal("?") : Component.translatable(req.key()));
            }
            case STAGE -> Component.translatable("skill.bleachmod.state.stage", Component.translatable(stageKey(node)));
            case LEVEL -> Component.translatable("skill.bleachmod.state.level", node.minLevel(), Progression.get(player).level());
            case POINTS -> Component.translatable("skill.bleachmod.state.points");
        };
    }

    /** Lang key of the stage a node waits for, in its own path's words (Ginrei Kojaku, Clad Fullbring, Adjuchas...). */
    public static String stageKey(Node node) {
        int path = node.branch().path;
        return path == SoulData.PATH_SOUL_REAPER || path < 0
                ? Stage.key(node.minStage()) : Paths.stageKey(path, node.minStage());
    }

    /** Server: buys one rank. Returns null on success or the reason it was refused. */
    public static Component buy(ServerPlayer player, String id) {
        if (!available(player)) {
            return Component.translatable("skill.bleachmod.state.not_awakened");
        }
        Node node = SkillTree.get(id);
        if (node == null) {
            return Component.translatable("skill.bleachmod.state.unknown");
        }
        Lock lock = lock(player, node);
        if (lock != Lock.NONE) {
            return lockMessage(player, node, lock);
        }
        SkillData data = get(player);
        set(player, data.with(id, rank(data, id) + 1));
        SkillEffects.refresh(player);
        player.level().playSound(null, player.blockPosition(), SoundEvents.PLAYER_LEVELUP, player.getSoundSource(), 0.6f, 1.6f);
        return null;
    }

    /**
     * Server: the paid reset (5 experience levels, free in Creative). Returns null on success or the reason it was
     * refused. Refused outside Creative for a player who has not awakened ({@code /bleach skills reset} still works).
     */
    public static Component respec(ServerPlayer player) {
        if (!available(player)) {
            return Component.translatable("skill.bleachmod.state.not_awakened");
        }
        SkillData data = get(player);
        if (data.isEmpty()) {
            return Component.translatable("skill.bleachmod.respec.nothing");
        }
        if (!Unbound.active(player)) {
            if (player.experienceLevel < SkillTree.RESPEC_LEVELS) {
                return Component.translatable("skill.bleachmod.respec.cost", SkillTree.RESPEC_LEVELS);
            }
            player.giveExperienceLevels(-SkillTree.RESPEC_LEVELS);
        }
        int refunded = pointsSpent(data);
        reset(player);
        player.sendSystemMessage(Component.translatable("skill.bleachmod.respec.done", refunded).withStyle(ChatFormatting.LIGHT_PURPLE));
        player.level().playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, player.getSoundSource(), 1f, 0.7f);
        return null;
    }

    private Skills() {
    }
}
