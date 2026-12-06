package com.bleachmod.structure;

import java.util.Optional;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;

/**
 * One of the Bleach places ({@code "site": "<id>"} in the structure file). Finds the spot (ground height at the
 * chunk centre, a buried pocket, or a cavern floor) and hands it to one {@link SitePiece} per district of the site.
 */
public final class SiteStructure extends Structure {
    public static final MapCodec<SiteStructure> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(settingsCodec(i),
            Site.CODEC.fieldOf("site").forGetter(s -> s.site)).apply(i, SiteStructure::new));

    final Site site;

    public SiteStructure(StructureSettings settings, Site site) {
        super(settings);
        this.site = site;
    }

    private static int top(GenerationContext c, int x, int z, Heightmap.Types type) {
        return c.chunkGenerator().getFirstOccupiedHeight(x, z, type, c.heightAccessor(), c.randomState());
    }

    /** Is the ground here dry (no water or lava over it)? */
    private static boolean dry(GenerationContext c, int x, int z) {
        return top(c, x, z, Heightmap.Types.WORLD_SURFACE_WG) == top(c, x, z, Heightmap.Types.OCEAN_FLOOR_WG);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext c) {
        // Seireitei, Las Noches and the Royal Palace: one per world, in their one chunk (UniqueSites)
        if (!UniqueSites.mayStart(site, c.chunkPos())) return Optional.empty();
        RandomSource r = c.random();
        long seed = r.nextLong();
        Rotation turn = Rotation.getRandom(r);
        if (!site.turns()) turn = Rotation.NONE;
        int x = c.chunkPos().getMiddleBlockX();
        int z = c.chunkPos().getMiddleBlockZ();
        if (site.placement == Site.Placement.PALACE) {
            // the start chunk lies PALACE_START_DZ behind the landing, the site itself is set on the landing
            x = c.chunkPos().getMinBlockX();
            z = c.chunkPos().getMinBlockZ() - Site.PALACE_START_DZ;
            if (palaceCentre(x) != x || palaceCentre(z) != z) return Optional.empty();
        }
        if (site.originGap() > 0 && nearOrigin(c.chunkPos().x(), c.chunkPos().z(), site.originGap())) return Optional.empty();
        int minY = c.heightAccessor().getMinY();
        int maxY = c.heightAccessor().getMaxY();
        int ground = top(c, x, z, Heightmap.Types.WORLD_SURFACE_WG);
        if (ground <= minY + 1 && site.placement != Site.Placement.PALACE) return Optional.empty(); // void, or no terrain yet
        Integer y = switch (site.placement) {
            case SURFACE -> surface(c, x, z, ground);
            case DEN -> dry(c, x, z) ? ground - Site.DEN_DEPTH : null;
            case CAVERN -> cavern(c, x, z, ground);
            case LEVELLED -> levelled(c, x, z);
            case PALACE -> Site.PALACE_FLOOR_Y;
        };
        if (y == null || y - site.below <= minY + 1 || y + site.above >= maxY) return Optional.empty();
        BlockPos at = new BlockPos(x, y, z);
        Rotation t = turn;
        int parts = site.parts().size();
        return Optional.of(new GenerationStub(at, b -> {
            for (int i = 0; i < parts; i++) b.addPiece(new SitePiece(site, seed, at, t, i));
        }));
    }

    /** Is this chunk within {@code gap} chunks of an origin Las Noches (chunk 0, 0 of its region)? */
    private static boolean nearOrigin(int cx, int cz, int gap) {
        int half = Site.ORIGIN_REGION / 2;
        int dx = Math.floorMod(cx + half, Site.ORIGIN_REGION) - half;
        int dz = Math.floorMod(cz + half, Site.ORIGIN_REGION) - half;
        return Math.max(Math.abs(dx), Math.abs(dz)) <= gap;
    }

    private static int palaceCentre(int coordinate) {
        return Math.floorDiv(coordinate, Site.PALACE_GRID) * Site.PALACE_GRID + Site.PALACE_GRID / 2;
    }

    /** The mean ground height of nine points across the site (half its reach apart). */
    private Integer levelled(GenerationContext c, int x, int z) {
        int s = site.reach / 2;
        int sum = 0;
        for (int i = -1; i <= 1; i++)
            for (int j = -1; j <= 1; j++) sum += top(c, x + i * s, z + j * s, Heightmap.Types.WORLD_SURFACE_WG);
        return Math.round(sum / 9.0F);
    }

    /** The ground height at the centre, if the plot is dry and fairly level. */
    private Integer surface(GenerationContext c, int x, int z, int ground) {
        int s = Math.max(4, site.reach / 2);
        int lo = ground;
        int hi = ground;
        for (int i = -1; i <= 1; i++) {
            for (int j = -1; j <= 1; j++) {
                int px = x + i * s;
                int pz = z + j * s;
                if (!dry(c, px, pz)) return null;
                int h = top(c, px, pz, Heightmap.Types.WORLD_SURFACE_WG);
                lo = Math.min(lo, h);
                hi = Math.max(hi, h);
            }
        }
        return hi - lo > site.steep ? null : ground;
    }

    /** The highest cavern floor with room over it, deep enough to leave rock on top; or a depth to dig one at. */
    private static Integer cavern(GenerationContext c, int x, int z, int ground) {
        NoiseColumn col = c.chunkGenerator().getBaseColumn(x, z, c.heightAccessor(), c.randomState());
        int start = ground - Site.CAVERN_COVER - Site.CAVERN_HEIGHT;
        int stop = c.heightAccessor().getMinY() + 16;
        for (int y = start; y > stop; y--) {
            if (solid(col.getBlock(y)) && open(col.getBlock(y + 1)) && open(col.getBlock(y + 2)) && open(col.getBlock(y + 3))
                    && open(col.getBlock(y + 4))) {
                return y;
            }
        }
        return start - 4;
    }

    private static boolean solid(BlockState s) {
        return !s.isAir() && s.getFluidState().isEmpty();
    }

    private static boolean open(BlockState s) {
        return s.isAir();
    }

    @Override
    public StructureType<?> type() {
        return StructureInit.SITE.get();
    }
}
