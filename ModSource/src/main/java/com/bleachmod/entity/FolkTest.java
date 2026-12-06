package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.TestData;
import net.minecraft.gametest.framework.TestEnvironmentDefinition;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.storage.loot.LootTable;
import net.neoforged.fml.ModList;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.zombie.Zombie;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of the people of the sites ({@link FolkEntity}), run by {@code gradlew runGameTestServer}: test type
 * {@code bleachmod:folk}, {@code "check": "<name>"} in {@code data/bleachmod/test_instance/folk/<name>.json}.
 * <ul>
 * <li>{@code stats}: each of the six spawns as a FolkEntity with its NpcKind's size, health, attack, armour, speed and
 * pressure rating, and a spawn egg.</li>
 * <li>{@code stance}: the townsfolk never take a target; the fighters only answer a blow (and the Quincy also hunts
 * Hollows); Kukaku cannot be hurt, the doctor can; the pit master is a tier-3 Hollow.</li>
 * <li>{@code spar}: Shinji puts his mask on (released model, stronger), and at 0 health yields instead of dying.</li>
 * <li>{@code boss_insight}: the Awakening Insight table ({@link BossInsight}) has its one pool, conditional on Upgrade
 * Arsenal ({@code neoforge:mod_loaded}), killed by a player, 10%; the pool loads exactly when Upgrade Arsenal and its
 * item are there; Menos and up and the boss-bar NPCs count, ordinary Hollows, the pit master, Domain mobs and pit
 * fighters do not.</li>
 * </ul>
 * Placement in the sites is checked by the Structure lane's {@code bleachmod:site_people} test.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class FolkTest extends GameTestInstance {
    public static final MapCodec<FolkTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(FolkTest::data)).apply(i, FolkTest::new));

    /** The six kinds, in the order of Design/Structures.md "People in the sites". */
    static final List<NpcKind> FOLK = List.of(NpcKind.VISORED_SHINJI, NpcKind.XCUTION_GINJO, NpcKind.QUINCY_WANDERER, NpcKind.PIT_MASTER,
            NpcKind.KUKAKU_SHIBA, NpcKind.CLINIC_DOCTOR);

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.of(
            "stats", FolkTest::stats,
            "stance", FolkTest::stance,
            "spar", FolkTest::spar,
            "boss_insight", FolkTest::bossInsight);

    private final String check;

    private FolkTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<FolkTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.literal("Bleach people of the sites");
    }

    @Override
    public Component describe() {
        return describeType().append(Component.literal(" " + check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) throw helper.assertionException(Component.literal("Unknown folk check: " + check));
        body.accept(helper);
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("folk"), () -> CODEC);
    }

    private static FolkEntity spawn(GameTestHelper helper, NpcKind kind, List<String> wrong) {
        EntityType<NpcEntity> type = EntityInit.npcType(kind);
        NpcEntity e = helper.spawn(type, new BlockPos(1, 1, 1));
        if (e instanceof FolkEntity f) return f;
        wrong.add(kind.id + " is " + e.getClass().getSimpleName() + ", not a FolkEntity");
        e.discard();
        return null;
    }

    private static void fail(GameTestHelper helper, List<String> wrong) {
        helper.killAllEntities();
        if (!wrong.isEmpty()) throw helper.assertionException(Component.literal(String.join("; ", wrong)));
        helper.succeed();
    }

    private static void stats(GameTestHelper helper) {
        List<String> wrong = new ArrayList<>();
        for (NpcKind k : FOLK) {
            if (!k.isFolk()) wrong.add(k.id + " is not marked as folk");
            FolkEntity f = spawn(helper, k, wrong);
            if (f == null) continue;
            if (f.kind() != k) wrong.add(k.id + " reads its kind as " + f.kind().id);
            if (Math.abs(f.getBbWidth() - k.width) > 1e-4 || Math.abs(f.getBbHeight() - k.height) > 1e-4) {
                wrong.add(k.id + " is " + f.getBbWidth() + " x " + f.getBbHeight());
            }
            base(f, Attributes.MAX_HEALTH, k.health, k.id + " health", wrong);
            base(f, Attributes.ATTACK_DAMAGE, k.attack, k.id + " attack", wrong);
            base(f, Attributes.ARMOR, k.armour, k.id + " armour", wrong);
            base(f, Attributes.MOVEMENT_SPEED, k.speed, k.id + " speed", wrong);
            // full health (the max may differ from the base: the balance config scales Hollow-tagged kinds, the pit master)
            if (Math.abs(f.getHealth() - f.getMaxHealth()) > 1e-4) wrong.add(k.id + " spawns at " + f.getHealth() + " of " + f.getMaxHealth() + " health");
            if (SpiritPressure.rating(f) != k.pressure) wrong.add(k.id + " pressure " + SpiritPressure.rating(f) + ", not " + k.pressure);
            if (!BuiltInRegistries.ITEM.containsKey(BleachMod.id(k.eggId()))) wrong.add(k.id + " has no spawn egg");
            if (!f.modelKey().equals(k.id)) wrong.add(k.id + " draws model " + f.modelKey());
            if (f.removeWhenFarAway(1e9)) wrong.add(k.id + " may despawn");
        }
        fail(helper, wrong);
    }

    private static void base(LivingEntity e, Holder<Attribute> attribute, double want, String what, List<String> wrong) {
        var inst = e.getAttribute(attribute);
        if (inst == null) wrong.add(what + " missing");
        else if (Math.abs(inst.getBaseValue() - want) > 1e-6) wrong.add(what + " " + inst.getBaseValue() + ", not " + want);
    }

    private static void stance(GameTestHelper helper) {
        List<String> wrong = new ArrayList<>();
        Zombie zombie = helper.spawn(net.minecraft.world.entity.EntityTypes.ZOMBIE, new BlockPos(3, 1, 3));
        zombie.setNoAi(true);
        for (NpcKind k : FOLK) {
            FolkEntity f = spawn(helper, k, wrong);
            if (f == null) continue;
            f.setNoAi(true);
            List<Class<?>> goals = f.targetGoalTypes();
            boolean hunts = goals.contains(NearestAttackableTargetGoal.class);
            boolean answers = goals.contains(HurtByTargetGoal.class);
            if (k.peaceful()) {
                if (!goals.isEmpty()) wrong.add(k.id + " (townsfolk) has target goals " + goals);
                f.setTarget(zombie);
                if (f.getTarget() != null) wrong.add(k.id + " (townsfolk) took a target");
            } else {
                if (!answers) wrong.add(k.id + " does not fight back");
                if (hunts != (k == NpcKind.QUINCY_WANDERER)) wrong.add(k.id + (hunts ? " starts fights" : " (Quincy) does not hunt Hollows"));
                f.setTarget(zombie);
                if (f.getTarget() != zombie) wrong.add(k.id + " cannot take a target");
                f.setTarget(null);
            }
            float before = f.getHealth();
            boolean hurt = f.hurtServer(helper.getLevel(), helper.getLevel().damageSources().generic(), 2f);
            if (k == NpcKind.KUKAKU_SHIBA && (hurt || f.getHealth() < before)) wrong.add("Kukaku can be hurt");
            if (k != NpcKind.KUKAKU_SHIBA && (!hurt || f.getHealth() >= before)) wrong.add(k.id + " cannot be hurt");
            boolean hollow = f.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS);
            if (hollow != (k == NpcKind.PIT_MASTER)) wrong.add(k.id + (hollow ? " is tagged a Hollow" : " (pit master) is not a Hollow"));
            if (k == NpcKind.PIT_MASTER && !f.getType().builtInRegistryHolder().is(ModKeys.hollowTier(3))) wrong.add("the pit master is not tier 3");
            boolean spared = SpiritPressure.spared(f);
            if (spared != k.peaceful()) wrong.add(k.id + (spared ? " is spared by player pressure" : " (townsfolk) is pressed by players"));
        }
        fail(helper, wrong);
    }

    private static void spar(GameTestHelper helper) {
        List<String> wrong = new ArrayList<>();
        FolkEntity shinji = spawn(helper, NpcKind.VISORED_SHINJI, wrong);
        if (shinji == null) {
            fail(helper, wrong);
            return;
        }
        shinji.setNoAi(true);
        double atk = shinji.getAttributeValue(Attributes.ATTACK_DAMAGE);
        shinji.enterPhase(helper.getLevel(), 2);
        if (!shinji.modelKey().equals("visored_shinji_released")) wrong.add("masked Shinji draws " + shinji.modelKey());
        double masked = shinji.getAttributeValue(Attributes.ATTACK_DAMAGE);
        if (Math.abs(masked - atk * (1 + NpcKind.MASK_BONUS)) > 1e-6) wrong.add("masked attack " + masked + ", not " + atk * (1 + NpcKind.MASK_BONUS));
        // a blow that would kill him: he yields, alive, resting, unmasked
        shinji.setHealth(1f);
        shinji.hurtServer(helper.getLevel(), helper.getLevel().damageSources().generic(), 50f);
        if (!shinji.isAlive() || shinji.isDeadOrDying()) wrong.add("Shinji died instead of yielding");
        if (!shinji.resting()) wrong.add("Shinji did not yield");
        if (shinji.phase() != 1 || !shinji.modelKey().equals("visored_shinji")) wrong.add("Shinji kept the mask on after yielding");
        if (Math.abs(shinji.getAttributeValue(Attributes.ATTACK_DAMAGE) - atk) > 1e-6) wrong.add("the mask's bonus stayed after yielding");
        if (shinji.hurtServer(helper.getLevel(), helper.getLevel().damageSources().generic(), 5f)) wrong.add("a resting Shinji can be hurt");
        // the others die as anyone does
        FolkEntity ginjo = spawn(helper, NpcKind.XCUTION_GINJO, wrong);
        if (ginjo != null) {
            ginjo.setNoAi(true);
            ginjo.setHealth(1f);
            ginjo.hurtServer(helper.getLevel(), helper.getLevel().damageSources().generic(), 50f);
            if (!ginjo.isDeadOrDying()) wrong.add("Ginjo yields too (only Shinji spars)");
        }
        fail(helper, wrong);
    }

    private static void bossInsight(GameTestHelper helper) {
        List<String> wrong = new ArrayList<>();
        var server = helper.getLevel().getServer();
        // the file as written: one pool, guarded by neoforge:mod_loaded upgradearsenal, killed by a player, 10%
        Identifier file = BleachMod.id("loot_table/" + BossInsight.TABLE.identifier().getPath() + ".json");
        var resource = server.getResourceManager().getResource(file);
        if (resource.isEmpty()) {
            wrong.add("no " + file);
        } else {
            try (var reader = resource.get().openAsReader()) {
                JsonObject json = JsonParser.parseReader(reader).getAsJsonObject();
                JsonArray pools = json.getAsJsonArray("pools");
                if (pools == null || pools.size() != 1) wrong.add("the table should have one pool");
                else {
                    JsonObject pool = pools.get(0).getAsJsonObject();
                    String text = pool.toString();
                    boolean modLoaded = false;
                    JsonArray conds = pool.getAsJsonArray("neoforge:conditions");
                    if (conds != null) {
                        for (var c : conds) {
                            JsonObject o = c.getAsJsonObject();
                            if ("neoforge:mod_loaded".equals(o.get("type").getAsString()) && "upgradearsenal".equals(o.get("modid").getAsString())) modLoaded = true;
                        }
                    }
                    if (!modLoaded) wrong.add("the pool is not conditional on neoforge:mod_loaded upgradearsenal");
                    if (!text.contains("\"" + BossInsight.ITEM + "\"")) wrong.add("the pool does not give " + BossInsight.ITEM);
                    if (!text.contains("minecraft:killed_by_player")) wrong.add("the pool does not need a player kill");
                    if (!text.contains("\"chance\":0.1")) wrong.add("the chance is not 0.1");
                }
            } catch (Exception ex) {
                wrong.add("cannot read " + file + ": " + ex);
            }
        }
        // the table as loaded: the pool is there exactly when Upgrade Arsenal and its item are
        LootTable table = server.reloadableRegistries().getLootTable(BossInsight.TABLE);
        if (table == LootTable.EMPTY) wrong.add("the table did not load");
        boolean arsenal = ModList.get().isLoaded("upgradearsenal") && BuiltInRegistries.ITEM.containsKey(Identifier.parse(BossInsight.ITEM));
        if ((table.getPool("awakening_insight") != null) != arsenal) {
            wrong.add("the pool is " + (arsenal ? "missing with" : "loaded without") + " Upgrade Arsenal's item");
        }
        // who rolls it
        LivingEntity gillian = spawnNoAi(helper, "gillian");
        LivingEntity fishbone = spawnNoAi(helper, "fishbone_d");
        LivingEntity espada = spawnNoAi(helper, NpcKind.ESPADA_GRIMMJOW.id);
        LivingEntity pitMaster = spawnNoAi(helper, NpcKind.PIT_MASTER.id);
        if (gillian != null && !BossInsight.eligible(gillian)) wrong.add("a Gillian does not roll it");
        if (fishbone != null && BossInsight.eligible(fishbone)) wrong.add("a tier-1 Hollow rolls it");
        if (espada != null && !BossInsight.eligible(espada)) wrong.add("Grimmjow does not roll it");
        if (pitMaster != null && BossInsight.eligible(pitMaster)) wrong.add("the pit master rolls it");
        if (gillian != null) {
            gillian.addTag("upgradearsenal.domain_mob");
            if (BossInsight.eligible(gillian)) wrong.add("a Domain Gillian rolls it");
            gillian.removeTag("upgradearsenal.domain_mob");
            if (gillian instanceof HollowEntity h) {
                h.markPit();
                if (BossInsight.eligible(gillian)) wrong.add("a pit Gillian rolls it");
            }
        }
        fail(helper, wrong);
    }

    private static LivingEntity spawnNoAi(GameTestHelper helper, String id) {
        var type = BuiltInRegistries.ENTITY_TYPE.getValue(BleachMod.id(id));
        if (type == null || !(helper.spawn(type, new BlockPos(1, 1, 1)) instanceof LivingEntity e)) {
            throw helper.assertionException(Component.literal("cannot spawn " + id));
        }
        if (e instanceof net.minecraft.world.entity.Mob m) m.setNoAi(true);
        return e;
    }
}
