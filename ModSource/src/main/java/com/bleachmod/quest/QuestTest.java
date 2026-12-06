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
 * <p>Most checks drive this lane's half of the hand-over, {@link PackQuests}, exactly as the bridge does: its goals
 * read {@link PackQuests#progress}, its Claim calls {@link PackQuests#paid} once for each of its reward lines, and its
 * once-a-second pass calls {@link PackQuests#reconcile} with "does the pack count this quest as paid", so they hold with
 * or without Upgrade Arsenal. When Upgrade Arsenal is in the run (its jar in {@code run/mods}), {@code pack_line} also
 * checks the real line in its quest screen and claims through its own Claim ({@code compat.arsenal.QuestLine}, called
 * by reflection so this class loads without that mod). Upgrade Arsenal's own half (a step's extra reward is paid once;
 * settled steps are closed without paying) is also checked by its self-test, "quest hooks ...".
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
            "book_rules", QuestTest::bookRules,
            "path_rewards", QuestTest::pathRewards,
            "pack_path_rewards", QuestTest::packPathRewards,
            "boss_table", QuestTest::bossTable,
            "pack_line", QuestTest::packLine);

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

        // The pack's Claim: it gives the neutral items itself, then calls paid() for each of its lines (path items,
        // spirit XP, Kan); paid() gives the items of the player's path (here the Asauchi as written), XP and Kan once.
        SoulData before = Progression.get(player);
        helper.assertTrue(PackQuests.paid(player, quest), "the pack's Claim pays this mod's part");
        helper.assertFalse(PackQuests.paid(player, quest), "its second line pays nothing more");
        helper.assertFalse(PackQuests.paid(player, quest), "its third line pays nothing more");
        helper.assertTrue(data.isClaimed(quest.id()), "the pack's Claim is recorded in the handbook too");
        assertPackPaid(helper, player, quest, 1, "after the pack's Claim (the neutral items are the pack's to give)");
        SoulData after = Progression.get(player);
        helper.assertTrue(after.level() > before.level() || after.xp() > before.xp(), "the pack's Claim pays spirit XP");

        // The pass that keeps the two in line finds nothing to do: claimed here, paid there.
        helper.assertTrue(PackQuests.reconcile(player, q -> q == quest).isEmpty(), "nothing to settle after the pack's Claim");
        assertPackPaid(helper, player, quest, 1, "after the pass that follows the pack's Claim");
        helper.assertTrue(after.equals(Progression.get(player)), "the pass pays no spirit XP again");

        // Without Upgrade Arsenal later on, the handbook does not offer the reward again.
        PackQuests.set(false);
        helper.assertFalse(Quests.claim(player, quest), "a reward the pack paid cannot be claimed again in the handbook");
        assertPackPaid(helper, player, quest, 1, "after the refused handbook Claim");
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

    /** The quest that gives the shihakusho (and Soul Candy), and the one that gives a Tempering Stone (and Soul Candy). */
    private static final String GARB = "substitute";
    private static final String STONE = "ask_its_name";

    /**
     * The handbook pays each Bleach path its own gear and another mod's path plain gear and renown (QuestRewards); the
     * table never hands out more of an earned thing on any path, nor a Zanpakuto.
     */
    private static void pathRewards(GameTestHelper helper) {
        PackQuests.set(false);
        QuestBook.Quest garb = quest(helper, GARB);
        QuestBook.Quest stone = quest(helper, STONE);
        // Soul Reaper: as written.
        ServerPlayer reaper = onPath(helper, SoulData.PATH_SOUL_REAPER);
        claimDone(helper, reaper, garb);
        expect(helper, reaper, "Soul Reaper", Map.of("bleachmod:shihakusho_kosode", 1, "bleachmod:shihakusho_hakama", 1,
                "bleachmod:shihakusho_waraji", 1, "bleachmod:soul_candy", 3, "bleachmod:substitute_badge", 1));
        // Quincy: the Quincy Uniform; spirit XP for the Tempering Stone.
        ServerPlayer quincy = onPath(helper, SoulData.PATH_QUINCY);
        claimDone(helper, quincy, garb);
        expect(helper, quincy, "Quincy", Map.of("bleachmod:quincy_tunic", 1, "bleachmod:quincy_trousers", 1,
                "bleachmod:quincy_mantle", 1, "bleachmod:shihakusho_kosode", 0, "bleachmod:soul_candy", 3, "bleachmod:substitute_badge", 1));
        SoulData before = Progression.get(quincy);
        claimDone(helper, quincy, stone);
        expect(helper, quincy, "Quincy", Map.of("bleachmod:tempering_stone", 0, "bleachmod:spirit_thread", 2));
        helper.assertValueEqual(QuestRewards.xp(stone, SoulData.PATH_QUINCY), stone.xp() + com.bleachmod.combat.CombatStats.TEMPERING_STONE_XP,
                "a Quincy's spirit XP for the quest with a Tempering Stone");
        SoulData after = Progression.get(quincy);
        helper.assertTrue(after.level() > before.level() || after.xp() > before.xp(), "the Quincy is paid spirit XP");
        // Fullbringer: chain armour.
        ServerPlayer bringer = onPath(helper, SoulData.PATH_FULLBRINGER);
        claimDone(helper, bringer, garb);
        expect(helper, bringer, "Fullbringer", Map.of("minecraft:chainmail_chestplate", 1, "minecraft:chainmail_leggings", 1,
                "minecraft:chainmail_boots", 1, "bleachmod:shihakusho_hakama", 0, "bleachmod:soul_candy", 3));
        // Hollow: the Arrancar's clothes.
        ServerPlayer hollow = onPath(helper, SoulData.PATH_HOLLOW);
        claimDone(helper, hollow, garb);
        expect(helper, hollow, "Hollow", Map.of("bleachmod:arrancar_jacket", 1, "bleachmod:arrancar_hakama", 1,
                "bleachmod:healing_salve", 1, "bleachmod:shihakusho_waraji", 0, "bleachmod:soul_candy", 3));
        // Another mod's path (the bridge's hook, stood in for here): plain gear, no Soul Candy, renown instead of XP.
        ServerPlayer other = player(helper);
        int[] renown = {0};
        var wasOther = QuestRewards.otherPath;
        var wasRenown = QuestRewards.renown;
        try {
            QuestRewards.otherPath = p -> p == other;
            QuestRewards.renown = (p, n) -> renown[0] += p == other ? n : 0;
            helper.assertValueEqual(QuestRewards.pathOf(other), QuestRewards.OTHER_PATH, "the stand-in hook puts the player on another path");
            claimDone(helper, other, garb);
            expect(helper, other, "another path", Map.of("minecraft:chainmail_chestplate", 1, "minecraft:chainmail_leggings", 1,
                    "minecraft:chainmail_boots", 1, "minecraft:golden_carrot", 3, "bleachmod:soul_candy", 0, "bleachmod:substitute_badge", 1));
            helper.assertValueEqual(renown[0], (int) Math.round(garb.xp() / QuestRewards.xpPerRenown), "renown for the Substitute on another path");
            claimDone(helper, other, stone);
            expect(helper, other, "another path", Map.of("bleachmod:tempering_stone", 0, "bleachmod:spirit_thread", 2, "minecraft:golden_carrot", 7));
            helper.assertValueEqual(renown[0], (int) Math.round(garb.xp() / QuestRewards.xpPerRenown)
                    + (int) Math.round((stone.xp() + com.bleachmod.combat.CombatStats.TEMPERING_STONE_XP) / QuestRewards.xpPerRenown),
                    "renown for the Tempering Stone's worth too");
            helper.assertValueEqual(Kan.count(other), garb.kan() + stone.kan(), "Kan is the same on every path");
        } finally {
            QuestRewards.otherPath = wasOther;
            QuestRewards.renown = wasRenown;
        }
        // The table's own rules, on every path.
        int[] paths = {SoulData.PATH_NONE, SoulData.PATH_SOUL_REAPER, SoulData.PATH_QUINCY, SoulData.PATH_FULLBRINGER,
                SoulData.PATH_HOLLOW, QuestRewards.OTHER_PATH};
        for (var row : QuestRewards.swaps().entrySet()) {
            helper.assertFalse(EARNED.containsKey(row.getKey()) && !row.getKey().equals("bleachmod:asauchi"),
                    "a swap replaces " + row.getKey() + ", an earned thing other than the Asauchi");
            for (var swap : row.getValue().values()) {
                for (QuestBook.Reward r : swap.items()) {
                    Identifier id = Identifier.tryParse(r.item());
                    helper.assertTrue(id != null && BuiltInRegistries.ITEM.containsKey(id), "the swap item " + r.item() + " is registered");
                    helper.assertFalse(EARNED.containsKey(r.item()), "a swap hands out " + r.item() + ", an earned thing");
                    helper.assertFalse(new ItemStack(BuiltInRegistries.ITEM.getValue(id)).is(ModKeys.ZANPAKUTO), "a swap hands out a Zanpakuto");
                }
            }
        }
        for (int path : paths) {
            Map<String, Integer> earned = new HashMap<>();
            for (QuestBook.Quest q : QuestBook.all()) {
                helper.assertTrue(QuestRewards.items(q, path).size() <= QuestBook.MAX_REWARD_ITEMS, q.id() + " fits the screen's row on path " + path);
                for (QuestBook.Reward r : QuestRewards.items(q, path)) {
                    earned.merge(r.item(), r.count(), Integer::sum);
                }
            }
            for (Map.Entry<String, Integer> e : EARNED.entrySet()) {
                helper.assertTrue(earned.getOrDefault(e.getKey(), 0) <= e.getValue(), "path " + path + " is handed no more " + e.getKey() + " than the design allows");
            }
        }
    }

    /** In the pack's screen a Quincy's Claim gives the Quincy's gear through paid(), and the shihakusho never. */
    private static void packPathRewards(GameTestHelper helper) {
        PackQuests.set(true);
        QuestBook.Quest garb = quest(helper, GARB);
        ServerPlayer quincy = onPath(helper, SoulData.PATH_QUINCY);
        QuestData.get(quincy).completed.add(garb.id());
        helper.assertTrue(PackQuests.paid(quincy, garb), "the pack's Claim pays this mod's part");
        helper.assertFalse(PackQuests.paid(quincy, garb), "once");
        // The pack's own Claim gives the items that are the same on every path (the badge); paid() the path's, and Soul
        // Candy is one of those (another mod's path gets Golden Carrots), so a Quincy gets it from paid().
        expect(helper, quincy, "Quincy in the pack's screen", Map.of("bleachmod:quincy_tunic", 1, "bleachmod:quincy_trousers", 1,
                "bleachmod:quincy_mantle", 1, "bleachmod:shihakusho_kosode", 0, "bleachmod:substitute_badge", 0, "bleachmod:soul_candy", 3));
        helper.assertValueEqual(Kan.count(quincy), garb.kan(), "Kan once");
        helper.assertTrue(QuestRewards.neutral(garb).stream().noneMatch(r -> QuestRewards.swapped(r.item())), "the neutral list has no path item");
    }

    /** Every boss of the line is a real entity, fought in a quest that counts it, and every boss of the mod has a step. */
    private static void bossTable(GameTestHelper helper) {
        java.util.Set<String> covered = new java.util.HashSet<>();
        for (BossLine.Boss b : BossLine.all()) {
            QuestBook.Quest q = quest(helper, b.quest());
            helper.assertTrue(BossLine.of(q.id()) == b, b.id() + ": one boss per quest");
            for (String type : b.types()) {
                Identifier id = Identifier.tryParse(type);
                helper.assertTrue(id != null && BuiltInRegistries.ENTITY_TYPE.containsKey(id), b.id() + ": " + type + " is an entity type");
                String kind = id.getPath();
                com.bleachmod.entity.HollowKind hollow = com.bleachmod.entity.HollowKind.byId(kind);
                com.bleachmod.entity.NpcKind npc = com.bleachmod.entity.NpcKind.byId(kind);
                helper.assertTrue(hollow != null || npc != null, b.id() + ": " + kind + " is a Hollow or an NPC of this mod");
                BossLine.Fight fight = hollow != null ? BossLine.Fight.TRIAL
                        : npc.role == com.bleachmod.entity.NpcKind.Role.CAPTAIN ? BossLine.Fight.DUEL : BossLine.Fight.LAS_NOCHES;
                helper.assertTrue(b.fight() == fight, b.id() + ": " + kind + " is fought as " + fight);
                // The quest counts this kind: its own kill, or a kill of its Hollow class.
                boolean counts = false;
                for (QuestBook.Objective o : q.objectives()) {
                    counts |= o.type() == QuestEvent.KILL_HOLLOW && o.target().equals(kind);
                    counts |= o.type() == QuestEvent.KILL_TIER && hollow != null && o.target().equals(Integer.toString(hollow.tier));
                }
                helper.assertTrue(counts, b.id() + ": quest " + q.id() + " counts a kill of " + kind);
                covered.add(kind);
            }
            if (b.fight() == BossLine.Fight.DUEL) {
                helper.assertValueEqual(q.role(), SoulData.PATH_SOUL_REAPER, b.id() + ": only a Soul Reaper can duel a captain");
            }
        }
        for (com.bleachmod.entity.NpcKind k : com.bleachmod.entity.NpcKind.values()) {
            helper.assertFalse(k.isBoss() && !covered.contains(k.id), "the boss " + k.id + " has a boss step");
        }
        for (com.bleachmod.entity.HollowKind k : com.bleachmod.entity.HollowKind.values()) {
            boolean boss = k.tier >= 2 || k == com.bleachmod.entity.HollowKind.GRAND_FISHER;
            helper.assertFalse(boss && !covered.contains(k.id), "the Hollow " + k.id + " (Menos Grande and up, or named) has a boss step");
        }
    }

    /**
     * The real line in Upgrade Arsenal's quest screen, when that mod is in the run: every quest is a step there, every boss
     * a boss step, and a claim in either screen pays once, fitted to the path (compat.arsenal.QuestLine).
     */
    @SuppressWarnings("unchecked")
    private static void packLine(GameTestHelper helper) {
        if (!net.neoforged.fml.ModList.get().isLoaded(PackQuests.MOD)) {
            BleachMod.LOGGER.info("pack_line: Upgrade Arsenal is not in this run, nothing to check");
            return;
        }
        helper.assertTrue(PackQuests.active(), "Upgrade Arsenal is here, so its quest screen pays the quest line");
        try {
            Class<?> line = Class.forName("com.bleachmod.compat.arsenal.QuestLine");
            List<String> bad = (List<String>) line.getMethod("check").invoke(null);
            helper.assertTrue(bad.isEmpty(), "the line in the pack's screen: " + bad);
            var claim = line.getMethod("claim", ServerPlayer.class, String.class);
            var claimed = line.getMethod("claimed", ServerPlayer.class, String.class);
            var reconcile = line.getMethod("reconcile", ServerPlayer.class);
            var ownPath = line.getMethod("ownPath", ServerPlayer.class, String.class);
            var renown = line.getMethod("renown", ServerPlayer.class);
            QuestBook.Quest quest = quest(helper, FIRST);

            // Claimed in the pack's screen: neutral items from its Claim, the path's from ours, Kan once; never again in either.
            ServerPlayer player = awakened(helper);
            Quests.trigger(player, QuestEvent.KILL_HOLLOW, "bleachmod:gillian", 1);
            helper.assertTrue(claim.invoke(null, player, FIRST) == null, "the pack's Claim pays a finished quest");
            expect(helper, player, "after the pack's Claim", Map.of("bleachmod:onigiri", 4, "bleachmod:asauchi", 1));
            helper.assertValueEqual(Kan.count(player), quest.kan(), "Kan after the pack's Claim");
            helper.assertTrue(QuestData.get(player).isClaimed(quest.id()), "the pack's Claim is recorded in the handbook");
            helper.assertTrue(claim.invoke(null, player, FIRST) != null, "a second Claim in the pack's screen is refused");
            PackQuests.set(false);
            helper.assertFalse(Quests.claim(player, quest), "nor can the handbook pay it again");
            PackQuests.set(true);
            expect(helper, player, "after both refusals", Map.of("bleachmod:onigiri", 4, "bleachmod:asauchi", 1));
            helper.assertValueEqual(Kan.count(player), quest.kan(), "Kan after both refusals");

            // A Quincy claiming there gets the Quincy's weapon in place of the Asauchi.
            ServerPlayer quincy = onPath(helper, SoulData.PATH_QUINCY);
            Quests.trigger(quincy, QuestEvent.KILL_HOLLOW, "bleachmod:gillian", 1);
            helper.assertTrue(claim.invoke(null, quincy, FIRST) == null, "the pack's Claim pays the Quincy");
            expect(helper, quincy, "a Quincy's Claim", Map.of("bleachmod:onigiri", 4, "bleachmod:asauchi", 0, "bleachmod:spirit_arrow_quiver", 1));

            // A Cursed Energy user (Upgrade Arsenal's own path): an iron sword, and renown instead of spirit XP.
            ServerPlayer sorcerer = player(helper);
            ownPath.invoke(null, sorcerer, "energy");
            helper.assertValueEqual(QuestRewards.pathOf(sorcerer), QuestRewards.OTHER_PATH, "Cursed Energy is another path");
            Quests.trigger(sorcerer, QuestEvent.KILL_HOLLOW, "bleachmod:gillian", 1);
            int was = (int) renown.invoke(null, sorcerer);
            helper.assertTrue(claim.invoke(null, sorcerer, FIRST) == null, "the pack's Claim pays the sorcerer");
            expect(helper, sorcerer, "a sorcerer's Claim", Map.of("bleachmod:onigiri", 4, "bleachmod:asauchi", 0, "minecraft:iron_sword", 1));
            helper.assertValueEqual((int) renown.invoke(null, sorcerer) - was, QuestRewards.renown(quest, QuestRewards.OTHER_PATH), "the sorcerer's renown");
            helper.assertValueEqual(Kan.count(sorcerer), quest.kan(), "the sorcerer's Kan");

            // Claimed in the handbook first: the pack's screen is told, and refuses to pay it again.
            ServerPlayer early = awakened(helper);
            Quests.trigger(early, QuestEvent.KILL_HOLLOW, "bleachmod:gillian", 1);
            PackQuests.set(false);
            helper.assertTrue(Quests.claim(early, quest), "the handbook pays a finished quest");
            PackQuests.set(true);
            reconcile.invoke(null, early);
            helper.assertTrue((boolean) claimed.invoke(null, early, FIRST), "the pack's screen counts the handbook's claim");
            helper.assertTrue(claim.invoke(null, early, FIRST) != null, "and refuses to pay it again");
            expect(helper, early, "after the handbook's claim and the refused pack Claim", Map.of("bleachmod:onigiri", 4, "bleachmod:asauchi", 1));
            helper.assertValueEqual(Kan.count(early), quest.kan(), "Kan once");
        } catch (ReflectiveOperationException e) {
            throw helper.assertionException(Component.literal("pack_line: " + e + (e.getCause() != null ? " / " + e.getCause() : "")));
        }
    }

    // ---------------------------------------------------------------- helpers

    /** An awakened player on this Bleach path. */
    private static ServerPlayer onPath(GameTestHelper helper, int path) {
        ServerPlayer player = awakened(helper);
        if (path != SoulData.PATH_NONE && !Progression.choosePath(player, path)) {
            Progression.changePath(player, path);
        }
        helper.assertValueEqual(Progression.path(player), path, "the test player's path");
        return player;
    }

    /** Marks the quest done and claims it in the handbook. */
    private static void claimDone(GameTestHelper helper, ServerPlayer player, QuestBook.Quest quest) {
        QuestData.get(player).completed.add(quest.id());
        helper.assertTrue(Quests.claim(player, quest), "the handbook pays " + quest.id());
    }

    /** The player holds exactly these numbers of these items. */
    private static void expect(GameTestHelper helper, ServerPlayer player, String who, Map<String, Integer> items) {
        for (Map.Entry<String, Integer> e : items.entrySet()) {
            helper.assertValueEqual(count(player, e.getKey()), e.getValue(), e.getKey() + " for " + who);
        }
    }

    /** After a claim in the pack's screen paid through {@link PackQuests#paid} only: the path's items {@code times}, no neutral item, Kan {@code times}. */
    private static void assertPackPaid(GameTestHelper helper, ServerPlayer player, QuestBook.Quest quest, int times, String when) {
        for (QuestBook.Reward reward : QuestRewards.neutral(quest)) {
            helper.assertValueEqual(count(player, reward.item()), 0, reward.item() + " " + when);
        }
        for (QuestBook.Reward reward : QuestRewards.pathItems(quest, QuestRewards.pathOf(player))) {
            helper.assertValueEqual(count(player, reward.item()), reward.count() * times, reward.item() + " " + when);
        }
        helper.assertValueEqual(Kan.count(player), quest.kan() * times, "Kan " + when);
    }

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
