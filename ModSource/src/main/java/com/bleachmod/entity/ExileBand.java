package com.bleachmod.entity;

import java.util.List;

import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.entity.EntityTypeTest;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

/**
 * The wandering exiles' band (Design/Expansion.md 21.2): every {@link CompanionStats#BAND_CHECK_TICKS} in Hueco Mundo,
 * a player out in the open desert with no exile within {@link CompanionStats#BAND_SPACING} blocks may meet a band (1 in
 * {@link CompanionStats#BAND_CHANCE}): Pinto (the leader), Chispa, Caparazón and their Bawabawa appear 32-56 blocks away
 * on open sand. Each of them leaves on its own after five minutes with no player within 128 blocks.
 */
final class ExileBand {
    private ExileBand() {
    }

    static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != ModKeys.HUECO_MUNDO) return;
        if (level.getGameTime() % CompanionStats.BAND_CHECK_TICKS != 0 || level.players().isEmpty()) return;
        List<? extends ExileEntity> exiles = level.getEntities(EntityTypeTest.forClass(ExileEntity.class), e -> e.isAlive());
        RandomSource random = level.getRandom();
        for (ServerPlayer player : level.players()) {
            if (player.isSpectator() || !level.canSeeSky(player.blockPosition())) continue;
            double spacing = CompanionStats.BAND_SPACING * CompanionStats.BAND_SPACING;
            boolean near = false;
            for (ExileEntity e : exiles) {
                if (e.distanceToSqr(player) < spacing) {
                    near = true;
                    break;
                }
            }
            if (near || random.nextInt(CompanionStats.BAND_CHANCE) != 0) continue;
            if (spawnBand(level, player, random)) return; // one band per check
        }
    }

    /** Spawns a band on open sand near the player; false if no spot was found. */
    static boolean spawnBand(ServerLevel level, ServerPlayer player, RandomSource random) {
        for (int attempt = 0; attempt < 8; attempt++) {
            double angle = random.nextDouble() * Math.PI * 2;
            int dist = CompanionStats.BAND_MIN_DISTANCE + random.nextInt(CompanionStats.BAND_MAX_DISTANCE - CompanionStats.BAND_MIN_DISTANCE + 1);
            int x = (int) Math.floor(player.getX() + Math.cos(angle) * dist), z = (int) Math.floor(player.getZ() + Math.sin(angle) * dist);
            if (!level.isLoaded(new BlockPos(x, 0, z))) continue;
            int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            BlockPos pos = new BlockPos(x, y, z);
            if (!level.canSeeSky(pos) || !level.getBlockState(pos.below()).is(BlockTags.SAND) && !isModSand(level, pos.below())) continue;
            ExileEntity leader = spawn(level, ExpansionInit.EXILE_PINTO.get(), pos);
            if (leader == null) return false;
            ExileEntity a = spawn(level, ExpansionInit.EXILE_CHISPA.get(), pos.offset(2, 0, 1));
            ExileEntity b = spawn(level, ExpansionInit.EXILE_CAPARAZON.get(), pos.offset(-2, 0, 1));
            if (a != null) a.leader = leader.getUUID();
            if (b != null) b.leader = leader.getUUID();
            BawabawaEntity mount = spawn(level, ExpansionInit.BAWABAWA.get(), pos.offset(0, 0, -3));
            if (mount != null) mount.bandLeader = leader.getUUID();
            return true;
        }
        return false;
    }

    private static boolean isModSand(ServerLevel level, BlockPos pos) {
        return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos).getBlock()).getPath().contains("sand");
    }

    private static <T extends Mob> T spawn(ServerLevel level, EntityType<T> type, BlockPos at) {
        T e = type.create(level, EntitySpawnReason.EVENT);
        if (e == null) return null;
        int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at.getX(), at.getZ());
        e.snapTo(at.getX() + 0.5, y, at.getZ() + 0.5, level.getRandom().nextFloat() * 360f, 0f);
        level.addFreshEntity(e);
        return e;
    }
}
