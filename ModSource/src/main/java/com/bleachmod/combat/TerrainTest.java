package com.bleachmod.combat;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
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
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of the terrain rules in {@link WorldDamage} and of where a flash step lands ({@link FlashStep}), run by {@code gradlew runGameTestServer}: test type
 * {@code bleachmod:terrain}, {@code "check": "<name>"} in {@code data/bleachmod/test_instance/terrain/<name>.json}, in the
 * empty 9 x 7 x 9 box {@code bleachmod:combat_test/terrain_box}. Each check uses its own detached server player as the
 * caster (as {@code charm.CharmTest} does). Changes are carried out a tick or more after they are planned, so the checks
 * that look at blocks wait with {@code succeedWhen}.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class TerrainTest extends GameTestInstance {
    public static final MapCodec<TerrainTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(TerrainTest::data)).apply(i, TerrainTest::new));

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.ofEntries(
            Map.entry("rule_off", TerrainTest::ruleOff),
            Map.entry("adventure_refused", TerrainTest::adventureRefused),
            Map.entry("protected_untouched", TerrainTest::protectedUntouched),
            Map.entry("cap_respected", TerrainTest::capRespected),
            Map.entry("freeze_water", TerrainTest::freezeWater),
            Map.entry("shred_soft_only", TerrainTest::shredSoftOnly),
            Map.entry("bore_thin_only", TerrainTest::boreThinOnly),
            Map.entry("spike_shatters", TerrainTest::spikeShatters),
            Map.entry("spike_spares_entity", TerrainTest::spikeSparesEntity),
            Map.entry("ring_cracks_ring", TerrainTest::ringCracksRing),
            Map.entry("mob_mark_needs_griefing", TerrainTest::mobMarkNeedsGriefing),
            // Flash steps (FlashStep), in the same box: they land on footing up or down, short of walls, never in lava.
            Map.entry("flash_step_up", TerrainTest::flashStepUp),
            Map.entry("flash_step_down", TerrainTest::flashStepDown),
            Map.entry("flash_step_wall", TerrainTest::flashStepWall),
            Map.entry("flash_step_lava", TerrainTest::flashStepLava),
            Map.entry("flash_step_nowhere", TerrainTest::flashStepNowhere),
            Map.entry("flash_step_air", TerrainTest::flashStepAir));

    private final String check;

    private TerrainTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<TerrainTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.terrain");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.terrain", check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) {
            throw helper.assertionException(Component.literal("Unknown terrain check: " + check));
        }
        body.accept(helper); // each check succeeds on its own (at once or with succeedWhen)
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("terrain"), () -> CODEC);
    }

    // ---------------------------------------------------------------- the checks

    /** With bleachmod:zanpakuto_terrain off, a technique plans nothing and no block changes. */
    private static void ruleOff(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 2, 1, 2, 6, 3, 6, Blocks.STONE);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        boolean before = level.getGameRules().get(WorldDamage.ZANPAKUTO_TERRAIN.get());
        int planned;
        try {
            level.getGameRules().set(WorldDamage.ZANPAKUTO_TERRAIN.get(), false, level.getServer());
            helper.assertFalse(WorldDamage.allowed(level, player, WorldDamage.Cause.TECHNIQUE), "allowed() with the rule off");
            planned = WorldDamage.carve(level, player, ball(helper, 4, 2, 4, 2.5), CombatStats.MARK_MAX_BLOCKS, null)
                    + WorldDamage.blast(level, player, centre(helper, 4, 2, 4), 3f)
                    + WorldDamage.freeze(level, player, ball(helper, 4, 2, 4, 2.5), new WorldDamage.Frost(1f, 0.5f, 100, true),
                            CombatStats.MARK_MAX_BLOCKS)
                    + WorldDamage.raise(level, player, List.of(List.of(helper.absolutePos(new BlockPos(4, 4, 4)))), 100);
        } finally {
            level.getGameRules().set(WorldDamage.ZANPAKUTO_TERRAIN.get(), before, level.getServer());
        }
        helper.assertValueEqual(planned, 0, "changes planned with the rule off");
        helper.runAfterDelay(5, () -> {
            assertAll(helper, 2, 1, 2, 6, 3, 6, Blocks.STONE, "stone left alone with the rule off");
            helper.succeed();
        });
    }

    /** An Adventure or Spectator caster never alters blocks. */
    private static void adventureRefused(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 2, 1, 2, 6, 3, 6, Blocks.STONE);
        for (GameType mode : new GameType[] {GameType.ADVENTURE, GameType.SPECTATOR}) {
            ServerPlayer player = player(helper, mode);
            helper.assertFalse(WorldDamage.allowed(level, player, WorldDamage.Cause.TECHNIQUE), "allowed() in " + mode);
            helper.assertValueEqual(WorldDamage.carve(level, player, ball(helper, 4, 2, 4, 2.5), CombatStats.MARK_MAX_BLOCKS, null), 0,
                    "changes planned in " + mode);
        }
        helper.succeed();
    }

    /** A chest, bedrock, obsidian and a #bleachmod:cero_proof block inside a crater all survive; the stone round them goes. */
    private static void protectedUntouched(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 2, 1, 2, 6, 3, 6, Blocks.STONE);
        BlockPos chest = new BlockPos(4, 2, 4), bedrock = new BlockPos(3, 2, 4), obsidian = new BlockPos(5, 2, 4), proof = new BlockPos(4, 2, 3);
        helper.setBlock(chest, Blocks.CHEST);
        helper.setBlock(bedrock, Blocks.BEDROCK);
        helper.setBlock(obsidian, Blocks.OBSIDIAN);
        Block proofBlock = BuiltInRegistries.BLOCK.getTagOrEmpty(WorldDamage.CERO_PROOF).iterator().next().value();
        helper.setBlock(proof, proofBlock);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        int planned = WorldDamage.carve(level, player, ball(helper, 4, 2, 4, 2.6), CombatStats.MARK_MAX_BLOCKS, null);
        helper.assertTrue(planned > 0, "the stone round the protected blocks is planned");
        helper.succeedWhen(() -> {
            helper.assertBlockPresent(Blocks.CHEST, chest);
            helper.assertBlockPresent(Blocks.BEDROCK, bedrock);
            helper.assertBlockPresent(Blocks.OBSIDIAN, obsidian);
            helper.assertBlockPresent(proofBlock, proof);
            helper.assertBlockPresent(Blocks.AIR, new BlockPos(4, 1, 4)); // under the chest: carved
        });
    }

    /** A mark plans no more than its cap, and exactly that many blocks go. */
    private static void capRespected(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 0, 1, 0, 8, 5, 8, Blocks.STONE); // 405 blocks
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        int cap = 50;
        // A disc that holds exactly the stone (y 1 to 5), so nothing under the test box can count.
        int planned = WorldDamage.carve(level, player, WorldDamage.disc(centre(helper, 4, 3, 4), 6, 2.5, 2.5), cap, null);
        helper.assertValueEqual(planned, cap, "changes planned under a cap of " + cap);
        helper.assertTrue(WorldDamage.pending() <= CombatStats.MARK_QUEUE_MAX, "queue within its limit");
        int total = 9 * 5 * 9;
        helper.succeedWhen(() -> helper.assertValueEqual(count(helper, 0, 1, 0, 8, 5, 8, Blocks.STONE), total - cap, "stone left"));
    }

    /** Freezing turns still water to ice and puts fire out, and leaves the stone. */
    private static void freezeWater(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 1, 0, 1, 7, 0, 7, Blocks.STONE);
        BlockPos water = new BlockPos(3, 1, 4), fire = new BlockPos(5, 1, 4);
        fill(helper, 2, 1, 3, 4, 1, 5, Blocks.STONE);
        helper.setBlock(water, Blocks.WATER);
        helper.setBlock(new BlockPos(5, 0, 4), Blocks.NETHERRACK);
        helper.setBlock(fire, Blocks.FIRE);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        int planned = WorldDamage.freeze(level, player, ball(helper, 4, 1, 4, 3), new WorldDamage.Frost(0f, 0f, 0, false),
                CombatStats.MARK_MAX_BLOCKS);
        helper.assertTrue(planned > 0, "freezing planned something");
        helper.succeedWhen(() -> {
            helper.assertBlockPresent(Blocks.ICE, water);
            helper.assertBlockPresent(Blocks.AIR, fire);
            helper.assertBlockPresent(Blocks.STONE, new BlockPos(2, 1, 4));
        });
    }

    /** Petals take leaves and glass and leave stone and planks. */
    private static void shredSoftOnly(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        BlockPos leaves = new BlockPos(3, 1, 4), glass = new BlockPos(5, 1, 4), stone = new BlockPos(4, 1, 3), planks = new BlockPos(4, 1, 5);
        helper.setBlock(leaves, Blocks.OAK_LEAVES);
        helper.setBlock(glass, Blocks.GLASS);
        helper.setBlock(stone, Blocks.STONE);
        helper.setBlock(planks, Blocks.OAK_PLANKS);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        helper.assertValueEqual(WorldDamage.shred(level, player, ball(helper, 4, 1, 4, 3), CombatStats.MARK_MAX_BLOCKS), 2, "blocks shredded");
        helper.succeedWhen(() -> {
            helper.assertBlockPresent(Blocks.AIR, leaves);
            helper.assertBlockPresent(Blocks.AIR, glass);
            helper.assertBlockPresent(Blocks.STONE, stone);
            helper.assertBlockPresent(Blocks.OAK_PLANKS, planks);
        });
    }

    /** Shinso bores through a 2-thick wall and leaves a 4-thick one whole. */
    private static void boreThinOnly(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 2, 1, 1, 2, 3, 2, Blocks.STONE); // thin wall: x = 2, z = 1..2 (two thick along z)
        fill(helper, 6, 1, 1, 6, 3, 4, Blocks.STONE); // thick wall: x = 6, z = 1..4
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        Vec3 thinFrom = centre(helper, 2, 2, 0).add(0, 0, -0.4);
        Vec3 thickFrom = centre(helper, 6, 2, 0).add(0, 0, -0.4);
        Vec3 south = new Vec3(0, 0, 1);
        helper.assertValueEqual(WorldDamage.bore(level, player, thinFrom, south, 8, 2), 2, "blocks bored through the thin wall");
        helper.assertValueEqual(WorldDamage.bore(level, player, thickFrom, south, 8, 2), 0, "blocks bored into the thick wall");
        helper.succeedWhen(() -> {
            helper.assertBlockPresent(Blocks.AIR, new BlockPos(2, 2, 1));
            helper.assertBlockPresent(Blocks.AIR, new BlockPos(2, 2, 2));
            helper.assertBlockPresent(Blocks.STONE, new BlockPos(2, 1, 1));
            helper.assertBlockPresent(Blocks.STONE, new BlockPos(6, 2, 1));
        });
    }

    /** Raised spirit ice rises (two layers, one a tick), then shatters by itself after its lifetime and leaves air. */
    private static void spikeShatters(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 3, 0, 3, 5, 0, 5, Blocks.STONE);
        BlockPos low = new BlockPos(4, 1, 4), high = new BlockPos(4, 2, 4);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        int lifetime = 20;
        helper.assertValueEqual(WorldDamage.raise(level, player,
                List.of(List.of(helper.absolutePos(low)), List.of(helper.absolutePos(high))), lifetime), 1, "first layer planned");
        Block ice = CombatBlocks.SPIRIT_ICE.get();
        helper.runAfterDelay(5, () -> {
            helper.assertBlockPresent(ice, low);
            helper.assertBlockPresent(ice, high);
        });
        // After lifetime + jitter (and the rise), both are gone and nothing dropped.
        helper.runAfterDelay(lifetime + CombatStats.SPIRIT_ICE_JITTER_TICKS + 10, () -> {
            helper.assertBlockPresent(Blocks.AIR, low);
            helper.assertBlockPresent(Blocks.AIR, high);
            helper.assertTrue(level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class,
                    new net.minecraft.world.phys.AABB(helper.absolutePos(low)).inflate(3)).isEmpty(), "spirit ice dropped nothing");
            helper.succeed();
        });
    }

    /** A spike never rises inside a living thing: the cell of an armour stand stays open, the one beside it fills. */
    private static void spikeSparesEntity(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 2, 0, 2, 6, 0, 6, Blocks.STONE);
        BlockPos occupied = new BlockPos(4, 1, 4), free = new BlockPos(2, 1, 2);
        helper.spawn(net.minecraft.world.entity.EntityTypes.ARMOR_STAND, occupied);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        WorldDamage.raise(level, player, List.of(List.of(helper.absolutePos(occupied), helper.absolutePos(free))), 200);
        helper.runAfterDelay(5, () -> {
            helper.assertBlockPresent(Blocks.AIR, occupied);
            helper.assertBlockPresent(CombatBlocks.SPIRIT_ICE.get(), free);
            helper.succeed();
        });
    }

    /** Dirty Boots' ring of cracks: the ground on the ring goes, the ground under the feet stays. */
    private static void ringCracksRing(GameTestHelper helper) {
        fill(helper, 0, 0, 0, 8, 0, 8, Blocks.STONE);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        player.setPos(Vec3.atBottomCenterOf(helper.absolutePos(new BlockPos(4, 1, 4))));
        TerrainMarks.dirtyBoots(player, helper.getLevel());
        int r = (int) CombatStats.DIRTY_BOOTS_RING_RADIUS;
        helper.succeedWhen(() -> {
            helper.assertBlockPresent(Blocks.AIR, new BlockPos(4 - r, 0, 4));
            helper.assertBlockPresent(Blocks.AIR, new BlockPos(4 + r, 0, 4));
            helper.assertBlockPresent(Blocks.AIR, new BlockPos(4, 0, 4 + r));
            helper.assertBlockPresent(Blocks.STONE, new BlockPos(4, 0, 4));
            helper.assertBlockPresent(Blocks.STONE, new BlockPos(5, 0, 4));
        });
    }

    /** A mob's mark (Jidanbo's slam) needs mob griefing: off, the stone stays; on, it craters. */
    private static void mobMarkNeedsGriefing(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        fill(helper, 1, 0, 1, 7, 2, 7, Blocks.STONE);
        net.minecraft.world.entity.Mob mob = helper.spawn(net.minecraft.world.entity.EntityTypes.ZOMBIE, new BlockPos(4, 4, 4));
        Vec3 spot = Vec3.atBottomCenterOf(helper.absolutePos(new BlockPos(4, 3, 4)));
        var rules = level.getGameRules();
        boolean before = rules.get(net.minecraft.world.level.gamerules.GameRules.MOB_GRIEFING);
        try {
            rules.set(net.minecraft.world.level.gamerules.GameRules.MOB_GRIEFING, false, level.getServer());
            helper.assertFalse(WorldDamage.allowed(level, mob, WorldDamage.Cause.TECHNIQUE), "a mob's mark allowed with mob griefing off");
            TerrainMarks.jidanboSlam(level, mob, spot);
        } finally {
            rules.set(net.minecraft.world.level.gamerules.GameRules.MOB_GRIEFING, before, level.getServer());
        }
        helper.runAfterDelay(5, () -> {
            assertAll(helper, 1, 0, 1, 7, 2, 7, Blocks.STONE, "stone left alone with mob griefing off");
            rules.set(net.minecraft.world.level.gamerules.GameRules.MOB_GRIEFING, true, level.getServer());
            try {
                TerrainMarks.jidanboSlam(level, mob, spot);
            } finally {
                rules.set(net.minecraft.world.level.gamerules.GameRules.MOB_GRIEFING, before, level.getServer());
            }
            helper.succeedWhen(() -> helper.assertBlockPresent(Blocks.AIR, new BlockPos(4, 2, 4)));
        });
    }

    // ---------------------------------------------------------------- flash steps (FlashStep)

    /** An empty box with a stone floor at y 0 and a player standing at (x, y, 4.5), on the ground or not. */
    private static ServerPlayer stepper(GameTestHelper helper, double x, double y, boolean onGround) {
        fill(helper, 0, 1, 0, 8, 6, 8, Blocks.AIR);
        fill(helper, 0, 0, 0, 8, 0, 8, Blocks.STONE);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        player.setPos(Vec3.atLowerCornerOf(helper.absolutePos(BlockPos.ZERO)).add(x, y, 4.5));
        player.setOnGround(onGround);
        return player;
    }

    /** Where the step ends, in the box's own coordinates; fails the test when the step was refused. */
    private static Vec3 step(GameTestHelper helper, ServerPlayer player, Vec3 direction, double max) {
        Vec3 offset = FlashStep.landing(player, direction, max);
        if (offset == null) {
            throw helper.assertionException(Component.literal("the step was refused"));
        }
        return player.position().add(offset).subtract(Vec3.atLowerCornerOf(helper.absolutePos(BlockPos.ZERO)));
    }

    private static void near(GameTestHelper helper, double actual, double expected, String what) {
        if (Math.abs(actual - expected) > 1.0E-3) {
            throw helper.assertionException(Component.literal(what + ": expected " + expected + ", got " + actual));
        }
    }

    private static void check(GameTestHelper helper, boolean ok, String what) {
        if (!ok) {
            throw helper.assertionException(Component.literal(what));
        }
    }

    /** Looking level at a ledge two blocks high: the step climbs onto it. */
    private static void flashStepUp(GameTestHelper helper) {
        ServerPlayer player = stepper(helper, 1.5, 1, true);
        fill(helper, 5, 1, 0, 8, 2, 8, Blocks.STONE);
        Vec3 to = step(helper, player, new Vec3(1, 0, 0), 6);
        near(helper, to.y, 3, "feet on top of the ledge");
        check(helper, to.x > 5, "landed on the ledge, x " + to.x);
        helper.succeed();
    }

    /** Looking level off a two-block drop: the step goes down onto the floor below, the full range. */
    private static void flashStepDown(GameTestHelper helper) {
        ServerPlayer player = stepper(helper, 1.5, 3, true);
        fill(helper, 0, 1, 0, 3, 2, 8, Blocks.STONE);
        Vec3 to = step(helper, player, new Vec3(1, 0, 0), 6);
        near(helper, to.y, 1, "feet on the floor below");
        near(helper, to.x, 7.5, "the full range");
        helper.succeed();
    }

    /** A wall too high to climb: the step stops in front of it, never beyond, and looking a little down changes nothing. */
    private static void flashStepWall(GameTestHelper helper) {
        ServerPlayer player = stepper(helper, 1.5, 1, true);
        fill(helper, 5, 1, 0, 5, 6, 8, Blocks.STONE);
        Vec3 to = step(helper, player, new Vec3(1, -0.2, 0), 7);
        check(helper, to.x <= 5 - 0.3 + 1.0E-6, "stopped short of the wall, x " + to.x);
        check(helper, to.x >= 2.5, "still stepped, x " + to.x);
        near(helper, to.y, 1, "on the floor");
        helper.succeed();
    }

    /** A lava pool ahead: the step lands before it, not in it. */
    private static void flashStepLava(GameTestHelper helper) {
        ServerPlayer player = stepper(helper, 1.5, 1, true);
        fill(helper, 5, 1, 0, 8, 1, 8, Blocks.LAVA);
        Vec3 to = step(helper, player, new Vec3(1, 0, 0), 7);
        check(helper, to.x + 0.3 <= 5 + 1.0E-6, "landed before the lava, x " + to.x);
        helper.succeed();
    }

    /** Walled in: nowhere to stand within reach, so the step is refused. */
    private static void flashStepNowhere(GameTestHelper helper) {
        ServerPlayer player = stepper(helper, 4.5, 1, true);
        fill(helper, 5, 1, 0, 8, 6, 8, Blocks.STONE);
        check(helper, FlashStep.landing(player, new Vec3(1, 0, 0), 6) == null, "a step into solid stone was not refused");
        helper.succeed();
    }

    /** Mid-jump over flat ground: the step lands on the floor, not in the air. */
    private static void flashStepAir(GameTestHelper helper) {
        ServerPlayer player = stepper(helper, 1.5, 3.5, false);
        Vec3 to = step(helper, player, new Vec3(1, 0, 0), 5);
        near(helper, to.y, 1, "feet on the floor");
        near(helper, to.x, 6.5, "the full range");
        helper.succeed();
    }

    // ---------------------------------------------------------------- helpers

    private static Vec3 centre(GameTestHelper helper, int x, int y, int z) {
        return Vec3.atCenterOf(helper.absolutePos(new BlockPos(x, y, z)));
    }

    private static WorldDamage.Region ball(GameTestHelper helper, int x, int y, int z, double r) {
        return WorldDamage.sphere(centre(helper, x, y, z), r, 1.0);
    }

    private static void fill(GameTestHelper helper, int x0, int y0, int z0, int x1, int y1, int z1, Block block) {
        for (BlockPos pos : BlockPos.betweenClosed(x0, y0, z0, x1, y1, z1)) {
            helper.setBlock(pos, block);
        }
    }

    private static int count(GameTestHelper helper, int x0, int y0, int z0, int x1, int y1, int z1, Block block) {
        int n = 0;
        for (BlockPos pos : BlockPos.betweenClosed(x0, y0, z0, x1, y1, z1)) {
            if (helper.getBlockState(pos).is(block)) {
                n++;
            }
        }
        return n;
    }

    private static void assertAll(GameTestHelper helper, int x0, int y0, int z0, int x1, int y1, int z1, Block block, String what) {
        int volume = (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1);
        helper.assertValueEqual(count(helper, x0, y0, z0, x1, y1, z1, block), volume, what);
    }

    /** A detached server player in the given game mode, as in {@code charm.CharmTest}. */
    private static ServerPlayer player(GameTestHelper helper, GameType mode) {
        ServerLevel level = helper.getLevel();
        MinecraftServer server = level.getServer();
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "bleach-test"), false);
        ServerPlayer player = new ServerPlayer(server, level, cookie.gameProfile(), cookie.clientInformation()) {
            @Override
            public GameType gameMode() {
                return mode;
            }

            @Override
            public boolean mayBuild() {
                return !mode.isBlockPlacingRestricted();
            }
        };
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        new ServerGamePacketListenerImpl(server, connection, player, cookie);
        player.setPos(Vec3.atBottomCenterOf(helper.absolutePos(BlockPos.ZERO)).add(0, 8, 0));
        return player;
    }
}
