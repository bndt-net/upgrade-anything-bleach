package com.bleachmod.structure;

import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;

/**
 * The three places there is only one of in a world (owner ruling 2026-12-05, Design/Structures.md "One per world"):
 * Seireitei and the Royal Palace in Soul Society, Las Noches in Hueco Mundo. Everything else repeats across its dimension.
 *
 * <ul>
 * <li>Seireitei and Las Noches start only in chunk (0, 0) of their dimension. Their structure sets ({@code seireitei_origin},
 * {@code las_noches_origin}: spacing 4096, separation 4095) offer that chunk once per 65536-block region; {@link SiteStructure}
 * refuses every region but the one at the origin.</li>
 * <li>The Royal Palace hangs over the middle of the 1024-block region at the origin, landing floor at Y 261, so its landing
 * is (512, 261, 512) and its start chunk (32, 36) ({@link Site#PALACE_START_DZ} behind it). The set offers a candidate
 * every 4 chunks; {@link SiteStructure} refuses every other one.</li>
 * </ul>
 *
 * <p>Public for other lanes: the World lane's Kakaku Cannon should fly every rider to {@link #PALACE_LANDING} (it used to
 * fly to the middle of the cannon's own 1024-block region, which only matches this palace inside that region).
 */
public final class UniqueSites {
    private UniqueSites() {
    }

    /** The middle of chunk (0, 0): where Seireitei (Soul Society) and Las Noches (Hueco Mundo) stand. Y is the ground's. */
    public static final int ORIGIN_X = 8, ORIGIN_Z = 8;
    /** Seireitei's middle (Soul Society); its main gate is on the west side. Y 0 stands for "on the ground". */
    public static final BlockPos SEIREITEI = new BlockPos(ORIGIN_X, 0, ORIGIN_Z);
    /** Las Noches' middle (Hueco Mundo). Y 0 stands for "on the ground". */
    public static final BlockPos LAS_NOCHES = new BlockPos(ORIGIN_X, 0, ORIGIN_Z);
    /** Where a visitor stands on the Royal Palace landing (Soul Society): the floor is one lower, at {@link Site#PALACE_FLOOR_Y}. */
    public static final BlockPos PALACE_LANDING = new BlockPos(Site.PALACE_GRID / 2, Site.PALACE_FLOOR_Y + 1, Site.PALACE_GRID / 2);
    /** The palace's start chunk: the chunk whose corner lies {@link Site#PALACE_START_DZ} blocks south of the landing. */
    public static final ChunkPos PALACE_START = new ChunkPos(PALACE_LANDING.getX() >> 4, (PALACE_LANDING.getZ() + Site.PALACE_START_DZ) >> 4);

    /** The dimension each unique site belongs to. */
    public static ResourceKey<Level> dimensionOf(String siteId) {
        return switch (siteId) {
            case "seireitei", "royal_palace" -> ModKeys.SOUL_SOCIETY;
            case "las_noches" -> ModKeys.HUECO_MUNDO;
            default -> null;
        };
    }

    /** Is this one of the three one-per-world sites? */
    static boolean unique(Site site) {
        return site == Site.SEIREITEI || site == Site.LAS_NOCHES || site == Site.ROYAL_PALACE;
    }

    /** May {@code site} start in this chunk? Always true for a site that repeats; for the three unique ones only their one chunk. */
    static boolean mayStart(Site site, ChunkPos chunk) {
        return switch (site) {
            case SEIREITEI, LAS_NOCHES -> chunk.x() == 0 && chunk.z() == 0;
            case ROYAL_PALACE -> chunk.equals(PALACE_START);
            default -> true;
        };
    }
}
