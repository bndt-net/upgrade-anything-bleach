package com.bleachmod.compat.arsenal;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.quest.PackQuests;
import com.bleachmod.quest.QuestBook;
import com.upgradearsenal.QuestPath;
import com.upgradearsenal.Quests;

import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Makes Upgrade Arsenal's quest screen the pack's only quest GUI: the handbook's quest line is a path there with its
 * main line, its side chapters and its rewards, and the handbook's own tracker, toast, quest page and Claim step aside
 * ({@link PackQuests#active}). Started by the quest lane ({@code PackQuests}), after {@link ArsenalBridge}.
 *
 * <p>The path is built from {@link QuestBook}, the same table the handbook reads, and replaces the rewardless mirror
 * {@link ArsenalBridge} registers (same path id; that class's two extra chapters are kept as they are):
 * <ul>
 * <li>A chapter with main-line quests is a chapter of the path's main line and those quests are its required steps, the
 * chain the screen draws and the tracker follows. Every other quest is an optional step that opens when the quests it
 * needs are done, as in the handbook.</li>
 * <li>Goals read the handbook's progress live ({@link PackQuests#progress}); the handbook stays the only counter.</li>
 * <li>Each step is made by {@link QuestLine}: path-neutral items are paid by Upgrade Arsenal's Claim; the items of the
 * player's path, spirit XP (renown on another path) and Kan are "extra" rewards: shown there, paid here
 * ({@link PackQuests#paid}), which also records the claim in the handbook's own data. Boss quests are boss steps.</li>
 * <li>Claims made in the handbook before are settled in Upgrade Arsenal without paying, at login and once a second
 * ({@link PackQuests#reconcile}).</li>
 * </ul>
 *
 * <p>This needs two hooks a stock Upgrade Arsenal does not have, {@code QuestPath.Step.extra} and {@code Quests.settle}.
 * They are looked up by name, so this class also loads against a stock build; without them nothing changes: the
 * rewardless mirror stays and the handbook keeps its own GUI and pays its own rewards.
 */
public final class QuestBridge {
    /** Step ids of the handbook's quests in Upgrade Arsenal: this and the quest id. */
    static final String STEP = ArsenalBridge.PATH + "/";
    /** Chapter ids of the handbook's chapters ({@link ArsenalBridge#build}); its other chapters are not ours. */
    static final String HANDBOOK_CHAPTER = "chapter_";
    /** How often (ticks) every player's claims are compared; the same beat as Upgrade Arsenal's own update. */
    static final int RECONCILE_INTERVAL = 20;

    private static boolean started;
    /** {@code QuestPath.Step.extra(String, int, Consumer)} and {@code Quests.settle(ServerPlayer, Collection)}. */
    private static Method extra, settle;

    private QuestBridge() {
    }

    /** Both sides; once. Leaves everything as it is on an Upgrade Arsenal without the hooks. */
    public static synchronized void init() {
        if (started) {
            return;
        }
        started = true;
        ArsenalBridge.init(); // does nothing a second time: its crossover counters and its poke have to be there first
        try {
            extra = QuestPath.Step.class.getMethod("extra", String.class, int.class, Consumer.class);
            settle = Quests.class.getMethod("settle", ServerPlayer.class, Collection.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            BleachMod.LOGGER.info("Upgrade Arsenal has no Step.extra / Quests.settle (stock build): the handbook keeps its own quest tracker and rewards");
            return;
        }
        QuestPath path;
        try {
            QuestLine.bosses(); // before the path: Upgrade Arsenal drops the boss steps of bosses it does not know
            path = build();
        } catch (ReflectiveOperationException e) {
            BleachMod.LOGGER.error("Quest bridge: the handbook's path could not be built, the handbook keeps its own quest tracker and rewards", e);
            return;
        }
        QuestLine.hooks(); // the reward table learns who is on another of Upgrade Arsenal's paths
        Quests.register(path); // same id: replaces the mirror
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, QuestBridge::onLogin);
        NeoForge.EVENT_BUS.addListener(QuestBridge::onServerTick);
        PackQuests.activate(); // last: from here on the handbook does not pay, Upgrade Arsenal does
        BleachMod.LOGGER.info("Upgrade Arsenal quest bridge: its quest screen shows and pays the {} handbook quests", QuestBook.all().size());
    }

    // ------------------------------------------------------------------ the path

    static QuestPath build() throws ReflectiveOperationException {
        QuestPath path = ArsenalBridge.build();
        List<QuestPath.Chapter> others = new ArrayList<>();
        for (QuestPath.Chapter c : path.chapters) {
            if (!c.id.startsWith(HANDBOOK_CHAPTER)) {
                others.add(c);
            }
        }
        path.chapters.clear();
        for (int c = 1; c <= QuestBook.CHAPTERS; c++) {
            List<QuestBook.Quest> quests = QuestBook.chapter(c);
            if (quests.isEmpty()) {
                continue;
            }
            boolean line = quests.stream().anyMatch(QuestBook.Quest::main);
            QuestPath.Chapter chapter = (line ? path.chapter(HANDBOOK_CHAPTER + c) : path.side(HANDBOOK_CHAPTER + c))
                    .title(QuestBook.chapterKey(c));
            for (QuestBook.Quest q : quests) {
                QuestLine.step(chapter, q, extra);
            }
        }
        path.chapters.addAll(others);
        return path;
    }

    // ------------------------------------------------------------------ old saves, and keeping the two in line

    /** After Upgrade Arsenal's own login update (LOWEST), so the first thing the player sees is already settled. */
    private static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            reconcile(player);
        }
    }

    private static void onServerTick(ServerTickEvent.Post event) {
        if (event.getServer().getTickCount() % RECONCILE_INTERVAL != 0) {
            return;
        }
        for (ServerPlayer player : event.getServer().getPlayerList().getPlayers()) {
            reconcile(player);
        }
    }

    static void reconcile(ServerPlayer player) {
        List<QuestBook.Quest> paidBefore = PackQuests.reconcile(player, q -> Quests.claimed(player, STEP + q.id()));
        if (paidBefore.isEmpty()) {
            return;
        }
        List<String> ids = new ArrayList<>();
        for (QuestBook.Quest q : paidBefore) {
            if (Quests.step(STEP + q.id()) != null) {
                ids.add(STEP + q.id());
            }
        }
        if (ids.isEmpty()) {
            return;
        }
        try {
            settle.invoke(null, player, ids);
        } catch (ReflectiveOperationException e) {
            BleachMod.LOGGER.error("Quest bridge: could not settle {} handbook claims in Upgrade Arsenal", ids.size(), e);
        }
    }
}
