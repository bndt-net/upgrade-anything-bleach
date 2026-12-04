package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Predicate;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.QuincyBalance;
import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.util.random.Weighted;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.level.entity.EntityTypeTest;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.level.LevelEvent;

/**
 * Hollow spawning.
 * <ul>
 * <li><b>Overworld</b> (and the Plus in the Overworld and Soul Society): vanilla natural spawning. {@link #onPotentialSpawns}
 * adds the tier-1 Hollows (MONSTER, night, open sky) and the Plus (AMBIENT) with the weights from {@link HollowKind}.
 * A Hollow only spawns where the nearest player is one Hollows hunt ({@link SpiritSense#hunts}).</li>
 * <li><b>Hueco Mundo</b>: no vanilla Hollow spawning at all. The vanilla spawner there filled the whole MONSTER cap
 * (70 per player, at any light, every tick) with Hollows. Instead a director ({@link #tickHueco}, called once a tick
 * from {@code world/HollowTide}) sends small groups to each player on a timer, out of sight, under per-player and
 * dimension caps, with the tier chosen by zone and by distance from the player's arrival point. All numbers:
 * {@link SpawnStats}. During a Hollow tide the director pauses and {@link #tidePack} sends the tide's packs instead.</li>
 * </ul>
 */
public final class HollowSpawns {
    private static final ResourceKey<Biome> HUECO_ROCKLANDS = ResourceKey.create(Registries.BIOME, BleachMod.id("hueco_rocklands"));
    private static final ResourceKey<Biome> MENOS_FOREST = ResourceKey.create(Registries.BIOME, BleachMod.id("menos_forest"));
    private static final String ARRIVAL_X = "bleachmod_hueco_arrival_x", ARRIVAL_Z = "bleachmod_hueco_arrival_z",
            SEEN = "bleachmod_hueco_seen";
    private static List<Weighted<MobSpawnSettings.SpawnerData>> overworldHollows;
    private static Weighted<MobSpawnSettings.SpawnerData> plus;
    private static Weighted<MobSpawnSettings.SpawnerData> bawabawa;
    /** Per player: game time before which no new ambient group comes. Not saved: a restart gives a quiet grace. */
    private static final Map<UUID, Long> NEXT_GROUP = new HashMap<>();
    private static final Map<UUID, Long> NEXT_VASTO = new HashMap<>();
    private static final Predicate<HollowEntity> ALIVE = Entity::isAlive;

    private HollowSpawns() {
    }

    /** Built once, after registration, so the same entries are offered on every call (the spawner re-checks them). */
    private static void build() {
        if (plus != null) return;
        List<Weighted<MobSpawnSettings.SpawnerData>> ow = new ArrayList<>();
        for (HollowKind k : HollowKind.values()) {
            if (!k.isHollow()) continue;
            if (k.overworldWeight > 0) {
                ow.add(new Weighted<>(new MobSpawnSettings.SpawnerData(EntityInit.type(k), UniformInt.of(1, 1)), k.overworldWeight));
            }
        }
        overworldHollows = List.copyOf(ow);
        plus = new Weighted<>(new MobSpawnSettings.SpawnerData(EntityInit.PLUS.get(), UniformInt.of(1, 2)), HollowKind.PLUS.overworldWeight);
    }

    static void onPotentialSpawns(LevelEvent.PotentialSpawns event) {
        if (!(event.getLevel() instanceof ServerLevelAccessor accessor)) return;
        build();
        ResourceKey<Level> dim = accessor.getLevel().dimension();
        MobCategory category = event.getMobCategory();
        if (category == MobCategory.MONSTER) {
            // Hueco Mundo's Hollows come from the director (tickHueco), never from the vanilla spawner.
            if (dim != Level.OVERWORLD || excludedBiome(accessor.getBiome(event.getPos()))) return;
            // The balance of souls: near a Quincy who destroyed too many Hollows, Hollows come more often.
            float m = QuincyBalance.spawnMultiplier(accessor.getLevel(), event.getPos());
            if (m == 1f) {
                overworldHollows.forEach(event::addSpawnerData);
            } else {
                for (Weighted<MobSpawnSettings.SpawnerData> w : overworldHollows) {
                    event.addSpawnerData(new Weighted<>(w.value(), Math.max(1, Math.round(w.weight() * m))));
                }
            }
        } else if (category == MobCategory.CREATURE && dim == ModKeys.HUECO_MUNDO) {
            // Bawabawa dozing in the dunes (rarity and sand checks in its placement rule).
            if (bawabawa == null) bawabawa = new Weighted<>(new MobSpawnSettings.SpawnerData(ExpansionInit.BAWABAWA.get(), UniformInt.of(1, 1)),
                    CompanionStats.BAWABAWA_WEIGHT);
            event.addSpawnerData(bawabawa);
        } else if (category == MobCategory.AMBIENT && (dim == Level.OVERWORLD || dim == ModKeys.SOUL_SOCIETY)) {
            event.addSpawnerData(plus);
        }
    }

