package com.bleachmod.forge;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.quest.MultiblockGuide;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The Great Forge multiblock (Design/Expansion.md 12.1), relative to the {@code forge_heart} at (0,0,0), drawn facing
 * north (hearth at -z). Checked in all four rotations.
 * <ul>
 * <li>y=0: a 7x7 floor of forge_brick, the Heart in the centre.</li>
 * <li>y=1: soul_forge (0,1,-2), forge_anvil (0,1,0), quench_trough (0,1,2), bellows (-1,1,-2).</li>
 * <li>corner pillars (+-3, 1..3, +-3) of forge_brick, each topped (y=4) with a spirit_lantern.</li>
 * <li>chimney: air at (0,2,-2) for the fire, forge_brick at (0,3..5,-2).</li>
 * </ul>
 */
public final class GreatForge {
    private static final Identifier SPIRIT_LANTERN = BleachMod.id("spirit_lantern");

    /** One required block. {@code block} supplies the expected block (null-safe for blocks of other lanes looked up by id). */
    public record Part(int dx, int dy, int dz, Supplier<Block> block) {
        boolean matches(BlockState state) {
            Block expected = this.block.get();
            return expected == Blocks.AIR ? state.isAir() : state.is(expected);
        }
    }

    /** A part that is missing or wrong, at its world position. {@code empty}: nothing is there yet. */
    public record Fault(BlockPos pos, Block expected, boolean empty) {
    }

    public static final List<Part> PARTS = parts();

    private static List<Part> parts() {
        List<Part> parts = new ArrayList<>();
        Supplier<Block> brick = ForgeBlocks.FORGE_BRICK::get;
        for (int x = -3; x <= 3; x++) {
            for (int z = -3; z <= 3; z++) {
                if (x != 0 || z != 0) {
                    parts.add(new Part(x, 0, z, brick));
                }
            }
        }
        parts.add(new Part(0, 1, -2, ForgeBlocks.SOUL_FORGE::get));
        parts.add(new Part(0, 1, 0, ForgeBlocks.FORGE_ANVIL::get));
        parts.add(new Part(0, 1, 2, ForgeBlocks.QUENCH_TROUGH::get));
        parts.add(new Part(-1, 1, -2, ForgeBlocks.BELLOWS::get));
        for (int sx = -3; sx <= 3; sx += 6) {
            for (int sz = -3; sz <= 3; sz += 6) {
                for (int y = 1; y <= 3; y++) {
                    parts.add(new Part(sx, y, sz, brick));
                }
                parts.add(new Part(sx, 4, sz, () -> BuiltInRegistries.BLOCK.getValue(SPIRIT_LANTERN)));
            }
        }
        parts.add(new Part(0, 2, -2, () -> Blocks.AIR));
        for (int y = 3; y <= 5; y++) {
            parts.add(new Part(0, y, -2, brick));
        }
        return parts;
    }

    /** World position of a part around {@code heart} in rotation {@code r} (0..3, quarter turns clockwise). */
    public static BlockPos at(BlockPos heart, Part part, int r) {
        int x = part.dx();
        int z = part.dz();
        for (int i = 0; i < r; i++) {
            int t = x;
            x = -z;
            z = t;
        }
        return heart.offset(x, part.dy(), z);
    }

    /** The faults of the rotation that fits best (fewest faults). Empty if the structure is complete. */
    public static List<Fault> faults(Level level, BlockPos heart) {
        List<Fault> best = null;
        for (int r = 0; r < 4; r++) {
            List<Fault> faults = new ArrayList<>();
            for (Part part : PARTS) {
                BlockPos pos = at(heart, part, r);
                BlockState state = level.getBlockState(pos);
                if (!part.matches(state)) {
                    faults.add(new Fault(pos, part.block().get(), state.isAir()));
                }
            }
            if (best == null || faults.size() < best.size()) {
                best = faults;
            }
            if (best.isEmpty()) {
                break;
            }
        }
        return best;
    }

    /** True if the structure is complete in some rotation. */
    public static boolean complete(net.minecraft.world.level.BlockGetter level, BlockPos heart) {
        return rotation(level, heart) >= 0;
    }

    /**
     * The rotation (0..3, quarter turns clockwise seen from above: 0 hearth north, 1 east, 2 south, 3 west) in which the
     * structure is complete, or -1 if it is complete in none.
     */
    public static int rotation(net.minecraft.world.level.BlockGetter level, BlockPos heart) {
        rotations:
        for (int r = 0; r < 4; r++) {
            for (Part part : PARTS) {
                if (!part.matches(level.getBlockState(at(heart, part, r)))) {
                    continue rotations;
                }
            }
            return r;
        }
        return -1;
    }

    /** The name of what belongs at a fault: the block, or "empty space" for the chimney gap. */
    public static Component describe(Fault fault) {
        return fault.expected() == Blocks.AIR ? Component.translatable("message.bleachmod.forge.empty_space") : fault.expected().getName();
    }

    /**
     * The handbook page, drawn from {@link #PARTS} in rotation 0 (hearth to the north), the Heart at the centre, in the
     * order it is built. Every part goes into exactly one step (a part no rule names lands in the last one), and the
     * finished build must pass {@link #complete} or the page is left out.
     */
    public static MultiblockGuide guide() {
        List<MultiblockGuide.Cell> floor = new ArrayList<>();
        List<MultiblockGuide.Cell> stations = new ArrayList<>();
        List<MultiblockGuide.Cell> pillars = new ArrayList<>();
        List<MultiblockGuide.Cell> chimney = new ArrayList<>();
        Block brick = ForgeBlocks.FORGE_BRICK.get();
        for (Part part : PARTS) {
            Block block = part.block().get();
            MultiblockGuide.Key key = block == Blocks.AIR ? MultiblockGuide.KEEP_EMPTY
                    : MultiblockGuide.block(BuiltInRegistries.BLOCK.getKey(block).toString());
            MultiblockGuide.Cell cell = new MultiblockGuide.Cell(part.dx(), part.dy(), part.dz(), key);
            boolean corner = Math.abs(part.dx()) == 3 && Math.abs(part.dz()) == 3;
            if (part.dy() == 0) {
                floor.add(cell);
            } else if (corner) {
                pillars.add(cell);
            } else if (part.dy() == 1 && block != brick) {
                stations.add(cell);
            } else {
                chimney.add(cell);
            }
        }
        List<MultiblockGuide.Cell> heart = List.of(new MultiblockGuide.Cell(0, 0, 0,
                MultiblockGuide.block(BuiltInRegistries.BLOCK.getKey(ForgeBlocks.FORGE_HEART.get()).toString())));
        return MultiblockGuide.build("great_forge", BleachMod.id("forge_heart").toString(), 40)
                .place("floor", floor)
                .place("heart", heart)
                .place("stations", stations)
                .place("pillars", pillars)
                .place("chimney", chimney)
                .use("kindle", "", heart, List.of())
                .check(built -> complete(built, BlockPos.ZERO))
                .done();
    }

    private GreatForge() {
    }
}
