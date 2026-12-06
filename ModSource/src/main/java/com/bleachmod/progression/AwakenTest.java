package com.bleachmod.progression;

import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatComponents;
import com.bleachmod.combat.CombatItems;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.skill.SkillTree;
import com.bleachmod.skill.SkillTree.Node;
import com.bleachmod.skill.Skills;
import com.google.gson.JsonObject;
import com.mojang.authlib.GameProfile;
import com.mojang.serialization.Codec;
import com.mojang.serialization.JsonOps;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import io.netty.channel.embedded.EmbeddedChannel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.TestData;
import net.minecraft.gametest.framework.TestEnvironmentDefinition;
import net.minecraft.network.Connection;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of the awakening rules, run by {@code gradlew runGameTestServer}: the test type
 * {@code bleachmod:progression} ({@code "check": "<name>"} in
 * {@code data/bleachmod/test_instance/progression/<name>.json}, one file per entry of {@link #CHECKS}).
 *
 * <p>Each check makes its own player: a {@link ServerPlayer} with a connection that leads nowhere, never added to the
 * level or the player list, so no login or logout handler of any mod sees it. Every rule under test takes a
 * {@link ServerPlayer} and decides on the server, which is all these players are for.
 *
 * <p>The Reiatsu card of the pack's Awaken screen is {@code compat.arsenal.PathBridge.chosen}; that class loads
 * Upgrade Arsenal and cannot be touched without it, so the checks call what the card calls,
 * {@link Progression#awaken}.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class AwakenTest extends GameTestInstance {
    public static final MapCodec<AwakenTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(AwakenTest::data)).apply(i, AwakenTest::new));

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.of(
            "card_awakens", AwakenTest::cardAwakens,
            "undecided_takes_discipline", AwakenTest::undecidedTakesDiscipline,
            "legacy_save_is_soul_reaper", AwakenTest::legacySaveIsSoulReaper,
            "forsake_clears_undecided", AwakenTest::forsakeClearsUndecided,
            "unawakened_purchase_refused", AwakenTest::unawakenedPurchaseRefused,
            "bonus_skill_points", AwakenTest::bonusSkillPoints);

    /** Spirit XP given to a test player so that level and XP are not zero when they are compared. */
    private static final int SOME_XP = 500;
    /** More Hollow Fragments than a memento asks for. */
    private static final int FRAGMENTS = 16;

    private final String check;

    private AwakenTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<AwakenTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.progression");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.progression", check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) {
            throw helper.assertionException(Component.literal("Unknown progression check: " + check));
        }
        body.accept(helper);
        helper.succeed();
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("progression"), () -> CODEC);
    }

    // ---------------------------------------------------------------- the checks

    /** The card's callback awakens an un-awakened player, with no discipline and nothing a discipline gives. */
    private static void cardAwakens(GameTestHelper helper) {
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        helper.assertFalse(Progression.get(player).isAwakened(), "a new player starts un-awakened");
        helper.assertTrue(Progression.awaken(player), "awaken() wakes an un-awakened player");

        SoulData data = Progression.get(player);
        helper.assertTrue(data.isAwakened(), "awakened after the card");
        helper.assertTrue(data.isUndecided(), "undecided after the card");
        helper.assertFalse(data.isSoulReaper() || data.isQuincy() || data.isFullbringer() || data.isHollow(), "no discipline after the card");
        helper.assertValueEqual(Progression.effectivePath(data), SoulData.PATH_NONE, "effective path");
        helper.assertValueEqual(data.stage(), Stage.SOUL_REAPER, "stage");
        float max = Progression.maxReiatsu(player);
        helper.assertTrue(max > 0f, "an awakened player has a Reiatsu pool");
        helper.assertValueEqual(data.reiatsu(), max, "Reiatsu after the card (a full pool)");
        helper.assertTrue(Skills.pointsEarned(player) >= SkillTree.AWAKEN_POINTS, "awakening earns the first skill point");

        // Nothing a discipline gives: no rank, no stage above 1, the path branches of the tree stay shut.
        helper.assertFalse(Progression.canHoldRank(data), "undecided holds no rank");
        helper.assertFalse(Progression.setRank(player, 3), "undecided cannot be given a rank");
        helper.assertValueEqual(Progression.maxStage(data), Stage.SOUL_REAPER, "highest stage while undecided");
        for (int stage = Stage.SHIKAI; stage <= Stage.VISORED; stage++) {
            helper.assertFalse(Progression.canReach(data.withStage(stage - 1).withLevel(Progression.MAX_LEVEL)
                    .withFlag(SoulData.FLAG_JINZEN | SoulData.FLAG_VASTO_SLAIN | SoulData.FLAG_INNER_HOLLOW), stage),
                    "undecided cannot reach stage " + stage);
        }
        helper.assertValueEqual(Skills.lock(player, pathNode(helper, SoulData.PATH_SOUL_REAPER)), Skills.Lock.WRONG_PATH, "Hollowfication node lock");
        helper.assertValueEqual(Skills.lock(player, pathNode(helper, SoulData.PATH_QUINCY)), Skills.Lock.WRONG_PATH, "Quincy node lock");
        helper.assertValueEqual(Skills.lock(player, pathNode(helper, SoulData.PATH_FULLBRINGER)), Skills.Lock.WRONG_PATH, "Fullbring node lock");
        helper.assertValueEqual(Skills.lock(player, sharedRoot(helper)), Skills.Lock.NONE, "shared root node lock");

        // What being awakened gives: spirit XP and levels, and still no stage from them.
        Progression.awardXp(player, SOME_XP);
        data = Progression.get(player);
        helper.assertTrue(data.level() >= 1, "an undecided player earns spirit levels");
        helper.assertValueEqual(data.stage(), Stage.SOUL_REAPER, "stage after levelling");
        helper.assertTrue(data.isUndecided(), "still undecided after levelling");

        helper.assertFalse(Progression.awaken(player), "awaken() does nothing to an awakened player");

        // Spirit sense is not part of the card: Hollows notice an undecided player by latent Reiatsu, as a Human.
        helper.assertFalse(data.hasDiscipline(), "an undecided player has no discipline");
        helper.assertFalse(SpiritPressure.noticeable(player), "the card alone does not make Hollows notice the player");
        SpiritPressure.addLatent(player, SpiritPressure.NOTICEABLE_RATING - 1);
        helper.assertFalse(SpiritPressure.noticeable(player), "an undecided player below latent Reiatsu 5 is not noticed");
        SpiritPressure.addLatent(player, 1);
        helper.assertTrue(SpiritPressure.noticeable(player), "an undecided player at latent Reiatsu 5 is noticed, as a Human is");
    }

    /** An undecided player takes each discipline through its item: no refusal, level and XP kept, no longer undecided. */
    private static void undecidedTakesDiscipline(GameTestHelper helper) {
        // Soul Reaper: an unbound Asauchi binds and decides.
        ServerPlayer reaper = undecided(helper);
        SoulData before = Progression.get(reaper);
        ItemStack asauchi = hold(reaper, CombatItems.ASAUCHI.get());
        asauchi.use(helper.getLevel(), reaper, InteractionHand.MAIN_HAND);
        SoulData data = Progression.get(reaper);
        helper.assertTrue(data.isSoulReaper(), "an undecided player who binds an Asauchi is a Soul Reaper");
        helper.assertValueEqual(data.path(), SoulData.PATH_SOUL_REAPER, "stored path after the Asauchi");
        helper.assertTrue(reaper.getUUID().equals(reaper.getMainHandItem().get(CombatComponents.OWNER.get())), "the Asauchi is bound to the player");
        decided(helper, reaper, before, data);

        // Quincy: the Cross.
        ServerPlayer quincy = undecided(helper);
        before = Progression.get(quincy);
        hold(quincy, CombatItems.QUINCY_CROSS.get()).use(helper.getLevel(), quincy, InteractionHand.MAIN_HAND);
        data = Progression.get(quincy);
        helper.assertTrue(data.isQuincy(), "an undecided player who uses a Quincy Cross is a Quincy");
        decided(helper, quincy, before, data);

        // Fullbringer: a memento (held first: it takes the selected slot) and its Hollow Fragments.
        ServerPlayer bringer = undecided(helper);
        before = Progression.get(bringer);
        ItemStack memento = hold(bringer, CombatItems.MEMENTO.get());
        helper.assertTrue(bringer.getInventory().add(new ItemStack(CombatItems.HOLLOW_FRAGMENT.get(), FRAGMENTS)), "fragments fit in the inventory");
        memento.use(helper.getLevel(), bringer, InteractionHand.MAIN_HAND);
        data = Progression.get(bringer);
        helper.assertTrue(data.isFullbringer(), "an undecided player who uses a memento is a Fullbringer");
        helper.assertTrue(bringer.getMainHandItem().is(CombatItems.FULLBRING_FOCUS.get()), "the memento became the Fullbring Focus");
        decided(helper, bringer, before, data);

        // The straight call: every path is open to an undecided player, and only one of them.
        for (int path = SoulData.PATH_SOUL_REAPER; path <= SoulData.MAX_PATH; path++) {
            ServerPlayer player = undecided(helper);
            helper.assertTrue(Progression.choosePath(player, path), "choosePath(" + path + ") accepts an undecided player");
            helper.assertValueEqual(Progression.path(player), path, "path after choosePath");
            int other = path == SoulData.PATH_QUINCY ? SoulData.PATH_FULLBRINGER : SoulData.PATH_QUINCY;
            helper.assertFalse(Progression.choosePath(player, other), "a second discipline is refused");
            helper.assertValueEqual(Progression.path(player), path, "path after the refused second discipline");
        }
    }

    /** A save from before paths existed (stage 1+, no path, no flag) still counts as a Soul Reaper. */
    private static void legacySaveIsSoulReaper(GameTestHelper helper) {
        JsonObject saved = new JsonObject();
        saved.addProperty("stage", Stage.SHIKAI);
        saved.addProperty("level", 12);
        SoulData loaded = SoulData.CODEC.codec().parse(JsonOps.INSTANCE, saved).result().orElse(null);
        helper.assertTrue(loaded != null, "an old save without path or flags still loads");
        helper.assertValueEqual(loaded.path(), SoulData.PATH_NONE, "stored path of the old save");
        helper.assertTrue(loaded.isSoulReaper(), "the old save is a Soul Reaper");
        helper.assertFalse(loaded.isUndecided(), "the old save is not undecided");
        helper.assertValueEqual(Progression.effectivePath(loaded), SoulData.PATH_SOUL_REAPER, "effective path of the old save");
        helper.assertTrue(Progression.canHoldRank(loaded), "the old save can hold a rank");
        helper.assertValueEqual(Progression.maxStage(loaded), Stage.VISORED, "highest stage of the old save");
        helper.assertTrue(Progression.canReach(loaded.withLevel(Progression.MAX_LEVEL).withFlag(SoulData.FLAG_VASTO_SLAIN), Stage.BANKAI),
                "the old save climbs the Soul Reaper ladder");

        ServerPlayer player = player(helper, GameType.SURVIVAL);
        Progression.set(player, loaded);
        helper.assertFalse(Progression.awaken(player), "awaken() leaves the old save alone");
        helper.assertTrue(Progression.get(player).isSoulReaper(), "still a Soul Reaper after awaken()");
        helper.assertFalse(Progression.choosePath(player, SoulData.PATH_QUINCY), "the old save cannot become a Quincy");
        helper.assertTrue(Progression.get(player).isSoulReaper(), "still a Soul Reaper after the refused Quincy Cross");
        Progression.choosePath(player, SoulData.PATH_SOUL_REAPER);
        helper.assertValueEqual(Progression.get(player).path(), SoulData.PATH_SOUL_REAPER, "the old save has its path stored when asked again");

        // The undecided state itself survives a save and a load.
        ServerPlayer card = undecided(helper);
        SoulData undecided = Progression.get(card);
        SoulData reloaded = SoulData.CODEC.codec().encodeStart(JsonOps.INSTANCE, undecided).result()
                .flatMap(json -> SoulData.CODEC.codec().parse(JsonOps.INSTANCE, json).result()).orElse(null);
        helper.assertTrue(undecided.equals(reloaded), "an undecided player saves and loads unchanged");
        helper.assertTrue(reloaded.isUndecided(), "an undecided player is still undecided after a reload");
    }

    /** Leaving Reiatsu for another power returns an undecided player to un-awakened, with nothing left behind. */
    private static void forsakeClearsUndecided(GameTestHelper helper) {
        ServerPlayer player = undecided(helper);
        Node root = sharedRoot(helper);
        helper.assertTrue(Skills.buy(player, root.id()) == null, "an undecided player learns a shared node");
        SoulData before = Progression.get(player);

        Progression.forsake(player);
        SoulData data = Progression.get(player);
        helper.assertFalse(data.isAwakened(), "un-awakened after forsake");
        helper.assertFalse(data.isUndecided(), "not undecided after forsake");
        helper.assertFalse(data.hasFlag(SoulData.FLAG_UNDECIDED), "the undecided flag is cleared by forsake");
        helper.assertValueEqual(data.path(), SoulData.PATH_NONE, "path after forsake");
        helper.assertValueEqual(data.stage(), Stage.HUMAN, "stage after forsake");
        helper.assertValueEqual(data.reiatsu(), 0f, "Reiatsu after forsake");
        helper.assertValueEqual(Progression.maxReiatsu(player), 0f, "Reiatsu pool after forsake");
        helper.assertValueEqual(data.level(), before.level(), "spirit level is kept by forsake");
        helper.assertValueEqual(Skills.rank(player, root.id()), 0, "skill ranks after forsake");
        // No trace: raised to stage 1 by an old-style write, the data is a plain Soul Reaper again, not undecided.
        helper.assertTrue(data.withStage(Stage.SOUL_REAPER).isSoulReaper(), "nothing of the undecided state is left in the data");

        helper.assertTrue(Progression.awaken(player), "the card works again after forsake");
        helper.assertTrue(Progression.get(player).isUndecided(), "undecided again after the second card");

        // A decided player is un-awakened by forsake as before.
        ServerPlayer quincy = undecided(helper);
        Progression.choosePath(quincy, SoulData.PATH_QUINCY);
        Progression.forsake(quincy);
        helper.assertFalse(Progression.get(quincy).isAwakened(), "a Quincy is un-awakened after forsake");
        helper.assertValueEqual(Progression.get(quincy).path(), SoulData.PATH_NONE, "a Quincy's path after forsake");
    }

    /**
     * Outside Creative the server refuses every purchase and reset from a player who has not awakened. In Creative
     * every tab is open to anyone, but points still count (owner report 2026-12-05): a level-0 Creative player has the
     * awakening's point, so after one purchase a path's node waits for points, and after a reset it is open again.
     */
    private static void unawakenedPurchaseRefused(GameTestHelper helper) {
        Node root = sharedRoot(helper);
        for (GameType mode : new GameType[] {GameType.SURVIVAL, GameType.ADVENTURE}) {
            ServerPlayer player = player(helper, mode);
            helper.assertFalse(Skills.available(player), mode.getName() + ": no tree before awakening");
            helper.assertValueEqual(Skills.lock(player, root), Skills.Lock.NOT_AWAKENED, mode.getName() + ": lock before awakening");
            helper.assertTrue(Skills.buy(player, root.id()) != null, mode.getName() + ": a purchase is refused before awakening");
            helper.assertValueEqual(Skills.rank(player, root.id()), 0, mode.getName() + ": rank after the refused purchase");
            helper.assertTrue(Skills.get(player).isEmpty(), mode.getName() + ": no ranks after the refused purchase");
            helper.assertTrue(Skills.respec(player) != null, mode.getName() + ": a reset is refused before awakening");
        }

        // Creative, not awakened: the tree is open, a shared node and a path's node are both sold, and a reset works.
        ServerPlayer creative = player(helper, GameType.CREATIVE);
        helper.assertTrue(Skills.available(creative), "creative: the tree is open before awakening");
        helper.assertValueEqual(Skills.lock(creative, root), Skills.Lock.NONE, "creative: no lock before awakening");
        helper.assertTrue(Skills.buy(creative, root.id()) == null, "creative: a shared node is sold before awakening");
        helper.assertValueEqual(Skills.rank(creative, root.id()), 1, "creative: rank after the purchase");
        Node quincy = pathNode(helper, SoulData.PATH_QUINCY);
        helper.assertValueEqual(Skills.lock(creative, quincy), Skills.Lock.POINTS, "creative: points still count before awakening");
        helper.assertTrue(Skills.respec(creative) == null, "creative: a reset works before awakening");
        helper.assertTrue(Skills.get(creative).isEmpty(), "creative: no ranks after the reset");
        helper.assertValueEqual(Skills.lock(creative, quincy), quincy.requires().isEmpty() ? Skills.Lock.NONE : Skills.Lock.REQUIRES,
                "creative: a path's tab is open before awakening");
        helper.assertFalse(Progression.get(creative).isAwakened(), "creative: buying does not awaken the player");

        // Once awakened (no discipline yet) the shared node is sold and a path's node is not.
        ServerPlayer player = undecided(helper);
        helper.assertTrue(Skills.available(player), "the tree opens with the awakening");
        helper.assertTrue(Skills.buy(player, root.id()) == null, "an awakened player learns a shared node");
        helper.assertValueEqual(Skills.rank(player, root.id()), 1, "rank after the purchase");
        Node hollow = pathNode(helper, SoulData.PATH_SOUL_REAPER);
        helper.assertTrue(Skills.buy(player, hollow.id()) != null, "a path's node is refused without that discipline");
        helper.assertValueEqual(Skills.rank(player, hollow.id()), 0, "rank after the refused path node");
    }

    /**
     * Bonus skill points (the pack's Awakening Insight): added on top of the level formula, past its cap, never below 0;
     * an old save loads with none; they survive a save and a load, the sync to clients, a skill-tree reset, a change of
     * path and forsaking the path.
     */
    private static void bonusSkillPoints(GameTestHelper helper) {
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        helper.assertTrue(Progression.choosePath(player, SoulData.PATH_SOUL_REAPER), "a Human becomes a Soul Reaper");
        Progression.set(player, Progression.get(player).withLevel(Progression.MAX_LEVEL).withStage(Stage.VISORED));
        int cap = SkillTree.AWAKEN_POINTS + Progression.MAX_LEVEL + SkillTree.STAGE_POINTS * (Stage.VISORED - Stage.SOUL_REAPER);
        helper.assertValueEqual(Skills.levelPoints(Progression.get(player)), cap, "level-formula points at level 50, stage 4");
        helper.assertValueEqual(Skills.pointsEarned(player), cap, "points earned at the level cap with no bonus");

        helper.assertValueEqual(Progression.addBonusSkillPoints(player, 1), 1, "bonus after one point");
        helper.assertValueEqual(Skills.pointsEarned(player), cap + 1, "a bonus point raises the points past the level cap");
        helper.assertValueEqual(Progression.addBonusSkillPoints(player, 2), 3, "bonus after three points");
        helper.assertValueEqual(Skills.pointsEarned(player), cap + 3, "points earned with three bonus points");
        helper.assertValueEqual(Progression.addBonusSkillPoints(player, -10), 0, "taking back more than the bonus stops at 0");
        helper.assertValueEqual(Skills.pointsEarned(player), cap, "points earned with the bonus taken back");
        Progression.addBonusSkillPoints(player, 3);

        // Saved and loaded, and sent to clients, unchanged; a save from before the bonus loads with none.
        SoulData saved = Progression.get(player);
        SoulData reloaded = SoulData.CODEC.codec().encodeStart(JsonOps.INSTANCE, saved).result()
                .flatMap(json -> SoulData.CODEC.codec().parse(JsonOps.INSTANCE, json).result()).orElse(null);
        helper.assertTrue(saved.equals(reloaded), "the bonus saves and loads unchanged");
        helper.assertValueEqual(Skills.pointsEarned(reloaded), cap + 3, "points earned after a reload");
        ByteBuf buf = Unpooled.buffer();
        SoulData.STREAM_CODEC.encode(buf, saved);
        helper.assertTrue(saved.equals(SoulData.STREAM_CODEC.decode(buf)), "the bonus reaches the client unchanged");
        buf.release();
        JsonObject old = new JsonObject();
        old.addProperty("stage", Stage.SHIKAI);
        old.addProperty("level", 12);
        SoulData oldSave = SoulData.CODEC.codec().parse(JsonOps.INSTANCE, old).result().orElse(null);
        helper.assertTrue(oldSave != null, "an old save without the bonus still loads");
        helper.assertValueEqual(oldSave.bonusSkillPoints(), 0, "bonus of an old save");

        // Kept through a skill-tree reset, a change of path and forsaking the path.
        Skills.reset(player);
        helper.assertValueEqual(Skills.pointsEarned(player), cap + 3, "points earned after a skill-tree reset");
        helper.assertTrue(Progression.changePath(player, SoulData.PATH_QUINCY), "an operator's path change moves the player");
        SoulData quincy = Progression.get(player);
        helper.assertValueEqual(quincy.bonusSkillPoints(), 3, "bonus after a change of path");
        helper.assertValueEqual(Skills.pointsEarned(player), Skills.levelPoints(quincy) + 3, "points earned after a change of path");
        Progression.forsake(player);
        helper.assertValueEqual(Progression.get(player).bonusSkillPoints(), 3, "bonus after forsaking the path");
        helper.assertValueEqual(Skills.pointsEarned(player), 0, "no points while Human");
        helper.assertTrue(Progression.awaken(player), "the card awakens the player again");
        helper.assertValueEqual(Skills.pointsEarned(player), Skills.levelPoints(Progression.get(player)) + 3, "the bonus counts again once awakened");
    }

    // ---------------------------------------------------------------- helpers

    /** Level and XP carry over into the discipline, the player is no longer undecided, and Hollows notice them now. */
    private static void decided(GameTestHelper helper, ServerPlayer player, SoulData before, SoulData after) {
        helper.assertTrue(after.hasDiscipline(), "a discipline is held after taking one");
        helper.assertTrue(SpiritPressure.noticeable(player), "Hollows notice a player who has taken a discipline");
        helper.assertTrue(after.isAwakened(), "awakened after taking a discipline");
        helper.assertFalse(after.isUndecided(), "no longer undecided after taking a discipline");
        helper.assertFalse(after.hasFlag(SoulData.FLAG_UNDECIDED), "the undecided flag is cleared by a discipline");
        helper.assertValueEqual(after.level(), before.level(), "spirit level kept through the discipline");
        helper.assertValueEqual(after.xp(), before.xp(), "spirit XP kept through the discipline");
        helper.assertValueEqual(after.stage(), Stage.SOUL_REAPER, "stage after taking a discipline");
    }

    /** A Survival player the card has awakened, with some spirit XP. */
    private static ServerPlayer undecided(GameTestHelper helper) {
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        helper.assertTrue(Progression.awaken(player), "awaken() wakes an un-awakened player");
        Progression.awardXp(player, SOME_XP);
        helper.assertTrue(Progression.get(player).isUndecided(), "undecided after the card");
        helper.assertFalse(SpiritPressure.noticeable(player), "Hollows do not notice an undecided player with no latent Reiatsu");
        return player;
    }

    /** Puts one {@code item} in the player's main hand and returns the stack that is there. */
    private static ItemStack hold(ServerPlayer player, Item item) {
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(item));
        return player.getMainHandItem();
    }

    /** A node of the shared arts that an awakened player with one point can learn at once. */
    private static Node sharedRoot(GameTestHelper helper) {
        for (Node node : SkillTree.all()) {
            if (node.branch().path == SoulData.PATH_NONE && node.requires().isEmpty() && node.group().isEmpty()
                    && node.minLevel() == 0 && node.cost() <= SkillTree.AWAKEN_POINTS) {
                return node;
            }
        }
        throw helper.assertionException(Component.literal("The skill tree has no shared root node that costs one point"));
    }

    /** Any node of the branch that belongs to {@code path}. */
    private static Node pathNode(GameTestHelper helper, int path) {
        for (Node node : SkillTree.all()) {
            if (node.branch().path == path) {
                return node;
            }
        }
        throw helper.assertionException(Component.literal("The skill tree has no node for path " + path));
    }

    /**
     * A server player for one check, as {@code GameTestHelper.makeMockServerPlayerInLevel} builds one, but in the given
     * game mode and never placed in the level or the player list: the connection only swallows what is sent to it.
     */
    private static ServerPlayer player(GameTestHelper helper, GameType mode) {
        ServerLevel level = helper.getLevel();
        MinecraftServer server = level.getServer();
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "bleach-test"), false);
        ServerPlayer player = new ServerPlayer(server, level, cookie.gameProfile(), cookie.clientInformation()) {
            @Override
            public GameType gameMode() {
                return mode;
            }
        };
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        new ServerGamePacketListenerImpl(server, connection, player, cookie); // sets player.connection
        player.setPos(Vec3.atBottomCenterOf(helper.absolutePos(BlockPos.ZERO)));
        return player;
    }
}
