package com.bleachmod.world;

import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Set;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A built Senkaimon (Design/Dimensions.md): a Threshold row at the bottom, a Pillar column on each side, a Lintel row on
 * top, and an inside 2..5 wide and 3..5 tall. The corners may be either the row's block or a Pillar.
 *
 * <p>Coordinates: {@code bottomLeft} is the lowest inside block on the left; {@code rightDir} runs along the gate.
 */
public final class SenkaimonShape {
    /** The first thing a gate is missing, with its message. */
    public enum Problem {
        THRESHOLD("senkaimon_needs_threshold"),
        PILLAR("senkaimon_needs_pillar"),
        LINTEL("senkaimon_needs_lintel"),
        SIZE("senkaimon_wrong_size"),
        DOORS("senkaimon_needs_doors"),
        NO_LANTERNS("senkaimon_needs_lanterns"),
        SECOND_LANTERN("senkaimon_needs_second_lantern");

        private final String key;

        Problem(String key) {
            this.key = key;
        }

        public Component message() {
            String id = "message.bleachmod." + this.key;
            return switch (this) {
                case SIZE -> Component.translatable(id, WorldRules.SENKAIMON_MIN_WIDTH, WorldRules.SENKAIMON_MAX_WIDTH,
                        WorldRules.SENKAIMON_MIN_HEIGHT, WorldRules.SENKAIMON_MAX_HEIGHT);
                case NO_LANTERNS, SECOND_LANTERN -> Component.translatable(id, WorldRules.SENKAIMON_LANTERN_RANGE);
                default -> Component.translatable(id);
            };
        }
    }

    /** Either a shape or the problem that stopped it. */
    public record Result(@Nullable SenkaimonShape shape, @Nullable Problem problem) {
        static Result of(Problem problem) {
            return new Result(null, problem);
        }

        public boolean found() {
            return this.shape != null;
        }
    }

    private final Direction.Axis axis;
    private final Direction rightDir;
    private final BlockPos bottomLeft;
    private final int width;
    private final int height;

    private SenkaimonShape(Direction.Axis axis, Direction rightDir, BlockPos bottomLeft, int width, int height) {
        this.axis = axis;
        this.rightDir = rightDir;
        this.bottomLeft = bottomLeft;
        this.width = width;
        this.height = height;
    }

    public Direction.Axis axis() {
        return this.axis;
    }

    // ---- the handbook page ----

    /**
     * The smallest gate {@link #find} and {@link #checkReady} accept ({@link WorldRules#SENKAIMON_MIN_WIDTH} x
     * {@link WorldRules#SENKAIMON_MIN_HEIGHT} inside), seen layer by layer: Pillars up both sides (corners included),
     * Threshold along the bottom, Lintel across the top, Shoji Doors inside, and {@link WorldRules#SENKAIMON_LANTERNS}
     * Spirit Lanterns one block in front of the pillars.
     */
    public static com.bleachmod.quest.MultiblockGuide guide() {
        int w = WorldRules.SENKAIMON_MIN_WIDTH;
        int h = WorldRules.SENKAIMON_MIN_HEIGHT;
        var pillar = key(WorldBlocks.SENKAIMON_FRAME.get());
        var threshold = key(WorldBlocks.SENKAIMON_THRESHOLD.get());
        var lintel = key(WorldBlocks.SENKAIMON_LINTEL.get());
        var door = key(WorldBlocks.SHOJI_DOOR.get());
        var lantern = key(WorldBlocks.SPIRIT_LANTERN.get());
        java.util.List<com.bleachmod.quest.MultiblockGuide.Cell> cells = new java.util.ArrayList<>();
        for (int y = 0; y <= h + 1; y++) {
            for (int x = -1; x <= w; x++) {
                boolean side = x == -1 || x == w;
                var k = side ? pillar : y == 0 ? threshold : y == h + 1 ? lintel : door;
                cells.add(new com.bleachmod.quest.MultiblockGuide.Cell(x, y, 0, k));
            }
        }
        for (int i = 0; i < WorldRules.SENKAIMON_LANTERNS; i++) {
            cells.add(new com.bleachmod.quest.MultiblockGuide.Cell(i % 2 == 0 ? -1 : w, 0, 1 + i / 2, lantern));
        }
        return com.bleachmod.quest.MultiblockGuide.of("senkaimon", "bleachmod:senkaimon_lintel", 10, cells);
    }

    private static com.bleachmod.quest.MultiblockGuide.Key key(Block block) {
        return com.bleachmod.quest.MultiblockGuide.block(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(block).toString());
    }

    // ---- block tests ----

    public static boolean isPillar(BlockState state) {
        return state.is(WorldBlocks.SENKAIMON_FRAME.get());
    }

    public static boolean isLintel(BlockState state) {
        return state.is(WorldBlocks.SENKAIMON_LINTEL.get());
    }

