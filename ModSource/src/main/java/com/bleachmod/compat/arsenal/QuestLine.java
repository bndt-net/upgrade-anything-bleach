package com.bleachmod.compat.arsenal;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.Consumer;

import com.bleachmod.progression.Progression;
import com.bleachmod.quest.BossLine;
import com.bleachmod.quest.PackQuests;
import com.bleachmod.quest.QuestBook;
import com.bleachmod.quest.QuestRewards;
import com.upgradearsenal.AwakenPaths;
import com.upgradearsenal.PlayerData;
import com.upgradearsenal.Progress;
import com.upgradearsenal.QuestPath;
import com.upgradearsenal.Quests;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * The handbook's quest line as a line of Upgrade Arsenal's quest screen, built the way that mod builds its own lines
 * (Design/Quests.md, "In the pack's quest screen"): {@link QuestBridge} makes the chapters, this class makes each step.
 *
 * <ul>
 * <li><b>Steps.</b> A main-line quest is a required step of its chapter; every other quest is optional and opens when
 * the quests it needs are done. A quest of one Bleach path stays locked for the other paths, with the reason shown.</li>
 * <li><b>Rewards</b>, one payer for each part, so a claim in either screen pays once: Upgrade Arsenal's Claim gives the
 * path-neutral items (its own icon row, {@link QuestRewards#neutral}); its "extra" lines are paid here, once, by
 * {@link PackQuests#paid}: the items of the player's path, spirit XP (renown on another mod's path) and Kan.</li>
 * <li><b>Bosses</b> ({@link BossLine}): a boss quest is a boss step, drawn with the boss's model. A Hollow can be called
 * with a Trial Seal; an Espada (it would return to the trial's spot) and a captain (a duel never ends in a death) are
 * fought where they live, and their Trial Seal stays shut with the reason shown.</li>
 * <li><b>Paths.</b> Like Upgrade Arsenal's lines, the line is shown to every player; {@link #hooks} tells the reward
 * table who is on another of its paths and pays them in renown.</li>
 * </ul>
 * Loaded only with Upgrade Arsenal, by {@link QuestBridge}.
 */
public final class QuestLine {
    /** The "extra" reward lines: spirit XP (renown on another path), Kan, and the items that change with the path. */
    static final String XP_TEXT = "quest.bleachmod.arsenal.xp";
    static final String KAN_TEXT = "quest.bleachmod.ui.kan";
    static final String PATH_TEXT = "quest.bleachmod.arsenal.path_items";
    /** Lang key of "<role> only", then the path number ({@code SoulData.PATH_*}). */
    static final String ROLE_ONLY = "quest.bleachmod.arsenal.only.";

    private QuestLine() {
    }

    // ------------------------------------------------------------------ set-up

    /** Who is on another of Upgrade Arsenal's paths, and how they are paid: the reward table's hooks. */
    static void hooks() {
        QuestRewards.otherPath = QuestLine::otherPath;
        QuestRewards.renown = Progress::addRenown;
        QuestRewards.xpPerRenown = PackHooks.RENOWN_TO_XP;
    }

    /** On a path of Upgrade Arsenal's (its own, or another mod's) that is not Reiatsu. */
    static boolean otherPath(ServerPlayer player) {
        String path = AwakenPaths.current(player);
        return path != null && !path.isEmpty() && !path.equals(PathBridge.ID);
    }

    /** Registers every boss of {@link BossLine} with Upgrade Arsenal. Before the path, which drops boss steps of unknown bosses. */
    static void bosses() {
        for (BossLine.Boss b : BossLine.all()) {
            Quests.boss(b.packId(), (level, pos, player) -> summon(b, level, pos, player), b.types().toArray(String[]::new))
                    .name(b.nameKey());
        }
    }

    /** A Trial Seal's boss: one of its kinds, facing the player. Only Hollows are ever called ({@link BossLine.Fight#TRIAL}). */
    private static Entity summon(BossLine.Boss b, ServerLevel level, Vec3 pos, ServerPlayer player) {
        if (b.fight() != BossLine.Fight.TRIAL) {
            return null; // the step's gate never opens; were it called anyway, the trial is refused
        }
        String id = b.types().get(level.getRandom().nextInt(b.types().size()));
        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.getOptional(Identifier.parse(id)).orElse(null);
        Entity e = type == null ? null : type.create(level, EntitySpawnReason.MOB_SUMMONED);
        if (e == null) {
            return null;
        }
        float yaw = (float) (Math.atan2(player.getZ() - pos.z, player.getX() - pos.x) * 180 / Math.PI) - 90f;
        e.snapTo(pos.x, pos.y, pos.z, yaw, 0f);
        if (e instanceof LivingEntity living) {
            living.setYBodyRot(yaw);
            living.setYHeadRot(yaw);
        }
        return level.addFreshEntity(e) ? e : null;
    }

    // ------------------------------------------------------------------ one step

    /** The step of one handbook quest. {@code extra} is {@code QuestPath.Step.extra}, which a stock build lacks. */
    static void step(QuestPath.Chapter chapter, QuestBook.Quest q, Method extra) throws ReflectiveOperationException {
        QuestPath.Step step = chapter.step(q.id()).text(q.key("title"), q.key("desc")).icon(q.icon());
        if (!q.main()) {
            // Off the main line: open whenever the quests it needs are done, in any order, as in the handbook.
            step.optional();
            for (String need : q.requires()) {
                step.opens(QuestPath.Goal.step(QuestBridge.STEP + need));
            }
            // A quest of one role stays locked for the other roles, with the reason shown ("Quincy only"): the
            // handbook hides it from them, the pack's screen has no per-player hiding. The table never puts a
            // one-role quest on the main line (QuestBook), so it is always optional here.
            if (q.role() != QuestBook.EVERY_ROLE) {
                final int role = q.role();
                step.opens(QuestPath.Goal.check(ROLE_ONLY + role, p -> Progression.path(p) == role));
            }
        }
        for (int i = 0; i < q.objectives().size(); i++) {
            final int index = i;
            step.goal(QuestPath.Goal.value(q.key("obj" + i), q.objectives().get(i).count(), p -> PackQuests.progress(p, q, index)));
        }
        BossLine.Boss boss = BossLine.of(q.id());
        if (boss != null) {
            // The handbook's goals stay (so both screens agree); the boss adds its model, its name and the Trial Seal.
            step.boss(boss.packId());
            if (boss.fight() != BossLine.Fight.TRIAL) {
                step.gate(QuestPath.Goal.check(BossLine.NO_TRIAL + boss.fight().name().toLowerCase(Locale.ROOT), p -> false));
            }
        }
        for (QuestBook.Reward reward : QuestRewards.neutral(q)) {
            step.item(reward.item(), reward.count());
        }
        if (QuestRewards.insight(q) > 0) {
            // A boss step pays skill points as Upgrade Arsenal's own boss steps do (its Claim gives the item, on any path).
            step.item(BossLine.INSIGHT, QuestRewards.insight(q));
        }
        if (q.honour()) {
            step.grantTitle(q.key("honour"));
        }
        if (q.xp() <= 0 && q.kan() <= 0) {
            // The payment below is also what records the claim in the handbook; without it the claim would look unpaid there.
            throw new IllegalStateException("Quest " + q.id() + " pays neither spirit XP nor Kan");
        }
        // Every line calls the same payment; it pays them all together and only once.
        Consumer<ServerPlayer> pay = p -> PackQuests.paid(p, q);
        int units = QuestRewards.pathUnits(q);
        if (units > 0) {
            extra.invoke(step, PATH_TEXT, units, pay);
        }
        if (q.xp() > 0) {
            extra.invoke(step, XP_TEXT, q.xp(), pay);
        }
        if (q.kan() > 0) {
            extra.invoke(step, KAN_TEXT, q.kan(), pay);
        }
    }

    // ------------------------------------------------------------------ for the game tests (quest.QuestTest, by reflection)

    /**
     * What is wrong with the registered line, or nothing: the path is there, every handbook quest is a step with the
     * right rewards, every boss is a boss step with a registered boss whose kinds are real entities.
     */
    public static List<String> check() {
        List<String> bad = new ArrayList<>();
        QuestPath path = null;
        for (QuestPath p : Quests.paths()) {
            if (p.id.equals(ArsenalBridge.PATH)) {
                path = p;
            }
        }
        if (path == null) {
            bad.add("no quest path " + ArsenalBridge.PATH + " in Upgrade Arsenal");
            return bad;
        }
        for (QuestBook.Quest q : QuestBook.all()) {
            QuestPath.Step s = Quests.step(QuestBridge.STEP + q.id());
            if (s == null) {
                bad.add(q.id() + ": no step (dropped by Upgrade Arsenal: an unknown boss, item or goal)");
                continue;
            }
            if (!s.chapter.path.id.equals(ArsenalBridge.PATH)) {
                bad.add(q.id() + ": its step is in path " + s.chapter.path.id);
            }
            Map<String, Integer> shown = new HashMap<>();
            for (QuestPath.Reward r : s.rewards) {
                if (r.items().size() == 1) {
                    shown.merge(r.items().getFirst(), r.n(), Integer::sum);
                }
            }
            Map<String, Integer> neutral = new HashMap<>();
            for (QuestBook.Reward r : QuestRewards.neutral(q)) {
                neutral.merge(r.item(), r.count(), Integer::sum);
            }
            if (QuestRewards.insight(q) > 0) {
                neutral.merge(BossLine.INSIGHT, QuestRewards.insight(q), Integer::sum);
            }
            if (!shown.equals(neutral)) {
                bad.add(q.id() + ": the step shows " + shown + ", the neutral rewards are " + neutral);
            }
            int lines = (QuestRewards.pathUnits(q) > 0 ? 1 : 0) + (q.xp() > 0 ? 1 : 0) + (q.kan() > 0 ? 1 : 0);
            if (s.extras.size() != lines) {
                bad.add(q.id() + ": " + s.extras.size() + " extra reward lines, expected " + lines);
            }
            if (q.main() != s.required()) {
                bad.add(q.id() + ": main line " + q.main() + " but the step is " + (s.required() ? "required" : "optional"));
            }
            if (q.role() != QuestBook.EVERY_ROLE && s.opens.isEmpty()) {
                bad.add(q.id() + ": a one-path quest that is open to every path");
            }
            BossLine.Boss b = BossLine.of(q.id());
            if (b == null ? s.boss != null : !b.packId().equals(s.boss)) {
                bad.add(q.id() + ": boss " + s.boss + ", expected " + (b == null ? null : b.packId()));
            }
        }
        for (BossLine.Boss b : BossLine.all()) {
            for (String type : b.types()) {
                if (!BuiltInRegistries.ENTITY_TYPE.containsKey(Identifier.parse(type))) {
                    bad.add(b.id() + ": " + type + " is not an entity type");
                }
            }
            Component name = Quests.bossName(b.packId());
            if (!(name.getContents() instanceof TranslatableContents t) || !t.getKey().equals(b.nameKey())) {
                bad.add(b.id() + ": not registered as a boss (name " + name.getString() + ")");
            }
            QuestPath.Step s = Quests.step(QuestBridge.STEP + b.quest());
            if (s != null && (b.fight() == BossLine.Fight.TRIAL) != s.gates.isEmpty()) {
                bad.add(b.id() + ": " + b.fight() + " but the Trial Seal is " + (s.gates.isEmpty() ? "open" : "gated"));
            }
        }
        return bad;
    }

    /** Claims a quest's step in Upgrade Arsenal's screen as its Claim button does. Null when paid, else why not. */
    public static String claim(ServerPlayer player, String questId) throws ReflectiveOperationException {
        Method claim = Quests.class.getDeclaredMethod("claim", ServerPlayer.class, String.class, int.class);
        claim.setAccessible(true);
        Object why = claim.invoke(null, player, QuestBridge.STEP + questId, -1);
        return why == null ? null : ((Component) why).getString();
    }

    /** Whether Upgrade Arsenal counts this quest's step as claimed. */
    public static boolean claimed(ServerPlayer player, String questId) {
        return Quests.claimed(player, QuestBridge.STEP + questId);
    }

    /** The once-a-second pass of {@link QuestBridge} that keeps the two screens' claims in line. */
    public static void reconcile(ServerPlayer player) {
        QuestBridge.reconcile(player);
    }

    /** Puts a player on one of Upgrade Arsenal's own paths ("energy": Cursed Energy) without its awakening. */
    public static void ownPath(ServerPlayer player, String path) {
        PlayerData.get(player).path = path;
    }

    public static int renown(ServerPlayer player) {
        return PlayerData.get(player).renown;
    }
}
