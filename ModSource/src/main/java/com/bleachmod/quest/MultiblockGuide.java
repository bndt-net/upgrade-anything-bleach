package com.bleachmod.quest;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Predicate;
import java.util.function.Supplier;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;

/**
 * A player-built multiblock as the handbook shows it: the steps it is built in, each step a set of cells, played as a
 * 3D scene by {@code client/quest/BuildScene}. Common code, no client classes: the screen reads it, the owning lane
 * supplies it.
 *
 * <p>Hook: each lane builds its guide from the <b>same</b> pattern data its validation code reads, and registers a
 * supplier in its {@code <Lane>Init.init} with {@link #register}. The supplier runs on first use (after registries are
 * filled), so it may look blocks up. A guide is put together with {@link #build}: one {@link Builder#place} per
 * building step, {@link Builder#use} for what the player does to finish it, and {@link Builder#check} with the lane's
 * own server-side test, run on a model of the finished build ({@link Grid}). A guide that fails its own test is left
 * out of the book, so a preview can never show something the server would refuse.
 *
 * <p>Text keys: {@code guide.bleachmod.build.<id>.name}, {@code .what} and {@code .step.<step name>}.
 *
 * @param id    short id, also the lang key part
 * @param icon  item id shown beside the name
 * @param order sort order in the list
 * @param steps the build, in the order it is shown
 */
public record MultiblockGuide(String id, String icon, int order, List<Step> steps) {
    /** A legend entry. {@code item} is an item id; an empty item is a marker (keep empty, stand here), not a part. */
    public record Key(String item, String label) {
        public boolean isPart() {
            return !this.item.isEmpty();
        }
    }

    /**
     * One cell of a pattern, in block offsets from any origin. {@code key} says what goes there; {@code state} is the
     * exact block state to draw, or null for the default state of the key's block.
     */
    public record Cell(int x, int y, int z, Key key, @Nullable BlockState state) {
        public Cell(int x, int y, int z, Key key) {
            this(x, y, z, key, null);
        }

        public BlockPos pos() {
            return new BlockPos(this.x, this.y, this.z);
        }

        /** The block drawn (and tested) here: air for a marker or an item that is not a block. */
        public BlockState blockState() {
            if (this.state != null) {
                return this.state;
            }
            Identifier id = Identifier.tryParse(this.key.item());
            if (id == null) {
                return Blocks.AIR.defaultBlockState();
            }
            if (BuiltInRegistries.ITEM.containsKey(id) && BuiltInRegistries.ITEM.getValue(id) instanceof BlockItem blockItem) {
                return blockItem.getBlock().defaultBlockState();
            }
            return BuiltInRegistries.BLOCK.containsKey(id) ? BuiltInRegistries.BLOCK.getValue(id).defaultBlockState()
                    : Blocks.AIR.defaultBlockState();
        }
    }

    /**
     * One step of the build.
     *
     * @param name   lang key part ({@code guide.bleachmod.build.<id>.step.<name>}); empty for a step made by {@link #of},
     *               which the screen words itself ("Place 4 x Spirit Lantern")
     * @param cells  what appears in this step. A cell on a spot an earlier step filled replaces it.
     * @param focus  the cells the step points at and outlines (the cells themselves unless it is a {@link Builder#use})
     * @param item   the item the player uses in this step, or empty
     * @param from   the side the cells arrive from
     * @param result true if the cells show what happens rather than something to build: they are not parts and are
     *               not in the {@link Grid}
     */
    public record Step(String name, List<Cell> cells, List<Cell> focus, String item, Direction from, boolean result) {
    }

    /** A part with how many are needed. */
    public record Part(Key key, int count) {
    }

    /** Marker: the space must stay empty. */
    public static final Key KEEP_EMPTY = new Key("", "guide.bleachmod.ui.keep_empty");
    /** Marker: where the player stands. */
    public static final Key STAND_HERE = new Key("", "guide.bleachmod.ui.stand_here");
    /** Marker for a result cell that is not a part (the light in an opened gate). Give such a cell its block state. */
    public static final Key OUTCOME = new Key("", "");