    public static boolean isThreshold(BlockState state) {
        return state.is(WorldBlocks.SENKAIMON_THRESHOLD.get());
    }

    /** Any block of a Senkaimon's frame. */
    public static boolean isPart(BlockState state) {
        return isPillar(state) || isLintel(state) || isThreshold(state);
    }

    public static boolean isDoor(BlockState state) {
        return state.is(WorldBlocks.SHOJI_DOOR.get());
    }

    public static boolean isPortal(BlockState state) {
        return state.is(WorldBlocks.SENKAIMON_PORTAL.get());
    }

    private static boolean isFilling(BlockState state) {
        return isDoor(state) || isPortal(state);
    }

    // ---- finding the frame ----

    /**
     * Measures the frame around {@code inside} (a block inside the gate, not a frame part) for a gate whose plane runs
     * along {@code axis}. Checks the frame only, not what fills it and not the lanterns.
     */
    public static Result find(BlockGetter level, BlockPos inside, Direction.Axis axis) {
        Direction rightDir = axis == Direction.Axis.X ? Direction.WEST : Direction.SOUTH;
        Direction leftDir = rightDir.getOpposite();
        int maxW = WorldRules.SENKAIMON_MAX_WIDTH;
        int maxH = WorldRules.SENKAIMON_MAX_HEIGHT;

        BlockPos.MutableBlockPos cursor = inside.mutable();
        if (isPart(level.getBlockState(cursor))) {
            return Result.of(Problem.DOORS);
        }
        // down to the threshold
        for (int steps = 0; !isPart(level.getBlockState(cursor.below())); steps++) {
            if (steps >= maxH) {
                return Result.of(overrun(level, cursor.below(), Problem.THRESHOLD));
            }
            cursor.move(Direction.DOWN);
        }
        if (!isThreshold(level.getBlockState(cursor.below()))) {
            return Result.of(Problem.THRESHOLD);
        }
        // left to the pillar
        for (int steps = 0; !isPart(level.getBlockState(cursor.relative(leftDir))); steps++) {
            if (steps >= maxW) {
                return Result.of(overrun(level, cursor.relative(leftDir), Problem.PILLAR));
            }
            cursor.move(leftDir);
        }
        if (!isPillar(level.getBlockState(cursor.relative(leftDir)))) {
            return Result.of(Problem.PILLAR);
        }
        BlockPos bottomLeft = cursor.immutable();
        // width: right to the other pillar
        int width = 1;
        while (!isPart(level.getBlockState(bottomLeft.relative(rightDir, width)))) {
            if (width >= maxW) {
                return Result.of(overrun(level, bottomLeft.relative(rightDir, width), Problem.PILLAR));
            }
            width++;
        }
        if (!isPillar(level.getBlockState(bottomLeft.relative(rightDir, width)))) {
            return Result.of(Problem.PILLAR);
        }
        // height: up to the lintel
        int height = 1;
        while (!isPart(level.getBlockState(bottomLeft.above(height)))) {
            if (height >= maxH) {
                return Result.of(overrun(level, bottomLeft.above(height), Problem.LINTEL));
            }
            height++;
        }
        if (!isLintel(level.getBlockState(bottomLeft.above(height)))) {
            return Result.of(Problem.LINTEL);
        }
        if (width < WorldRules.SENKAIMON_MIN_WIDTH || height < WorldRules.SENKAIMON_MIN_HEIGHT) {
            return Result.of(Problem.SIZE);
        }

        SenkaimonShape shape = new SenkaimonShape(axis, rightDir, bottomLeft, width, height);
        Problem problem = shape.checkFrame(level);
        return problem == null ? new Result(shape, null) : Result.of(problem);
    }

    /** When a walk runs past the largest size: still doors there means the gate is too big, otherwise a part is missing. */
    private static Problem overrun(BlockGetter level, BlockPos next, Problem missing) {
        return isFilling(level.getBlockState(next)) ? Problem.SIZE : missing;
    }

    /** Tries {@code preferred} first, then the other horizontal axis; reports the preferred axis's problem if both fail. */
    public static Result findEither(BlockGetter level, BlockPos inside, Direction.Axis preferred) {
        Result first = find(level, inside, preferred);
        if (first.found()) {
            return first;
        }
        Result second = find(level, inside, preferred == Direction.Axis.X ? Direction.Axis.Z : Direction.Axis.X);
        return second.found() ? second : first;
    }

    private BlockPos at(int along, int up) {
        return this.bottomLeft.relative(this.rightDir, along).above(up);
    }