    private static boolean excludedBiome(Holder<Biome> biome) {
        return biome.is(Biomes.MUSHROOM_FIELDS) || biome.is(Biomes.DEEP_DARK);
    }

    private static boolean natural(EntitySpawnReason reason) {
        return reason == EntitySpawnReason.NATURAL || reason == EntitySpawnReason.CHUNK_GENERATION;
    }

    /** Placement rule for every Hollow. In Hueco Mundo only the ground is checked: the director chooses who and where. */
    static boolean canHollowSpawn(EntityType<HollowEntity> type, ServerLevelAccessor level, EntitySpawnReason reason, BlockPos pos,
                                  RandomSource random) {
        if (!natural(reason)) return Monster.checkAnyLightMonsterSpawnRules(type, level, reason, pos, random);
        HollowKind k = EntityInit.kindOf(type);
        if (k == null || level.getDifficulty() == Difficulty.PEACEFUL) return false;
        ResourceKey<Level> dim = level.getLevel().dimension();
        if (dim == Level.OVERWORLD) {
            return k.tier == 1 && level.getLevel().isDarkOutside() && !excludedBiome(level.getBiome(pos))
                    && huntedNear(level.getLevel(), pos) && Monster.checkSurfaceMonstersSpawnRules(type, level, reason, pos, random);
        }
        return dim == ModKeys.HUECO_MUNDO && reason == EntitySpawnReason.NATURAL && Mob.checkMobSpawnRules(type, level, reason, pos, random);
    }

    /**
     * Spirit sense: an Overworld Hollow only comes where the nearest player (within the vanilla spawn reach) is one
     * Hollows hunt ({@link SpiritSense#hunts}). Around a player who cannot sense them no spawn is spent at all.
     */
    private static boolean huntedNear(ServerLevel level, BlockPos pos) {
        Player nearest = level.getNearestPlayer(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, SpawnStats.OVERWORLD_HOST_RANGE,
                EntitySelector.NO_SPECTATORS);
        return nearest != null && SpiritSense.hunts(nearest);
    }

    /** Placement rule for the Plus: open sky, at night in the Overworld, any time in Soul Society. */
    static boolean canPlusSpawn(EntityType<PlusSoul> type, ServerLevelAccessor level, EntitySpawnReason reason, BlockPos pos,
                                RandomSource random) {
        if (!natural(reason)) return Mob.checkMobSpawnRules(type, level, reason, pos, random);
        ResourceKey<Level> dim = level.getLevel().dimension();
        boolean timeOk = dim == ModKeys.SOUL_SOCIETY || (dim == Level.OVERWORLD && level.getLevel().isDarkOutside());
        // Plus souls are rare: 1 try in 8, and never near another one.
        return timeOk && random.nextInt(HollowKind.PLUS_RARITY) == 0 && level.canSeeSky(pos)
                && Mob.checkMobSpawnRules(type, level, reason, pos, random)
                && level.getEntitiesOfClass(PlusSoul.class, new AABB(pos).inflate(HollowKind.PLUS_SPACING)).isEmpty();
    }

    // ================================================================== Hueco Mundo director

    /** Forget per-player timers (server stopped). */
    public static void reset() {
        NEXT_GROUP.clear();
        NEXT_VASTO.clear();
    }

