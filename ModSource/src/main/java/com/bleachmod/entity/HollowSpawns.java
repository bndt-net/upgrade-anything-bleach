package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.QuincyBalance;
import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.RandomSource;
import net.minecraft.util.random.Weighted;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.event.level.LevelEvent;

/**
 * Natural spawning, keyed on the dimension so no biome file has to change:
 * <ul>
 * <li>{@link #onPotentialSpawns} adds the Hollows (MONSTER) and the Plus (AMBIENT) to the spawn list of every position
 * in the Overworld, Hueco Mundo and Soul Society, with the weights from {@link HollowKind}.</li>
 * <li>The placement predicates decide the rest: night and open sky in the Overworld, Gillians mostly underground in
 * Hueco Mundo, Vasto Lordes very rare and never near each other, Plus souls on the surface.</li>
 * </ul>
 */
final class HollowSpawns {
    private static final ResourceKey<Biome> HUECO_ROCKLANDS = ResourceKey.create(Registries.BIOME, BleachMod.id("hueco_rocklands"));
    private static List<Weighted<MobSpawnSettings.SpawnerData>> overworldHollows;
    private static List<Weighted<MobSpawnSettings.SpawnerData>> huecoHollows;
    private static Weighted<MobSpawnSettings.SpawnerData> plus;
    private static Weighted<MobSpawnSettings.SpawnerData> bawabawa;

    private HollowSpawns() {
    }

    /** Built once, after registration, so the same entries are offered on every call (the spawner re-checks them). */
    private static void build() {
        if (plus != null) return;
        List<Weighted<MobSpawnSettings.SpawnerData>> ow = new ArrayList<>();
        List<Weighted<MobSpawnSettings.SpawnerData>> hm = new ArrayList<>();
        for (HollowKind k : HollowKind.values()) {
            if (!k.isHollow()) continue;
            EntityType<?> type = EntityInit.type(k);
            if (k.overworldWeight > 0) ow.add(new Weighted<>(new MobSpawnSettings.SpawnerData(type, UniformInt.of(1, 1)), k.overworldWeight));
            if (k.huecoWeight > 0) {
                int max = k.tier == 1 ? 2 : 1;
                hm.add(new Weighted<>(new MobSpawnSettings.SpawnerData(type, UniformInt.of(1, max)), k.huecoWeight));
            }
        }
        overworldHollows = List.copyOf(ow);
        huecoHollows = List.copyOf(hm);
        plus = new Weighted<>(new MobSpawnSettings.SpawnerData(EntityInit.PLUS.get(), UniformInt.of(1, 2)), HollowKind.PLUS.overworldWeight);
    }

    static void onPotentialSpawns(LevelEvent.PotentialSpawns event) {
        if (!(event.getLevel() instanceof ServerLevelAccessor accessor)) return;
        build();
        ResourceKey<Level> dim = accessor.getLevel().dimension();
        MobCategory category = event.getMobCategory();
        if (category == MobCategory.MONSTER) {
            List<Weighted<MobSpawnSettings.SpawnerData>> list = null;
            if (dim == Level.OVERWORLD && !excludedBiome(accessor.getBiome(event.getPos()))) {
                list = overworldHollows;
            } else if (dim == ModKeys.HUECO_MUNDO) {
                list = huecoHollows;
            }
            if (list == null) return;
            // The balance of souls: near a Quincy who destroyed too many Hollows, Hollows come more often.
            float m = QuincyBalance.spawnMultiplier(accessor.getLevel(), event.getPos());
            if (m == 1f) {
                list.forEach(event::addSpawnerData);
            } else {
                for (Weighted<MobSpawnSettings.SpawnerData> w : list) {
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

    /** Placement rule for every Hollow. */
    static boolean canHollowSpawn(EntityType<HollowEntity> type, ServerLevelAccessor level, EntitySpawnReason reason, BlockPos pos,
                                  RandomSource random) {
        if (!natural(reason)) return Monster.checkAnyLightMonsterSpawnRules(type, level, reason, pos, random);
        HollowKind k = EntityInit.kindOf(type);
        if (k == null || level.getDifficulty() == Difficulty.PEACEFUL) return false;
        ResourceKey<Level> dim = level.getLevel().dimension();
        if (dim == Level.OVERWORLD) {
            return k.tier == 1 && level.getLevel().isDarkOutside() && !excludedBiome(level.getBiome(pos))
                    && Monster.checkSurfaceMonstersSpawnRules(type, level, reason, pos, random);
        }
        if (dim != ModKeys.HUECO_MUNDO || !Mob.checkMobSpawnRules(type, level, reason, pos, random)) return false;
        boolean open = level.canSeeSky(pos);
        return switch (k.tier) {
            // Adjuchas hunt the Rocklands; a newcomer on the dunes should meet ordinary Hollows first.
            case 3 -> level.getBiome(pos).is(HUECO_ROCKLANDS) || random.nextInt(HollowKind.ADJUCHAS_OFF_ROCKLANDS) == 0;
            // The Menos Forest is underground: Gillians mostly spawn in the caverns; the colossi stay on the dunes.
            case 2 -> k.colossal() ? open : (!open || random.nextInt(4) == 0);
            case 4 -> random.nextInt(HollowKind.VASTO_RARITY) == 0 && level.getEntitiesOfClass(VastoLordeEntity.class,
                    new AABB(pos).inflate(HollowKind.VASTO_SPACING)).isEmpty();
            default -> true;
        };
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
}