    public static Key block(String itemId) {
        return new Key(itemId, "");
    }

    private static final List<Supplier<MultiblockGuide>> SOURCES = new ArrayList<>();
    private static List<MultiblockGuide> resolved;

    /** Called by the owning lane in its init. */
    public static synchronized void register(Supplier<MultiblockGuide> source) {
        SOURCES.add(source);
        resolved = null;
    }

    /** Every registered guide, in order. A guide whose supplier fails is left out rather than breaking the book. */
    public static synchronized List<MultiblockGuide> all() {
        if (resolved == null) {
            List<MultiblockGuide> out = new ArrayList<>();
            for (Supplier<MultiblockGuide> source : SOURCES) {
                try {
                    MultiblockGuide guide = source.get();
                    if (guide != null) {
                        out.add(guide);
                    }
                } catch (RuntimeException e) {
                    com.bleachmod.BleachMod.LOGGER.warn("Multiblock guide failed to build", e);
                }
            }
            out.sort(Comparator.comparingInt(MultiblockGuide::order));
            resolved = List.copyOf(out);
        }
        return resolved;
    }

    /** The guide with this id, or null. */
    public static @Nullable MultiblockGuide byId(String id) {
        for (MultiblockGuide guide : all()) {
            if (guide.id().equals(id)) {
                return guide;
            }
        }
        return null;
    }

    // ------------------------------------------------------------------ building a guide

    /** Starts a guide. See the class comment. */
    public static Builder build(String id, String icon, int order) {
        return new Builder(id, icon, order);
    }

    /**
     * A guide from loose cells with no steps given: one step per kind of part, lowest first, markers last. For a lane
     * that has not described its steps; {@link #build} tells the build better.
     */
    public static MultiblockGuide of(String id, String icon, int order, List<Cell> cells) {
        Map<Key, List<Cell>> byKey = new LinkedHashMap<>();
        List<Cell> sorted = new ArrayList<>(cells);
        sorted.sort(Comparator.comparingInt(Cell::y).thenComparingInt(Cell::z).thenComparingInt(Cell::x));
        for (Cell cell : sorted) {
            if (cell.key().isPart()) {
                byKey.computeIfAbsent(cell.key(), k -> new ArrayList<>()).add(cell);
            }
        }
        for (Cell cell : sorted) {
            if (!cell.key().isPart()) {
                byKey.computeIfAbsent(cell.key(), k -> new ArrayList<>()).add(cell);
            }
        }
        Builder builder = build(id, icon, order);
        byKey.values().forEach(group -> builder.place("", group));
        return builder.done();
    }

    public static final class Builder {
        private final String id;
        private final String icon;
        private final int order;
        private final List<Step> steps = new ArrayList<>();
        private final List<Predicate<Grid>> checks = new ArrayList<>();

        private Builder(String id, String icon, int order) {
            this.id = id;
            this.icon = icon;
            this.order = order;
        }

        /** A building step: these cells are placed, dropping in from above. A step with no cells is skipped. */
        public Builder place(String name, List<Cell> cells) {
            return place(name, Direction.UP, cells);
        }

        /** A building step whose cells arrive from {@code from} (the side they would be put in from). */
        public Builder place(String name, Direction from, List<Cell> cells) {
            if (!cells.isEmpty()) {
                List<Cell> copy = List.copyOf(cells);
                this.steps.add(new Step(name, copy, copy, "", from, false));
            }
            return this;
        }

        /**
         * What the player does to a finished build: use {@code item} (may be empty for an empty hand) on {@code focus}.
         * {@code outcome} is what that turns cells into (may be empty); it replaces what stood there and is not a part.
         */
        public Builder use(String name, String item, List<Cell> focus, List<Cell> outcome) {
            this.steps.add(new Step(name, List.copyOf(outcome), List.copyOf(focus), item, Direction.UP, true));
            return this;
        }