    private @Nullable Problem checkFrame(BlockGetter level) {
        for (int y = 0; y < this.height; y++) {
            if (!isPillar(level.getBlockState(at(-1, y))) || !isPillar(level.getBlockState(at(this.width, y)))) {
                return Problem.PILLAR;
            }
        }
        for (int x = -1; x <= this.width; x++) {
            boolean corner = x == -1 || x == this.width;
            BlockState below = level.getBlockState(at(x, -1));
            if (!(isThreshold(below) || corner && isPillar(below))) {
                return Problem.THRESHOLD;
            }
            BlockState above = level.getBlockState(at(x, this.height));
            if (!(isLintel(above) || corner && isPillar(above))) {
                return Problem.LINTEL;
            }
        }
        return null;
    }

    /** What still stops this frame from being lit: the inside must be all Shoji Doors and enough lanterns must stand near. */
    public @Nullable Problem checkReady(BlockGetter level) {
        for (int x = 0; x < this.width; x++) {
            for (int y = 0; y < this.height; y++) {
                if (!isDoor(level.getBlockState(at(x, y)))) {
                    return Problem.DOORS;
                }
            }
        }
        int lanterns = countLanterns(level);
        if (lanterns >= WorldRules.SENKAIMON_LANTERNS) {
            return null;
        }
        return lanterns == 0 ? Problem.NO_LANTERNS : Problem.SECOND_LANTERN;
    }

    private int countLanterns(BlockGetter level) {
        BlockPos a = at(-1, -1);
        BlockPos b = at(this.width, this.height);
        int r = WorldRules.SENKAIMON_LANTERN_RANGE;
        BlockPos min = new BlockPos(Math.min(a.getX(), b.getX()) - r, Math.min(a.getY(), b.getY()) - r, Math.min(a.getZ(), b.getZ()) - r);
        BlockPos max = new BlockPos(Math.max(a.getX(), b.getX()) + r, Math.max(a.getY(), b.getY()) + r, Math.max(a.getZ(), b.getZ()) + r);
        int count = 0;
        for (BlockPos pos : BlockPos.betweenClosed(min, max)) {
            if (level.getBlockState(pos).is(WorldBlocks.SPIRIT_LANTERN.get())) {
                count++;
            }
        }
        return count;
    }

    /** True if a Reishi Converter sits anywhere on top of the lintel row. */
    public boolean hasConverter(BlockGetter level) {
        for (int x = -1; x <= this.width; x++) {
            if (level.getBlockState(at(x, this.height + 1)).is(WorldBlocks.REISHI_CONVERTER.get())) {
                return true;
            }
        }
        return false;
    }

    /** Slides the doors open: the inside becomes Senkaimon portal blocks. */
    public void open(LevelAccessor level) {
        BlockState portal = WorldBlocks.SENKAIMON_PORTAL.get().defaultBlockState().setValue(SenkaimonPortalBlock.AXIS, this.axis);
        fillInside(level, portal);
    }

    /** Fills the inside with closed Shoji Doors (used by the return gate before it is opened). */
    void fillWithDoors(LevelAccessor level) {
        fillInside(level, door(this.axis));
    }

    private void fillInside(LevelAccessor level, BlockState state) {
        for (int x = 0; x < this.width; x++) {
            for (int y = 0; y < this.height; y++) {
                level.setBlock(at(x, y), state, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
            }
        }
    }

    static BlockState door(Direction.Axis axis) {
        return WorldBlocks.SHOJI_DOOR.get().defaultBlockState().setValue(ShojiDoorBlock.AXIS, axis);
    }

    /** Largest number of portal blocks one gate can hold, which bounds the closing flood fill. */
    private static final int MAX_PORTAL_BLOCKS = WorldRules.SENKAIMON_MAX_WIDTH * WorldRules.SENKAIMON_MAX_HEIGHT;

    /**
     * Closes every open gate touching {@code pos} (a frame part that was just removed): each connected group of portal
     * blocks next to it, corners included, turns back into Shoji Doors.
     */
    static void closeAround(LevelAccessor level, BlockPos pos) {
        for (BlockPos near : BlockPos.betweenClosed(pos.offset(-1, -1, -1), pos.offset(1, 1, 1))) {
            if (isPortal(level.getBlockState(near))) {
                closeConnected(level, near.immutable());
            }
        }
    }

    private static void closeConnected(LevelAccessor level, BlockPos start) {
        Set<BlockPos> seen = new HashSet<>();
        ArrayDeque<BlockPos> queue = new ArrayDeque<>();
        queue.add(start);
        seen.add(start);
        while (!queue.isEmpty() && seen.size() <= MAX_PORTAL_BLOCKS * 2) {
            BlockPos pos = queue.poll();
            BlockState state = level.getBlockState(pos);
            if (!isPortal(state)) {
                continue;
            }
            level.setBlock(pos, door(state.getValue(SenkaimonPortalBlock.AXIS)), Block.UPDATE_ALL);
            for (Direction dir : Direction.values()) {
                BlockPos next = pos.relative(dir);
                if (seen.add(next) && isPortal(level.getBlockState(next))) {
                    queue.add(next);
                }
            }
        }
    }
}
