package com.bleachmod.structure;

import java.util.Optional;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.Holder;
import net.minecraft.core.Vec3i;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadType;

/**
 * The placement {@code bleachmod:apart}: a {@code minecraft:random_spread} (same fields, same grid, same salts) that
 * also keeps the Bleach Overworld sites away from each other. The rule, its table and its numbers are in
 * {@link SiteApart}. It stays a RandomSpreadStructurePlacement so /locate and other mods (the pack's own spacing rule
 * asks this placement whether a Bleach site builds) go on treating it as one.
 */
public final class ApartPlacement extends RandomSpreadStructurePlacement {
    private static final MapCodec<ApartPlacement> OWN = RecordCodecBuilder.<ApartPlacement>mapCodec(i -> placementCodec(i)
                    .and(i.group(
                            Codec.intRange(0, 4096).fieldOf("spacing").forGetter(RandomSpreadStructurePlacement::spacing),
                            Codec.intRange(0, 4096).fieldOf("separation").forGetter(RandomSpreadStructurePlacement::separation),
                            RandomSpreadType.CODEC.optionalFieldOf("spread_type", RandomSpreadType.LINEAR)
                                    .forGetter(RandomSpreadStructurePlacement::spreadType)))
                    .apply(i, ApartPlacement::new))
            .validate(p -> p.spacing() <= p.separation() ? DataResult.error(() -> "Spacing has to be larger than separation")
                    : DataResult.success(p));

    /** The registered codec, typed as the parent's because {@link #codec()} overrides the parent's method. */
    public static final MapCodec<RandomSpreadStructurePlacement> CODEC = OWN.xmap(p -> p, p -> (ApartPlacement) p);

    public ApartPlacement(Vec3i locateOffset, FrequencyReductionMethod method, float frequency, int salt,
            Optional<ExclusionZone> exclusionZone, int spacing, int separation, RandomSpreadType spreadType) {
        super(locateOffset, method, frequency, salt, exclusionZone, spacing, separation, spreadType);
    }

    @Override
    public boolean isStructureChunk(ChunkGeneratorStructureState state, int sourceX, int sourceZ) {
        // Nearly every chunk ends here: it is not the chunk of its grid cell.
        if (!isPlacementChunk(state, sourceX, sourceZ)) return false;
        return SiteApart.builds(this, state, sourceX, sourceZ);
    }

    /**
     * Only StructureCheck calls this from outside (for /locate on chunks not generated yet; vanilla checks nothing more
     * there). Asking the rule too keeps /locate from naming a site that gave way. {@link #raw} uses the parent's own.
     */
    @Override
    public boolean applyAdditionalChunkRestrictions(int sourceX, int sourceZ, long levelSeed) {
        return super.applyAdditionalChunkRestrictions(sourceX, sourceZ, levelSeed) && SiteApart.buildsForLocate(this, sourceX, sourceZ, levelSeed);
    }

    /** What plain random_spread says: the grid, the frequency and the file's own exclusion zone. */
    boolean raw(ChunkGeneratorStructureState state, int sourceX, int sourceZ) {
        return isPlacementChunk(state, sourceX, sourceZ)
                && super.applyAdditionalChunkRestrictions(sourceX, sourceZ, state.getLevelSeed())
                && applyInteractionsWithOtherStructures(state, sourceX, sourceZ);
    }

    /** The set the file's own exclusion zone names, if it has one. */
    Optional<Holder<StructureSet>> avoids() {
        return exclusionZone().map(ExclusionZone::otherSet);
    }

    @Override
    public MapCodec<RandomSpreadStructurePlacement> codec() {
        return CODEC;
    }
}
