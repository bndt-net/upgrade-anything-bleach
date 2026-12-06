package com.bleachmod.combat;

import java.util.List;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.mojang.authlib.GameProfile;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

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
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.monster.zombie.Zombie;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game test of the Hollow's soul meal ({@link HollowSoul}): test type {@code bleachmod:hollow_soul}, one check
 * {@code drop_and_eat}. A Hollow's kill leaves a soul; only the killer eats it at first; eating pays spirit XP; gallery
 * mobs, non-player deaths and non-Hollow killers leave none.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class HollowSoulTest extends GameTestInstance {
    public static final MapCodec<HollowSoulTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(HollowSoulTest::data)).apply(i, HollowSoulTest::new));

    private final String check;

    private HollowSoulTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<HollowSoulTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.hollow_soul");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.hollow_soul", check)).append(describeInfo());
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("hollow_soul"), () -> CODEC);
    }

    @Override
    public void run(GameTestHelper helper) {
        if (!check.equals("drop_and_eat")) {
            throw helper.assertionException(Component.literal("Unknown hollow soul check: " + check));
        }
        dropAndEat(helper);
        helper.succeed();
    }

    private static void dropAndEat(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        ServerPlayer killer = hollow(helper);
        ServerPlayer rival = hollow(helper);
        ServerPlayer reaper = player(helper);
        helper.assertTrue(Progression.becomeSoulReaper(reaper), "becomes a Soul Reaper");

        // a Hollow's kill leaves one soul
        Zombie zombie = helper.spawn(EntityTypes.ZOMBIE, new BlockPos(1, 2, 1));
        HollowSoul.onDeath(new LivingDeathEvent(zombie, killer.damageSources().playerAttack(killer)));
        List<HollowSoul> souls = level.getEntitiesOfClass(HollowSoul.class, new AABB(zombie.blockPosition()).inflate(3));
        helper.assertTrue(souls.size() == 1, "one soul left by the Hollow's kill, found " + souls.size());
        HollowSoul soul = souls.get(0);
        helper.assertTrue(soul.xp() == HollowSoul.xpFor(0, zombie.getMaxHealth()) && soul.xp() > 0, "soul pays by max health");

        // only the killer early; never a non-Hollow
        helper.assertFalse(soul.eat(rival), "another Hollow cannot eat it in the first seconds");
        helper.assertFalse(soul.eat(reaper), "a Soul Reaper never eats a soul");
        int before = Progression.get(killer).xp();
        int levelBefore = Progression.get(killer).level();
        helper.assertTrue(soul.eat(killer), "the killer eats it");
        helper.assertFalse(soul.isAlive(), "an eaten soul is gone");
        SoulData after = Progression.get(killer);
        helper.assertTrue(after.level() > levelBefore || after.xp() > before, "eating gave spirit XP");

        // after the killer's window anyone on the Hollow path may eat it
        HollowSoul late = HollowSoul.spawn(level, zombie.position(), killer.getUUID(), 5, 1);
        helper.assertTrue(late != null, "a soul spawns");
        late.setAge(HollowSoul.KILLER_ONLY_TICKS);
        int pointsBefore = CombatAttachments.devoured(rival);
        helper.assertTrue(late.eat(rival), "another Hollow eats it once the killer's window is over");
        helper.assertTrue(CombatAttachments.devoured(rival) == pointsBefore + PathStats.DEVOUR_POINTS[1], "a tier 1 meal gives its Devoured points");

        // none for gallery mobs, non-player deaths or non-Hollow killers
        Zombie exhibit = helper.spawn(EntityTypes.ZOMBIE, new BlockPos(3, 2, 3));
        exhibit.addTag("bleachmod.gallery");
        helper.assertTrue(HollowSoul.soulKiller(exhibit, killer.damageSources().playerAttack(killer)) == null, "no soul for a gallery mob");
        exhibit.removeTag("bleachmod.gallery");
        exhibit.addTag("upgradearsenal.domain_mob");
        helper.assertTrue(HollowSoul.soulKiller(exhibit, killer.damageSources().playerAttack(killer)) == null, "no soul for a Domain mob");
        exhibit.removeTag("upgradearsenal.domain_mob");
        helper.assertTrue(HollowSoul.soulKiller(exhibit, level.damageSources().inWall()) == null, "no soul for a suffocation death");
        helper.assertTrue(HollowSoul.soulKiller(exhibit, reaper.damageSources().playerAttack(reaper)) == null, "no soul for a Soul Reaper's kill");
        helper.assertTrue(HollowSoul.soulKiller(exhibit, killer.damageSources().playerAttack(killer)) == killer, "a plain mob does leave one");
        level.getEntitiesOfClass(HollowSoul.class, new AABB(helper.absolutePos(BlockPos.ZERO)).inflate(16)).forEach(HollowSoul::discard);
    }

    private static ServerPlayer hollow(GameTestHelper helper) {
        ServerPlayer p = player(helper);
        Progression.set(p, Progression.get(p).withPath(SoulData.PATH_HOLLOW).withStage(Stage.SOUL_REAPER));
        helper.assertTrue(Progression.get(p).isHollow(), "a Hollow player");
        return p;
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
        new ServerGamePacketListenerImpl(server, connection, player, cookie);
        player.setPos(Vec3.atBottomCenterOf(helper.absolutePos(BlockPos.ZERO)));
        return player;
    }
}
