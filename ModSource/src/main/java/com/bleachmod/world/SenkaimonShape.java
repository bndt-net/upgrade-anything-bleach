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
import net.minecraft.world.phys.Vec3;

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
     * {@link WorldRules#SENKAIMON_MIN_HEIGHT} inside), in the order it is built: Threshold along the bottom, Pillars up
     * both sides (bottom corners included), Lintel across the top and over the pillars, Shoji Doors inside, {@link WorldRules#SENKAIMON_LANTERNS}
     * Spirit Lanterns one block in front of the pillars, then a Hell Butterfly on a door. The gate is laid out with
     * this class's own {@link #at}, given the looks {@link #dress} gives a real one, and the finished build must pass
     * {@link #find} and {@link #checkReady} or the page is left out.
     */
    public static com.bleachmod.quest.MultiblockGuide guide() {
        int w = WorldRules.SENKAIMON_MIN_WIDTH;
        int h = WorldRules.SENKAIMON_MIN_HEIGHT;
        Direction.Axis axis = Direction.Axis.X;
        // The same frame of reference find() works out: inside cells are at(0..w-1, 0..h-1), the ground is y 0.
        SenkaimonShape shape = new SenkaimonShape(axis, Direction.WEST, new BlockPos(0, 1, 0), w, h);
        Direction front = Direction.SOUTH;
        var grid = new com.bleachmod.quest.MultiblockGuide.Grid();
        for (int y = -1; y <= h; y++) {
            for (int x = -1; x <= w; x++) {
                boolean side = x == -1 || x == w;
                // The lintel lies across the pillar tops (so its roof ends overhang); the pillars stand on the ground.
                BlockState state = y == h ? WorldBlocks.SENKAIMON_LINTEL.get().defaultBlockState().setValue(SenkaimonLintelBlock.FACING, front)
                        : side ? WorldBlocks.SENKAIMON_FRAME.get().defaultBlockState()
                        : y == -1 ? WorldBlocks.SENKAIMON_THRESHOLD.get().defaultBlockState()
                        : door(axis);
                grid.put(shape.at(x, y), state);
            }
        }
        // The looks dress() gives a gate (the lintel twice: its ends depend on its facing).
        for (int pass = 0; pass < 2; pass++) {
            for (int y = -1; y <= h; y++) {
                for (int x = -1; x <= w; x++) {
                    BlockPos pos = shape.at(x, y);
                    grid.put(pos, shape.dressedPart(grid, pos, grid.getBlockState(pos)));
                }
            }
        }

        var threshold = new java.util.ArrayList<com.bleachmod.quest.MultiblockGuide.Cell>();
        var pillars = new java.util.ArrayList<com.bleachmod.quest.MultiblockGuide.Cell>();
        var lintel = new java.util.ArrayList<com.bleachmod.quest.MultiblockGuide.Cell>();
        var doors = new java.util.ArrayList<com.bleachmod.quest.MultiblockGuide.Cell>();
        var light = new java.util.ArrayList<com.bleachmod.quest.MultiblockGuide.Cell>();
        for (int y = -1; y <= h; y++) {
            for (int x = -1; x <= w; x++) {
                BlockPos pos = shape.at(x, y);
                BlockState state = grid.getBlockState(pos);
                var cell = cell(pos, state);
                (isPillar(state) ? pillars : isThreshold(state) ? threshold : isLintel(state) ? lintel : doors).add(cell);
                if (isDoor(state)) {
                    light.add(new com.bleachmod.quest.MultiblockGuide.Cell(pos.getX(), pos.getY(), pos.getZ(),
                            com.bleachmod.quest.MultiblockGuide.OUTCOME, shape.cell(x, SenkaimonPortalBlock.OPEN)));
                }
            }
        }
        var lanterns = new java.util.ArrayList<com.bleachmod.quest.MultiblockGuide.Cell>();
        for (int i = 0; i < WorldRules.SENKAIMON_LANTERNS; i++) {
            BlockPos pos = shape.at(i % 2 == 0 ? -1 : w, -1).relative(front, 1 + i / 2);
            lanterns.add(cell(pos, WorldBlocks.SPIRIT_LANTERN.get().defaultBlockState()));
        }
        String butterfly = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(WorldBlocks.HELL_BUTTERFLY.get()).toString();
        return com.bleachmod.quest.MultiblockGuide.build("senkaimon", "bleachmod:senkaimon_lintel", 10)
                .place("threshold", threshold)
                .place("pillars", pillars)
                .place("lintel", lintel)
                .place("doors", front, doors)
                .place("lanterns", lanterns)
                .use("open", butterfly, doors, light)
                .check(built -> {
                    Result found = find(built, shape.at(0, 0), axis);
                    return found.found() && found.shape().width == w && found.shape().height == h
                            && found.shape().checkReady(built) == null;
                })
                .done();
    }

    private static com.bleachmod.quest.MultiblockGuide.Cell cell(BlockPos pos, BlockState state) {
        String item = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString();
        return new com.bleachmod.quest.MultiblockGuide.Cell(pos.getX(), pos.getY(), pos.getZ(),
                com.bleachmod.quest.MultiblockGuide.block(item), state);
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

    /** Changes that must not make the gate's own blocks re-check each other. */
    private static final int QUIET = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;

    public int width() {
        return this.width;
    }

    /**
     * The top-centre cell of the opening: the top row, right under the middle of the lintel. For an even width it is the
     * middle column nearer {@code bottomLeft} (always the same one for a given gate).
     */
    public BlockPos topCentre() {
        return at((this.width - 1) / 2, this.height - 1);
    }

    /** The middle of the gate's opening. */
    public Vec3 center() {
        Vec3 a = Vec3.atLowerCornerOf(at(0, 0));
        Vec3 b = Vec3.atLowerCornerOf(at(this.width - 1, this.height - 1)).add(1, 1, 1);
        return a.add(b).scale(0.5);
    }

    /**
     * Slides the doors open. Every cell becomes a gate cell that still shows its door shut, and is told when to move:
     * the leaves part from the middle and travel half a block every {@link WorldRules#SENKAIMON_SLIDE_TICKS} until the
     * last of them reach the pillars. (The cells do the moving in {@link SenkaimonPortalBlock#tick}, so a gate caught
     * half open by a server stop finishes opening afterwards.)
     */
    public void open(LevelAccessor level) {
        dress(level);
        Block gate = WorldBlocks.SENKAIMON_PORTAL.get();
        for (int x = 0; x < this.width; x++) {
            BlockState shut = cell(x, 0);
            // Half-block steps before this column's leaf first moves: the middle goes first, the pillar side last.
            int firstStep = Math.max(1, this.width - 2 * Math.min(x, this.width - 1 - x) - 1);
            for (int y = 0; y < this.height; y++) {
                level.setBlock(at(x, y), shut, QUIET);
                level.scheduleTick(at(x, y), gate, firstStep * WorldRules.SENKAIMON_SLIDE_TICKS);
            }
        }
    }

    /** Opens the gate with the doors already aside (the return gate a traveller arrives at). */
    void openNow(LevelAccessor level) {
        dress(level);
        for (int x = 0; x < this.width; x++) {
            BlockState open = cell(x, SenkaimonPortalBlock.OPEN);
            for (int y = 0; y < this.height; y++) {
                level.setBlock(at(x, y), open, QUIET);
            }
        }
    }

    /** The gate cell for column {@code x}: its leaf slides to the nearer pillar, and the columns beside a pillar are edges. */
    private BlockState cell(int x, int slide) {
        int toLeft = x;
        int toRight = this.width - 1 - x;
        SenkaimonPortalBlock.Leaf leaf = toLeft == toRight ? SenkaimonPortalBlock.Leaf.BOTH
                : SenkaimonPortalBlock.Leaf.toward(toLeft < toRight ? this.rightDir.getOpposite() : this.rightDir);
        return WorldBlocks.SENKAIMON_PORTAL.get().defaultBlockState()
                .setValue(SenkaimonPortalBlock.AXIS, this.axis)
                .setValue(SenkaimonPortalBlock.LEAF, leaf)
                .setValue(SenkaimonPortalBlock.SLIDE, slide)
                .setValue(SenkaimonPortalBlock.EDGE, Math.min(toLeft, toRight) == 0);
    }

    /**
     * Gives every block of the gate the look its place calls for: the sill's steps face across the gate, each pillar gets
     * its footing and collar, the lintel's roof runs along the gate and turns up at its open ends, and cells that are
     * already open show their leaf ends beside the pillars. Blocks placed with neighbour updates do most of this
     * themselves; this is for gates laid down by world generation, and for gates saved before the parts had these looks.
     */
    public void dress(LevelAccessor level) {
        for (int x = -1; x <= this.width; x++) {
            dressPart(level, at(x, -1));
            dressPart(level, at(x, this.height));
        }
        for (int y = 0; y < this.height; y++) {
            dressPart(level, at(-1, y));
            dressPart(level, at(this.width, y));
        }
        // The lintel's ends depend on its facing, which the pass above may have just turned.
        for (int x = -1; x <= this.width; x++) {
            dressPart(level, at(x, this.height));
        }
        for (int x = 0; x < this.width; x++) {
            BlockState open = cell(x, SenkaimonPortalBlock.OPEN);
            for (int y = 0; y < this.height; y++) {
                BlockState now = level.getBlockState(at(x, y));
                if (isPortal(now) && SenkaimonPortalBlock.isOpen(now) && now != open) {
                    level.setBlock(at(x, y), open, QUIET);
                }
            }
        }
    }

    private void dressPart(LevelAccessor level, BlockPos pos) {
        BlockState now = level.getBlockState(pos);
        BlockState want = dressedPart(level, pos, now);
        if (want != now) {
            level.setBlock(pos, want, QUIET);
        }
    }

    /** The look a frame part of this gate should have at {@code pos}; {@code now} itself if it is no frame part. */
    private BlockState dressedPart(BlockGetter level, BlockPos pos, BlockState now) {
        BlockState want = now;
        if (isThreshold(now)) {
            want = now.setValue(SenkaimonThresholdBlock.AXIS, this.axis);
        } else if (isPillar(now)) {
            want = SenkaimonPillarBlock.dressed(level, pos, now);
        } else if (isLintel(now)) {
            // The roof's ridge runs along the gate: a lintel placed facing along it is turned to face out of it.
            if (now.getValue(SenkaimonLintelBlock.FACING).getAxis() == this.axis) {
                want = now.setValue(SenkaimonLintelBlock.FACING, this.rightDir.getClockWise());
            }
            want = SenkaimonLintelBlock.dressed(level, pos, want);
        }
        return want;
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
