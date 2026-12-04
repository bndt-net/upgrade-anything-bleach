package com.bleachmod.world;

import java.util.Comparator;
import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.village.poi.PoiManager;
import net.minecraft.world.entity.ai.village.poi.PoiRecord;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/**
 * What the World lane tells other lanes about where a player stands (Design/Expansion.md 21.1 and 21.2). Plain static
 * calls with no side effects, safe on both sides unless marked server side; the numbers are in {@link WorldRules}.
 */
public final class WorldHooks {
    /** Reishi-dense air: Reiatsu regeneration multiplier (1.5 in Hueco Mundo, else 1). */
    public static float reiatsuRegenMultiplier(Player player) {
        return inHuecoMundo(player) ? WorldRules.HUECO_REIATSU_REGEN_MULTIPLIER : 1f;
    }

    /** Reishi-dense air: Quincy technique cost multiplier (0.8 in Hueco Mundo, else 1). */
    public static float quincyCostMultiplier(Player player) {
        return inHuecoMundo(player) ? WorldRules.HUECO_QUINCY_COST_MULTIPLIER : 1f;
    }

    /** The hunting ground: spirit XP multiplier for Hollow kills (1.25 in Hueco Mundo, else 1). */
    public static float hollowXpMultiplier(Player player) {
        return inHuecoMundo(player) ? WorldRules.HUECO_HOLLOW_XP_MULTIPLIER : 1f;
    }

    /** Whether a Hollow tide is running in this level (only ever in Hueco Mundo). Works on the client too. */
    public static boolean tideActive(Level level) {
        return HollowTide.active(level);
    }

    /**
     * The top-centre portal block (right under the middle of the lintel) of the nearest lit Senkaimon within
     * {@code radius} blocks of {@code pos}, or null. Server side; cheap enough to call once every 2 seconds per player.
     *
     * <p>Reads the level's point-of-interest index ({@link WorldPoi#OPEN_SENKAIMON}, fully open cells only), never the
     * blocks around: only chunks already loaded are asked, so it never loads or generates a chunk. The index is saved
     * with the world, so gates lit before a restart or a chunk unload are found again. "Nearest" is by straight-line
     * distance from {@code pos} to the nearest open cell of a gate; for an even-width gate the top-centre is the middle
     * column given by {@link SenkaimonShape#topCentre}.
     */
    public static @Nullable BlockPos openSenkaimonNear(ServerLevel level, BlockPos pos, int radius) {
        if (radius <= 0) {
            return null;
        }
        PoiManager pois = level.getPoiManager();
        long radiusSqr = (long) radius * radius;
        int minChunkX = SectionPos.blockToSectionCoord(pos.getX() - radius);
        int maxChunkX = SectionPos.blockToSectionCoord(pos.getX() + radius);
        int minChunkZ = SectionPos.blockToSectionCoord(pos.getZ() - radius);
        int maxChunkZ = SectionPos.blockToSectionCoord(pos.getZ() + radius);
        List<BlockPos> cells = new java.util.ArrayList<>();
        for (int cx = minChunkX; cx <= maxChunkX; cx++) {
            for (int cz = minChunkZ; cz <= maxChunkZ; cz++) {
                if (!level.hasChunk(cx, cz)) {
                    continue; // never load: an unloaded gate is too far from any player to matter
                }
                pois.getInChunk(type -> type.is(WorldPoi.OPEN_SENKAIMON.key()), new ChunkPos(cx, cz), PoiManager.Occupancy.ANY)
                        .map(PoiRecord::getPos)
                        .filter(cell -> cell.distSqr(pos) <= radiusSqr)
                        .forEach(cells::add);
            }
        }
        if (cells.isEmpty()) {
            return null;
        }
        cells.sort(Comparator.comparingDouble(cell -> cell.distSqr(pos)));
        for (BlockPos cell : cells) {
            // The index trails a block change by one server task; trust the block itself.
            BlockState state = level.getBlockState(cell);
            if (!SenkaimonShape.isPortal(state) || !SenkaimonPortalBlock.isOpen(state)) {
                continue;
            }
            SenkaimonShape.Result gate = SenkaimonShape.find(level, cell, state.getValue(SenkaimonPortalBlock.AXIS));
            if (gate.found()) {
                return gate.shape().topCentre();
            }
        }
        return null;
    }

    public static boolean inHuecoMundo(Player player) {
        return player != null && player.level().dimension() == ModKeys.HUECO_MUNDO;
    }

    private WorldHooks() {
    }
}
