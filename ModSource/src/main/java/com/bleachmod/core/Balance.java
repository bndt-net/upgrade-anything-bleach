package com.bleachmod.core;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Set;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.jspecify.annotations.Nullable;

/**
 * The server's balance multipliers, file {@code config/bleachmod-balance.toml} (a world may override it from its
 * {@code serverconfig} folder; the server's values are sent to clients). Each one multiplies what the lanes' own stats
 * tables say ({@code HollowKind}, {@code NpcKind}, {@code CombatStats}, {@code Progression}, {@code KanStats}); all are
 * 1.0 by default, which is the standalone balance of Design/Balance.md section 10. A modpack ships its own file:
 * the Upgrade Anything values are in {@code Pack/overrides/config} and explained in Design/Balance.md section 13.
 *
 * <p>Mob health and mob damage are applied here, for every Hollow and for the Gotei 13 and Las Noches fighters.
 * The other lanes ask for their factor: {@link #playerDamage}, {@link #spiritXp}, {@link #kan}. Cero craters have a
 * switch and a size factor of their own: {@link #ceroCraters}, {@link #craterSize}.
 *
 * <p><b>Scaling with the player</b> (Design/Balance.md section 15; option {@code scaling}). Our enemies grow with the
 * players near them by Upgrade Arsenal's model, so the pack is one system:
 * <ul>
 * <li>Strength S = path + gear. Path: {@code scalingStrengthPerLevel} x spirit level, plus {@link #STAGE_STRENGTH} for
 * the highest stage reached, at most {@link #MAX_PATH_STRENGTH} ({@link #pathStrength}). Gear: 0 to 10 from extra max
 * health, armour and toughness.</li>
 * <li>Ordinary enemies (Hollows of classes 1 to 3, Arrancar): buffed once, a tick after they appear, from the nearest
 * player within {@link #RADIUS} blocks: health +5% per S, damage +3% per S, armour + S / 10, knockback resistance
 * + S / 100, with caps. The damage part is kept on the mob and applied to every blow it deals (claws, Cero, moves), not
 * to its attack attribute.</li>
 * <li>Bosses (Vasto Lordes, captains, Jidanbo, Espada, Privaron): per person. A boss hits a player g times as hard and
 * takes 1 / g of that player's damage, g = {@link #bossFactor} in 0.6 .. 3.0. Their health never changes.</li>
 * <li>While scaling is on, the tables count as what an equally advanced player meets: Hollows start from
 * {@link #SCALED_HOLLOW_BASE} and the others from {@link #SCALED_NPC_BASE} of their table health and damage.</li>
 * </ul>
 * With Upgrade Arsenal installed, {@code compat.arsenal.ScalingBridge} hands the work to it ({@link #scaledBy}): the buff
 * numbers are its own, from its own measure of the nearest player (which then counts our path through its addon hook),
 * and its per-person boss rule replaces ours. One system at a time.
 */
public final class Balance {
    public static final String FILE = "bleachmod-balance.toml";

    private static final double MIN = 0.1, MAX = 10.0;
    private static final Identifier HEALTH_ID = BleachMod.id("balance_health");

    // ------------------------------------------------------------------ scaling with the player: the numbers

