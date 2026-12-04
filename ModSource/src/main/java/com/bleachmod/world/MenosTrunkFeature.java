package com.bleachmod.world;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.IntProvider;
import net.minecraft.util.valueproviders.IntProviders;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;

/**
 * A giant quartz trunk of the Menos Forest (Design/Expansion.md 21.1): a thick column of {@code trunk} rising from the
 * cavern floor straight up through the sand ceiling, ending in a few bare arms and twigs above the dunes. Knots of
 * {@code knot} (Menos Ember) are set into its bark wherever it is inside the ground or the cavern. Feature type
 * {@code bleachmod:menos_trunk}; the configured feature is {@code data/bleachmod/worldgen/feature/menos_trunk.json}.
 *
 * <p>Only air, replaceable blocks, the Hueco ground ({@code #bleachmod:hueco_ground}) and quartz-tree blocks are
 * replaced, so a trunk never cuts through a generated structure.</p>
 */
public record MenosTrunkFeature(BlockState trunk, BlockState knot, BlockState branch, IntProvider radius, IntProvider crownHeight,
        float knotChance) implements Feature {
    public static final MapCodec<MenosTrunkFeature> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            BlockState.CODEC.fieldOf("trunk").forGetter(MenosTrunkFeature::trunk),
            BlockState.CODEC.fieldOf("knot").forGetter(MenosTrunkFeature::knot),
            BlockState.CODEC.fieldOf("branch").forGetter(MenosTrunkFeature::branch),
            IntProviders.codec(1, 3).fieldOf("radius").forGetter(MenosTrunkFeature::radius),
            IntProviders.codec(0, 12).fieldOf("crown_height").forGetter(MenosTrunkFeature::crownHeight),
            Codec.floatRange(0f, 1f).fieldOf("knot_chance").forGetter(MenosTrunkFeature::knotChance))
            .apply(i, MenosTrunkFeature::new));

    private static final TagKey<Block> HUECO_GROUND = TagKey.create(Registries.BLOCK, BleachMod.id("hueco_ground"));

    @Override
    public MapCodec<MenosTrunkFeature> codec() {
        return CODEC;
    }

    @Override
    public boolean place(WorldGenLevel level, ChunkGenerator chunkGenerator, RandomSource random, BlockPos origin) {
        int x0 = origin.getX();
        int z0 = origin.getZ();
        int surface = level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, x0, z0);
        int rise = surface - origin.getY();
        // No ceiling above (open sky) or none found within reach: not a cavern floor.
        if (rise < 8 || rise > WorldRules.MENOS_TRUNK_MAX_HEIGHT) {
            return false;
        }
        int r = this.radius.sample(random);
        int top = surface + this.crownHeight.sample(random);
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int y = origin.getY() - 1; y <= top; y++) {
            // Flared roots: one block wider for the first three blocks.
            int rr = y < origin.getY() + 3 ? r + 1 : r;
            for (int dx = -rr; dx <= rr; dx++) {
                for (int dz = -rr; dz <= rr; dz++) {
                    int d2 = dx * dx + dz * dz;
                    if (d2 > rr * rr + rr) {
                        continue;
                    }
                    pos.set(x0 + dx, y, z0 + dz);
                    if (!replaceable(level.getBlockState(pos))) {
                        continue;
                    }
                    boolean bark = d2 > (rr - 1) * (rr - 1) + (rr - 1);
                    boolean knotted = bark && y >= origin.getY() && y < surface - 1 && random.nextFloat() < this.knotChance;
                    level.setBlock(pos, knotted ? this.knot : this.trunk, Block.UPDATE_CLIENTS);
                }
            }
        }
        // Bare arms near the top, each ending in a twig.
        int arms = 3 + random.nextInt(3);
        for (int a = 0; a < arms; a++) {
            Direction dir = Direction.Plane.HORIZONTAL.getRandomDirection(random);
            int y = top - random.nextInt(3);
            pos.set(x0, y, z0).move(dir, r);
            BlockState arm = this.trunk.hasProperty(BlockStateProperties.AXIS) ? this.trunk.setValue(BlockStateProperties.AXIS, dir.getAxis()) : this.trunk;
            int length = 2 + random.nextInt(3);
            for (int i = 0; i < length; i++) {
                pos.move(dir);
                if (i > 0 && random.nextInt(3) == 0) {
                    pos.move(Direction.UP);
                }
                if (!replaceable(level.getBlockState(pos))) {
                    break;
                }
                level.setBlock(pos, arm, Block.UPDATE_CLIENTS);
            }
            pos.move(Direction.UP);
            if (level.getBlockState(pos).isAir()) {
                level.setBlock(pos, this.branch, Block.UPDATE_CLIENTS);
            }
        }
        pos.set(x0, top + 1, z0);
        if (level.getBlockState(pos).isAir()) {
            level.setBlock(pos, this.branch, Block.UPDATE_CLIENTS);
        }
        return true;
    }

    private static boolean replaceable(BlockState state) {
        return state.isAir() || state.canBeReplaced() || state.is(HUECO_GROUND)
                || state.is(WorldBlocks.QUARTZ_TREE_LOG.get()) || state.is(WorldBlocks.QUARTZ_TREE_BRANCH.get());
    }
}