    /**
     * Once a tick in Hueco Mundo. Every {@link SpawnStats#PASS_INTERVAL} ticks: record arrival points, let far idle
     * ambient Hollows go, and (unless a tide runs) offer each player one ambient group if their timer and the caps allow.
     */
    public static void tickHueco(ServerLevel level, boolean tide) {
        long now = level.getGameTime();
        if (now % SpawnStats.PASS_INTERVAL != 0) return;
        List<ServerPlayer> players = new ArrayList<>();
        for (ServerPlayer p : level.players()) {
            if (p.isAlive() && !p.isSpectator()) {
                trackArrival(p, now);
                // Spirit sense: no ambient groups are spent on a player Hollows cannot notice.
                if (SpiritSense.hunts(p)) players.add(p);
            }
        }
        List<? extends HollowEntity> loaded = level.getEntities(EntityTypeTest.forClass(HollowEntity.class),
                h -> h.isAlive() && !h.isPersistenceRequired());
        despawnIdle(level, loaded);
        if (tide || players.isEmpty() || level.getDifficulty() == Difficulty.PEACEFUL
                || !level.getGameRules().get(GameRules.SPAWN_MOBS) || SpawnStats.rateMultiplier() <= 0) {
            return;
        }
        int total = loaded.size();
        int ceiling = Math.min(SpawnStats.DIM_MAX, SpawnStats.DIM_PER_PLAYER * players.size());
        for (ServerPlayer player : players) {
            if (total >= ceiling) return;
            total += ambientGroup(level, player, now);
        }
    }

    /** Ambient Hollows nobody is near or fighting leave, so the caps keep turning over. Vanilla also removes them past 128. */
    private static void despawnIdle(ServerLevel level, List<? extends HollowEntity> loaded) {
        RandomSource random = level.getRandom();
        for (HollowEntity h : loaded) {
            if (h.entityTags().contains(SpawnStats.AMBIENT_TAG) && h.getTarget() == null && h.tickCount > SpawnStats.IDLE_MIN_AGE
                    && !h.kind().isBoss() && random.nextInt(SpawnStats.IDLE_DESPAWN_CHANCE) == 0
                    && level.getNearestPlayer(h, SpawnStats.IDLE_DESPAWN_DIST) == null) {
                h.discard();
            }
        }
    }

    /** The arrival point resets whenever the player comes back after being away (or dead, or offline) for a moment. */
    private static void trackArrival(ServerPlayer player, long now) {
        CompoundTag tag = player.getPersistentData();
        long seen = tag.getLongOr(SEEN, Long.MIN_VALUE);
        if (seen == Long.MIN_VALUE || now < seen || now - seen > SpawnStats.ARRIVAL_RESET_GAP) {
            tag.putLong(ARRIVAL_X, player.getBlockX());
            tag.putLong(ARRIVAL_Z, player.getBlockZ());
            NEXT_GROUP.put(player.getUUID(), now + SpawnStats.ARRIVAL_GRACE);
        }
        tag.putLong(SEEN, now);
    }

    /** Danger band 0 (calm) .. 3 from horizontal distance to the arrival point; the deep Menos Forest counts one more. */
    static int band(ServerPlayer player, boolean forest) {
        CompoundTag tag = player.getPersistentData();
        double dx = player.getX() - tag.getLongOr(ARRIVAL_X, player.getBlockX());
        double dz = player.getZ() - tag.getLongOr(ARRIVAL_Z, player.getBlockZ());
        double d = Math.sqrt(dx * dx + dz * dz);
        if (d < SpawnStats.CALM_RADIUS) return 0;
        int band = d < SpawnStats.BAND2_FROM ? 1 : d < SpawnStats.BAND3_FROM ? 2 : 3;
        if (forest && player.getBlockY() < SpawnStats.DEEP_FOREST_Y) band = Math.min(3, band + 1);
        return band;
    }

