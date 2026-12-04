package com.bleachmod.quest;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.entity.Kan;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.mojang.authlib.GameProfile;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.channel.embedded.EmbeddedChannel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.TestData;
import net.minecraft.gametest.framework.TestEnvironmentDefinition;
import net.minecraft.network.Connection;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of the quest rewards and of the hand-over to the pack's quest screen, run by {@code gradlew
 * runGameTestServer}: test type {@code bleachmod:quest}, {@code "check": "<name>"} in
 * {@code data/bleachmod/test_instance/quest/<name>.json}, one file per entry of {@link #CHECKS}. Each check makes its own
 * detached server player, as {@code progression.AwakenTest} does.
 *
 * <p>Upgrade Arsenal is not in the test run, and {@code compat.arsenal.QuestBridge} cannot be loaded without it. The
 * checks therefore drive this lane's half of the hand-over, {@link PackQuests}, exactly as the bridge does: its goals
 * read {@link PackQuests#progress}, its Claim calls {@link PackQuests#paid} once for each of its two reward lines, and
 * its once-a-second pass calls {@link PackQuests#reconcile} with "does the pack count this quest as paid". Upgrade
 * Arsenal's own half (a step's extra reward is paid once; settled steps are closed without paying) is checked by its
 * self-test, "quest hooks ...".
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class QuestTest extends GameTestInstance {
    public static final MapCodec<QuestTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(QuestTest::data)).apply(i, QuestTest::new));

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.of(
            "standalone_claim_pays_once", QuestTest::standaloneClaimPaysOnce,
            "progress_reaches_pack", QuestTest::progressReachesPack,
            "pack_claim_pays_once", QuestTest::packClaimPaysOnce,
            "old_claims_carried_over", QuestTest::oldClaimsCarriedOver,
            "book_rules", QuestTest::bookRules);

    /** The first quest of the book: one Hollow kill, open from the start. */
    private static final String FIRST = "something_in_the_dark";
    /** A quest that counts (tier 1 Hollow kills) and opens after {@link #OPENS_COUNTED}. */
    private static final String COUNTED = "hollow_hunter";
    private static final String OPENS_COUNTED = "substitute";
    private static final String TIER_ONE = "1";

    /**
     * Discipline 10: what quests may hand out of the things that are earned, in all (Design/Quests.md, "Rewards"). Raising
     * the rewards must never raise these; nothing in the Zanpakuto tag is ever a reward.
     */
    private static final Map<String, Integer> EARNED = Map.of(
            "bleachmod:asauchi", 1,
            "bleachmod:hell_butterfly", 1,
            "bleachmod:garganta_shard", 5,
            "bleachmod:hollow_mask", 0,
            "bleachmod:hollow_mask_shard", 6,
            "bleachmod:hollow_fragment", 12,
            "bleachmod:menos_shard", 4,
            "bleachmod:vasto_core", 5);

    private final String check;

    private QuestTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<QuestTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.quest");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.quest", check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) {
            throw helper.assertionException(Component.literal("Unknown quest check: " + check));
        }
        boolean was = PackQuests.active();
        try {
            body.accept(helper);
        } finally {
            PackQuests.set(was);
        }
        helper.succeed();
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("quest"), () -> CODEC);
    }

    // ---------------------------------------------------------------- the checks

    /** Without the pack's screen the handbook pays a finished quest itself: items, Kan and spirit XP, once. */
    private static void standaloneClaimPaysOnce(GameTestHelper helper) {
        PackQuests.set(false);
        ServerPlayer player = awakened(helper);
        QuestBook.Quest quest = quest(helper, FIRST);
        QuestData data = QuestData.get(player);

        helper.assertFalse(Quests.claim(player, quest), "an unfinished quest is not paid");
        assertPaid(helper, player, quest, 0, 0, "before the quest is done");

        Quests.trigger(player, QuestEvent.KILL_HOLLOW, "bleachmod:gillian", 1);
        helper.assertTrue(data.isCompleted(quest.id()), "one Hollow kill completes the first quest");
        helper.assertFalse(data.isClaimed(quest.id()), "completing a quest does not claim it");
        assertPaid(helper, player, quest, 0, 0, "before the claim");

        SoulData before = Progression.get(player);
        helper.assertTrue(Quests.claim(player, quest), "the handbook pays a finished quest");
        helper.assertTrue(data.isClaimed(quest.id()), "the claim is recorded");
        assertPaid(helper, player, quest, 1, 1, "after the claim");
        SoulData after = Progression.get(player);
        helper.assertTrue(after.level() > before.level() || after.xp() > before.xp(), "the claim pays spirit XP");

        helper.assertFalse(Quests.claim(player, quest), "a second claim is refused");
        assertPaid(helper, player, quest, 1, 1, "after the refused second claim");
        helper.assertTrue(after.equals(Progression.get(player)), "the refused second claim pays no spirit XP");
    }

    /** With the pack's screen active the handbook still counts; what the pack's goals read follows Quests.trigger. */
    private static void progressReachesPack(GameTestHelper helper) {
        PackQuests.set(true);
        QuestBook.Quest quest = quest(helper, COUNTED);
        int need = quest.objectives().getFirst().count();
        helper.assertTrue(need > 3, "the counted quest asks for more than three kills");

        // Not open yet: nothing counts, here or there.
        ServerPlayer locked = player(helper);
        Quests.trigger(locked, QuestEvent.KILL_TIER, TIER_ONE, 3);
        helper.assertValueEqual(PackQuests.progress(locked, quest, 0), 0, "progress of a quest that is not open yet");

        ServerPlayer player = player(helper);
        QuestData data = QuestData.get(player);
        data.completed.add(OPENS_COUNTED);
        helper.assertValueEqual(PackQuests.progress(player, quest, 0), 0, "progress before any kill");
        Quests.trigger(player, QuestEvent.KILL_TIER, TIER_ONE, 3);
        helper.assertValueEqual(PackQuests.progress(player, quest, 0), 3, "progress the pack reads after three kills");
        helper.assertValueEqual(PackQuests.progress(player, quest, 0), data.progress(quest.id(), 0), "the pack reads the handbook's own count");
        helper.assertFalse(data.isCompleted(quest.id()), "three kills do not complete it");

        Quests.trigger(player, QuestEvent.KILL_TIER, TIER_ONE, need * 2);
        helper.assertTrue(data.isCompleted(quest.id()), "enough kills complete it");
        helper.assertValueEqual(PackQuests.progress(player, quest, 0), need, "progress the pack reads once complete (never past the goal)");
        helper.assertFalse(data.isClaimed(quest.id()), "completing a quest claims nothing while the pack's screen pays");
        assertPaid(helper, player, quest, 0, 0, "after completing it");
    }

    /**
     * With the pack's screen active the handbook's own Claim is refused, the pack's Claim pays this mod's part (Kan and
     * spirit XP) once however often it is called, and nothing is handed over a second time afterwards.
     */
    private static void packClaimPaysOnce(GameTestHelper helper) {
        PackQuests.set(true);
        ServerPlayer player = awakened(helper);
        QuestBook.Quest quest = quest(helper, FIRST);
        QuestData data = QuestData.get(player);
        Quests.trigger(player, QuestEvent.KILL_HOLLOW, "bleachmod:gillian", 1);
        helper.assertTrue(data.isCompleted(quest.id()), "one Hollow kill completes the first quest");

        helper.assertFalse(Quests.claim(player, quest), "the handbook's own Claim is refused while the pack's screen pays");
        helper.assertFalse(data.isClaimed(quest.id()), "the refused Claim records nothing");
        assertPaid(helper, player, quest, 0, 0, "after the refused handbook Claim");

        // The pack's Claim: it gives the items itself, then calls paid() for each of its two lines (spirit XP, Kan).
        SoulData before = Progression.get(player);
        helper.assertTrue(PackQuests.paid(player, quest), "the pack's Claim pays this mod's part");
        helper.assertFalse(PackQuests.paid(player, quest), "its second line pays nothing more");
        helper.assertTrue(data.isClaimed(quest.id()), "the pack's Claim is recorded in the handbook too");
        assertPaid(helper, player, quest, 0, 1, "after the pack's Claim (the items are the pack's to give)");
        SoulData after = Progression.get(player);
        helper.assertTrue(after.level() > before.level() || after.xp() > before.xp(), "the pack's Claim pays spirit XP");

        // The pass that keeps the two in line finds nothing to do: claimed here, paid there.
        helper.assertTrue(PackQuests.reconcile(player, q -> q == quest).isEmpty(), "nothing to settle after the pack's Claim");
        assertPaid(helper, player, quest, 0, 1, "after the pass that follows the pack's Claim");
        helper.assertTrue(after.equals(Progression.get(player)), "the pass pays no spirit XP again");

        // Without Upgrade Arsenal later on, the handbook does not offer the reward again.
        PackQuests.set(false);
        helper.assertFalse(Quests.claim(player, quest), "a reward the pack paid cannot be claimed again in the handbook");
        assertPaid(helper, player, quest, 0, 1, "after the refused handbook Claim");
    }

    /** A save from before the pack's screen took over: no reward twice, no reward lost. */
    private static void oldClaimsCarriedOver(GameTestHelper helper) {
        QuestBook.Quest quest = quest(helper, FIRST);

        // Claimed in the handbook before: the pack is told to close it, and nothing is paid.
        PackQuests.set(false);
        ServerPlayer claimed = awakened(helper);
        Quests.trigger(claimed, QuestEvent.KILL_HOLLOW, "bleachmod:gillian", 1);
        helper.assertTrue(Quests.claim(claimed, quest), "the handbook pays a finished quest");
        PackQuests.set(true);
        SoulData soul = Progression.get(claimed);
        List<QuestBook.Quest> settle = PackQuests.reconcile(claimed, q -> false);
        helper.assertTrue(settle.size() == 1 && settle.getFirst() == quest, "exactly the quest claimed before is settled in the pack");
        assertPaid(helper, claimed, quest, 1, 1, "after carrying an old claim over");
        helper.assertTrue(soul.equals(Progression.get(claimed)), "carrying an old claim over pays no spirit XP");
        helper.assertTrue(PackQuests.reconcile(claimed, q -> q == quest).isEmpty(), "once settled there is nothing left to do");

        // Finished but never claimed, and the pack already counts it closed (the earlier bridge closed every finished
        // quest by itself): the whole reward is handed over, once.
        ServerPlayer unclaimed = awakened(helper);
        QuestData data = QuestData.get(unclaimed);
        Quests.trigger(unclaimed, QuestEvent.KILL_HOLLOW, "bleachmod:gillian", 1);
        helper.assertTrue(data.isCompleted(quest.id()) && !data.isClaimed(quest.id()), "finished and not claimed");
        soul = Progression.get(unclaimed);
        helper.assertTrue(PackQuests.reconcile(unclaimed, q -> q == quest).isEmpty(), "nothing to settle: the pack has it closed already");
        helper.assertTrue(data.isClaimed(quest.id()), "the handed-over reward is recorded as claimed");
        assertPaid(helper, unclaimed, quest, 1, 1, "after the hand-over");
        SoulData after = Progression.get(unclaimed);
        helper.assertTrue(after.level() > soul.level() || after.xp() > soul.xp(), "the hand-over pays spirit XP");
        helper.assertTrue(PackQuests.reconcile(unclaimed, q -> q == quest).isEmpty(), "nothing to settle the second time");
        assertPaid(helper, unclaimed, quest, 1, 1, "after the second pass");
        helper.assertTrue(after.equals(Progression.get(unclaimed)), "the second pass pays no spirit XP");

        // Closed in the pack but not finished here (an operator advanced it): nothing is paid for work not done.
        ServerPlayer unfinished = awakened(helper);
        helper.assertTrue(PackQuests.reconcile(unfinished, q -> q == quest).isEmpty(), "nothing to settle for an unfinished quest");
        helper.assertFalse(QuestData.get(unfinished).isClaimed(quest.id()), "an unfinished quest is not claimed");
        assertPaid(helper, unfinished, quest, 0, 0, "for an unfinished quest");
    }

    /** The reward table keeps its own rules: every quest pays, chapters end once, the main line is one chain, discipline 10. */
    private static void bookRules(GameTestHelper helper) {
        Map<String, Integer> earned = new HashMap<>();
        int[] finales = new int[QuestBook.CHAPTERS + 1];
        QuestBook.Quest lastMain = null;
        for (QuestBook.Quest q : QuestBook.all()) {
            helper.assertTrue(q.kan() > 0 && q.xp() > 0, q.id() + " pays Kan and spirit XP");
            helper.assertTrue(q.items().size() <= QuestBook.MAX_REWARD_ITEMS, q.id() + " gives no more kinds of item than the pack's screen shows");
            if (q.finale()) {
                finales[q.chapter()]++;
            }
            if (q.main()) {
                if (lastMain != null) {
                    helper.assertTrue(q.requires().contains(lastMain.id()), q.id() + " needs the main-line quest before it");
                    helper.assertTrue(q.chapter() >= lastMain.chapter(), q.id() + " is not in an earlier chapter than the main-line quest before it");
                }
                for (String need : q.requires()) {
                    helper.assertTrue(QuestBook.get(need).main(), q.id() + " needs only main-line quests");
                }
                helper.assertValueEqual(q.role(), QuestBook.EVERY_ROLE, q.id() + " is on the main line, so it is every path's");
                lastMain = q;
            }
            for (QuestBook.Reward reward : q.items()) {
                Identifier id = Identifier.tryParse(reward.item());
                helper.assertTrue(id != null && BuiltInRegistries.ITEM.containsKey(id), q.id() + ": the reward " + reward.item() + " is a registered item");
                helper.assertTrue(reward.count() > 0, q.id() + ": the reward " + reward.item() + " has a count");
                // The nameless Asauchi sits in the Zanpakuto tag too; the design hands out exactly one (EARNED holds the count).
                boolean asauchi = id.getPath().equals("asauchi");
                helper.assertFalse(!asauchi && new ItemStack(BuiltInRegistries.ITEM.getValue(id)).is(ModKeys.ZANPAKUTO), q.id() + " does not hand out a Zanpakuto");
                earned.merge(reward.item(), reward.count(), Integer::sum);
            }
        }
        for (int c = 1; c <= QuestBook.CHAPTERS; c++) {
            helper.assertValueEqual(finales[c], 1, "quests that end chapter " + c);
        }
        for (Map.Entry<String, Integer> e : EARNED.entrySet()) {
            helper.assertValueEqual(earned.getOrDefault(e.getKey(), 0), e.getValue(), "all the " + e.getKey() + " the quests hand out");
        }
        QuestBook.Quest end = QuestBook.get("bankai"); // the main line is every path's: it ends where they part
        helper.assertTrue(end != null && end == lastMain && end.finale(), "the main line ends on a chapter's last quest");
    }

    // ---------------------------------------------------------------- helpers

    private static QuestBook.Quest quest(GameTestHelper helper, String id) {
        QuestBook.Quest quest = QuestBook.get(id);
        if (quest == null) {
            throw helper.assertionException(Component.literal("The quest book has no quest " + id));
        }
        return quest;
    }

    /** The player holds {@code items} times the quest's item rewards and {@code bonus} times its Kan. */
    private static void assertPaid(GameTestHelper helper, ServerPlayer player, QuestBook.Quest quest, int items, int bonus, String when) {
        for (QuestBook.Reward reward : quest.items()) {
            helper.assertValueEqual(count(player, reward.item()), reward.count() * items, reward.item() + " " + when);
        }
        helper.assertValueEqual(Kan.count(player), quest.kan() * bonus, "Kan " + when);
    }

    private static int count(ServerPlayer player, String itemId) {
        int n = 0;
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            ItemStack stack = player.getInventory().getItem(i);
            if (!stack.isEmpty() && BuiltInRegistries.ITEM.getKey(stack.getItem()).toString().equals(itemId)) {
                n += stack.getCount();
            }
        }
        return n;
    }

    /** A player the card has awakened, so that spirit XP is paid. */
    private static ServerPlayer awakened(GameTestHelper helper) {
        ServerPlayer player = player(helper);
        helper.assertTrue(Progression.awaken(player), "awaken() wakes an un-awakened player");
        return player;
    }

    /** A detached server player, as {@code progression.AwakenTest} makes one: the connection only swallows what is sent. */
    private static ServerPlayer player(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        MinecraftServer server = level.getServer();
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "bleach-test"), false);
        ServerPlayer player = new ServerPlayer(server, level, cookie.gameProfile(), cookie.clientInformation()) {
            @Override
            public GameType gameMode() {
                return GameType.SURVIVAL;
            }
        };
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        new ServerGamePacketListenerImpl(server, connection, player, cookie); // sets player.connection
        player.setPos(Vec3.atBottomCenterOf(helper.absolutePos(BlockPos.ZERO)));
        return player;
    }
}
