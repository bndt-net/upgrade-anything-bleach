package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.quest.MultiblockGuide;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The Shrine of Surrender (Design/Expansion.md section 8), around its {@code surrender_altar} at (0,0,0). Drawn in
 * rotation 0: the altar's front faces south, toward the mat the owner kneels on. The shrine is checked only in the
 * rotation the altar faces, so the mat always goes in front of it.
 * <ul>
 * <li>y=-1: a 5 x 5 floor of ishidatami, x -2..2, z -1..3 (under the altar too).</li>
 * <li>y=0: incense_burner (0,0,1) in front of the altar, meditation_mat (0,0,2) in front of that.</li>
 * <li>corner pillars (+-2, 0..1, -1) and (+-2, 0..1, 3) of vermilion_pillar, each topped (y=2) with a spirit_lantern.</li>
 * </ul>
 * Blocks of other lanes are found by id.
 */
public final class SurrenderShrine {
    /** One required block, relative to the altar in rotation 0. */
    public record Part(int dx, int dy, int dz, Supplier<Block> block) {
        boolean matches(BlockState state) {
            Block expected = this.block.get();
            return expected != Blocks.AIR && state.is(expected);
        }
    }

    /** A part that is missing or wrong, at its world position. {@code empty}: nothing is there yet. */
    public record Fault(BlockPos pos, Block expected, boolean empty) {
    }

    /** Where the owner kneels, relative to the altar in rotation 0. */
    public static final Part MAT = new Part(0, 0, 2, CombatBlocks.MEDITATION_MAT::get);
    public static final List<Part> PARTS = parts();

    private static List<Part> parts() {
        Supplier<Block> floor = byId("ishidatami");
        Supplier<Block> pillar = byId("vermilion_pillar");
        Supplier<Block> lantern = byId("spirit_lantern");
        List<Part> parts = new ArrayList<>();
        for (int x = -2; x <= 2; x++) {
            for (int z = -1; z <= 3; z++) {
                parts.add(new Part(x, -1, z, floor));
            }
        }
        parts.add(new Part(0, 0, 1, byId("incense_burner")));
        parts.add(MAT);
        for (int x = -2; x <= 2; x += 4) {
            for (int z = -1; z <= 3; z += 4) {
                parts.add(new Part(x, 0, z, pillar));
                parts.add(new Part(x, 1, z, pillar));
                parts.add(new Part(x, 2, z, lantern));
            }
        }
        return parts;
    }

    private static Supplier<Block> byId(String name) {
        Identifier id = BleachMod.id(name);
        return () -> BuiltInRegistries.BLOCK.getValue(id);
    }

    /** The rotation (0..3, quarter turns clockwise seen from above) an altar facing {@code front} stands in. */
    public static int rotation(Direction front) {
        return switch (front) {
            case WEST -> 1;
            case NORTH -> 2;
            case EAST -> 3;
            default -> 0;
        };
    }

    /** World position of a part around {@code altar} in rotation {@code r}, turned as {@code GreatForge.at} turns. */
    public static BlockPos at(BlockPos altar, Part part, int r) {
        int x = part.dx();
        int z = part.dz();
        for (int i = 0; i < r; i++) {
            int t = x;
            x = -z;
            z = t;
        }
        return altar.offset(x, part.dy(), z);
    }

    public static List<Fault> faults(BlockGetter level, BlockPos altar, int r) {
        List<Fault> faults = new ArrayList<>();
        for (Part part : PARTS) {
            BlockPos pos = at(altar, part, r);
            BlockState state = level.getBlockState(pos);
            if (!part.matches(state)) {
                faults.add(new Fault(pos, part.block().get(), state.isAir()));
            }
        }
        return faults;
    }

    /** True if the whole shrine stands around the altar in rotation {@code r}. */
    public static boolean complete(BlockGetter level, BlockPos altar, int r) {
        for (Part part : PARTS) {
            if (!part.matches(level.getBlockState(at(altar, part, r)))) {
                return false;
            }
        }
        return true;
    }

    /**
     * The handbook page, drawn from {@link #PARTS} in rotation 0, in the order it is built. The finished build must
     * pass {@link #complete} or the page is left out.
     */
    public static MultiblockGuide guide() {
        List<MultiblockGuide.Cell> floor = new ArrayList<>();
        List<MultiblockGuide.Cell> pillars = new ArrayList<>();
        List<MultiblockGuide.Cell> front = new ArrayList<>();
        for (Part part : PARTS) {
            MultiblockGuide.Cell cell = new MultiblockGuide.Cell(part.dx(), part.dy(), part.dz(),
                    MultiblockGuide.block(BuiltInRegistries.BLOCK.getKey(part.block().get()).toString()));
            if (part.dy() < 0) {
                floor.add(cell);
            } else if (part.dx() != 0) {
                pillars.add(cell);
            } else {
                front.add(cell);
            }
        }
        SurrenderAltarBlock block = CombatBlocks.SURRENDER_ALTAR.get();
        String altarId = BuiltInRegistries.BLOCK.getKey(block).toString();
        List<MultiblockGuide.Cell> altar = List.of(new MultiblockGuide.Cell(0, 0, 0, MultiblockGuide.block(altarId),
                block.defaultBlockState().setValue(SurrenderAltarBlock.FACING, Direction.SOUTH)));
        List<MultiblockGuide.Cell> kneel = List.of(new MultiblockGuide.Cell(MAT.dx(), MAT.dy() + 1, MAT.dz(), MultiblockGuide.STAND_HERE));
        String sword = BuiltInRegistries.ITEM.getKey(CombatItems.ASAUCHI.get()).toString();
        return MultiblockGuide.build("surrender_shrine", altarId, 30)
                .place("floor", floor)
                .place("altar", altar)
                .place("front", front)
                .place("pillars", pillars)
                .use("offer", sword, altar, List.of())
                .use("kneel", "", kneel, List.of())
                .check(built -> complete(built, BlockPos.ZERO, 0))
                .done();
    }

    private SurrenderShrine() {
    }
}