    /** Strength each stage is worth on top of the levels, index = stage: human, awakened, Shikai, Bankai, mask. */
    public static final double[] STAGE_STRENGTH = {0, 0, 5, 7, 8};
    /** The path part of strength never passes this (Upgrade Arsenal's top level; level 50 at stage 4 is 28). */
    public static final double MAX_PATH_STRENGTH = 30;
    /** Gear: +1 per 4 extra max health, +1 per 5 armour, +1 per 4 toughness, at most 10 (Upgrade Arsenal's measure). */
    private static final double GEAR_PER_HEALTH = 4, GEAR_PER_ARMOR = 5, GEAR_PER_TOUGHNESS = 4, GEAR_MAX = 10;
    /**
     * Ordinary enemies, per point of strength. Health is 18% below the first tuning (5% a point, cap 1.5). The health
     * cap is the option; damage stops at this share of it, which keeps the default damage cap at +90%.
     */
    private static final double HEALTH_PER_STRENGTH = 0.041, DAMAGE_PER_STRENGTH = 0.03, DAMAGE_CAP_SHARE = 0.9 / 1.23;
    /** Default of the health cap option. */
    private static final double HEALTH_CAP_DEFAULT = 1.23;
    /** Share of a boss's extra toughness (g above 1) that applies to a player's blows on it: 18% below g itself. */
    private static final double BOSS_HEALTH_SHARE = 0.82;
    private static final double ARMOR_PER_STRENGTH = 0.1, ARMOR_CAP = 4, KNOCKBACK_PER_STRENGTH = 0.01, KNOCKBACK_CAP = 0.3;
    /** The nearest player within this many blocks decides an enemy's buff. */
    public static final double RADIUS = 128;
    /** Bosses: g is 0.6 at strength 0, 1.0 at BOSS_EVEN, then +1 per BOSS_RISE points, never outside BOSS_MIN .. BOSS_MAX. */
    private static final double BOSS_EVEN = 15, BOSS_RISE = 30, BOSS_MIN = 0.6, BOSS_MAX = 3.0;
    /**
     * Share of the table health and damage our enemies start from while scaling is on. The tables are tuned for the
     * player expected to fight each mob; these put that fight back where it was once the buff is on top: an iron-geared
     * new player (strength 5, health x 1.25) meets an ordinary Hollow at 0.8 x 1.25 = 1.0, and the captains and Espada
     * (g 1.2 to 1.75 for the players they were made for) come out between 0.8 and 1.25 of their tables.
     */
    public static final double SCALED_HOLLOW_BASE = 0.8, SCALED_NPC_BASE = 0.7;
    /** Bosses for scaling besides the Vasto Lordes and {@link SpiritPressure#isBoss}: the Privaron Espada. */
    private static final Set<String> EXTRA_BOSSES = Set.of("privaron_dordoni", "privaron_cirucci", "privaron_gantenbainne");

    private static final Identifier SCALE_HEALTH_ID = BleachMod.id("scale_health");
    private static final Identifier SCALE_ARMOR_ID = BleachMod.id("scale_armor");
    private static final Identifier SCALE_KNOCKBACK_ID = BleachMod.id("scale_knockback");
    /** Key in a mob's persistent data once it has been buffed: {@code damage} is its damage bonus (0.3 = +30%). */
    private static final String SCALE_KEY = "bleachmod_scaling";

