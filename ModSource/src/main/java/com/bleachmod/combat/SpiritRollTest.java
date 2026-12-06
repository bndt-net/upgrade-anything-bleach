package com.bleachmod.combat;

import java.util.EnumMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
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
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of the Zanpakuto roll ({@link SpiritRoll}), run by {@code gradlew runGameTestServer}: test type
 * {@code bleachmod:spirit_roll}, {@code "check": "<name>"} in {@code data/bleachmod/test_instance/spirit_roll/<name>.json}.
 * Each check makes its own detached server player (a connection that leads nowhere, never added to the level), as
 * {@code progression.AwakenTest} does, and calls {@link SpiritRoll#check}, which the player tick calls in play.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class SpiritRollTest extends GameTestInstance {
    public static final MapCodec<SpiritRollTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(SpiritRollTest::data)).apply(i, SpiritRollTest::new));

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.of(
            "rolled_once", SpiritRollTest::rolledOnce,
            "stored_synced_kept", SpiritRollTest::storedSyncedKept,
            "awakening_uses_roll", SpiritRollTest::awakeningUsesRoll,
            "grown_sword_kept", SpiritRollTest::grownSwordKept,
            "weights_match", SpiritRollTest::weightsMatch,
            "reroll_never_same", SpiritRollTest::rerollNeverSame);

    /** Rolls drawn for the weight check, and how far (percentage points) a share may stray: over 10 standard deviations. */
    private static final int DRAWS = 200_000;
    private static final double TOLERANCE_POINTS = 1.0;
    private static final long SEED = 0x5EED_B1EAL;
    /** Times the roll is looked at again, to show it never rolls twice. */
    private static final int REPEATS = 20;

    private final String check;

    private SpiritRollTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<SpiritRollTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.spirit_roll");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.spirit_roll", check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) {
            throw helper.assertionException(Component.literal("Unknown spirit roll check: " + check));
        }
        body.accept(helper);
        helper.succeed();
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("spirit_roll"), () -> CODEC);
    }

    // ---------------------------------------------------------------- the checks

    /** Becoming a Soul Reaper rolls once, by every route; looking again never rolls again; other paths never roll. */
    private static void rolledOnce(GameTestHelper helper) {
        // Binding an Asauchi (the standalone route).
        ServerPlayer reaper = player(helper);
        SpiritRoll.check(reaper);
        helper.assertFalse(Progression.get(reaper).hasZanpakuto(), "a Human has no spirit rolled");
        ItemStack asauchi = hold(reaper, new ItemStack(CombatItems.ASAUCHI.get()));
        asauchi.use(helper.getLevel(), reaper, InteractionHand.MAIN_HAND);
        helper.assertTrue(Progression.get(reaper).isSoulReaper(), "binding an Asauchi makes a Soul Reaper");
        SpiritRoll.check(reaper);
        SoulData data = Progression.get(reaper);
        helper.assertTrue(data.hasZanpakuto(), "a new Soul Reaper has a spirit rolled");
        helper.assertTrue(ZanpakutoSpirit.byId(data.zanpakuto()) != null, "the rolled id is a real spirit: " + data.zanpakuto());
        helper.assertTrue(data.hasFlag(SoulData.FLAG_SPIRIT_UNSEEN), "a fresh roll waits for its reveal");
        String first = data.zanpakuto();
        for (int i = 0; i < REPEATS; i++) {
            SpiritRoll.check(reaper);
        }
        helper.assertValueEqual(Progression.get(reaper).zanpakuto(), first, "the spirit after looking again");

        // An operator's /bleach path soul_reaper (the route the pack's role roll shares: choosePath + starter).
        ServerPlayer moved = player(helper);
        Progression.changePath(moved, SoulData.PATH_SOUL_REAPER);
        SpiritRoll.check(moved);
        helper.assertTrue(Progression.get(moved).hasZanpakuto(), "/bleach path soul_reaper rolls a spirit");

        // The other paths and an undecided soul never roll.
        for (int path : new int[] {SoulData.PATH_QUINCY, SoulData.PATH_FULLBRINGER, SoulData.PATH_HOLLOW}) {
            ServerPlayer other = player(helper);
            Progression.changePath(other, path);
            SpiritRoll.check(other);
            helper.assertFalse(Progression.get(other).hasZanpakuto(), "path " + path + " rolls no Zanpakuto");
        }
        ServerPlayer undecided = player(helper);
        Progression.awaken(undecided);
        SpiritRoll.check(undecided);
        helper.assertFalse(Progression.get(undecided).hasZanpakuto(), "an undecided soul rolls no Zanpakuto");

        // Leaving the path clears it; coming back rolls again (with a reveal).
        Progression.changePath(reaper, SoulData.PATH_QUINCY);
        helper.assertFalse(Progression.get(reaper).hasZanpakuto(), "leaving the Soul Reaper path clears the spirit");
        Progression.changePath(reaper, SoulData.PATH_SOUL_REAPER);
        SpiritRoll.check(reaper);
        helper.assertTrue(Progression.get(reaper).hasZanpakuto(), "a returning Soul Reaper rolls again");
        Progression.forsake(reaper);
        helper.assertFalse(Progression.get(reaper).hasZanpakuto(), "forsaking spiritual pressure clears the spirit");
    }

    /** The spirit saves and loads, reaches the client unchanged, and survives death. */
    private static void storedSyncedKept(GameTestHelper helper) {
        ServerPlayer player = reaper(helper);
        SpiritRoll.set(player, ZanpakutoSpirit.SHINSO);
        SoulData saved = Progression.get(player);
        helper.assertValueEqual(saved.zanpakuto(), "shinso", "stored spirit");
        helper.assertFalse(saved.hasFlag(SoulData.FLAG_SPIRIT_UNSEEN), "an operator's set has no reveal");

        SoulData reloaded = SoulData.CODEC.codec().encodeStart(JsonOps.INSTANCE, saved).result()
                .flatMap(json -> SoulData.CODEC.codec().parse(JsonOps.INSTANCE, json).result()).orElse(null);
        helper.assertTrue(saved.equals(reloaded), "the spirit saves and loads unchanged");
        ByteBuf buf = Unpooled.buffer();
        SoulData.STREAM_CODEC.encode(buf, saved);
        helper.assertTrue(saved.equals(SoulData.STREAM_CODEC.decode(buf)), "the spirit reaches the client unchanged");
        buf.release();
        SoulData old = SoulData.CODEC.codec().parse(JsonOps.INSTANCE, new com.google.gson.JsonObject()).result().orElse(null);
        helper.assertTrue(old != null && old.zanpakuto().isEmpty(), "a save from before the roll loads with no spirit");

        // Death: the respawned player is a new entity that copies the attachments kept on death (PlayerEvent.Clone).
        ServerPlayer respawned = player(helper);
        respawned.copyAttachmentsFrom(player, true);
        helper.assertValueEqual(Progression.get(respawned).zanpakuto(), "shinso", "spirit after death");
        SpiritRoll.check(respawned);
        helper.assertValueEqual(Progression.get(respawned).zanpakuto(), "shinso", "no new roll after death");
    }

    /** At full Imprint the owner's Asauchi becomes the rolled spirit, whatever its tallies say; a loot Asauchi too. */
    private static void awakeningUsesRoll(GameTestHelper helper) {
        for (ZanpakutoSpirit rolled : new ZanpakutoSpirit[] {ZanpakutoSpirit.RYUJIN_JAKKA, ZanpakutoSpirit.SUZUMEBACHI}) {
            ServerPlayer player = reaper(helper);
            SpiritRoll.set(player, rolled);
            // An unbound Asauchi as from loot or the Great Forge: binding it makes it the player's.
            ItemStack asauchi = hold(player, new ItemStack(CombatItems.ASAUCHI.get()));
            asauchi.use(helper.getLevel(), player, InteractionHand.MAIN_HAND);
            helper.assertTrue(Imprint.isOwner(player.getMainHandItem(), player), "the loot Asauchi binds to its user");
            // Tallies that point elsewhere decide nothing now.
            ZanpakutoSpirit other = rolled == ZanpakutoSpirit.ZANGETSU ? ZanpakutoSpirit.HYORINMARU : ZanpakutoSpirit.ZANGETSU;
            SoulAffinity.add(player.getMainHandItem(), other, 1000);
            player.getMainHandItem().set(CombatComponents.IMPRINT.get(), CombatStats.imprintMax() - 1);
            int slot = player.getInventory().getSelectedSlot();
            Imprint.addToSlot(player, slot, 1);
            ItemStack grown = player.getInventory().getItem(slot);
            helper.assertValueEqual(ZanpakutoItem.formOf(grown), ZanpakutoItem.SEALED, "the Asauchi awakened into a sealed sword");
            helper.assertValueEqual(ZanpakutoItem.spiritOf(grown), rolled, "the awakened sword's spirit");
        }

        // A Soul Reaper whose roll has not happened yet (an Asauchi completed the moment it bound): rolled on the spot.
        ServerPlayer late = player(helper);
        Progression.becomeSoulReaper(late);
        helper.assertFalse(Progression.get(late).hasZanpakuto(), "no tick yet: nothing rolled");
        ItemStack asauchi = hold(late, new ItemStack(CombatItems.ASAUCHI.get()));
        asauchi.set(CombatComponents.OWNER.get(), late.getUUID());
        asauchi.set(CombatComponents.IMPRINT.get(), CombatStats.imprintMax() - 1);
        Imprint.addToSlot(late, late.getInventory().getSelectedSlot(), 1);
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(late.getInventory().getItem(late.getInventory().getSelectedSlot()));
        helper.assertTrue(spirit != null, "the late Asauchi awakened");
        helper.assertValueEqual(Progression.get(late).zanpakuto(), spirit.id(), "the late roll is stored and used");

        // A Name Slip on the Asauchi renames the soul's sword too.
        ServerPlayer named = reaper(helper);
        SpiritRoll.set(named, ZanpakutoSpirit.ZABIMARU);
        ItemStack bound = hold(named, new ItemStack(CombatItems.ASAUCHI.get()));
        bound.set(CombatComponents.OWNER.get(), named.getUUID());
        ItemStack slip = new ItemStack(CombatItems.NAME_SLIP.get());
        slip.set(CombatComponents.SPIRIT.get(), ZanpakutoSpirit.BENIHIME.id());
        named.setItemInHand(InteractionHand.OFF_HAND, slip);
        named.getOffhandItem().use(helper.getLevel(), named, InteractionHand.OFF_HAND);
        helper.assertValueEqual(Progression.get(named).zanpakuto(), "benihime", "the spirit after a Name Slip");
    }

    /** A Soul Reaper from before the roll keeps their grown sword's spirit with no reveal; an un-awakened one is rolled. */
    private static void grownSwordKept(GameTestHelper helper) {
        // Grown sword in the inventory (a Shikai-stage save from before the roll).
        ServerPlayer veteran = legacy(helper, Stage.SHIKAI);
        hold(veteran, owned(veteran, new ItemStack(CombatItems.sword(ZanpakutoSpirit.BENIHIME, ZanpakutoItem.SHIKAI))));
        SpiritRoll.check(veteran);
        SoulData data = Progression.get(veteran);
        helper.assertValueEqual(data.zanpakuto(), "benihime", "a grown sword's spirit is kept");
        helper.assertFalse(data.hasFlag(SoulData.FLAG_SPIRIT_UNSEEN), "a kept sword has no reveal");

        // Grown sword in the ender chest.
        ServerPlayer hoarder = legacy(helper, Stage.BANKAI);
        hoarder.getEnderChestInventory().setItem(3, owned(hoarder,
                new ItemStack(CombatItems.sword(ZanpakutoSpirit.SENBONZAKURA, ZanpakutoItem.SEALED))));
        SpiritRoll.check(hoarder);
        helper.assertValueEqual(Progression.get(hoarder).zanpakuto(), "senbonzakura", "a sword in the ender chest counts");

        // Someone else's sword does not count; past Shikai with neither sword nor Asauchi, the roll waits for the sword.
        ServerPlayer waiting = legacy(helper, Stage.SHIKAI);
        ItemStack foreign = new ItemStack(CombatItems.sword(ZanpakutoSpirit.SHINSO, ZanpakutoItem.SEALED));
        foreign.set(CombatComponents.OWNER.get(), UUID.randomUUID());
        hold(waiting, foreign);
        SpiritRoll.check(waiting);
        helper.assertFalse(Progression.get(waiting).hasZanpakuto(), "a Shikai-stage player without their sword waits");
        waiting.getInventory().setItem(Inventory.SLOT_OFFHAND, owned(waiting,
                new ItemStack(CombatItems.sword(ZanpakutoSpirit.HYORINMARU, ZanpakutoItem.SEALED))));
        SpiritRoll.check(waiting);
        helper.assertValueEqual(Progression.get(waiting).zanpakuto(), "hyorinmaru", "the sword turning up is kept");

        // An un-awakened Asauchi (stage 1 save): rolled, with the reveal.
        ServerPlayer fresh = legacy(helper, Stage.SOUL_REAPER);
        hold(fresh, owned(fresh, new ItemStack(CombatItems.ASAUCHI.get())));
        SpiritRoll.check(fresh);
        data = Progression.get(fresh);
        helper.assertTrue(data.hasZanpakuto(), "an un-awakened Soul Reaper is rolled");
        helper.assertTrue(data.hasFlag(SoulData.FLAG_SPIRIT_UNSEEN), "and the reveal waits");

        // A stage 1 save holding an Asauchi a Name Slip already named keeps the slip's choice.
        ServerPlayer slipped = legacy(helper, Stage.SOUL_REAPER);
        ItemStack slipAsauchi = owned(slipped, new ItemStack(CombatItems.ASAUCHI.get()));
        slipAsauchi.set(CombatComponents.SPIRIT.get(), ZanpakutoSpirit.SUZUMEBACHI.id());
        hold(slipped, slipAsauchi);
        SpiritRoll.check(slipped);
        helper.assertValueEqual(Progression.get(slipped).zanpakuto(), "suzumebachi", "a Name Slip's choice is kept");
    }

    /** Over many rolls each spirit's share matches its weight; the table covers every spirit and sums to 100. */
    private static void weightsMatch(GameTestHelper helper) {
        int total = 0;
        for (ZanpakutoSpirit spirit : ZanpakutoSpirit.values()) {
            helper.assertTrue(CombatStats.SPIRIT_ROLL_WEIGHTS.containsKey(spirit.id()), "weight table lists " + spirit.id());
            total += SpiritRoll.weight(spirit);
        }
        helper.assertValueEqual(total, 100, "sum of the weights");
        helper.assertValueEqual(CombatStats.SPIRIT_ROLL_WEIGHTS.size(), ZanpakutoSpirit.values().length, "weight table size");

        Map<ZanpakutoSpirit, Integer> counts = new EnumMap<>(ZanpakutoSpirit.class);
        RandomSource random = RandomSource.create(SEED);
        for (int i = 0; i < DRAWS; i++) {
            counts.merge(SpiritRoll.pick(random, null), 1, Integer::sum);
        }
        for (ZanpakutoSpirit spirit : ZanpakutoSpirit.values()) {
            double observed = 100.0 * counts.getOrDefault(spirit, 0) / DRAWS;
            double expected = SpiritRoll.share(spirit);
            helper.assertTrue(Math.abs(observed - expected) <= TOLERANCE_POINTS,
                    spirit.id() + ": " + String.format(java.util.Locale.ROOT, "%.2f", observed) + "% of rolls, table says " + expected + "%");
        }
        helper.assertTrue(SpiritRoll.share(ZanpakutoSpirit.RYUJIN_JAKKA) < SpiritRoll.share(ZanpakutoSpirit.SODE_NO_SHIRAYUKI),
                "a Bankai-heavy sword is rarer than a common one");
    }

    /** The Ritual of Surrender's reroll never gives the same spirit back, and a pick that excludes one never returns it. */
    private static void rerollNeverSame(GameTestHelper helper) {
        RandomSource random = RandomSource.create(SEED);
        for (ZanpakutoSpirit not : ZanpakutoSpirit.values()) {
            for (int i = 0; i < 2_000; i++) {
                helper.assertTrue(SpiritRoll.pick(random, not) != not, "a reroll excluding " + not.id() + " returned it");
            }
        }
        ServerPlayer player = reaper(helper);
        SpiritRoll.set(player, ZanpakutoSpirit.ZANGETSU);
        for (int i = 0; i < REPEATS; i++) {
            String before = Progression.get(player).zanpakuto();
            SpiritRoll.reroll(player, null);
            SoulData after = Progression.get(player);
            helper.assertFalse(after.zanpakuto().equals(before), "the surrender reroll changed the spirit");
            helper.assertTrue(after.hasFlag(SoulData.FLAG_SPIRIT_UNSEEN), "the new spirit is revealed");
        }
    }

    // ---------------------------------------------------------------- helpers

    /** A Soul Reaper who has not been rolled yet (no tick has run for a detached player). */
    private static ServerPlayer reaper(GameTestHelper helper) {
        ServerPlayer player = player(helper);
        helper.assertTrue(Progression.becomeSoulReaper(player), "becomes a Soul Reaper");
        return player;
    }

    /** A Soul Reaper save from before the roll: stage {@code stage}, no spirit stored. */
    private static ServerPlayer legacy(GameTestHelper helper, int stage) {
        ServerPlayer player = reaper(helper);
        Progression.set(player, Progression.get(player).withStage(stage).withZanpakuto(""));
        return player;
    }

    private static ItemStack owned(ServerPlayer player, ItemStack stack) {
        stack.set(CombatComponents.OWNER.get(), player.getUUID());
        return stack;
    }

    private static ItemStack hold(ServerPlayer player, ItemStack stack) {
        player.setItemInHand(InteractionHand.MAIN_HAND, stack);
        return player.getMainHandItem();
    }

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
