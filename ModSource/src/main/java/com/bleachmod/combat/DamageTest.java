package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import java.util.function.ToDoubleFunction;

import org.jspecify.annotations.Nullable;
import org.slf4j.Logger;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.net.Ability;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.skill.SkillData;
import com.bleachmod.skill.SkillEffects;
import com.bleachmod.skill.SkillInit;
import com.bleachmod.skill.SkillTree;
import com.mojang.authlib.GameProfile;
import com.mojang.logging.LogUtils;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.channel.embedded.EmbeddedChannel;
import net.minecraft.commands.arguments.EntityAnchorArgument;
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
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * The damage sweep (owner report 2026-12-05: "make sure the powers do damage"), run by {@code gradlew runGameTestServer}:
 * test type {@code bleachmod:damage}, {@code "check": "<group>_<target>"} or {@code "ua_mobs_<n>"} in
 * {@code data/bleachmod/test_instance/damage/<check>.json}, in the empty 9 x 7 x 9 box {@code bleachmod:combat_test/terrain_box}.
 *
 * <p>Each ability of a group is fired, one after another, by a fresh detached caster on the right path, stage, form and
 * with a full Reiatsu bar, standing at (1.5, 1, 4.5) and looking at a fresh target three blocks away: a plain mob (a
 * Husk), a Hollow (the {@code bleachmod:hollows} tag) or another player with PvP on (vanilla rule and the pack's opt-in).
 * Targets have 1000 health, no armour and full knockback resistance, so the number that lands is the number the ability
 * sends. Every hit is counted by {@link LivingDamageEvent.Post}, with whom it was credited to; the test logs a table
 * ({@code [DamageSweep]} lines) and fails for any ability that lands under {@link #LOW_SHARE} of what it should. Only
 * hits credited to the case's own caster count, so damage credited to no one or to someone else fails as too little;
 * a hit from another player (a neighbouring test's caster, since some cuts pass through walls) is noted, not counted.
 *
 * <p>{@code ua_mobs_<n>}: every living entity type in the {@code upgradearsenal} namespace (from the registry, split in
 * {@link #UA_PARTS} parts) takes one hit of each Bleach damage family; the table says what landed. Logged only: which
 * pack mobs ignore Bleach damage is the pack's rule, reported, not failed.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class DamageTest extends GameTestInstance {
    public static final MapCodec<DamageTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(DamageTest::data)).apply(i, DamageTest::new));

    private static final Logger LOG = LogUtils.getLogger();
    private static final String UA = "upgradearsenal";
    /** The UA mob sweep is split in this many tests, so they run side by side. */
    static final int UA_PARTS = 8;
    /** Every target's health: no ability can kill it, so every hit lands in full. */
    private static final float HP = 1000f;
    /** The caster's spirit level: technique power is full from level 10 ({@link CombatStats#techniquePower}). */
    private static final int LEVEL = 50;
    /** Under this share of the expected damage the ability fails the test. */
    private static final double LOW_SHARE = 0.6;
    /** Over this share it is reported as HIGH (logged, not failed). */
    private static final double HIGH_SHARE = 1.6;
    /** Where the caster stands and where the target stands, in the box's own coordinates. */
    private static final Vec3 CASTER_AT = new Vec3(1.5, 1, 4.5);
    private static final BlockPos TARGET_AT = new BlockPos(4, 1, 4);

    /** Hits counted per victim (by UUID): what landed, how often, and how much was credited to the expected caster. */
    private static final Map<UUID, Tally> TALLY = new ConcurrentHashMap<>();

    private final String check;

    private DamageTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<DamageTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.damage");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.damage", check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        if (check.startsWith("ua_mobs_")) {
            uaMobs(helper, Integer.parseInt(check.substring("ua_mobs_".length())));
            return;
        }
        for (Target target : Target.values()) {
            String suffix = "_" + target.name().toLowerCase(Locale.ROOT);
            if (check.endsWith(suffix)) {
                String group = check.substring(0, check.length() - suffix.length());
                List<Case> cases = cases(group, target);
                if (cases == null) {
                    break;
                }
                sweep(helper, group, target, cases);
                return;
            }
        }
        throw helper.assertionException(Component.literal("Unknown damage check: " + check));
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("damage"), () -> CODEC);
    }

    // ================================================================== counting

    private static final class Tally {
        final UUID caster;
        float landed;
        int hits;
        float foreign;
        @Nullable String strayCredit;

        Tally(UUID caster) {
            this.caster = caster;
        }
    }

    /** Every hit that really took health from a tracked victim, and whom it was credited to. */
    @SubscribeEvent
    public static void onDamaged(LivingDamageEvent.Post event) {
        Tally tally = TALLY.get(event.getEntity().getUUID());
        if (tally == null) {
            return;
        }
        DamageSource source = event.getSource();
        Entity by = source.getEntity();
        if (by != null && by.getUUID().equals(tally.caster)) {
            tally.landed += event.getHealthDamage();
            tally.hits++;
        } else if (by instanceof Player) {
            // another player's hit (a neighbouring test's caster): logged, never counted as this case's damage
            tally.strayCredit = by.getName().getString();
            tally.foreign += event.getHealthDamage();
        } else {
            tally.foreign += event.getHealthDamage(); // fire, poison, suffocation: not the ability's own hit
        }
    }

    // ================================================================== the Bleach sweep

    enum Target {
        MOB, HOLLOW, PLAYER
    }

    @FunctionalInterface
    interface Fire {
        /** Fires the ability. Returns false if it refused to fire. */
        boolean fire(GameTestHelper helper, ServerPlayer caster, LivingEntity target);
    }

    /**
     * One ability: its path, how the caster is set up, how it is fired, what it should land on a mob (before PvP
     * scaling; read after setup), how long its damage takes to arrive, and the share under which it fails.
     */
    private record Case(String id, int path, int stage, Consumer<ServerPlayer> setup, Fire fire, ToDoubleFunction<ServerPlayer> expected,
                        boolean technique, int settle, double low) {
    }

    private static final class Run {
        @Nullable ServerPlayer caster;
        @Nullable LivingEntity target;
        @Nullable ServerPlayer victim;
        boolean fired;
        double expected;
        float before;
    }

    private record Result(String id, int path, double expected, float landed, int hits, float drop, boolean fired, @Nullable String stray, String status) {
    }

    /** Fires every case in turn and fails at the end if any landed too little. */
    private static void sweep(GameTestHelper helper, String group, Target target, List<Case> cases) {
        ServerLevel level = helper.getLevel();
        level.getGameRules().set(GameRules.PVP, true, level.getServer());
        stage(helper);
        Run run = new Run();
        List<Result> results = new ArrayList<>();
        long at = 2;
        for (Case c : cases) {
            long start = at;
            helper.runAfterDelay(start, () -> begin(helper, target, c, run));
            helper.runAfterDelay(start + 3, () -> fire(helper, target, c, run));
            helper.runAfterDelay(start + 3 + c.settle(), () -> results.add(finish(helper, target, c, run)));
            at += c.settle() + 6;
        }
        helper.runAfterDelay(at, () -> {
            clear(helper, run);
            report(helper, group, target, results);
        });
    }

    /** The floor at y 0 and a wall at x 8 (stray shots burst there, not in the next test). */
    private static void stage(GameTestHelper helper) {
        fill(helper, 0, 0, 0, 8, 0, 8, Blocks.STONE);
        fill(helper, 8, 1, 0, 8, 5, 8, Blocks.STONE);
    }

    private static void clear(GameTestHelper helper, Run run) {
        if (run.target != null) {
            TALLY.remove(run.target.getUUID());
            if (!(run.target instanceof Player)) {
                run.target.discard();
            }
        }
        if (run.victim != null) {
            helper.getLevel().removePlayerImmediately(run.victim, Entity.RemovalReason.DISCARDED);
        }
        for (BleachProjectile shot : helper.getLevel().getEntitiesOfClass(BleachProjectile.class, helper.getBounds().inflate(4))) {
            shot.discard();
        }
        run.caster = null;
        run.target = null;
        run.victim = null;
    }

    /** A fresh target and a fresh caster set up for the case. */
    private static void begin(GameTestHelper helper, Target target, Case c, Run run) {
        clear(helper, run);
        // the ground back as it was: craters and ice from the case before must not change this one
        fill(helper, 0, 1, 0, 7, 6, 8, Blocks.AIR);
        stage(helper);
        run.target = spawnTarget(helper, target, c, run);
        ServerPlayer caster = player(helper, GameType.SURVIVAL, "dmg-caster");
        Progression.awaken(caster);
        Progression.set(caster, Progression.get(caster).withPath(c.path()).withStage(c.stage()).withLevel(LEVEL).withRelease(0));
        caster.setPos(helper.absoluteVec(CASTER_AT));
        c.setup().accept(caster);
        if (target == Target.PLAYER) {
            uaPvp(caster, true);
        }
        run.caster = caster;
    }

    private static LivingEntity spawnTarget(GameTestHelper helper, Target target, Case c, Run run) {
        return switch (target) {
            case MOB -> {
                Mob husk = helper.spawn(EntityTypes.HUSK, TARGET_AT);
                husk.setNoAi(true);
                yield husk;
            }
            case HOLLOW -> {
                LivingEntity hollow = hollow(helper);
                if (hollow instanceof Mob mob) {
                    mob.setNoAi(true);
                }
                yield hollow;
            }
            case PLAYER -> {
                ServerPlayer victim = player(helper, GameType.SURVIVAL, "dmg-victim");
                victim.setPos(Vec3.atBottomCenterOf(helper.absolutePos(TARGET_AT)));
                placeInLookup(helper, victim);
                uaPvp(victim, !c.id().endsWith("_pvp_off"));
                run.victim = victim;
                yield victim;
            }
        };
    }

    private static void fire(GameTestHelper helper, Target target, Case c, Run run) {
        ServerPlayer caster = run.caster;
        LivingEntity victim = run.target;
        if (caster == null || victim == null) {
            return;
        }
        normalize(victim);
        caster.lookAt(EntityAnchorArgument.Anchor.EYES, victim.getBoundingBox().getCenter());
        SoulData data = Progression.get(caster);
        Progression.set(caster, data.withReiatsu(Progression.maxReiatsu(caster)));
        double expected = c.expected().applyAsDouble(caster);
        if (target == Target.PLAYER) {
            expected *= c.id().endsWith("_pvp_off") ? 0 : pvpFactor(c.technique());
        }
        run.expected = expected;
        run.before = victim.getHealth();
        TALLY.put(victim.getUUID(), new Tally(caster.getUUID()));
        run.fired = c.fire().fire(helper, caster, victim);
    }

    private static Result finish(GameTestHelper helper, Target target, Case c, Run run) {
        LivingEntity victim = run.target;
        Tally tally = victim == null ? null : TALLY.get(victim.getUUID());
        float landed = tally == null ? 0f : tally.landed;
        int hits = tally == null ? 0 : tally.hits;
        float drop = victim == null ? 0f : run.before - victim.getHealth();
        String stray = tally == null ? null : tally.strayCredit;
        double expected = run.expected;
        String status;
        if (!run.fired) {
            status = expected > 0 ? "FAIL refused to fire" : "ok (refused)";
        } else if (expected <= 0) {
            status = landed > 0 ? "FAIL landed " + fmt(landed) + ", expected none" : "ok (none, as it should)";
        } else if (landed <= 0) {
            status = "FAIL no damage";
        } else if (landed < expected * c.low()) {
            status = "FAIL too little (" + pct(landed / expected) + ")";
        } else if (landed > expected * HIGH_SHARE) {
            status = "HIGH (" + pct(landed / expected) + ")";
        } else {
            status = "ok (" + pct(landed / expected) + ")";
        }
        if (stray != null) {
            // Another player's hit on this target: a caster of a test running beside this one (Tenchi Kaijin's cut runs
            // through walls) or of an earlier case. Only hits credited to this case's caster count as landed, so an
            // ability whose damage went to anyone else already fails as "no damage" or "too little" above.
            status += "; also hit by another player (" + stray + "), not counted";
        }
        return new Result(c.id(), c.path(), expected, landed, hits, drop, run.fired, stray, status);
    }

    private static void report(GameTestHelper helper, String group, Target target, List<Result> results) {
        List<String> failures = new ArrayList<>();
        LOG.info("[DamageSweep] ==== {} vs {} ====", group, target);
        for (Result r : results) {
            LOG.info("[DamageSweep] {} | {} | {} | expected {} | landed {} in {} hits | health drop {} | {}",
                    group, target.name().toLowerCase(Locale.ROOT), r.id(), fmt(r.expected()), fmt(r.landed()), r.hits(), fmt(r.drop()), r.status());
            if (r.status().startsWith("FAIL")) {
                failures.add(r.id() + ": " + r.status());
            }
        }
        if (!failures.isEmpty()) {
            throw helper.assertionException(Component.literal(group + " vs " + target + ": " + String.join("; ", failures)));
        }
        helper.succeed();
    }

    /** Full health of {@link #HP}, no armour, never pushed away, no effects: what lands is what was sent. */
    private static void normalize(LivingEntity e) {
        for (Holder<Attribute> a : List.of(Attributes.ARMOR, Attributes.ARMOR_TOUGHNESS)) {
            AttributeInstance instance = e.getAttribute(a);
            if (instance != null) {
                instance.removeModifiers();
                instance.setBaseValue(0);
            }
        }
        AttributeInstance health = e.getAttribute(Attributes.MAX_HEALTH);
        if (health != null) {
            health.removeModifiers();
            health.setBaseValue(HP);
        }
        AttributeInstance knockback = e.getAttribute(Attributes.KNOCKBACK_RESISTANCE);
        if (knockback != null) {
            knockback.setBaseValue(1);
        }
        e.removeAllEffects();
        e.clearFire();
        e.setHealth(e.getMaxHealth());
        e.damageCooldownTime = 0;
    }

    /** What a PvP hit keeps: the pack's opt-in factor (UA GuardConfig, 0.35 by default) and the server's own. */
    private static double pvpFactor(boolean technique) {
        double ours = com.bleachmod.core.Balance.playerDamage(technique, true) / com.bleachmod.core.Balance.playerDamage(technique, false);
        return ours * uaPvpDamage();
    }

    // ================================================================== the cases

    private static final int SR = SoulData.PATH_SOUL_REAPER;
    private static final int QC = SoulData.PATH_QUINCY;
    private static final int FB = SoulData.PATH_FULLBRINGER;
    private static final int HL = SoulData.PATH_HOLLOW;
    /** Default wait for a case's damage, in ticks; charged and repeated ones say their own. */
    private static final int SETTLE = 40;
    /** A held Cero gathers to its cap and fires by itself, then flies three blocks. */
    private static final int CERO_SETTLE = CombatStats.CERO_HOLD_MAX_TICKS + 30;

    private static @Nullable List<Case> cases(String group, Target target) {
        List<Case> list = new ArrayList<>();
        switch (group) {
            case "kido" -> {
                list.add(key("byakurai_key", SR, Stage.SOUL_REAPER, Ability.MASK, tech(CombatStats.BYAKURAI_DAMAGE)));
                list.add(key("shakkaho_key", SR, Stage.SHIKAI, Ability.MASK, tech(CombatStats.SHAKKAHO_DAMAGE)));
                list.add(withSettle(key("sokatsui_key", SR, Stage.BANKAI, Ability.MASK, tech(CombatStats.SOKATSUI_DAMAGE)),
                        CombatStats.SOKATSUI_CHARGE_TICKS + SETTLE));
                list.add(art("hainawa", SR, Stage.SHIKAI, PathTechnique.HAINAWA, tech(CombatStats.HAINAWA_DAMAGE)));
                list.add(art("rikujokoro", SR, Stage.BANKAI, PathTechnique.RIKUJOKORO, tech(CombatStats.RIKUJOKORO_DAMAGE)));
                if (target == Target.PLAYER) {
                    // the pack's PvP opt-in: the victim has it off, so nothing may land
                    list.add(key("byakurai_key_pvp_off", SR, Stage.SOUL_REAPER, Ability.MASK, tech(CombatStats.BYAKURAI_DAMAGE)));
                }
            }
            case "arts" -> {
                list.add(art("zanjutsu_cut", SR, Stage.VISORED, PathTechnique.ZANJUTSU_CUT, tech(CombatStats.ZANJUTSU_CUT_DAMAGE)));
                list.add(art("senka", SR, Stage.VISORED, PathTechnique.SENKA, tech(CombatStats.SENKA_DAMAGE)));
                list.add(new Case("counter_stance", SR, Stage.VISORED, p -> { }, (h, p, t) -> {
                    if (!PathTechniques.use(p, PathTechnique.COUNTER_STANCE)) {
                        return false;
                    }
                    // the target swings at the caster inside the window; the stance answers
                    if (t instanceof Mob mob) {
                        mob.doHurtTarget(h.getLevel(), p);
                    } else if (t instanceof Player victim) {
                        victim.attack(p);
                    }
                    return true;
                }, tech(CombatStats.COUNTER_DAMAGE), true, SETTLE, LOW_SHARE));
                list.add(new Case("sword_blow", SR, Stage.VISORED, p -> {
                    Progression.set(p, Progression.get(p).withRelease(ZanpakutoItem.SHIKAI));
                    equip(p, new ItemStack(CombatItems.sword(ZanpakutoSpirit.ZANGETSU, ZanpakutoItem.SHIKAI)));
                }, (h, p, t) -> {
                    p.attack(t);
                    return true;
                }, p -> p.getAttributeValue(Attributes.ATTACK_DAMAGE), false, SETTLE, LOW_SHARE));
                list.add(new Case("shunko_burst", SR, Stage.VISORED, p -> equip(p, new ItemStack(CombatItems.SHUNKO_WRAPS.get())),
                        (h, p, t) -> {
                            Abilities.handle(p, Ability.SPECIAL);
                            return true;
                        }, tech(CombatStats.SHUNKO_BURST_DAMAGE), true, SETTLE, LOW_SHARE));
                list.add(new Case("visored_cero", SR, Stage.VISORED, p -> Progression.set(p, Progression.get(p).withMasked(true)),
                        (h, p, t) -> {
                            Abilities.handle(p, Ability.SPECIAL);
                            return true;
                        }, p -> CombatStats.PLAYER_CERO_DAMAGE * Delayed.holdPower(1) * power() * CombatStats.MASK_DAMAGE_MULTIPLIER, true,
                        CERO_SETTLE, LOW_SHARE));
            }
            case "shikai", "bankai" -> {
                int form = group.equals("shikai") ? ZanpakutoItem.SHIKAI : ZanpakutoItem.BANKAI;
                for (ZanpakutoSpirit spirit : ZanpakutoSpirit.values()) {
                    ZanpakutoSpirit.Form f = spirit.form(form);
                    if (f == null) {
                        continue;
                    }
                    list.add(sword(spirit, form, f.special()));
                    if (f.sneak() != null) {
                        list.add(sword(spirit, form, f.sneak()));
                    }
                }
            }
            case "quincy" -> {
                int st = Stage.BANKAI;
                list.add(art("heilig_pfeil", QC, st, PathTechnique.HEILIG_PFEIL, p -> PathStats.HEILIG_DAMAGE[st]));
                list.add(new Case("seele_schneider_shot", QC, st,
                        p -> p.setItemInHand(InteractionHand.OFF_HAND, new ItemStack(CombatItems.SEELE_SCHNEIDER.get())),
                        use(PathTechnique.SEELE_SCHNEIDER_SHOT), p -> PathStats.SEELE_SCHNEIDER_ARROW_DAMAGE, true, SETTLE, LOW_SHARE));
                // a volley spread over a cone: at three blocks most arrows hit, so a fifth is the floor
                list.add(new Case("licht_regen", QC, st, p -> { }, use(PathTechnique.LICHT_REGEN),
                        tech(PathStats.LICHT_REGEN_DAMAGE * PathStats.LICHT_REGEN_ARROWS), true, PathStats.LICHT_REGEN_CHARGE_TICKS + SETTLE, 0.2));
                list.add(new Case("licht_regen_vollstandig", QC, Stage.VISORED,
                        p -> Progression.set(p, Progression.get(p).withRelease(Quincy.VOLLSTANDIG_RELEASE)), use(PathTechnique.LICHT_REGEN_VOLLSTANDIG),
                        tech(PathStats.LICHT_REGEN_DAMAGE * PathStats.LICHT_REGEN_ARROWS_VOLLSTANDIG), true,
                        PathStats.LICHT_REGEN_CHARGE_TICKS + SETTLE, 0.2));
                list.add(withSettle(art("pfeil_burst", QC, st, PathTechnique.PFEIL_BURST,
                        tech(PathStats.HEILIG_DAMAGE[st] * PathStats.PFEIL_BURST_SHARE * PathStats.PFEIL_BURST_ARROWS)),
                        PathStats.PFEIL_BURST_INTERVAL * PathStats.PFEIL_BURST_ARROWS + SETTLE));
                list.add(art("seele_slash", QC, st, PathTechnique.SEELE_SLASH, tech(PathStats.SEELE_SLASH_DAMAGE)));
                list.add(new Case("heizen", QC, st, p -> { }, use(PathTechnique.HEIZEN),
                        p -> PathStats.HEIZEN_DAMAGE * GintoSpell.power(p) * power(), true, SETTLE, LOW_SHARE));
                list.add(art("gritz", QC, st, PathTechnique.GRITZ, tech(PathStats.GRITZ_ART_DAMAGE)));
                list.add(withSettle(art("sankt_zwinger", QC, st, PathTechnique.SANKT_ZWINGER,
                        tech(PathStats.SANKT_ZWINGER_DAMAGE * PathStats.SANKT_ZWINGER_PULSES)),
                        PathStats.SANKT_ZWINGER_CHARGE_TICKS + PathStats.SANKT_ZWINGER_INTERVAL * PathStats.SANKT_ZWINGER_PULSES + SETTLE));
            }
            case "fullbring" -> {
                int st = Stage.BANKAI;
                list.add(art("bringer_blast", FB, st, PathTechnique.BRINGER_BLAST, tech(PathStats.BRINGER_BLAST_DAMAGE)));
                list.add(art("dirty_boots", FB, st, PathTechnique.DIRTY_BOOTS, tech(PathStats.DIRTY_BOOTS_DAMAGE)));
                list.add(art("soul_pull", FB, st, PathTechnique.SOUL_PULL, tech(PathStats.SOUL_PULL_DAMAGE)));
                list.add(fullbring("scaffold_bringer_blade", FullbringKind.SCAFFOLD, Fullbring.CLAD, PathTechnique.BRINGER_BLADE,
                        PathStats.BRINGER_BLADE_DAMAGE[0], 0));
                list.add(fullbring("scaffold_bringer_completed", FullbringKind.SCAFFOLD, Fullbring.COMPLETED, PathTechnique.BRINGER_BLAST_COMPLETED,
                        PathStats.BRINGER_BLADE_DAMAGE[1], PathStats.BRINGER_COMPLETED_CHARGE_TICKS));
                list.add(fullbring("scaffold_rush", FullbringKind.SCAFFOLD, Fullbring.CLAD, PathTechnique.SCAFFOLD_RUSH,
                        PathStats.SCAFFOLD_RUSH_DAMAGE[0], 0));
                list.add(fullbring("giant_el_directo", FullbringKind.GIANT, Fullbring.CLAD, PathTechnique.EL_DIRECTO,
                        PathStats.EL_DIRECTO_DAMAGE[0], PathStats.EL_DIRECTO_CHARGE_TICKS));
                list.add(fullbring("giant_la_muerte", FullbringKind.GIANT, Fullbring.COMPLETED, PathTechnique.LA_MUERTE,
                        PathStats.LA_MUERTE_DAMAGE[1], PathStats.LA_MUERTE_CHARGE_TICKS));
                list.add(fullbring("boots_dirty_kick", FullbringKind.BOOTS, Fullbring.CLAD, PathTechnique.DIRTY_KICK,
                        PathStats.DIRTY_KICK_DAMAGE[0], 0));
                list.add(fullbring("boots_stomp", FullbringKind.BOOTS, Fullbring.COMPLETED, PathTechnique.DIRTY_BOOTS,
                        PathStats.STOMP_DAMAGE[1], 0));
            }
            case "hollow" -> {
                int st = Stage.VISORED;
                list.add(art("rend", HL, st, PathTechnique.REND, tech(PathStats.REND_DAMAGE_ADJUCHAS)));
                list.add(withSettle(art("hollow_cero", HL, st, PathTechnique.HOLLOW_CERO,
                        tech(PathStats.HOLLOW_CERO_DAMAGE[Math.min(st, PathStats.HOLLOW_CERO_DAMAGE.length - 1)] * Delayed.holdPower(1))), CERO_SETTLE));
                list.add(art("bala", HL, st, PathTechnique.BALA, tech(PathStats.BALA_DAMAGE)));
                list.add(withSettle(art("gran_rey_cero", HL, st, PathTechnique.GRAN_REY_CERO,
                        tech(PathStats.GRAN_REY_CERO_DAMAGE * Delayed.holdPower(1))), CERO_SETTLE + 20));
                list.add(art("hollow_roar", HL, st, PathTechnique.HOLLOW_ROAR, tech(PathStats.HOLLOW_ROAR_DAMAGE)));
                list.add(art("acid_spit", HL, st, PathTechnique.ACID_SPIT, tech(PathStats.ACID_SPIT_DAMAGE)));
                list.add(art("pounce", HL, st, PathTechnique.POUNCE, tech(PathStats.POUNCE_DAMAGE)));
                list.add(new Case("cero_doble_empty", HL, st, p -> { }, (h, p, t) -> {
                    if (!PathTechniques.use(p, PathTechnique.CERO_DOBLE)) {
                        return false;
                    }
                    // a detached player is never ticked: run the Hollow's tick for the window, as the player tick would
                    for (int i = 1; i <= PathStats.CERO_DOBLE_WINDOW_TICKS + 5; i++) {
                        h.runAfterDelay(i, () -> Hollow.tick(p, Progression.get(p), true));
                    }
                    return true;
                }, tech(PathStats.CERO_DOBLE_EMPTY_DAMAGE), true, PathStats.CERO_DOBLE_WINDOW_TICKS + SETTLE, LOW_SHARE));
            }
            case "keystone" -> {
                list.add(new Case("bankai_burst", SR, Stage.VISORED, p -> { }, (h, p, t) -> {
                    SkillEffects.burst(h.getLevel(), p);
                    return true;
                }, p -> SkillTree.BANKAI_BURST_DAMAGE, false, SETTLE, LOW_SHARE));
                list.add(keystone("sklaverei_keystone", QC, "vs_sklaverei", SkillTree.SKLAVEREI_DAMAGE));
                list.add(keystone("release_roar", HL, "hr_roar", SkillTree.ROAR_DAMAGE));
            }
            default -> {
                return null;
            }
        }
        return list;
    }

    /** The caster's technique power at {@link #LEVEL}: what {@code CombatEvents} multiplies every technique by. */
    private static float power() {
        return CombatStats.techniquePower(LEVEL);
    }

    private static ToDoubleFunction<ServerPlayer> tech(float base) {
        return p -> base * power();
    }

    private static Fire use(PathTechnique technique) {
        return (h, p, t) -> PathTechniques.use(p, technique);
    }

    private static Case art(String id, int path, int stage, PathTechnique technique, ToDoubleFunction<ServerPlayer> expected) {
        return new Case(id, path, stage, p -> { }, use(technique), expected, true, SETTLE, LOW_SHARE);
    }

    private static Case key(String id, int path, int stage, Ability key, ToDoubleFunction<ServerPlayer> expected) {
        return new Case(id, path, stage, p -> { }, (h, p, t) -> {
            Abilities.handle(p, key);
            return true;
        }, expected, true, SETTLE, LOW_SHARE);
    }

    private static Case withSettle(Case c, int settle) {
        return new Case(c.id(), c.path(), c.stage(), c.setup(), c.fire(), c.expected(), c.technique(), settle, c.low());
    }

    private static Case fullbring(String id, FullbringKind kind, int form, PathTechnique technique, float damage, int charge) {
        return new Case(id, FB, Stage.BANKAI, p -> {
            p.setData(CombatAttachments.FULLBRING_KIND, kind.ordinal() + 1);
            Progression.set(p, Progression.get(p).withRelease(form));
        }, use(technique), tech(damage), true, charge + SETTLE, LOW_SHARE);
    }

    private static Case keystone(String id, int path, String node, float damage) {
        return new Case(id, path, Stage.VISORED, p -> p.setData(SkillInit.SKILLS, new SkillData(Map.of(node, 1))), (h, p, t) ->
                SkillEffects.formKeystone(h.getLevel(), p), p -> damage, false, SETTLE, LOW_SHARE);
    }

    /** What each sword technique should land in one use: its damage constant times its hits. 0 for the ones that deal none. */
    private static final Map<Technique, Float> SWORD_DAMAGE = swordDamage();

    private static Map<Technique, Float> swordDamage() {
        Map<Technique, Float> m = new HashMap<>();
        m.put(Technique.GETSUGA, CombatStats.GETSUGA_DAMAGE);
        m.put(Technique.GETSUGA_BLACK, CombatStats.GETSUGA_BLACK_DAMAGE);
        m.put(Technique.ICE_DRAGON, CombatStats.ICE_DRAGON_DAMAGE);
        m.put(Technique.RYUSENKA, CombatStats.RYUSENKA_DAMAGE);
        m.put(Technique.TSUKISHIRO, CombatStats.TSUKISHIRO_DAMAGE);
        m.put(Technique.HAKUREN, CombatStats.HAKUREN_DAMAGE);
        m.put(Technique.HAKKA_NO_TOGAME, CombatStats.HAKKA_DAMAGE);
        m.put(Technique.SCATTER, CombatStats.SCATTER_DAMAGE * CombatStats.SCATTER_HITS);
        m.put(Technique.KAGEYOSHI, CombatStats.KAGEYOSHI_DAMAGE * CombatStats.KAGEYOSHI_HITS);
        m.put(Technique.SENKEI, 0f); // a melee buff, no hit of its own
        m.put(Technique.HOWL, CombatStats.HOWL_DAMAGE);
        m.put(Technique.HIKOTSU_TAIHO, CombatStats.HIKOTSU_DAMAGE);
        m.put(Technique.FLAME_WAVE, CombatStats.FLAME_WAVE_DAMAGE);
        m.put(Technique.KYOKUJITSUJIN, CombatStats.KYOKUJITSUJIN_DAMAGE);
        m.put(Technique.SHOOT_TO_KILL, CombatStats.SHOOT_TO_KILL_DAMAGE);
        m.put(Technique.KAMISHINI_NO_YARI, CombatStats.KAMISHINI_DAMAGE);
        m.put(Technique.BUTO, CombatStats.BUTO_DAMAGE * CombatStats.BUTO_SHOTS);
        m.put(Technique.NAKE, CombatStats.NAKE_DAMAGE);
        m.put(Technique.CHIKASUMI_NO_TATE, 0f); // a shield
        m.put(Technique.RESTRUCTURE, 0f); // a heal
        m.put(Technique.NAKE_BANKAI, CombatStats.NAKE_BANKAI_DAMAGE);
        m.put(Technique.JAKUHO_RAIKOBEN, CombatStats.RAIKOBEN_DAMAGE);
        m.put(Technique.RUSHING_CUT, CombatStats.RUSHING_CUT_DAMAGE);
        m.put(Technique.GETSUGA_JUJISHO, CombatStats.JUJISHO_DAMAGE * 2);
        m.put(Technique.GUNCHO_TSURARA, CombatStats.TSURARA_DAMAGE * CombatStats.TSURARA_VOLLEYS);
        m.put(Technique.SENNEN_HYORO, CombatStats.SENNEN_HYORO_DAMAGE);
        m.put(Technique.SHIRAFUNE, CombatStats.SHIRAFUNE_DAMAGE);
        m.put(Technique.GOKEI, CombatStats.GOKEI_DAMAGE * CombatStats.GOKEI_HITS);
        m.put(Technique.WHIP_SWEEP, CombatStats.WHIP_SWEEP_DAMAGE);
        m.put(Technique.HIGA_ZEKKO, CombatStats.HIGA_ZEKKO_DAMAGE * CombatStats.HIGA_ZEKKO_HITS);
        m.put(Technique.JOKAKU_ENJO, CombatStats.JOKAKU_ENJO_DAMAGE * CombatStats.JOKAKU_ENJO_PULSES);
        m.put(Technique.TENCHI_KAIJIN, CombatStats.TENCHI_KAIJIN_DAMAGE);
        m.put(Technique.EXTENDING_SWEEP, CombatStats.EXTENDING_SWEEP_DAMAGE);
        m.put(Technique.NIGEKI_KESSATSU, CombatStats.NIGEKI_FIRST_DAMAGE + CombatStats.NIGEKI_SECOND_DAMAGE);
        m.put(Technique.SHUNKO_STRIKE, CombatStats.SHUNKO_STRIKE_DAMAGE);
        return m;
    }

    /** A sword technique, fired as the special key fires it ({@link Techniques#use}) with the released sword in hand. */
    private static Case sword(ZanpakutoSpirit spirit, int form, Technique technique) {
        ToDoubleFunction<ServerPlayer> expected = technique == Technique.FLASH_STING
                ? p -> p.getAttributeValue(Attributes.ATTACK_DAMAGE) * power() // Homonka: the sword's own blow, as a technique
                : p -> SWORD_DAMAGE.getOrDefault(technique, -1f) * power();
        // repeated and charged ones take longer: wait long enough for the slowest (Kageyoshi's 3 s of petals)
        return new Case(spirit.id() + "/" + technique.name().toLowerCase(Locale.ROOT), SR, Stage.VISORED, p -> {
            Progression.set(p, Progression.get(p).withRelease(form));
            equip(p, new ItemStack(CombatItems.sword(spirit, form)));
        }, (h, p, t) -> Techniques.use(p, technique, form), expected, true, 80, LOW_SHARE);
    }

    // ================================================================== the pack's mobs (Upgrade Arsenal)

    /** One Bleach damage family: a name, the damage path it takes, and how one hit is dealt. */
    private record Family(String id, String path, Hit hit) {
    }

    @FunctionalInterface
    private interface Hit {
        /** Deals one hit of the family to {@code mob}; returns what was sent (before the mob's own rules). */
        float hit(ServerLevel level, ServerPlayer caster, LivingEntity mob);
    }

    private static final List<Family> FAMILIES = List.of(
            new Family("kido_hado", "technique", (l, p, m) -> techniqueHit(p, m, CombatStats.BYAKURAI_DAMAGE)),
            new Family("kido_shakkaho", "projectile", (l, p, m) -> shotHit(p, m, ProjectileKind.SHAKKAHO, CombatStats.SHAKKAHO_DAMAGE, false)),
            new Family("sword_blow", "melee", (l, p, m) -> {
                float sent = (float) p.getAttributeValue(Attributes.ATTACK_DAMAGE);
                p.attack(m);
                return sent;
            }),
            new Family("shikai_getsuga", "projectile", (l, p, m) -> shotHit(p, m, ProjectileKind.GETSUGA, CombatStats.GETSUGA_DAMAGE, false)),
            new Family("bankai_technique", "technique", (l, p, m) -> techniqueHit(p, m, CombatStats.KYOKUJITSUJIN_DAMAGE)),
            new Family("quincy_arrow", "projectile", (l, p, m) -> shotHit(p, m, ProjectileKind.HEILIG_PFEIL, PathStats.HEILIG_DAMAGE[Stage.BANKAI], true)),
            new Family("fullbring_blast", "projectile", (l, p, m) -> shotHit(p, m, ProjectileKind.BRINGER_BLAST, PathStats.BRINGER_BLAST_DAMAGE, false)),
            new Family("fullbring_el_directo", "technique", (l, p, m) -> techniqueHit(p, m, PathStats.EL_DIRECTO_DAMAGE[0])),
            new Family("cero", "projectile", (l, p, m) -> shotHit(p, m, ProjectileKind.CERO, CombatStats.PLAYER_CERO_DAMAGE, false)),
            new Family("hollow_rend", "technique", (l, p, m) -> techniqueHit(p, m, PathStats.REND_DAMAGE_ADJUCHAS)),
            new Family("keystone", "keystone", (l, p, m) -> {
                CombatHooks.hurtIgnoringCooldown(l, m, p.damageSources().playerAttack(p), SkillTree.BANKAI_BURST_DAMAGE);
                return SkillTree.BANKAI_BURST_DAMAGE;
            }));

    private static float techniqueHit(ServerPlayer caster, LivingEntity mob, float damage) {
        Techniques.hurt(caster, mob, damage);
        return damage * power();
    }

    /** A shot made the way the ability makes it, struck straight into the mob (as its flight would end there). */
    private static float shotHit(ServerPlayer caster, LivingEntity mob, ProjectileKind kind, float damage, boolean basic) {
        BleachProjectile shot = Projectiles.shoot(caster, kind, damage, 1f);
        if (shot == null) {
            return -1f;
        }
        shot.setBasic(basic);
        shot.onHitEntity(new EntityHitResult(mob));
        shot.discard();
        return basic ? damage : damage * power();
    }

    /** Every pack mob in part {@code part}: spawned, given time to finish its entrance, then one hit of each family. */
    private static void uaMobs(GameTestHelper helper, int part) {
        if (!ModList.get().isLoaded(UA)) {
            LOG.info("[DamageSweep] ua_mobs_{}: Upgrade Arsenal is not loaded, nothing to sweep", part);
            helper.succeed();
            return;
        }
        ServerLevel level = helper.getLevel();
        stage(helper);
        List<EntityType<?>> all = new ArrayList<>();
        for (EntityType<?> type : BuiltInRegistries.ENTITY_TYPE) {
            Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
            if (id != null && UA.equals(id.getNamespace())) {
                all.add(type);
            }
        }
        all.sort(Comparator.comparing(t -> BuiltInRegistries.ENTITY_TYPE.getKey(t).toString()));
        List<String> lines = new ArrayList<>();
        Map<EntityType<?>, LivingEntity> spawned = new java.util.LinkedHashMap<>();
        int slot = 0;
        for (int i = part; i < all.size(); i += UA_PARTS) {
            EntityType<?> type = all.get(i);
            String name = BuiltInRegistries.ENTITY_TYPE.getKey(type).getPath();
            Entity probe;
            try {
                probe = type.create(level, EntitySpawnReason.COMMAND);
            } catch (Throwable t) {
                lines.add(name + " | not made: " + t);
                continue;
            }
            if (!(probe instanceof LivingEntity) || probe.getClass().getSimpleName().endsWith("Part")) {
                lines.add(name + " | skipped: not a creature (" + (probe == null ? "null" : probe.getClass().getSimpleName()) + ")");
                continue;
            }
            BlockPos at = new BlockPos(1 + (slot % 4) * 2, 1, 1 + (slot / 4 % 4) * 2);
            slot++;
            try {
                Entity e = helper.spawn(type, at);
                if (e instanceof Mob mob) {
                    mob.setNoAi(true);
                    mob.setPersistenceRequired();
                }
                spawned.put(type, (LivingEntity) e);
            } catch (Throwable t) {
                lines.add(name + " | spawn failed: " + t);
            }
        }
        // entrances (UA CreatureEntity's spawn state) refuse damage until they end; the longest is about 3 s
        helper.runAfterDelay(100, () -> {
            ServerPlayer caster = player(helper, GameType.SURVIVAL, "dmg-ua-caster");
            Progression.awaken(caster);
            Progression.set(caster, Progression.get(caster).withPath(SR).withStage(Stage.VISORED).withLevel(LEVEL)
                    .withRelease(ZanpakutoItem.SHIKAI));
            equip(caster, new ItemStack(CombatItems.sword(ZanpakutoSpirit.ZANGETSU, ZanpakutoItem.SHIKAI)));
            caster.setPos(helper.absoluteVec(CASTER_AT));
            for (Map.Entry<EntityType<?>, LivingEntity> entry : spawned.entrySet()) {
                lines.add(sweepMob(level, caster, BuiltInRegistries.ENTITY_TYPE.getKey(entry.getKey()).getPath(), entry.getValue()));
            }
            LOG.info("[DamageSweep] ==== ua_mobs_{} ({} types in this part, {} in all) ====", part, lines.size(), all.size());
            LOG.info("[DamageSweep] ua | mob | class | enemy | technique target | shot target | " + String.join(" | ",
                    FAMILIES.stream().map(Family::id).toList()));
            for (String line : lines) {
                LOG.info("[DamageSweep] ua | {}", line);
            }
            for (LivingEntity e : spawned.values()) {
                TALLY.remove(e.getUUID());
                e.discard();
            }
            helper.succeed();
        });
    }

    /** One pack mob: whether Bleach aims at it at all, then each family's hit, what was sent and what landed. */
    private static String sweepMob(ServerLevel level, ServerPlayer caster, String name, LivingEntity mob) {
        if (!mob.isAlive() || mob.isRemoved()) {
            return name + " | gone before the hits (despawned or removed itself)";
        }
        caster.lookAt(EntityAnchorArgument.Anchor.EYES, mob.getBoundingBox().getCenter());
        boolean foe = Techniques.isFoe(caster, mob);
        BleachProjectile probe = Projectiles.shoot(caster, ProjectileKind.HEILIG_PFEIL, 0f, 1f);
        boolean shotHits = probe != null && probe.canHitEntity(mob);
        if (probe != null) {
            probe.discard();
        }
        StringBuilder line = new StringBuilder(name).append(" | ").append(mob.getClass().getSimpleName())
                .append(" | ").append(mob instanceof Enemy).append(" | ").append(foe).append(" | ").append(shotHits);
        AttributeInstance health = mob.getAttribute(Attributes.MAX_HEALTH);
        if (health != null && mob.getMaxHealth() < HP) {
            health.setBaseValue(health.getBaseValue() * Math.ceil(HP / mob.getMaxHealth()));
        }
        TALLY.put(mob.getUUID(), new Tally(caster.getUUID()));
        for (Family family : FAMILIES) {
            mob.setHealth(mob.getMaxHealth());
            mob.damageCooldownTime = 0;
            float before = mob.getHealth();
            String cell;
            try {
                float sent = family.hit().hit(level, caster, mob);
                float landed = before - mob.getHealth();
                cell = fmt(landed) + "/" + fmt(sent);
            } catch (Throwable t) {
                cell = "error " + t.getClass().getSimpleName();
            }
            line.append(" | ").append(cell);
            if (!mob.isAlive()) {
                line.append(" (died)");
                break;
            }
        }
        Tally tally = TALLY.get(mob.getUUID());
        if (tally != null && tally.strayCredit != null) {
            line.append(" | credited to ").append(tally.strayCredit);
        }
        return line.toString();
    }

    // ================================================================== helpers

    /** Puts a stack in the main hand and applies its attribute modifiers at once (a detached player is never ticked). */
    private static void equip(ServerPlayer player, ItemStack stack) {
        player.setItemInHand(InteractionHand.MAIN_HAND, stack);
        stack.forEachModifier(EquipmentSlot.MAINHAND, (attribute, modifier) -> {
            AttributeInstance instance = player.getAttribute(attribute);
            if (instance != null) {
                instance.removeModifier(modifier);
                instance.addTransientModifier(modifier);
            }
        });
    }

    /** The Hollow target: the smallest walking creature of the Hollow tag. */
    private static LivingEntity hollow(GameTestHelper helper) {
        EntityType<?> best = null;
        for (Holder<EntityType<?>> h : BuiltInRegistries.ENTITY_TYPE.getTagOrEmpty(ModKeys.HOLLOWS)) {
            EntityType<?> type = h.value();
            if (BuiltInRegistries.ENTITY_TYPE.getKey(type).getPath().equals("fishbone_d")) {
                best = type;
                break;
            }
            if (best == null) {
                best = type;
            }
        }
        if (best != null && helper.spawn(best, TARGET_AT) instanceof LivingEntity e) {
            return e;
        }
        throw helper.assertionException(Component.literal("no creature in the Hollow tag"));
    }

    /**
     * Makes a detached test player findable by the techniques' searches ({@code Level.getEntities}), which a player
     * target needs and the other tests' players never do. {@code ServerLevel.addNewPlayer} would also post the join
     * event, where other mods expect a real client (JourneyMap calls {@code Minecraft.getInstance()} and crashes on the
     * test server), so this does only the part after the event: the level's own entity manager
     * ({@code addNewEntityWithoutEvent}, as {@code ServerLevel.addPlayer} does). The field is private, so it is found
     * by its type. Removed again with {@code removePlayerImmediately}.
     */
    private static void placeInLookup(GameTestHelper helper, ServerPlayer player) {
        ServerLevel level = helper.getLevel();
        try {
            for (java.lang.reflect.Field field : ServerLevel.class.getDeclaredFields()) {
                if (net.minecraft.world.level.entity.PersistentEntitySectionManager.class.isAssignableFrom(field.getType())) {
                    field.setAccessible(true);
                    @SuppressWarnings("unchecked")
                    var manager = (net.minecraft.world.level.entity.PersistentEntitySectionManager<Entity>) field.get(level);
                    if (manager.addNewEntityWithoutEvent(player)) {
                        return;
                    }
                    throw helper.assertionException(Component.literal("the target player could not be added to the level"));
                }
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            if (e instanceof net.minecraft.gametest.framework.GameTestAssertException a) {
                throw a;
            }
            throw helper.assertionException(Component.literal("could not place the target player: " + e));
        }
        throw helper.assertionException(Component.literal("ServerLevel has no entity manager field"));
    }

    /** Turns the pack's PvP opt-in on or off for a player (Upgrade Arsenal's PlayerData.pvp, read by reflection). */
    private static void uaPvp(ServerPlayer player, boolean on) {
        if (!ModList.get().isLoaded(UA)) {
            return;
        }
        try {
            Class<?> data = Class.forName("com.upgradearsenal.PlayerData");
            Object d = data.getMethod("get", Player.class).invoke(null, player);
            data.getField("pvp").setBoolean(d, on);
        } catch (ReflectiveOperationException e) {
            LOG.warn("[DamageSweep] could not set the pack's PvP flag: {}", e.toString());
        }
    }

    /** The pack's PvP damage factor (UA GuardConfig.pvpDamage), 1 without the pack. */
    private static float uaPvpDamage() {
        if (!ModList.get().isLoaded(UA)) {
            return 1f;
        }
        try {
            return ((Number) Class.forName("com.upgradearsenal.GuardConfig").getMethod("pvpDamage").invoke(null)).floatValue();
        } catch (ReflectiveOperationException e) {
            return 0.35f;
        }
    }

    private static void fill(GameTestHelper helper, int x0, int y0, int z0, int x1, int y1, int z1, Block block) {
        for (BlockPos pos : BlockPos.betweenClosed(x0, y0, z0, x1, y1, z1)) {
            helper.setBlock(pos, block);
        }
    }

    private static String fmt(double v) {
        return String.format(Locale.ROOT, "%.2f", v);
    }

    private static String pct(double share) {
        return Math.round(share * 100) + "%";
    }

    /**
     * A detached server player (as in {@code TerrainTest}) whose blows always land at full strength (it is never ticked,
     * so its attack timer would stay empty), whose client counts as loaded and whose abilities match its game mode
     * (else a player takes no damage at all).
     */
    private static ServerPlayer player(GameTestHelper helper, GameType mode, String name) {
        ServerLevel level = helper.getLevel();
        MinecraftServer server = level.getServer();
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), name), false);
        ServerPlayer player = new ServerPlayer(server, level, cookie.gameProfile(), cookie.clientInformation()) {
            @Override
            public GameType gameMode() {
                return mode;
            }

            @Override
            public float getAttackStrengthScale(float a) {
                return 1f;
            }
        };
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        // NeoForge's game-test setup for a mock connection: acts as a NeoForge client that has every payload channel,
        // so the mod's own syncs (cooldowns, the pack's PathBridge sync) go into the embedded channel instead of throwing
        net.neoforged.neoforge.network.registration.NetworkRegistry.configureMockConnection(connection);
        new ServerGamePacketListenerImpl(server, connection, player, cookie);
        player.connection.markClientLoaded();
        // the abilities come from the test server's default mode (creative: invulnerable, so Player.hurtServer refuses
        // every hit); overriding gameMode() does not touch them, so set them from the mode this player stands for
        mode.updatePlayerAbilities(player.getAbilities());
        player.setPos(Vec3.atBottomCenterOf(helper.absolutePos(BlockPos.ZERO)).add(0, 8, 0));
        return player;
    }
}