        /**
         * The lane's own server-side test, given the finished build as a block world. Every check must pass or
         * {@link #done} throws and the guide is left out of the book (with a line in the log).
         */
        public Builder check(Predicate<Grid> rule) {
            this.checks.add(rule);
            return this;
        }

        public MultiblockGuide done() {
            MultiblockGuide guide = new MultiblockGuide(this.id, this.icon, this.order, List.copyOf(this.steps));
            Grid grid = guide.grid();
            for (int i = 0; i < this.checks.size(); i++) {
                if (!this.checks.get(i).test(grid)) {
                    throw new IllegalStateException("Multiblock guide '" + this.id + "' does not pass its own check " + (i + 1)
                            + ": the handbook would show a build the server refuses");
                }
            }
            return guide;
        }
    }

    // ------------------------------------------------------------------ the finished build as a block world

    /**
     * A tiny block world holding a build, cell coordinates as block positions, air everywhere else. It is a
     * {@link BlockGetter}, so a lane's validation code can be run on it unchanged, and a lane may use one while it lays
     * a pattern out (to give parts the look their neighbours call for).
     */
    public static final class Grid implements BlockGetter {
        private final Map<BlockPos, BlockState> blocks = new HashMap<>();

        public Grid put(BlockPos pos, BlockState state) {
            this.blocks.put(pos.immutable(), state);
            return this;
        }

        @Override
        public BlockState getBlockState(BlockPos pos) {
            BlockState state = this.blocks.get(pos);
            return state != null ? state : Blocks.AIR.defaultBlockState();
        }

        @Override
        public FluidState getFluidState(BlockPos pos) {
            return getBlockState(pos).getFluidState();
        }

        @Override
        public @Nullable BlockEntity getBlockEntity(BlockPos pos) {
            return null;
        }

        @Override
        public int getHeight() {
            return 384;
        }

        @Override
        public int getMinY() {
            return -64;
        }
    }

    /** What the player has built once every building step is done (no markers, no outcomes). */
    public Grid grid() {
        Grid grid = new Grid();
        for (Step step : this.steps) {
            if (step.result()) {
                continue;
            }
            for (Cell cell : step.cells()) {
                BlockState state = cell.blockState();
                if (!state.isAir()) {
                    grid.put(cell.pos(), state);
                }
            }
        }
        return grid;
    }

    // ------------------------------------------------------------------ reading a guide

    /** The parts list: each part with how many cells use it, in build order. Markers and outcomes are left out. */
    public List<Part> parts() {
        Map<Key, Integer> counts = new LinkedHashMap<>();
        for (Step step : this.steps) {
            if (step.result()) {
                continue;
            }
            for (Cell cell : step.cells()) {
                if (cell.key().isPart()) {
                    counts.merge(cell.key(), 1, Integer::sum);
                }
            }
        }
        List<Part> out = new ArrayList<>();
        counts.forEach((key, n) -> out.add(new Part(key, n)));
        return out;
    }

    /** The markers the build uses (keep empty, stand here), each once, in build order. */
    public List<Key> markers() {
        List<Key> out = new ArrayList<>();
        for (Step step : this.steps) {
            for (Cell cell : step.cells()) {
                Key key = cell.key();
                if (!key.isPart() && !key.label().isEmpty() && !out.contains(key)) {
                    out.add(key);
                }
            }
        }
        return out;
    }

    /** True if this item is a part of the build, is used on it, or is its icon. */
    public boolean involves(String itemId) {
        if (this.icon.equals(itemId)) {
            return true;
        }
        for (Step step : this.steps) {
            if (step.item().equals(itemId)) {
                return true;
            }
            if (!step.result()) {
                for (Cell cell : step.cells()) {
                    if (cell.key().item().equals(itemId)) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** Lang key under {@code guide.bleachmod.build.<id>.}. */
    public String key(String part) {
        return "guide.bleachmod.build." + this.id + "." + part;
    }

    /** Lang key of a named step's text. */
    public String stepKey(Step step) {
        return key("step." + step.name());
    }
}
