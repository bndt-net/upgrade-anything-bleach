package com.bleachmod.entity;

import java.util.List;
import java.util.Map;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.ModTab;
import com.bleachmod.world.WorldHooks;
import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.random.Weighted;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnPlacementTypes;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.MobBucketItem;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.loot.IGlobalLootModifier;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent;
import net.neoforged.neoforge.event.level.LevelEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * Soul Society wildlife (Design/HollowRoster.md, "Passive creatures"): the Hell Butterfly, the Spirit Koi and the
 * Rukongai Sweetfish, their spawn eggs, buckets and food, their natural spawns (Soul Society only, added through
 * {@link LevelEvent.PotentialSpawns} so the World lane's biome files stay untouched), the Senkaimon gate escort and the
 * Soul Society fishing modifier. None of them is a Hollow: no tag, no XP, no rating, ignored by Hollows. Numbers:
 * {@link WildlifeStats}.
 */
public final class Wildlife {
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);
    static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(BleachMod.MODID);
    static final DeferredRegister<MapCodec<? extends IGlobalLootModifier>> LOOT_MODIFIERS =
            DeferredRegister.create(NeoForgeRegistries.Keys.GLOBAL_LOOT_MODIFIER_SERIALIZERS, BleachMod.MODID);

    // ------------------------------------------------------------------ entities
    public static final DeferredHolder<EntityType<?>, EntityType<HellButterflyEntity>> HELL_BUTTERFLY = ENTITIES.registerEntityType(
            HellButterflyEntity.ID, HellButterflyEntity::new, MobCategory.AMBIENT,
            b -> b.sized(WildlifeStats.BUTTERFLY_WIDTH, WildlifeStats.BUTTERFLY_HEIGHT).eyeHeight(WildlifeStats.BUTTERFLY_HEIGHT * 0.5f)
                    .clientTrackingRange(8));
    public static final DeferredHolder<EntityType<?>, EntityType<SpiritKoiEntity>> SPIRIT_KOI = ENTITIES.registerEntityType(
            SpiritKoiEntity.ID, SpiritKoiEntity::new, MobCategory.WATER_AMBIENT,
            b -> b.sized(WildlifeStats.KOI_WIDTH, WildlifeStats.KOI_HEIGHT).eyeHeight(WildlifeStats.KOI_HEIGHT * 0.5f).clientTrackingRange(4));
    public static final DeferredHolder<EntityType<?>, EntityType<RukonAyuEntity>> RUKON_AYU = ENTITIES.registerEntityType(
            RukonAyuEntity.ID, RukonAyuEntity::new, MobCategory.WATER_AMBIENT,
            b -> b.sized(WildlifeStats.AYU_WIDTH, WildlifeStats.AYU_HEIGHT).eyeHeight(WildlifeStats.AYU_HEIGHT * 0.5f).clientTrackingRange(4));

    // ------------------------------------------------------------------ items
    public static final DeferredItem<Item> SPIRIT_KOI_ITEM = ModTab.add(ITEMS.registerSimpleItem("spirit_koi",
            p -> p.food(food(WildlifeStats.KOI_RAW_FOOD, WildlifeStats.KOI_RAW_SAT))));
    public static final DeferredItem<Item> GRILLED_SPIRIT_KOI = ModTab.add(ITEMS.registerSimpleItem("grilled_spirit_koi",
            p -> p.food(food(WildlifeStats.KOI_GRILLED_FOOD, WildlifeStats.KOI_GRILLED_SAT))));
    public static final DeferredItem<Item> RUKON_AYU_ITEM = ModTab.add(ITEMS.registerSimpleItem("rukon_ayu",
            p -> p.food(food(WildlifeStats.AYU_RAW_FOOD, WildlifeStats.AYU_RAW_SAT))));
    public static final DeferredItem<Item> SALTED_AYU = ModTab.add(ITEMS.registerSimpleItem("salted_ayu",
            p -> p.food(food(WildlifeStats.AYU_SALTED_FOOD, WildlifeStats.AYU_SALTED_SAT))));
    public static final DeferredItem<Item> SPIRIT_KOI_BUCKET = ModTab.add(ITEMS.registerItem("spirit_koi_bucket",
            p -> new MobBucketItem(SPIRIT_KOI.get(), Fluids.WATER, SoundEvents.BUCKET_EMPTY_FISH, p),
            p -> p.stacksTo(1).component(DataComponents.BUCKET_ENTITY_DATA, CustomData.EMPTY)));
    public static final DeferredItem<Item> RUKON_AYU_BUCKET = ModTab.add(ITEMS.registerItem("rukon_ayu_bucket",
            p -> new MobBucketItem(RUKON_AYU.get(), Fluids.WATER, SoundEvents.BUCKET_EMPTY_FISH, p),
            p -> p.stacksTo(1).component(DataComponents.BUCKET_ENTITY_DATA, CustomData.EMPTY)));

    static {
        egg(HELL_BUTTERFLY);
        egg(SPIRIT_KOI);
        egg(RUKON_AYU);
    }

    // ------------------------------------------------------------------ Soul Society fishing
    public static final DeferredHolder<MapCodec<? extends IGlobalLootModifier>, MapCodec<SoulFishingModifier>> SOUL_FISHING =
            LOOT_MODIFIERS.register("soul_society_fish", () -> SoulFishingModifier.CODEC);

    /** Body widths of the mobs registered here (renderer shadow size), by id. */
    public static final Map<String, Float> WIDTHS = Map.of(
            HellButterflyEntity.ID, WildlifeStats.BUTTERFLY_WIDTH,
            SpiritKoiEntity.ID, WildlifeStats.KOI_WIDTH,
            RukonAyuEntity.ID, WildlifeStats.AYU_WIDTH);

    private static final List<ResourceKey<Biome>> FISH_BIOMES = java.util.Arrays.stream(WildlifeStats.FISH_BIOMES)
            .map(id -> ResourceKey.create(Registries.BIOME, BleachMod.id(id))).toList();

    private static Weighted<MobSpawnSettings.SpawnerData> butterflySpawn, koiSpawn, ayuSpawn;

    private static FoodProperties food(int nutrition, float saturation) {
        return new FoodProperties.Builder().nutrition(nutrition).saturationModifier(saturation).build();
    }

    private static <T extends Mob> void egg(DeferredHolder<EntityType<?>, EntityType<T>> type) {
        ModTab.add(ITEMS.registerItem(type.getId().getPath() + "_spawn_egg", SpawnEggItem::new, p -> p.spawnEgg(type.get())));
    }

    static void init(IEventBus modBus) {
        ITEMS.register(modBus);
        ENTITIES.register(modBus);
        LOOT_MODIFIERS.register(modBus);
        modBus.addListener(Wildlife::onAttributes);
        modBus.addListener(Wildlife::onSpawnPlacements);
        NeoForge.EVENT_BUS.addListener(Wildlife::onPotentialSpawns);
        NeoForge.EVENT_BUS.addListener(Wildlife::onPlayerTick);
    }

    private static void onAttributes(EntityAttributeCreationEvent event) {
        event.put(HELL_BUTTERFLY.get(), HellButterflyEntity.attributes().build());
        event.put(SPIRIT_KOI.get(), SpiritKoiEntity.attributes().build());
        event.put(RUKON_AYU.get(), RukonAyuEntity.attributes().build());
    }

    private static void onSpawnPlacements(RegisterSpawnPlacementsEvent event) {
        event.register(HELL_BUTTERFLY.get(), SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                HellButterflyEntity::canSpawn, RegisterSpawnPlacementsEvent.Operation.REPLACE);
        event.register(SPIRIT_KOI.get(), SpawnPlacementTypes.IN_WATER, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                SpiritKoiEntity::canSpawn, RegisterSpawnPlacementsEvent.Operation.REPLACE);
        event.register(RUKON_AYU.get(), SpawnPlacementTypes.IN_WATER, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                RukonAyuEntity::canSpawn, RegisterSpawnPlacementsEvent.Operation.REPLACE);
    }

    // ------------------------------------------------------------------ natural spawns (Soul Society only)

    private static void onPotentialSpawns(LevelEvent.PotentialSpawns event) {
        if (!(event.getLevel() instanceof ServerLevelAccessor accessor) || accessor.getLevel().dimension() != ModKeys.SOUL_SOCIETY) return;
        if (butterflySpawn == null) {
            butterflySpawn = new Weighted<>(new MobSpawnSettings.SpawnerData(HELL_BUTTERFLY.get(),
                    UniformInt.of(WildlifeStats.BUTTERFLY_GROUP_MIN, WildlifeStats.BUTTERFLY_GROUP_MAX)), WildlifeStats.BUTTERFLY_WEIGHT);
            koiSpawn = new Weighted<>(new MobSpawnSettings.SpawnerData(SPIRIT_KOI.get(),
                    UniformInt.of(WildlifeStats.KOI_GROUP_MIN, WildlifeStats.KOI_GROUP_MAX)), WildlifeStats.KOI_WEIGHT);
            ayuSpawn = new Weighted<>(new MobSpawnSettings.SpawnerData(RUKON_AYU.get(),
                    UniformInt.of(WildlifeStats.AYU_SCHOOL_MIN, WildlifeStats.AYU_SCHOOL_MAX)), WildlifeStats.AYU_WEIGHT);
        }
        MobCategory category = event.getMobCategory();
        if (category == MobCategory.AMBIENT) {
            event.addSpawnerData(butterflySpawn);
        } else if (category == MobCategory.WATER_AMBIENT && fishBiome(accessor.getBiome(event.getPos()))) {
            event.addSpawnerData(koiSpawn);
            event.addSpawnerData(ayuSpawn);
        }
    }

    private static boolean fishBiome(Holder<Biome> biome) {
        for (ResourceKey<Biome> key : FISH_BIOMES) {
            if (biome.is(key)) return true;
        }
        return false;
    }

    /**
     * Placement rule of both fish. Natural spawns only: Soul Society, a Rukongai biome, at Y 50 or above, in water at
     * least {@link WildlifeStats#FISH_MIN_DEPTH} deep, and fewer than {@code cap} of the same fish within
     * {@link WildlifeStats#FISH_CAP_RANGE} blocks. Eggs, buckets and commands are not limited.
     */
    static <T extends Entity> boolean fishSpawnOk(ServerLevelAccessor level, EntitySpawnReason reason, BlockPos pos, Class<T> fish, int cap) {
        if (reason != EntitySpawnReason.NATURAL && reason != EntitySpawnReason.CHUNK_GENERATION) return true;
        if (level.getLevel().dimension() != ModKeys.SOUL_SOCIETY || pos.getY() < WildlifeStats.FISH_MIN_Y) return false;
        for (int i = 0; i < WildlifeStats.FISH_MIN_DEPTH; i++) {
            if (!level.getFluidState(pos.below(i)).is(FluidTags.WATER)) return false;
        }
        if (!fishBiome(level.getBiome(pos))) return false;
        return level.getEntitiesOfClass(fish, new AABB(pos).inflate(WildlifeStats.FISH_CAP_RANGE), Entity::isAlive).size() < cap;
    }

    // ------------------------------------------------------------------ gate escort

    /**
     * Every {@link WildlifeStats#ESCORT_CHECK_TICKS} ticks per player: a lit Senkaimon within
     * {@link WildlifeStats#ESCORT_PLAYER_RANGE} blocks keeps {@link WildlifeStats#ESCORT_COUNT} butterflies circling it.
     * Each check confirms the escorts already there; an escort nobody confirms for a while leaves on its own.
     */
    private static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.isSpectator() || !(player.level() instanceof ServerLevel level)) return;
        if ((player.tickCount + player.getId()) % WildlifeStats.ESCORT_CHECK_TICKS != 0) return;
        BlockPos gate = WorldHooks.openSenkaimonNear(level, player.blockPosition(), WildlifeStats.ESCORT_PLAYER_RANGE);
        if (gate == null) return;
        long now = level.getGameTime();
        boolean[] present = new boolean[WildlifeStats.ESCORT_COUNT];
        for (HellButterflyEntity b : level.getEntitiesOfClass(HellButterflyEntity.class, new AABB(gate).inflate(8),
                b -> b.isAlive() && gate.equals(b.gate()))) {
            int i = b.escortIndex();
            if (i >= 0 && i < present.length && !present[i]) {
                present[i] = true;
                b.confirmEscort(now);
            } else {
                b.discard(); // a duplicate index (two players' checks raced): keep exactly ESCORT_COUNT
            }
        }
        for (int i = 0; i < present.length; i++) {
            if (!present[i]) HellButterflyEntity.spawnEscort(level, gate, i, now);
        }
    }

    private Wildlife() {
    }
}