    private static final ModConfigSpec SPEC;
    private static final ModConfigSpec.DoubleValue HOLLOW_HEALTH, HOLLOW_DAMAGE, NPC_HEALTH, NPC_DAMAGE;
    private static final ModConfigSpec.DoubleValue ZANPAKUTO_DAMAGE, TECHNIQUE_DAMAGE, PVP_DAMAGE, SPIRIT_XP, KAN;
    private static final ModConfigSpec.BooleanValue CERO_CRATERS;
    private static final ModConfigSpec.DoubleValue CRATER_SIZE;
    private static final ModConfigSpec.DoubleValue HOLLOW_SPAWN_RATE;
    private static final ModConfigSpec.BooleanValue SCALING;
    private static final ModConfigSpec.DoubleValue SCALING_PER_LEVEL, SCALING_CAP;
    private static final ModConfigSpec.IntValue IMPRINT_TO_AWAKEN;
    /** Range of {@code asauchiImprintToAwaken}; its default is {@code CombatStats.IMPRINT_MAX}. */
    private static final int IMPRINT_MIN = 10, IMPRINT_LIMIT = 100000;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        HOLLOW_HEALTH = value(b, "hollowHealth", "Health of every Hollow, from the ordinary ones to the Vasto Lordes.",
                "Takes effect on Hollows that appear after the change.");
        HOLLOW_DAMAGE = value(b, "hollowDamage", "Damage dealt by every Hollow: claws, Cero and their other moves.");
        NPC_HEALTH = value(b, "npcHealth", "Health of the captains, Jidanbo, Arrancar, Espada and Privaron Espada.",
                "Takes effect on those that appear after the change.");
        NPC_DAMAGE = value(b, "npcDamage", "Damage dealt by the captains, Jidanbo, Arrancar, Espada and Privaron Espada.");
        ZANPAKUTO_DAMAGE = value(b, "zanpakutoDamage", "Damage of a player's sword blows with an Asauchi or a Zanpakuto in any form.");
        TECHNIQUE_DAMAGE = value(b, "techniqueDamage",
                "Damage of a player's techniques: sword techniques, Cero, Quincy arrows, Fullbring blasts.");
        PVP_DAMAGE = value(b, "pvpDamage", "A further factor on zanpakutoDamage and techniqueDamage when the target is another player.");
        SPIRIT_XP = value(b, "spiritXp", "Spirit XP from every source (kills, quests, duels, Jinzen in the Dangai).");
        KAN = value(b, "kan", "Kan dropped by Hollows and paid out by the Proving Pit.");
        CERO_CRATERS = b.comment("Ceros carve a crater where they land: the player's masked Cero, the Hollows' and the Espada's.",
                        "A player's Cero only where that player may break blocks; a mob's only when the mob griefing game rule allows.")
                .translation("bleachmod.configuration.ceroCraters").define("ceroCraters", true);
        CRATER_SIZE = value(b, "craterSize", "Radius of Cero craters.");
        HOLLOW_SPAWN_RATE = b.comment("Hueco Mundo ambient Hollow spawn rate. Divides the wait between groups; caps are unchanged.",
                        "0 turns ambient Hollow spawns off (tides still run).")
                .translation("bleachmod.configuration.hollowSpawnRate").defineInRange("hollowSpawnRate", 1.0, 0.0, 4.0);
        SCALING = b.comment("Enemies grow with the players near them. A Hollow or Arrancar takes health, damage and armour from the strength of the",
                        "nearest player when it appears; Vasto Lordes, captains, Jidanbo, Espada and Privaron are scaled for each player apart.",
                        "While on, Hollows start from 0.8 and the others from 0.7 of their table values, so a fight at the level it was made for stays about as it was.",
                        "With Upgrade Arsenal its own scaling does this, and spiritual pressure counts as strength for every mob of the pack.",
                        "Off: every enemy of this mod has its table values for everyone, and spiritual pressure counts for nothing in Upgrade Arsenal.")
                .translation("bleachmod.configuration.scaling").define("scaling", true);
        SCALING_PER_LEVEL = b.comment("Strength one spirit level is worth. Strength = this x level, +5 from Shikai, +7 from Bankai, +8 from the mask (at most 30),",
                        "plus 0 to 10 for extra health, armour and toughness. Each point is +4.1% health, +3% damage and 0.1 armour on enemies.")
                .translation("bleachmod.configuration.scalingStrengthPerLevel").defineInRange("scalingStrengthPerLevel", 0.4, 0.0, 2.0);
        SCALING_CAP = b.comment("Highest health bonus from scaling (1.23 = +123%); the damage bonus stops at 0.73 of it (+90% at the default).",
                        "Not used with Upgrade Arsenal, which has its own caps.")
                .translation("bleachmod.configuration.scalingHealthCap").defineInRange("scalingHealthCap", HEALTH_CAP_DEFAULT, 0.0, 10.0);
        IMPRINT_TO_AWAKEN = b.comment("Imprint an Asauchi needs to awaken as its owner's Zanpakuto. What gives Imprint is unchanged, so lower is faster.",
                        "An Asauchi already at or past the number awakens the next time it gains Imprint.")
                .translation("bleachmod.configuration.asauchiImprintToAwaken")
                .defineInRange("asauchiImprintToAwaken", com.bleachmod.combat.CombatStats.IMPRINT_MAX, IMPRINT_MIN, IMPRINT_LIMIT);
        SPEC = b.build();
    }

    private static ModConfigSpec.DoubleValue value(ModConfigSpec.Builder b, String key, String... comment) {
        return b.comment(comment).translation("bleachmod.configuration." + key).defineInRange(key, 1.0, MIN, MAX);
    }

    private Balance() {
    }

    public static void init(ModContainer container) {
        container.registerConfig(ModConfig.Type.SYNCED, SPEC, FILE);
        NeoForge.EVENT_BUS.addListener(Balance::onJoinLevel);
        // Before the Combat lane's own damage rules (mask, charms, armour sets, Blut Vene), which then see the scaled blow.
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, Balance::onIncomingDamage);
        NeoForge.EVENT_BUS.addListener(Balance::onServerTick);
        NeoForge.EVENT_BUS.addListener(Balance::onServerStopping);
        ArmorBonus.init();
    }

    // ------------------------------------------------------------------ what the other lanes ask for

    /**
     * Factor on a player's Bleach damage. {@code technique}: a technique or one of our projectiles; otherwise a sword
     * blow with an item in {@code ModKeys.ZANPAKUTO}. {@code againstPlayer}: the target is a player.
     */
    public static float playerDamage(boolean technique, boolean againstPlayer) {
        if (!SPEC.isLoaded()) {
            return 1f;
        }
        double factor = technique ? TECHNIQUE_DAMAGE.getAsDouble() : ZANPAKUTO_DAMAGE.getAsDouble();
        return (float) (againstPlayer ? factor * PVP_DAMAGE.getAsDouble() : factor);
    }

    /** Factor on all spirit XP. */
    public static float spiritXp() {
        return SPEC.isLoaded() ? (float) SPIRIT_XP.getAsDouble() : 1f;
    }

    /** Factor on Kan dropped by Hollows and paid by the Proving Pit. */
    public static double kan() {
        return SPEC.isLoaded() ? KAN.getAsDouble() : 1.0;
    }

    /** Whether Ceros carve craters at all (Combat lane's {@code WorldDamage}). */
    public static boolean ceroCraters() {
        return !SPEC.isLoaded() || CERO_CRATERS.getAsBoolean();
    }

    /** Factor on Cero crater radii. */
    public static float craterSize() {
        return SPEC.isLoaded() ? (float) CRATER_SIZE.getAsDouble() : 1f;
    }

    /**
     * Imprint at which an Asauchi awakens ({@code combat.Imprint}); the default before the config is loaded. Synced, so
     * a client's item bar and tooltip show the server's number.
     */
    public static int imprintToAwaken() {
        return SPEC.isLoaded() ? IMPRINT_TO_AWAKEN.getAsInt() : com.bleachmod.combat.CombatStats.IMPRINT_MAX;
    }

    /** Factor on how often ambient Hollow groups come in Hueco Mundo ({@code entity.SpawnStats}); 0 = none. */
    public static double hollowSpawnRate() {
        return SPEC.isLoaded() ? HOLLOW_SPAWN_RATE.getAsDouble() : 1.0;
    }

    // ------------------------------------------------------------------ mobs

    private enum Group {
        NONE, HOLLOW, NPC
    }

    /**
     * Hollows by their class tag; the fighters of {@code NpcKind} as the hostile or boss mobs of this mod that are not
     * Hollows (captains, Jidanbo, Arrancar, Espada, Privaron). Traders, companions, Plus souls and the rank-and-file
     * Soul Reaper guard are left alone.
     */
    private static Group group(Entity entity) {
        if (!(entity instanceof Mob mob)) {
            return Group.NONE;
        }
        EntityType<?> type = mob.getType();
        if (ModKeys.tierOf(type) > 0) {
            return Group.HOLLOW;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        if (id == null || !BleachMod.MODID.equals(id.getNamespace())) {
            return Group.NONE;
        }
        return mob instanceof Enemy || SpiritPressure.isBoss(mob) ? Group.NPC : Group.NONE;
    }

    /** The share of its table a mob of this group starts from: 1 unless scaling is on. */
    private static double base(Group group) {
        if (!scaling()) {
            return 1.0;
        }
        return group == Group.HOLLOW ? SCALED_HOLLOW_BASE : SCALED_NPC_BASE;
    }

    /**
     * Max health: one permanent modifier, set when the mob enters the world and corrected when the config changed.
     * A new ordinary enemy is also queued for its buff from the nearest player ({@link #judge}), a tick later, when
     * whoever spawned it has finished setting it up.
     */
    private static void onJoinLevel(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide() || !SPEC.isLoaded() || !(event.getEntity() instanceof LivingEntity living)) {
            return;
        }
        Group group = group(living);
        if (group == Group.NONE) {
            return;
        }
        if (!event.loadedFromDisk() && scaling() && living instanceof Mob mob && ordinary(mob) && !judged(mob)
                && event.getLevel() instanceof ServerLevel level) {
            PENDING.add(new Pending(mob, level.getServer().getTickCount() + 1));
        }
        AttributeInstance health = living.getAttribute(Attributes.MAX_HEALTH);
        if (health == null) {
            return;
        }
        double bonus = (group == Group.HOLLOW ? HOLLOW_HEALTH.getAsDouble() : NPC_HEALTH.getAsDouble()) * base(group) - 1.0;
        AttributeModifier current = health.getModifier(HEALTH_ID);
        if (current == null ? bonus == 0 : current.amount() == bonus) {
            return;
        }
        float share = living.getHealth() / Math.max(1f, living.getMaxHealth());
        if (bonus == 0) {
            health.removeModifier(HEALTH_ID);
        } else {
            health.addOrReplacePermanentModifier(new AttributeModifier(HEALTH_ID, bonus, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
        // A new mob starts full; one loaded from disk keeps the share of health it had.
        living.setHealth(event.loadedFromDisk() ? share * living.getMaxHealth() : living.getMaxHealth());
    }

    /**
     * Damage dealt by our mobs, whatever the move: the blow's source names the mob (melee, shots, hazards). The config
     * factor, the scaled base and the mob's own damage bonus from scaling all land here, so a Cero grows with the claws.
     * Without Upgrade Arsenal the per-person boss factor is applied here too, both ways.
     */
    private static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (!SPEC.isLoaded()) {
            return;
        }
        LivingEntity victim = event.getEntity();
        Entity attacker = event.getSource().getEntity();
        if (attacker == null || attacker == victim) {
            return;
        }
        double factor = 1.0;
        Group group = group(attacker);
        if (group != Group.NONE) {
            factor = (group == Group.HOLLOW ? HOLLOW_DAMAGE.getAsDouble() : NPC_DAMAGE.getAsDouble()) * base(group)
                    * (1.0 + damageBonus(attacker));
            if (victim instanceof ServerPlayer player && bossesHere() && isBoss(attacker)) {
                factor *= bossFactor(player);
            }
        } else if (attacker instanceof ServerPlayer player && bossesHere() && isBoss(victim)) {
            double g = bossFactor(player);
            factor = 1.0 / (g <= 1.0 ? g : 1.0 + BOSS_HEALTH_SHARE * (g - 1.0));
        }
        if (factor != 1.0) {
            event.setAmount((float) (event.getAmount() * factor));
        }
    }

    // ------------------------------------------------------------------ scaling with the player

    /** The buff of an ordinary enemy: health and damage as a share of base (0.5 = +50%), armour points and knockback resistance added. */
    public record Buff(double health, double damage, double armor, double knockback) {
    }

    /** Another mod's scaling that buffs our ordinary enemies instead of ours: the buff for a mob appearing here, or null for none. */
    @FunctionalInterface
    public interface Source {
        @Nullable Buff at(ServerLevel level, Vec3 pos);
    }

    private record Pending(Mob mob, int due) {
    }

    /** New ordinary enemies waiting one tick for their buff. Server thread only. */
    private static final List<Pending> PENDING = new ArrayList<>();
    private static volatile @Nullable Source outside;

    /**
     * Hands scaling to another mod (Upgrade Arsenal, through {@code compat.arsenal.ScalingBridge}): the buff of our
     * ordinary enemies comes from {@code source}, and the per-person boss factor is that mod's business (the bridge marks
     * our bosses for it), so ours is no longer applied. The option {@code scaling} still switches the whole thing.
     */
    public static void scaledBy(Source source) {
        outside = source;
    }

    /** Whether our enemies grow with the players near them (option {@code scaling}). */
    public static boolean scaling() {
        return SPEC.isLoaded() && SCALING.getAsBoolean();
    }

    /** True while the per-person boss factor is ours to apply: scaling on and nobody else doing it. */
    private static boolean bossesHere() {
        return outside == null && scaling();
    }

    /**
     * What this player's spirit path is worth, on Upgrade Arsenal's scale of levels (0 .. 30):
     * {@code scalingStrengthPerLevel} x spirit level + {@link #STAGE_STRENGTH} for the highest stage reached; 0 for a
     * player who has not awakened. The stage, not the form held right now: a mob is judged once, when it appears, and a
     * sealed sword must not make it weaker. Design/Balance.md section 15 has the table this was fitted to.
     */
    public static double pathStrength(Player player) {
        SoulData data = Progression.get(player);
        if (!data.isAwakened()) {
            return 0;
        }
        return pathStrength(data.level(), data.stage());
    }

    /** {@link #pathStrength(Player)} for an awakened player of this spirit level and highest stage. */
    public static double pathStrength(int level, int stage) {
        double perLevel = SPEC.isLoaded() ? SCALING_PER_LEVEL.getAsDouble() : 0.4;
        double stageStrength = STAGE_STRENGTH[Math.clamp(stage, 0, STAGE_STRENGTH.length - 1)];
        return Math.clamp(perLevel * level + stageStrength, 0.0, MAX_PATH_STRENGTH);
    }

    /** 0 .. 10 from what the player wears and has grown: extra max health, armour, toughness. */
    private static double gear(Player player) {
        return Math.clamp((player.getMaxHealth() - 20.0) / GEAR_PER_HEALTH + player.getArmorValue() / GEAR_PER_ARMOR
                + player.getAttributeValue(Attributes.ARMOR_TOUGHNESS) / GEAR_PER_TOUGHNESS, 0.0, GEAR_MAX);
    }

    /** Strength S = path + gear, 0 .. 40. Fake players count for nothing. */
    public static double strength(Player player) {
        return player instanceof FakePlayer ? 0 : pathStrength(player) + gear(player);
    }

    /** g for one strength: 0.6 at 0, 1.0 at 15, 1.5 at 30, 1.83 at 40. */
    static double bossFactor(double strength) {
        double g = strength < BOSS_EVEN ? BOSS_MIN + (1.0 - BOSS_MIN) * strength / BOSS_EVEN : 1.0 + (strength - BOSS_EVEN) / BOSS_RISE;
        return Math.clamp(g, BOSS_MIN, BOSS_MAX);
    }

    /** This player's boss factor without Upgrade Arsenal: a boss hits them g times as hard and takes 1 / g of their damage. */
    public static double bossFactor(Player player) {
        return player instanceof FakePlayer ? 1.0 : bossFactor(strength(player));
    }

    /**
     * Our bosses for scaling: every Vasto Lorde, the captains, Jidanbo, the Espada and the Privaron Espada. They get the
     * per-person factor and never the buff.
     */
    public static boolean isBoss(Entity entity) {
        if (!(entity instanceof Mob mob) || group(mob) == Group.NONE) {
            return false;
        }
        if (ModKeys.tierOf(mob.getType()) == 4 || SpiritPressure.isBoss(mob)) {
            return true;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(mob.getType());
        return id != null && EXTRA_BOSSES.contains(id.getPath());
    }

    /** An enemy that takes the buff: hostile, ours, not a boss. */
    private static boolean ordinary(Mob mob) {
        return mob instanceof Enemy && group(mob) != Group.NONE && !isBoss(mob);
    }

    private static boolean judged(Entity mob) {
        return mob.getPersistentData().contains(SCALE_KEY);
    }

    /** The damage bonus scaling gave this mob (0.3 = +30%), 0 for none. */
    private static double damageBonus(Entity mob) {
        CompoundTag data = mob.getPersistentData();
        return data.contains(SCALE_KEY) ? Math.max(0.0, data.getCompoundOrEmpty(SCALE_KEY).getDoubleOr("damage", 0.0)) : 0.0;
    }

    /** The health bonus scaling gave this mob as a share of its base (0.5 = +50%), 0 for none. */
    public static double healthBonus(LivingEntity mob) {
        AttributeInstance health = mob.getAttribute(Attributes.MAX_HEALTH);
        AttributeModifier modifier = health == null ? null : health.getModifier(SCALE_HEALTH_ID);
        return modifier == null ? 0.0 : modifier.amount();
    }

    /**
     * For the first-encounter rules ({@code entity.Encounters}): what is left of an encounter bonus on a mob that
     * scaling has already raised, so the larger of the two counts and never the sum. {@code health}: the bonus is on max
     * health (both are shares of base, so the rest is the difference); otherwise on attack damage (scaling multiplies
     * every blow, so the rest is the quotient).
     */
    public static double encounterBonus(LivingEntity mob, boolean health, double bonus) {
        if (bonus <= 0) {
            return 0;
        }
        return health ? Math.max(0.0, bonus - healthBonus(mob)) : Math.max(0.0, (1.0 + bonus) / (1.0 + damageBonus(mob)) - 1.0);
    }

    /** The nearest player who counts within {@link #RADIUS}, or null. */
    private static @Nullable ServerPlayer nearest(ServerLevel level, Vec3 pos) {
        ServerPlayer best = null;
        double bestD = RADIUS * RADIUS;
        for (ServerPlayer player : level.players()) {
            if (player.isSpectator() || player instanceof FakePlayer) {
                continue;
            }
            double d = player.position().distanceToSqr(pos);
            if (d <= bestD) {
                bestD = d;
                best = player;
            }
        }
        return best;
    }

    /** Our own buff for a mob appearing here: from the nearest player's strength, or null with nobody near. */
    private static @Nullable Buff own(ServerLevel level, Vec3 pos) {
        ServerPlayer player = nearest(level, pos);
        double s = player == null ? 0 : strength(player);
        if (s <= 0) {
            return null;
        }
        double cap = SCALING_CAP.getAsDouble();
        return new Buff(Math.min(HEALTH_PER_STRENGTH * s, cap), Math.min(DAMAGE_PER_STRENGTH * s, DAMAGE_CAP_SHARE * cap),
                Math.min(ARMOR_PER_STRENGTH * s, ARMOR_CAP), Math.min(KNOCKBACK_PER_STRENGTH * s, KNOCKBACK_CAP));
    }

    private static void onServerTick(ServerTickEvent.Post event) {
        if (PENDING.isEmpty()) {
            return;
        }
        int now = event.getServer().getTickCount();
        List<Mob> due = new ArrayList<>();
        for (Iterator<Pending> it = PENDING.iterator(); it.hasNext(); ) {
            Pending pending = it.next();
            if (pending.due() <= now) {
                it.remove();
                due.add(pending.mob());
            }
        }
        due.forEach(Balance::judge);
    }

    private static void onServerStopping(ServerStoppingEvent event) {
        PENDING.clear();
    }

    /**
     * Buffs a new ordinary enemy once from the nearest player. Never again: a stronger player walking up later changes
     * nothing, so there is no healing in mid-fight. Frozen exhibits (the /test gallery) are left alone.
     */
    private static void judge(Mob mob) {
        if (mob.isRemoved() || !mob.isAlive() || mob.isNoAi() || !scaling() || judged(mob) || !ordinary(mob)
                || !(mob.level() instanceof ServerLevel level)) {
            return;
        }
        Source source = outside;
        Buff buff = source != null ? source.at(level, mob.position()) : own(level, mob.position());
        if (buff != null) {
            apply(mob, buff);
        }
    }

    /** Health stays full, or keeps its share if the mob is already hurt. The modifiers are saved with the mob. */
    private static void apply(Mob mob, Buff buff) {
        float before = mob.getMaxHealth();
        float share = before <= 0 ? 1f : Math.min(1f, mob.getHealth() / before);
        modifier(mob, Attributes.MAX_HEALTH, SCALE_HEALTH_ID, buff.health(), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        modifier(mob, Attributes.ARMOR, SCALE_ARMOR_ID, buff.armor(), AttributeModifier.Operation.ADD_VALUE);
        modifier(mob, Attributes.KNOCKBACK_RESISTANCE, SCALE_KNOCKBACK_ID, buff.knockback(), AttributeModifier.Operation.ADD_VALUE);
        CompoundTag data = new CompoundTag();
        data.putDouble("damage", Math.max(0.0, buff.damage()));
        mob.getPersistentData().put(SCALE_KEY, data);
        mob.setHealth(share >= 0.999f ? mob.getMaxHealth() : mob.getMaxHealth() * share);
    }

    private static void modifier(Mob mob, Holder<Attribute> attribute, Identifier id, double amount, AttributeModifier.Operation operation) {
        AttributeInstance instance = mob.getAttribute(attribute);
        if (instance != null && amount > 0) {
            instance.addOrReplacePermanentModifier(new AttributeModifier(id, amount, operation));
        }
    }
}