    private static boolean underground(ServerLevel level, ServerPlayer player) {
        BlockPos at = player.blockPosition();
        int surface = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at.getX(), at.getZ());
        return !level.canSeeSky(at.above()) && at.getY() < surface - SpawnStats.UNDERGROUND_DEPTH;
    }

    private static AABB around(ServerPlayer player, double radius) {
        return player.getBoundingBox().inflate(radius, SpawnStats.CAP_HEIGHT, radius);
    }

    /** Tries one ambient group for this player; returns the number of Hollows spawned. */
    private static int ambientGroup(ServerLevel level, ServerPlayer player, long now) {
        UUID id = player.getUUID();
        Long next = NEXT_GROUP.get(id);
        if (next == null) {
            NEXT_GROUP.put(id, now + SpawnStats.ARRIVAL_GRACE);
            return 0;
        }
        if (now < next) return 0;
        boolean under = underground(level, player);
        Holder<Biome> biome = level.getBiome(player.blockPosition());
        boolean forest = under || biome.is(MENOS_FOREST);
        SpawnStats.Zone zone = forest ? SpawnStats.FOREST : biome.is(HUECO_ROCKLANDS) ? SpawnStats.ROCKLANDS : SpawnStats.DUNES;
        // Caps: count every Hollow (any source) near the player, so players standing together share one budget.
        if (level.getEntitiesOfClass(HollowEntity.class, around(player, SpawnStats.NEAR_RADIUS), ALIVE).size() >= zone.nearCap()) return 0;
        List<HollowEntity> wide = level.getEntitiesOfClass(HollowEntity.class, around(player, SpawnStats.WIDE_RADIUS), ALIVE);
        if (wide.size() >= SpawnStats.WIDE_CAP) return 0;
        int engaged = 0;
        for (HollowEntity h : wide) {
            if (h.getTarget() == player) engaged++;
        }
        if (engaged >= SpawnStats.ENGAGED_CAP) return 0;

        RandomSource random = level.getRandom();
        int band = band(player, forest);
        List<EntityType<?>> group = plan(level, player, zone, band, now, random);
        int room = SpawnStats.WIDE_CAP - wide.size();
        int spawned = spawnGroup(level, player, group.subList(0, Math.min(group.size(), room)), under, random, true);
        if (spawned > 0) {
            double rate = SpawnStats.rateMultiplier() * QuincyBalance.spawnMultiplier(level, player.blockPosition());
            int wait = Mth.nextInt(random, zone.intervalMin(), zone.intervalMax());
            NEXT_GROUP.put(id, now + Math.max(SpawnStats.PASS_INTERVAL, Math.round(wait / Math.max(0.05, rate))));
        }
        return spawned;
    }

    /** Who comes: leader first. */
    private static List<EntityType<?>> plan(ServerLevel level, ServerPlayer player, SpawnStats.Zone zone, int band, long now,
                                            RandomSource random) {
        List<EntityType<?>> group = new ArrayList<>();
        UUID id = player.getUUID();
        if (band >= 3 && now >= NEXT_VASTO.getOrDefault(id, 0L) && random.nextFloat() < SpawnStats.VASTO_ENCOUNTER_CHANCE
                && level.getEntitiesOfClass(VastoLordeEntity.class, player.getBoundingBox().inflate(SpawnStats.VASTO_ENCOUNTER_SPACING)).isEmpty()) {
            NEXT_VASTO.put(id, now + SpawnStats.VASTO_ENCOUNTER_COOLDOWN);
            group.add(pick(random, k -> k.tier == 4, k -> 1));
            return group;
        }
        if (random.nextFloat() < zone.gillianChance()[band]) {
            group.add(pick(random, k -> k.tier == 2 && !k.colossal() && (k != HollowKind.EVOLVING_GILLIAN || band >= SpawnStats.EVOLVING_GILLIAN_MIN_BAND),
                    HollowSpawns::gillianWeight));
            return group;
        }
        if (random.nextFloat() < zone.colossusChance()[band]) {
            group.add(pick(random, k -> k.tier == 2 && k.colossal(), k -> Math.max(1, k.huecoWeight)));
            return group;
        }
        if (random.nextFloat() < zone.adjuchasChance()[band]) {
            group.add(pick(random, k -> k.tier == 3, k -> Math.max(1, k.huecoWeight)));
            int followers = Mth.nextInt(random, SpawnStats.ADJUCHAS_FOLLOWERS_MIN, SpawnStats.ADJUCHAS_FOLLOWERS_MAX);
            for (int i = 0; i < followers; i++) group.add(lowHollow(random, band));
            return group;
        }
        int size = Mth.nextInt(random, zone.groupMin(), zone.groupMax());
        for (int i = 0; i < size; i++) group.add(lowHollow(random, band));
        return group;
    }

    private static int gillianWeight(HollowKind k) {
        return switch (k) {
            case GILLIAN -> SpawnStats.GILLIAN_WEIGHT;
            case FOREST_GILLIAN -> SpawnStats.FOREST_GILLIAN_WEIGHT;
            case EVOLVING_GILLIAN -> SpawnStats.EVOLVING_GILLIAN_WEIGHT;
            default -> 0;
        };
    }

    /** A tier-1 Hollow by its Hueco weight; inside the calm radius only the weakest (no Grand Fisher). */
    private static EntityType<?> lowHollow(RandomSource random, int band) {
        return pick(random, k -> k.tier == 1 && (band > 0 || k.health <= SpawnStats.CALM_MAX_HEALTH), k -> k.huecoWeight);
    }

    private static EntityType<?> pick(RandomSource random, Predicate<HollowKind> filter, java.util.function.ToIntFunction<HollowKind> weight) {
        List<HollowKind> kinds = new ArrayList<>();
        int total = 0;
        for (HollowKind k : HollowKind.values()) {
            if (k.isHollow() && filter.test(k) && weight.applyAsInt(k) > 0) {
                kinds.add(k);
                total += weight.applyAsInt(k);
            }
        }
        if (kinds.isEmpty()) return EntityInit.type(HollowKind.FISHBONE_D);
        int roll = random.nextInt(total);
        for (HollowKind k : kinds) {
            roll -= weight.applyAsInt(k);
            if (roll < 0) return EntityInit.type(k);
        }
        return EntityInit.type(kinds.getFirst());
    }

    // ================================================================== Hollow tide packs

    /**
     * One tide pack near the player (called by {@code world/HollowTide} on its own timer): an Adjuchas leader with
     * {@link SpawnStats#TIDE_FOLLOWERS_MIN}..{@link SpawnStats#TIDE_FOLLOWERS_MAX} followers, placed like ambient groups.
     * Inside the calm radius there is no Adjuchas and no Gillian. Returns the number spawned.
     */
    public static int tidePack(ServerLevel level, ServerPlayer player) {
        if (!SpiritSense.hunts(player)) return 0; // the tide passes a player Hollows cannot notice
        RandomSource random = level.getRandom();
        if (random.nextFloat() >= SpawnStats.TIDE_PACK_CHANCE) return 0;
        int crowd = level.getEntitiesOfClass(HollowEntity.class, player.getBoundingBox().inflate(SpawnStats.TIDE_CROWD_RANGE), ALIVE).size();
        if (crowd >= SpawnStats.TIDE_CROWD_CAP) return 0;
        boolean under = underground(level, player);
        int band = band(player, under || level.getBiome(player.blockPosition()).is(MENOS_FOREST));
        List<EntityType<?>> pack = new ArrayList<>();
        pack.add(band == 0 ? lowHollow(random, 0) : pick(random, k -> k.tier == 3, k -> Math.max(1, k.huecoWeight)));
        int followers = Mth.nextInt(random, SpawnStats.TIDE_FOLLOWERS_MIN, SpawnStats.TIDE_FOLLOWERS_MAX);
        for (int i = 0; i < followers; i++) {
            pack.add(band > 0 && random.nextFloat() < SpawnStats.TIDE_GILLIAN_CHANCE
                    ? pick(random, k -> k.tier == 2 && !k.colossal(), HollowSpawns::gillianWeight) : lowHollow(random, band));
        }
        return spawnGroup(level, player, pack.subList(0, Math.min(pack.size(), SpawnStats.TIDE_CROWD_CAP - crowd)), under, random, true);
    }

    // ================================================================== placement

    /** Finds a centre out of sight and spawns the leader there and the rest around it. */
    private static int spawnGroup(ServerLevel level, ServerPlayer player, List<EntityType<?>> group, boolean under, RandomSource random,
                                  boolean ambient) {
        if (group.isEmpty()) return 0;
        EntityType<?> leader = group.getFirst();
        BlockPos centre = findCentre(level, player, leader, under, random);
        if (centre == null) return 0;
        if (ModKeys.tierOf(leader) >= 2 && !level.getEntitiesOfClass(HollowEntity.class, new AABB(centre).inflate(SpawnStats.BIG_SPACING),
                h -> h.isAlive() && h.kind().tier >= 2).isEmpty()) {
            return 0;
        }
        int spawned = spawn(level, leader, centre, ambient) ? 1 : 0;
        if (spawned == 0) return 0;
        for (int i = 1; i < group.size(); i++) {
            BlockPos pos = findNear(level, group.get(i), centre, under, random);
            if (pos != null && spawn(level, group.get(i), pos, ambient)) spawned++;
        }
        return spawned;
    }

    /** Behind the player (within the rear arc), {@link SpawnStats#SPAWN_MIN_DIST}..{@link SpawnStats#SPAWN_MAX_DIST} away, on valid ground. */
    private static BlockPos findCentre(ServerLevel level, ServerPlayer player, EntityType<?> type, boolean under, RandomSource random) {
        Vec3 look = player.getLookAngle();
        boolean flat = look.x * look.x + look.z * look.z < 1.0E-4;
        double back = Math.atan2(-look.z, -look.x);
        double arc = Math.toRadians(SpawnStats.REAR_ARC_DEGREES);
        for (int t = 0; t < SpawnStats.CENTRE_TRIES; t++) {
            double angle = flat ? random.nextDouble() * Math.PI * 2 : back + (random.nextDouble() * 2 - 1) * arc;
            int dist = Mth.nextInt(random, SpawnStats.SPAWN_MIN_DIST, SpawnStats.SPAWN_MAX_DIST);
            int x = player.getBlockX() + (int) Math.round(Math.cos(angle) * dist);
            int z = player.getBlockZ() + (int) Math.round(Math.sin(angle) * dist);
            BlockPos pos = under ? caveFloor(level, type, x, player.getBlockY(), z, SpawnStats.CAVE_SCAN_UP, SpawnStats.CAVE_SCAN_DOWN, random)
                    : surface(level, type, x, z, player.getBlockY(), SpawnStats.SURFACE_HEIGHT_WINDOW, random);
            if (pos != null && player.distanceToSqr(Vec3.atBottomCenterOf(pos)) >= (double) SpawnStats.SPAWN_MIN_DIST * SpawnStats.SPAWN_MIN_DIST) {
                return pos;
            }
        }
        return null;
    }

    private static BlockPos findNear(ServerLevel level, EntityType<?> type, BlockPos centre, boolean under, RandomSource random) {
        int s = SpawnStats.GROUP_SPREAD;
        for (int t = 0; t < SpawnStats.MEMBER_TRIES; t++) {
            int x = centre.getX() + random.nextInt(2 * s + 1) - s;
            int z = centre.getZ() + random.nextInt(2 * s + 1) - s;
            BlockPos pos = under ? caveFloor(level, type, x, centre.getY(), z, 3, 3, random) : surface(level, type, x, z, centre.getY(), 3, random);
            if (pos != null) return pos;
        }
        return null;
    }

    /** Top of the ground at x/z under open sky (never inside a roofed building), near {@code nearY}. */
    private static BlockPos surface(ServerLevel level, EntityType<?> type, int x, int z, int nearY, int window, RandomSource random) {
        BlockPos probe = new BlockPos(x, nearY, z);
        if (!level.isLoaded(probe)) return null;
        int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        if (Math.abs(y - nearY) > window) return null;
        BlockPos pos = new BlockPos(x, y, z);
        return level.canSeeSky(pos) && valid(level, type, pos, random) ? pos : null;
    }

    /** A cavern floor at x/z between {@code y + up} and {@code y - down}, out of the open sky. */
    private static BlockPos caveFloor(ServerLevel level, EntityType<?> type, int x, int y, int z, int up, int down, RandomSource random) {
        if (!level.isLoaded(new BlockPos(x, y, z))) return null;
        for (int dy = up; dy >= -down; dy--) {
            BlockPos pos = new BlockPos(x, y + dy, z);
            if (!level.getBlockState(pos.below()).isAir() && level.getBlockState(pos).isAir() && !level.canSeeSky(pos)
                    && valid(level, type, pos, random)) {
                return pos;
            }
        }
        return null;
    }

    /** Ground, placement rule (and the Reishi Lamp veto, via the placement event) and room for the whole hitbox. */
    private static boolean valid(ServerLevel level, EntityType<?> type, BlockPos pos, RandomSource random) {
        return SpawnPlacements.isSpawnPositionOk(type, level, pos)
                && SpawnPlacements.checkSpawnRules(type, level, EntitySpawnReason.NATURAL, pos, random)
                && level.noCollision(type.getSpawnAABB(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5));
    }

    private static boolean spawn(ServerLevel level, EntityType<?> type, BlockPos pos, boolean ambient) {
        Entity e = type.spawn(level, pos, EntitySpawnReason.NATURAL);
        if (e == null) return false;
        // Vasto Lordes are encounters, not ambient: they keep their own (no-despawn) rules.
        if (ambient && ModKeys.tierOf(type) < 4) e.addTag(SpawnStats.AMBIENT_TAG);
        return true;
    }
}
