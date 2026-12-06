package com.bleachmod.skill;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatItems;
import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.skill.SkillTree.Effect;
import com.bleachmod.skill.SkillTree.Node;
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
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.zombie.Zombie;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of the skill tree, run by {@code gradlew runGameTestServer}: the test type {@code bleachmod:skill}
 * ({@code "check": "<name>"} in {@code data/bleachmod/test_instance/skill/<name>.json}, one file per entry of
 * {@link #CHECKS}). Players are detached server players, as {@code progression.AwakenTest} makes them.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class SkillTest extends GameTestInstance {
    public static final MapCodec<SkillTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(SkillTest::data)).apply(i, SkillTest::new));

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.of(
            "table_is_sound", SkillTest::tableIsSound,
            "stage_gates", SkillTest::stageGates,
            "every_node_applies", SkillTest::everyNodeApplies,
            "soul_reaper_nodes_act", SkillTest::soulReaperNodesAct,
            "old_save_repaired", SkillTest::oldSaveRepaired,
            "quincy_arrow_cost", SkillTest::quincyArrowCost,
            "quincy_nodes_act", SkillTest::quincyNodesAct,
            "fullbringer_nodes_act", SkillTest::fullbringerNodesAct,
            "hollow_nodes_act", SkillTest::hollowNodesAct);

    private final String check;

    private SkillTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<SkillTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.skill");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.skill", check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) {
            throw helper.assertionException(Component.literal("Unknown skill check: " + check));
        }
        body.accept(helper);
        helper.succeed();
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("skill"), () -> CODEC);
    }

    // ---------------------------------------------------------------- the checks

    /**
     * The table reads in order: prerequisites exist, sit on the same tab and wait for no more than the node does; no two
     * nodes share a cell; each tab-0 art has one basic node; every node without a number is a keystone; the Soul
     * Reaper's tab has no Hollow power before the Visored stage, and no branch on tab 0 belongs to a path.
     */
    private static void tableIsSound(GameTestHelper helper) {
        Set<String> cells = new HashSet<>();
        Map<SkillBranch, Integer> roots = new HashMap<>();
        for (Node n : SkillTree.all()) {
            helper.assertTrue(cells.add(n.tab() + ":" + n.x() + ":" + n.y()), n.id() + " shares its cell");
            if (n.requires().isEmpty()) {
                roots.merge(n.branch(), 1, Integer::sum);
            }
            for (String r : n.requires()) {
                Node req = SkillTree.get(r);
                helper.assertTrue(req != null, n.id() + " requires unknown " + r);
                helper.assertValueEqual(req.tab(), n.tab(), n.id() + " requires " + r + " on another tab");
                helper.assertTrue(req.minLevel() <= n.minLevel(), n.id() + " needs a level below its prerequisite " + r);
                helper.assertTrue(req.minStage() <= n.minStage(), n.id() + " needs a stage below its prerequisite " + r);
                helper.assertTrue(req.y() < n.y(), n.id() + " sits above its prerequisite " + r);
            }
            helper.assertTrue(!n.effects().isEmpty() || n.keystone(), n.id() + " has no effect and is no keystone");
            if (n.branch() == SkillBranch.HOLLOW) {
                helper.assertValueEqual(n.minStage(), Stage.VISORED, n.id() + ": Visored nodes wait for the Visored stage");
            }
            if (n.branch() == SkillBranch.SHIKAI || n.branch() == SkillBranch.BANKAI) {
                int stage = n.branch() == SkillBranch.SHIKAI ? Stage.SHIKAI : Stage.BANKAI;
                helper.assertValueEqual(n.minStage(), stage, n.id() + " waits for its section's stage");
            }
            if (n.tab() > 0) {
                helper.assertTrue(Math.abs(n.x() - n.branch().sealX) <= 1, n.id() + " sits in its section's three columns");
                helper.assertTrue(n.minStage() >= sectionStage(n.branch()), n.id() + " waits for its section's stage");
            }
            if (n.tab() == 0) {
                helper.assertValueEqual(n.branch().path, SoulData.PATH_NONE, n.id() + ": tab 0 is open to every path");
            }
        }
        for (SkillBranch b : SkillBranch.values()) {
            helper.assertValueEqual(roots.getOrDefault(b, 0), 1, b.id + " has one basic node");
        }
        // every power tab about as big as an Upgrade Anything tree (median 16): the Soul Reaper's without Visored
        helper.assertValueEqual((int) SkillTree.onTab(1).stream().filter(n -> n.branch() != SkillBranch.HOLLOW).count(), 16,
                "Soul Reaper nodes");
        for (int tab = 2; tab <= 4; tab++) {
            helper.assertValueEqual(SkillTree.onTab(tab).size(), 16, "nodes on tab " + tab);
        }
        helper.assertFalse(SkillBranch.HOLLOW.shownAt(Stage.BANKAI, false), "Visored is hidden at the Bankai stage");
        helper.assertTrue(SkillBranch.HOLLOW.shownAt(Stage.VISORED, false), "Visored shows at the Visored stage");
        helper.assertTrue(SkillBranch.HOLLOW.shownAt(Stage.SOUL_REAPER, true), "Creative shows Visored");
    }

    /** Shikai and Bankai nodes wait for their stage (Creative skips it), Visored nodes for the Visored stage. */
    private static void stageGates(GameTestHelper helper) {
        ServerPlayer p = soulReaper(helper, GameType.SURVIVAL, Stage.SOUL_REAPER, 50);
        Node shikai = SkillTree.get("zp_shikai");
        helper.assertTrue(Skills.buy(p, "zj_bond") == null, "Jinzen is sold at stage 1");
        helper.assertTrue(Skills.buy(p, "as_bond") == null, "the Asauchi section is sold at stage 1");
        helper.assertValueEqual(Skills.lock(p, shikai), Skills.Lock.STAGE, "Shikai Mastery waits for the Shikai stage");
        helper.assertTrue(Skills.buy(p, "zp_shikai") != null, "Shikai Mastery is refused at stage 1");
        setSoul(p, Progression.get(p).withStage(Stage.SHIKAI));
        helper.assertTrue(Skills.buy(p, "zp_shikai") == null, "Shikai Mastery is sold at the Shikai stage");
        helper.assertValueEqual(Skills.lock(p, SkillTree.get("zp_bankai")), Skills.Lock.STAGE, "Bankai Mastery waits for Bankai");
        setSoul(p, Progression.get(p).withStage(Stage.BANKAI));
        helper.assertTrue(Skills.buy(p, "zp_bankai") == null, "Bankai Mastery is sold at the Bankai stage");
        helper.assertValueEqual(Skills.lock(p, SkillTree.get("hl_endure")), Skills.Lock.STAGE, "Visored nodes wait at the Bankai stage");
        setSoul(p, Progression.get(p).withStage(Stage.VISORED));
        helper.assertValueEqual(Skills.lock(p, SkillTree.get("hl_endure")), Skills.Lock.NONE, "Visored nodes are sold at the Visored stage");

        ServerPlayer creative = soulReaper(helper, GameType.CREATIVE, Stage.SOUL_REAPER, 50);
        helper.assertTrue(Skills.buy(creative, "zj_bond") == null, "creative: Jinzen");
        helper.assertValueEqual(Skills.lock(creative, shikai), Skills.Lock.NONE, "creative skips the stage");
        helper.assertValueEqual(Skills.lock(creative, SkillTree.get("zp_burst")), Skills.Lock.REQUIRES, "creative keeps the prerequisites");
    }

    /**
     * Every node does something: for each path, a player on it with every rank of the shared tab and of its own tab
     * (Kansho for the Kido doctrine) gets a non-neutral {@link Skills#bonus} for every stat of every node, an attribute
     * modifier for every attribute node, and every keystone working.
     */
    private static void everyNodeApplies(GameTestHelper helper) {
        for (int path = SoulData.PATH_SOUL_REAPER; path <= SoulData.MAX_PATH; path++) {
            ServerPlayer p = player(helper, GameType.SURVIVAL);
            Progression.awaken(p);
            setSoul(p, Progression.get(p).withPath(path).withStage(Stage.VISORED).withLevel(Progression.MAX_LEVEL)
                    .withRelease(1).withMasked(path == SoulData.PATH_SOUL_REAPER));
            Map<String, Integer> ranks = new HashMap<>();
            for (Node n : SkillTree.all()) {
                if (n.branch().openTo(path) && !n.id().equals("kd_incant")) {
                    ranks.put(n.id(), n.maxRank());
                }
            }
            p.setData(SkillInit.SKILLS, new SkillData(ranks));
            p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(CombatItems.ASAUCHI.get())); // the sealed sword (Light Blade)
            SkillEffects.refresh(p);
            for (Node n : SkillTree.all()) {
                if (!ranks.containsKey(n.id())) {
                    continue;
                }
                // a node tied to a release is checked in that release (Shikai, Bankai, or sealed), and only there
                int release = n.inRelease() >= 0 ? n.inRelease() : 1;
                if (Progression.get(p).release() != release) {
                    setSoul(p, Progression.get(p).withRelease(release));
                    SkillEffects.refresh(p);
                }
                helper.assertTrue(Skills.has(p, n.id()), "path " + path + ": " + n.id() + " is active");
                for (Effect e : n.effects()) {
                    SkillStat stat = e.stat();
                    if (stat == SkillStat.REISHI_GATHER) {
                        continue; // folded into REIATSU_REGEN in Reishi-dense dimensions only
                    }
                    float v = Skills.bonus(p, stat);
                    helper.assertTrue(stat.mult ? v != 1f : v != 0f, "path " + path + ": " + n.id() + " changes " + stat);
                    Holder<Attribute> attr = SkillEffects.attributeOf(stat);
                    if (attr != null) {
                        AttributeInstance inst = p.getAttribute(attr);
                        helper.assertTrue(inst != null && inst.getModifier(SkillEffects.modifierId(stat)) != null,
                                "path " + path + ": " + n.id() + " puts its modifier on " + stat);
                    }
                }
            }
        }
    }

    /**
     * The Soul Reaper's own nodes act, each in its own release only: the Asauchi section while sealed, the Shikai section
     * in Shikai, the Bankai section in Bankai; and the keystones (Inner World, Call the Name, Bankai Burst).
     */
    private static void soulReaperNodesAct(GameTestHelper helper) {
        ServerPlayer p = soulReaper(helper, GameType.SURVIVAL, Stage.BANKAI, 40);
        Map<String, Integer> ranks = new HashMap<>();
        for (Node n : SkillTree.all()) {
            if (n.tab() == 1 && n.branch() != SkillBranch.HOLLOW) {
                ranks.put(n.id(), n.maxRank());
            }
        }
        p.setData(SkillInit.SKILLS, new SkillData(ranks));
        p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(CombatItems.ASAUCHI.get()));
        // Asauchi (sealed): Jinzen, the bond, the sealed blade
        p.setShiftKeyDown(true);
        helper.assertValueEqual(SkillEffects.jinzenGain(p, Progression.get(p), true), 1.0f, "Jinzen at two ranks");
        helper.assertValueEqual(SkillEffects.jinzenGain(p, Progression.get(p), false), 0f, "no Jinzen while moving");
        p.setShiftKeyDown(false);
        near(helper, Skills.bonus(p, SkillStat.IMPRINT_GAIN), 1.3f, "Asauchi Bond: Imprint +30%");
        near(helper, Skills.bonus(p, SkillStat.SEALED_DAMAGE), 1.06f, "Sealed Edge: +6% while sealed");
        SkillEffects.refresh(p);
        helper.assertTrue(p.getAttribute(Attributes.ATTACK_SPEED).getModifier(SkillEffects.modifierId(SkillStat.SEALED_SPEED)) != null,
                "Light Blade speeds the sealed sword");
        // Shikai: release-bound numbers count only in Shikai (Steady Release is not bought: these are the section's own)
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 1f, "sealed: no release upkeep cut");
        setSoul(p, Progression.get(p).withRelease(1));
        SkillEffects.refresh(p);
        helper.assertTrue(p.getAttribute(Attributes.ATTACK_SPEED).getModifier(SkillEffects.modifierId(SkillStat.SEALED_SPEED)) == null,
                "Light Blade stops once released");
        near(helper, Skills.bonus(p, SkillStat.SEALED_DAMAGE), 1f, "Sealed Edge stops once released");
        near(helper, Skills.bonus(p, SkillStat.FORM_MELEE), 1.06f, "Shikai Mastery: +6% released");
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 0.92f, "Shikai Control: -8% upkeep in Shikai");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_DAMAGE), 1.06f, "Shikai Technique: +6% in Shikai");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COST), 0.92f, "Shikai Economy: -8% in Shikai");
        near(helper, Skills.bonus(p, SkillStat.FLASH_COST), 0.8f, "Released Shunpo: -20% in Shikai");
        near(helper, Skills.bonus(p, SkillStat.FORM_SPEED), 0f, "no Bankai Speed in Shikai");
        // Bankai: its own upkeep, technique and speed; the Shikai numbers stop
        setSoul(p, Progression.get(p).withRelease(2));
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 0.88f, "Bankai Endurance: -12% upkeep in Bankai");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_DAMAGE), 1.06f, "Bankai Technique: +6% in Bankai");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COST), 1f, "Shikai Economy stops in Bankai");
        near(helper, Skills.bonus(p, SkillStat.FLASH_COST), 1f, "Released Shunpo stops in Bankai");
        SkillEffects.refresh(p);
        helper.assertTrue(p.getAttribute(Attributes.MOVEMENT_SPEED).getModifier(SkillEffects.modifierId(SkillStat.FORM_SPEED)) != null,
                "Bankai Speed in Bankai");
        var src = p.damageSources().generic();
        near(helper, SkillEffects.takenFactor(p, src), 0.88f, "Bankai Mastery at three ranks");
        // keystones
        long now = helper.getLevel().getGameTime();
        helper.assertValueEqual(SkillEffects.nameFactor(p, now), 1f, "no Call the Name before a release");
        SkillEffects.called(p, now);
        near(helper, SkillEffects.nameFactor(p, now + SkillTree.NAME_TICKS), 1.15f, "Call the Name: +15% after a release");
        helper.assertValueEqual(SkillEffects.nameFactor(p, now + SkillTree.NAME_TICKS + 1), 1f, "Call the Name ends");
        p.setHealth(p.getMaxHealth() * 0.2f);
        helper.assertTrue(SkillEffects.innerWorld(p, now), "Inner World holds a wounded wielder");
        helper.assertTrue(p.hasEffect(MobEffects.RESISTANCE), "Inner World gives Resistance");
        helper.assertFalse(SkillEffects.innerWorld(p, now + 20), "Inner World waits for its cooldown");
        ServerLevel level = helper.getLevel();
        Zombie zombie = helper.spawn(EntityTypes.ZOMBIE, new BlockPos(2, 1, 1));
        p.setPos(Vec3.atBottomCenterOf(helper.absolutePos(new BlockPos(1, 1, 1))));
        float before = zombie.getHealth();
        SkillEffects.burst(level, p);
        helper.assertTrue(zombie.getHealth() < before, "Bankai Burst hurts a foe within its radius");
        zombie.discard();
    }

    /** The stage a path section opens at: the bow, Soul of Matter and the Hollow at once, then one section a stage. */
    private static int sectionStage(SkillBranch b) {
        return switch (b) {
            case SHIKAI, BLUT, CLAD, ADJUCHAS -> Stage.SHIKAI;
            case BANKAI, VOLLSTANDIG, COMPLETED, ARRANCAR -> Stage.BANKAI;
            case HOLLOW, RESURRECCION -> Stage.VISORED;
            default -> 0;
        };
    }

    /**
     * Quincy: the bow and Blut act at all times, Vollstandig's numbers only in Vollstandig; Ginrei Kojaku's every fifth
     * Heilig Pfeil on one foe; Sklaverei; and a Blut node at stage 1 waits for Ginrei Kojaku by that name.
     */
    private static void quincyNodesAct(GameTestHelper helper) {
        ServerPlayer young = player(helper, GameType.SURVIVAL);
        Progression.awaken(young);
        setSoul(young, Progression.get(young).withPath(SoulData.PATH_QUINCY).withStage(Stage.SOUL_REAPER).withLevel(25));
        helper.assertValueEqual(Skills.lock(young, SkillTree.get("qc_vene")), Skills.Lock.STAGE, "Blut waits for stage 2");
        helper.assertValueEqual(Skills.stageKey(SkillTree.get("qc_vene")), "stage.bleachmod.quincy.2", "named Ginrei Kojaku");
        helper.assertValueEqual(Skills.stageKey(SkillTree.get("zp_shikai")), Stage.key(Stage.SHIKAI), "Soul Reaper stage names");

        ServerPlayer p = pathPlayer(helper, SoulData.PATH_QUINCY, 2);
        near(helper, Skills.bonus(p, SkillStat.ARROW_COST), 0.7f, "Light Arrows: -30%");
        near(helper, Skills.bonus(p, SkillStat.FLASH_COST), 0.84f, "Hirenkyaku: -16%");
        near(helper, Skills.bonus(p, SkillStat.ARROW_DAMAGE), 1.08f, "Blut Arterie: +8%");
        near(helper, Skills.bonus(p, SkillStat.BLUT_VENE_DRAIN), 0.7f, "Blut Vene: -30% drain");
        near(helper, Skills.bonus(p, SkillStat.SEELE_DAMAGE), 1.12f, "Seele Schneider Edge: +12%");
        near(helper, Skills.bonus(p, SkillStat.HEALTH), 2f, "Blut Veins: +2 health");
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 1f, "no Halo outside Vollstandig");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COST), 1f, "no Reishi Absorption outside Vollstandig");
        near(helper, Skills.bonus(p, SkillStat.FORM_SPEED), 0f, "no Wings of Light outside Vollstandig");
        var src = p.damageSources().generic();
        near(helper, SkillEffects.takenFactor(p, src), 1f, "no Mantle outside Vollstandig");
        setSoul(p, Progression.get(p).withRelease(2));
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 0.88f, "Halo: -12% upkeep in Vollstandig");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COST), 0.92f, "Reishi Absorption: -8% in Vollstandig");
        near(helper, Skills.bonus(p, SkillStat.FORM_SPEED), 0.1f, "Wings of Light: +10% in Vollstandig");
        near(helper, SkillEffects.takenFactor(p, src), 0.92f, "Mantle of Light: -8% taken in Vollstandig");
        // Ginrei Kojaku: the fifth hit in a row on one foe, then the count starts again; a new foe resets it
        for (int i = 1; i <= 4; i++) {
            near(helper, SkillEffects.kojaku(p, 7), 1f, "Kojaku hit " + i);
        }
        near(helper, SkillEffects.kojaku(p, 7), 1f + SkillTree.KOJAKU_BONUS, "Kojaku: the fifth Heilig Pfeil hits harder");
        near(helper, SkillEffects.kojaku(p, 7), 1f, "Kojaku counts again");
        for (int i = 1; i <= 3; i++) {
            SkillEffects.kojaku(p, 7);
        }
        near(helper, SkillEffects.kojaku(p, 8), 1f, "another foe starts the count again");
        // Sklaverei: entering Vollstandig hurts foes around and gives Reiatsu back for each
        Zombie zombie = helper.spawn(EntityTypes.ZOMBIE, new BlockPos(2, 1, 1));
        setSoul(p, Progression.get(p).withReiatsu(0f));
        float before = zombie.getHealth();
        helper.assertTrue(SkillEffects.formKeystone(helper.getLevel(), p), "Sklaverei fires");
        helper.assertTrue(zombie.getHealth() < before, "Sklaverei hurts a foe in reach");
        near(helper, Progression.get(p).reiatsu(), SkillTree.SKLAVEREI_GAIN, "Sklaverei: Reiatsu for the one foe");
        zombie.discard();
    }

    /**
     * Fullbringer: Soul of Matter at all times, Clad's numbers in the Clad form, Completed's in the Completed form; Own
     * Fullbring on the attribute of the player's own Fullbring; Fragment Hunter and True Fullbring.
     */
    private static void fullbringerNodesAct(GameTestHelper helper) {
        ServerPlayer p = pathPlayer(helper, SoulData.PATH_FULLBRINGER, 3);
        near(helper, Skills.bonus(p, SkillStat.FULLBRING_DAMAGE), 1.12f, "Fullbring Force: +12%");
        near(helper, Skills.bonus(p, SkillStat.BRINGER_CHAIN), 2f, "Bringer Light: +2 steps");
        near(helper, Skills.bonus(p, SkillStat.SOUL_PULL_RANGE), 4f, "Long Pull: +4 blocks");
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 1f, "no upkeep cut out of form");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COOLDOWN), 1f, "no Fighting Rhythm out of form");
        SkillEffects.ownFullbring(p);
        helper.assertTrue(ownModifier(p) == null, "no Own Fullbring out of form");
        // Clad
        setSoul(p, Progression.get(p).withRelease(1));
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 0.9f, "Steady Clad: -10% upkeep in Clad");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COOLDOWN), 0.9f, "Fighting Rhythm: -10% in Clad");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COST), 1f, "no Bound Reishi in Clad");
        SkillEffects.ownFullbring(p);
        var own = ownModifier(p);
        double want = switch (com.bleachmod.combat.FullbringKind.of(p)) {
            case SCAFFOLD -> 2 * SkillTree.OWN_SCAFFOLD_REACH;
            case GIANT -> 2 * SkillTree.OWN_GIANT_TOUGHNESS;
            case BOOTS -> 2 * SkillTree.OWN_BOOTS_SPEED;
        };
        helper.assertTrue(own != null && Math.abs(own.amount() - want) < 1e-6, "Own Fullbring follows the player's Fullbring");
        // Completed
        setSoul(p, Progression.get(p).withRelease(2));
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 0.88f, "Completed Will: -12% upkeep");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COST), 0.92f, "Bound Reishi: -8%");
        near(helper, Skills.bonus(p, SkillStat.TECHNIQUE_COOLDOWN), 1f, "Fighting Rhythm is Clad only");
        near(helper, SkillEffects.takenFactor(p, p.damageSources().generic()), 0.92f, "Hardened Form: -8% taken");
        p.setHealth(4f);
        helper.assertTrue(SkillEffects.formKeystone(helper.getLevel(), p), "True Fullbring fires");
        helper.assertTrue(p.getHealth() > 4f && p.hasEffect(MobEffects.ABSORPTION), "True Fullbring heals and shields");
        // Fragment Hunter: Reiatsu for a Hollow, nothing for a zombie
        setSoul(p, Progression.get(p).withReiatsu(0f));
        Zombie zombie = helper.spawn(EntityTypes.ZOMBIE, new BlockPos(2, 1, 1));
        helper.assertFalse(SkillEffects.fed(p, zombie), "a zombie feeds nobody");
        zombie.discard();
        LivingEntity hollow = hollow(helper);
        helper.assertTrue(SkillEffects.fed(p, hollow), "Fragment Hunter feeds on a Hollow");
        near(helper, Progression.get(p).reiatsu(), SkillTree.HUNT_REIATSU, "Fragment Hunter's Reiatsu");
        hollow.discard();
    }

    /**
     * Hollow: the beast's, the Adjuchas' and the Arrancar's numbers at all times, Resurreccion's in Resurreccion only;
     * Pesquisa, Ravenous and Release Roar.
     */
    private static void hollowNodesAct(GameTestHelper helper) {
        ServerPlayer p = pathPlayer(helper, SoulData.PATH_HOLLOW, 4);
        near(helper, Skills.bonus(p, SkillStat.FLASH_COST), 0.8f, "Beast Lunge: -20%");
        near(helper, Skills.bonus(p, SkillStat.CERO_DAMAGE), 1.12f, "Cero Control: +12%");
        near(helper, Skills.bonus(p, SkillStat.CERO_COST), 0.9f, "Cero Efficiency: -10%");
        near(helper, Skills.bonus(p, SkillStat.HEALTH), 2f, "Thick Hide: +2 health");
        near(helper, Skills.bonus(p, SkillStat.BALA_COST), 0.9f, "Bala: -10%");
        near(helper, Skills.bonus(p, SkillStat.HIERRO_DRAIN), 0.8f, "Hierro: -20% drain");
        near(helper, Skills.bonus(p, SkillStat.DESCORRER_COOLDOWN), 0.5f, "Descorrer: -50%");
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 1f, "no upkeep cut out of Resurreccion");
        near(helper, Skills.bonus(p, SkillStat.FORM_SPEED), 0f, "no Released Speed out of Resurreccion");
        setSoul(p, Progression.get(p).withRelease(2));
        near(helper, Skills.bonus(p, SkillStat.RELEASE_UPKEEP), 0.88f, "Unchained Form: -12% upkeep");
        near(helper, Skills.bonus(p, SkillStat.FORM_SPEED), 0.1f, "Released Speed: +10%");
        // Pesquisa and Release Roar
        Zombie zombie = helper.spawn(EntityTypes.ZOMBIE, new BlockPos(2, 1, 1));
        helper.assertTrue(SkillEffects.pesquisa(p) >= 1 && zombie.hasEffect(MobEffects.GLOWING), "Pesquisa shows a foe");
        float before = zombie.getHealth();
        helper.assertTrue(SkillEffects.formKeystone(helper.getLevel(), p), "Release Roar fires");
        helper.assertTrue(zombie.getHealth() < before && zombie.hasEffect(MobEffects.SLOWNESS), "Release Roar hurts and slows");
        zombie.discard();
        // Ravenous: a Hollow killed under half health heals
        LivingEntity hollow = hollow(helper);
        p.setHealth(p.getMaxHealth() * 0.3f);
        float health = p.getHealth();
        helper.assertTrue(SkillEffects.fed(p, hollow), "Ravenous feeds on a Hollow");
        near(helper, p.getHealth(), health + SkillTree.RAVENOUS_HEAL, "Ravenous heals");
        p.setHealth(p.getMaxHealth());
        helper.assertFalse(SkillEffects.fed(p, hollow), "Ravenous waits for half health");
        hollow.discard();
    }

    /** A player on {@code path} at the last stage and level 50 with every rank of tab {@code tab}, at (1, 1, 1). */
    private static ServerPlayer pathPlayer(GameTestHelper helper, int path, int tab) {
        ServerPlayer p = player(helper, GameType.SURVIVAL);
        Progression.awaken(p);
        setSoul(p, Progression.get(p).withPath(path).withStage(Stage.VISORED).withLevel(50).withRelease(0));
        Map<String, Integer> ranks = new HashMap<>();
        for (Node n : SkillTree.onTab(tab)) {
            ranks.put(n.id(), n.maxRank());
        }
        p.setData(SkillInit.SKILLS, new SkillData(ranks));
        p.setPos(Vec3.atBottomCenterOf(helper.absolutePos(new BlockPos(1, 1, 1))));
        return p;
    }

    private static net.minecraft.world.entity.ai.attributes.AttributeModifier ownModifier(ServerPlayer p) {
        for (Holder<Attribute> a : List.of(Attributes.ENTITY_INTERACTION_RANGE, Attributes.ARMOR_TOUGHNESS, Attributes.MOVEMENT_SPEED)) {
            var m = p.getAttribute(a).getModifier(SkillEffects.ownFullbringId());
            if (m != null) {
                return m;
            }
        }
        return null;
    }

    /** Some creature of the Hollow tag, spawned in the test area. */
    private static LivingEntity hollow(GameTestHelper helper) {
        for (Holder<EntityType<?>> h : BuiltInRegistries.ENTITY_TYPE.getTagOrEmpty(ModKeys.HOLLOWS)) {
            if (helper.spawn(h.value(), new BlockPos(3, 1, 3)) instanceof LivingEntity e) {
                return e;
            }
        }
        throw helper.assertionException(Component.literal("no creature in the Hollow tag"));
    }

    private static void near(GameTestHelper helper, float value, float expected, String what) {
        helper.assertTrue(Math.abs(value - expected) < 1e-4f, what + " (got " + value + ")");
    }

    /**
     * Heilig Pfeil ({@code qc_pfeil}) lowers the bow's shot cost, the ARROW_COST that PathTechniques.use multiplies
     * arrow techniques (Heilig Pfeil, Seele Schneider shot) by, 10% a rank, and touches neither arrow damage nor other
     * techniques' cost.
     */
    private static void quincyArrowCost(GameTestHelper helper) {
        ServerPlayer p = player(helper, GameType.SURVIVAL);
        Progression.awaken(p);
        setSoul(p, Progression.get(p).withPath(SoulData.PATH_QUINCY).withStage(Stage.SOUL_REAPER).withLevel(0));
        helper.assertValueEqual(Skills.bonus(p, SkillStat.ARROW_COST), 1f, "no discount without the node");
        p.setData(SkillInit.SKILLS, new SkillData(Map.of("qc_pfeil", 1)));
        helper.assertTrue(Math.abs(Skills.bonus(p, SkillStat.ARROW_COST) - 0.9f) < 1e-4f, "one rank: arrows cost 10% less");
        p.setData(SkillInit.SKILLS, new SkillData(Map.of("qc_pfeil", 3)));
        helper.assertTrue(Math.abs(Skills.bonus(p, SkillStat.ARROW_COST) - 0.7f) < 1e-4f, "three ranks: arrows cost 30% less");
        helper.assertValueEqual(Skills.bonus(p, SkillStat.ARROW_DAMAGE), 1f, "Heilig Pfeil does not change arrow damage");
        helper.assertValueEqual(Skills.bonus(p, SkillStat.TECHNIQUE_COST), 1f, "Heilig Pfeil does not change technique cost");
        // a Soul Reaper holding the same ranks gets nothing: the node is on the Quincy's tab
        setSoul(p, Progression.get(p).withPath(SoulData.PATH_SOUL_REAPER));
        helper.assertValueEqual(Skills.bonus(p, SkillStat.ARROW_COST), 1f, "no discount off the Quincy path");
    }

    /**
     * An old save is repaired: ranks that still fit stay, the rest are refunded. A Visored node bought at level 40
     * before the Visored stage is refunded; a removed id (Devour) counts for nothing; a node whose new prerequisite is
     * missing is refunded with whatever needed it; a non-Soul Reaper's old "Zanpakuto Bond" (now Jinzen) is refunded;
     * a Hollow's node moved under a new prerequisite or a later stage is refunded.
     */
    private static void oldSaveRepaired(GameTestHelper helper) {
        ServerPlayer p = soulReaper(helper, GameType.SURVIVAL, Stage.BANKAI, 40);
        Map<String, Integer> old = new HashMap<>();
        old.put("zj_bond", 2);          // kept: a Soul Reaper's Jinzen
        old.put("hl_instinct", 2);      // refunded: Visored only now
        old.put("hl_devour", 2);        // gone from the table: never counted
        old.put("kd_pool", 1);
        old.put("kd_regen", 3);
        old.put("kd_incant", 3);        // kept: now needs Deep Reserves, which is there
        old.put("kd_danku", 2);         // refunded: now needs Reiraku, which is not
        old.put("kd_kaido", 1);         // refunded: needs Danku
        old.put("hk_conditioning", 1);
        old.put("hk_fist", 1);
        old.put("hk_throw", 2);
        old.put("x_shunko", 1);         // kept: now a Hakuda node after Throw
        p.setData(SkillInit.SKILLS, new SkillData(old));
        int spentBefore = Skills.pointsSpent(p);
        int refunded = Skills.repair(p);
        helper.assertValueEqual(refunded, 2 + 2 + 3, "points refunded (Hollow Instinct, Danku, Kaido)");
        helper.assertValueEqual(Skills.pointsSpent(p), spentBefore - refunded, "points spent after the repair");
        for (String kept : List.of("zj_bond", "kd_pool", "kd_regen", "kd_incant", "hk_conditioning", "hk_fist", "hk_throw", "x_shunko")) {
            helper.assertTrue(Skills.rank(p, kept) > 0, kept + " is kept");
        }
        for (String gone : List.of("hl_instinct", "kd_danku", "kd_kaido")) {
            helper.assertValueEqual(Skills.rank(p, gone), 0, gone + " is refunded");
        }
        helper.assertValueEqual(Skills.repair(p), 0, "a second repair changes nothing");

        ServerPlayer quincy = player(helper, GameType.SURVIVAL);
        Progression.awaken(quincy);
        setSoul(quincy, Progression.get(quincy).withPath(SoulData.PATH_QUINCY).withLevel(20));
        quincy.setData(SkillInit.SKILLS, new SkillData(Map.of("zj_bond", 2, "zj_basics", 1)));
        helper.assertValueEqual(Skills.repair(quincy), 2, "a Quincy's old Zanpakuto Bond is refunded");
        helper.assertValueEqual(Skills.rank(quincy, "zj_basics"), 1, "a Quincy keeps the shared nodes");

        // the Hollow tab's sections (2026-12-05): Bala now hangs under Hierro, Gran Rey Cero waits for Resurreccion
        ServerPlayer hollow = player(helper, GameType.SURVIVAL);
        Progression.awaken(hollow);
        setSoul(hollow, Progression.get(hollow).withPath(SoulData.PATH_HOLLOW).withStage(Stage.BANKAI).withLevel(35));
        hollow.setData(SkillInit.SKILLS, new SkillData(Map.of("ar_devour", 2, "ar_cero", 3, "ar_bala", 2, "ar_granrey", 1)));
        helper.assertValueEqual(Skills.repair(hollow), 3, "Bala without Hierro and an early Gran Rey Cero are refunded");
        helper.assertValueEqual(Skills.rank(hollow, "ar_cero"), 3, "Cero Control is kept at the Arrancar stage");
    }

    // ---------------------------------------------------------------- helpers

    private static void setSoul(ServerPlayer p, SoulData data) {
        Progression.set(p, data);
    }

    /** An awakened Soul Reaper at {@code stage} and {@code level}. */
    private static ServerPlayer soulReaper(GameTestHelper helper, GameType mode, int stage, int level) {
        ServerPlayer p = player(helper, mode);
        Progression.awaken(p);
        setSoul(p, Progression.get(p).withPath(SoulData.PATH_SOUL_REAPER).withStage(stage).withLevel(level));
        return p;
    }

    /** A detached server player, as {@code progression.AwakenTest} makes one. */
    private static ServerPlayer player(GameTestHelper helper, GameType mode) {
        ServerLevel level = helper.getLevel();
        MinecraftServer server = level.getServer();
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "skill-test"), false);
        ServerPlayer player = new ServerPlayer(server, level, cookie.gameProfile(), cookie.clientInformation()) {
            @Override
            public GameType gameMode() {
                return mode;
            }
        };
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        new ServerGamePacketListenerImpl(server, connection, player, cookie);
        player.setPos(Vec3.atBottomCenterOf(helper.absolutePos(BlockPos.ZERO)));
        return player;
    }
}
