package com.bleachmod.devtest;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.StandingSignBlock;
import net.minecraft.world.level.block.WallSignBlock;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.entity.SignTextSlot;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.RotationSegment;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

/** A list of small server-side steps that {@link GalleryJobs} runs a few at a time each tick. */
final class Steps {
    /** One unit of work; returns true when finished, false to be called again next time. */
    interface Step {
        boolean run(ServerLevel level);
    }

    /** {@code dimension} null means the job's own dimension. */
    record Task(Component label, net.minecraft.resources.@org.jspecify.annotations.Nullable ResourceKey<net.minecraft.world.level.Level> dimension, Step step) {
    }

    /** No neighbour updates, no shape updates, no container drops: signs and frames stay where they are put. */
    static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SKIP_BLOCK_ENTITY_SIDEEFFECTS;
    /** Blocks a fill step touches per call. */
    private static final int FILL_BATCH = 4096;
    /**
     * A fill call that has run this long stops at the next chunk border. A long thin box crosses dozens of chunks in one
     * batch, and in fresh terrain each of them is generated on the spot: that is seconds inside a single server tick.
     */
    private static final long FILL_NANOS = 10_000_000L;

    static final String TAG = "bleachmod.gallery";

    static String runTag(long run) {
        return TAG + "." + Long.toHexString(run);
    }

    /** The run id in an entity's gallery tags, or null if it is not a gallery entity. */
    static Long runOf(Entity entity) {
        for (String tag : entity.entityTags()) {
            if (tag.startsWith(TAG + ".")) {
                try {
                    return Long.parseUnsignedLong(tag.substring(TAG.length() + 1), 16);
                } catch (NumberFormatException e) {
                    return null;
                }
            }
        }
        return null;
    }

    final List<Task> tasks = new ArrayList<>();
    private Component label = Component.empty();
    private long run;
    private net.minecraft.resources.@org.jspecify.annotations.Nullable ResourceKey<net.minecraft.world.level.Level> dimension;

    /** Runs these steps in another dimension than the job's (clearing an old gallery elsewhere). */
    Steps in(net.minecraft.resources.ResourceKey<net.minecraft.world.level.Level> dimension) {
        this.dimension = dimension;
        return this;
    }

    Steps label(Component label) {
        this.label = label;
        return this;
    }

    Steps run(long run) {
        this.run = run;
        return this;
    }

    void add(Step step) {
        this.tasks.add(new Task(this.label, this.dimension, step));
    }

    /** Sets every block in the box to {@code state(pos)} (null leaves the block alone), over as many calls as needed. */
    void fill(BoundingBox box, Function<BlockPos, BlockState> state) {
        final long total = (long) box.getXSpan() * box.getYSpan() * box.getZSpan();
        final long[] index = {0};
        add(level -> {
            BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
            int xs = box.getXSpan();
            int zs = box.getZSpan();
            long started = System.nanoTime();
            boolean first = true;
            int chunkX = 0;
            int chunkZ = 0;
            for (int n = 0; n < FILL_BATCH && index[0] < total; n++, index[0]++) {
                long i = index[0];
                int x = (int) (i % xs);
                int z = (int) (i / xs % zs);
                int y = (int) (i / ((long) xs * zs));
                pos.set(box.minX() + x, box.minY() + y, box.minZ() + z);
                if (first || pos.getX() >> 4 != chunkX || pos.getZ() >> 4 != chunkZ) {
                    if (!first && System.nanoTime() - started > FILL_NANOS) {
                        break;
                    }
                    first = false;
                    chunkX = pos.getX() >> 4;
                    chunkZ = pos.getZ() >> 4;
                }
                BlockState want = state.apply(pos);
                if (want != null && level.getBlockState(pos) != want) {
                    level.setBlock(pos, want, FLAGS);
                }
            }
            return index[0] >= total;
        });
    }

    void set(BlockPos pos, BlockState state) {
        add(level -> {
            level.setBlock(pos, state, FLAGS);
            return true;
        });
    }

    /** A standing sign readable by someone looking with {@code viewerYaw}. */
    void sign(BlockPos pos, float viewerYaw, Component... lines) {
        BlockState state = Blocks.OAK_SIGN.defaultBlockState()
                .setValue(StandingSignBlock.ROTATION, RotationSegment.convertToSegment(viewerYaw + 180f));
        signAt(pos, state, lines);
    }

    /** A wall sign whose text faces {@code facing} (it hangs on the block behind it). */
    void wallSign(BlockPos pos, Direction facing, Component... lines) {
        signAt(pos, Blocks.OAK_WALL_SIGN.defaultBlockState().setValue(WallSignBlock.FACING, facing), lines);
    }

    private void signAt(BlockPos pos, BlockState state, Component... lines) {
        add(level -> {
            level.setBlock(pos, state, FLAGS);
            if (level.getBlockEntity(pos) instanceof SignBlockEntity sign) {
                SignText.Mutable text = SignText.EMPTY.asMutable().setColor(DyeColor.BLACK).setTextGlowing(true);
                for (int i = 0; i < Math.min(lines.length, SignText.LINES); i++) {
                    text.setLine(i, lines[i]);
                }
                SignText done = text.asImmutable();
                sign.setWaxed(true);
                sign.setText(done, SignTextSlot.FRONT);
                sign.setText(done, SignTextSlot.BACK);
            }
            return true;
        });
    }

    /** Spawns an entity tagged with this run's tags (so /test clear and later chunk loads can find it). */
    void spawn(Function<ServerLevel, Entity> maker) {
        long run = this.run;
        add(level -> {
            Entity entity = maker.apply(level);
            if (entity != null) {
                entity.addTag(TAG);
                entity.addTag(runTag(run));
                level.addFreshEntity(entity);
            }
            return true;
        });
    }

    /** Splits an id path into sign lines of at most 15 characters, breaking at underscores. */
    static List<String> wrap(String path, int maxLines) {
        List<String> out = new ArrayList<>();
        StringBuilder line = new StringBuilder();
        for (String word : path.split("_")) {
            String add = line.isEmpty() ? word : "_" + word;
            if (line.length() + add.length() > 15 && !line.isEmpty()) {
                out.add(line.toString());
                line = new StringBuilder(word);
            } else {
                line.append(add);
            }
        }
        if (!line.isEmpty()) {
            out.add(line.toString());
        }
        while (out.size() > maxLines) {
            String last = out.remove(out.size() - 1);
            out.set(out.size() - 1, out.get(out.size() - 1) + "_" + last);
        }
        return out;
    }

    /** Sign lines: a grey kind line, then the wrapped id path. */
    static Component[] label(Component kind, String path) {
        List<String> parts = wrap(path, 3);
        Component[] lines = new Component[1 + parts.size()];
        lines[0] = kind;
        for (int i = 0; i < parts.size(); i++) {
            lines[i + 1] = Component.literal(parts.get(i));
        }
        return lines;
    }
}
