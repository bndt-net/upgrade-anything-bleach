package com.bleachmod.structure;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

import com.bleachmod.BleachMod;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.Vec3i;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.TestData;
import net.minecraft.gametest.framework.TestEnvironmentDefinition;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.IntTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * A site as a vanilla game test, so a Test Instance Block can spawn it: the test type {@code bleachmod:site}
 * ({@code "site": "<id>"} in {@code data/bleachmod/test_instance/site/<id>.json}). Running the test lays flat ground
 * of the site's dimension in the bottom of the test box, builds the site on it with the same {@link SitePiece} code
 * world generation uses (one chunk slice at a time, a few slices per tick), and passes when the last slice is written.
 * The block's Reset button clears the box again; Run builds a fresh variant (a new seed each run).
 *
 * <p>The test's structure template ({@code bleachmod:site_test/<id>}) is empty and only gives the box its size. The
 * files are written by {@code tools/structures/gen_site_tests.py}; at server start the sizes are set again from
 * {@link Site#parts}, so a site that grew since the files were written still fits.</p>
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class SiteTest extends GameTestInstance {
    public static final MapCodec<SiteTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Site.CODEC.fieldOf("site").forGetter(t -> t.site),
            TestData.CODEC.forGetter(SiteTest::data)).apply(i, SiteTest::new));

    /** Milliseconds of building per server tick, shared by every site test that is running. */
    static final int BUDGET_MS = 25;
    private static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;
    private static final String KEY = "test.bleachmod.site.";

    final Site site;

    SiteTest(Site site, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.site = site;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<SiteTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.site");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.site", site.id)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Job job = new Job(helper.getLevel(), site, box(helper.getBounds()), helper.getTestRotation());
        helper.startSequence().thenWaitUntil(() -> {
            if (!job.step()) {
                throw helper.assertionException(Component.translatable(KEY + "building", site.id, job.next, job.units.size()));
            }
        }).thenExecute(() -> {
            if (job.error != null) {
                job.held.clear();
                throw helper.assertionException(job.error);
            }
            helper.succeed(); // discards every entity in the box, so the residents are let in only now
            job.release();
        });
    }

    private static BoundingBox box(AABB b) {
        return new BoundingBox(Mth.floor(b.minX), Mth.floor(b.minY), Mth.floor(b.minZ), Mth.floor(b.maxX) - 1, Mth.floor(b.maxY) - 1,
                Mth.floor(b.maxZ) - 1);
    }

    // ---------------------------------------------------------------- the box a site needs

    static Identifier template(Site site) {
        return BleachMod.id("site_test/" + site.id);
    }

    /** The box holding every part of the site, in its local frame: {x1, y1, z1, x2, y2, z2}. */
    static int[] bounds(Site site) {
        int[] u = {Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MIN_VALUE, Integer.MIN_VALUE, Integer.MIN_VALUE};
        for (Site.Part p : site.parts()) {
            u[0] = Math.min(u[0], Math.min(p.x1(), p.x2()));
            u[1] = Math.min(u[1], Math.min(p.y1(), p.y2()));
            u[2] = Math.min(u[2], Math.min(p.z1(), p.z2()));
            u[3] = Math.max(u[3], Math.max(p.x1(), p.x2()));
            u[4] = Math.max(u[4], Math.max(p.y1(), p.y2()));
            u[5] = Math.max(u[5], Math.max(p.z1(), p.z2()));
        }
        return u;
    }

    static Vec3i size(Site site) {
        int[] u = bounds(site);
        return new Vec3i(u[3] - u[0] + 1, u[4] - u[1] + 1, u[5] - u[2] + 1);
    }

    /** Local y of the top block of the flat ground the site is built on, or null for a site that hangs in the sky. */
    static Integer groundTop(Site site) {
        return switch (site.placement) {
            case PALACE -> null;
            case DEN -> Site.DEN_DEPTH;
            case CAVERN -> Site.CAVERN_COVER + Site.CAVERN_HEIGHT + 6;
            default -> 0;
        };
    }

    /**
     * For other lanes (the /test gallery): how many layers of a site test's box lie at or under the top of the ground it
     * lays, so the box can be sunk until that ground is level with the floor around it. 0 for a site in the sky and for
     * a cavern (whose box is solid rock all the way up); -1 when {@code test} is not a site test.
     */
    public static int groundDepth(GameTestInstance test) {
        if (!(test instanceof SiteTest t)) return -1;
        Integer ground = groundTop(t.site);
        if (ground == null || t.site.placement == Site.Placement.CAVERN) return 0;
        return ground - bounds(t.site)[1] + 1;
    }

    // ---------------------------------------------------------------- registration

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("site"), () -> CODEC);
    }

    /** Gives every site's empty template the size the code asks for now (the shipped files may be older). */
    @SubscribeEvent
    public static void onStarted(ServerStartedEvent event) {
        MinecraftServer server = event.getServer();
        for (Site site : Site.values()) {
            Vec3i size = size(site);
            StructureTemplate template = server.overworld().getStructureTemplateManager().getOrCreate(template(site));
            if (template.getSize().equals(size)) continue;
            ListTag list = new ListTag();
            list.add(IntTag.valueOf(size.getX()));
            list.add(IntTag.valueOf(size.getY()));
            list.add(IntTag.valueOf(size.getZ()));
            CompoundTag tag = new CompoundTag();
            tag.put("size", list);
            template.load(server.registryAccess().lookupOrThrow(Registries.BLOCK), tag);
        }
    }

    // ---------------------------------------------------------------- building, a few chunk slices per tick

    /** The job whose slice is being written right now: what it spawns is held back until the test has passed. */
    private static volatile Job capturing;
    private static long budgetTick = Long.MIN_VALUE;
    private static long spent;

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onJoin(EntityJoinLevelEvent event) {
        Job job = capturing;
        if (job == null || event.getLevel() != job.level || event.loadedFromDisk() || event.getEntity() instanceof Player) return;
        event.setCanceled(true);
        job.held.add(event.getEntity());
    }

    private static final class Job {
        private static final int TERRAIN = 0, BUILD = 1, FINISH = 2;

        private record Unit(int kind, int piece, ChunkPos chunk) {
        }

        final ServerLevel level;
        final Site site;
        final BoundingBox box;
        final List<SitePiece> pieces = new ArrayList<>();
        final List<Unit> units = new ArrayList<>();
        final List<Entity> held = new ArrayList<>();
        BlockPos centre = BlockPos.ZERO;
        int next;
        Component error;

        Job(ServerLevel level, Site site, BoundingBox box, Rotation turn) {
            this.level = level;
            this.site = site;
            this.box = box;
            int[] u = bounds(site);
            BlockPos a = new BlockPos(u[0], u[1], u[2]).rotate(turn);
            BlockPos b = new BlockPos(u[3], u[4], u[5]).rotate(turn);
            int minX = Math.min(a.getX(), b.getX());
            int minZ = Math.min(a.getZ(), b.getZ());
            int spanX = Math.abs(a.getX() - b.getX()) + 1;
            int spanY = u[4] - u[1] + 1;
            int spanZ = Math.abs(a.getZ() - b.getZ()) + 1;
            if (box.getXSpan() < spanX || box.getYSpan() < spanY || box.getZSpan() < spanZ) {
                this.error = Component.translatable(KEY + "too_small", site.id, box.getXSpan() + "x" + box.getYSpan() + "x" + box.getZSpan(),
                        spanX + "x" + spanY + "x" + spanZ);
                return;
            }
            if (box.minY() <= level.getMinY() + 1 || box.maxY() >= level.getMaxY()) {
                this.error = Component.translatable(KEY + "out_of_world", site.id);
                return;
            }
            this.centre = new BlockPos(box.minX() - minX, box.minY() - u[1], box.minZ() - minZ);
            long seed = level.getRandom().nextLong();
            List<ChunkPos> all = box.intersectingChunks().toList();
            if (groundTop(site) != null) {
                for (ChunkPos c : all) units.add(new Unit(TERRAIN, 0, c));
            }
            for (int i = 0; i < site.parts().size(); i++) {
                SitePiece piece = new SitePiece(site, seed, centre, turn, i);
                pieces.add(piece);
                for (ChunkPos c : piece.getBoundingBox().intersectingChunks().toList()) units.add(new Unit(BUILD, i, c));
            }
            for (ChunkPos c : all) units.add(new Unit(FINISH, 0, c));
        }

        /** Does some of the work; true once nothing is left (or it failed, see {@link #error}). */
        boolean step() {
            if (error != null) return true;
            long tick = level.getServer().getTickCount();
            if (budgetTick != tick) {
                budgetTick = tick;
                spent = 0;
            } else if (spent >= BUDGET_MS * 1_000_000L) {
                return next >= units.size(); // another site test used this tick up
            }
            while (next < units.size()) {
                long t = System.nanoTime();
                try {
                    run(units.get(next));
                } catch (RuntimeException e) {
                    BleachMod.LOGGER.error("Site test {} failed at slice {} of {}", site.id, next, units.size(), e);
                    error = Component.translatable(KEY + "failed", site.id, String.valueOf(e));
                    return true;
                }
                next++;
                spent += System.nanoTime() - t;
                if (spent >= BUDGET_MS * 1_000_000L) break;
            }
            return next >= units.size();
        }

        private void run(Unit u) {
            ChunkPos c = u.chunk();
            LevelChunk chunk = level.getChunk(c.x(), c.z());
            switch (u.kind()) {
                case TERRAIN -> terrain(c);
                case BUILD -> {
                    // a loaded chunk no longer keeps its generation heightmaps up to date, and the layouts read them
                    Heightmap.primeHeightmaps(chunk, EnumSet.of(Heightmap.Types.WORLD_SURFACE_WG, Heightmap.Types.OCEAN_FLOOR_WG));
                    BoundingBox slice = new BoundingBox(c.getMinBlockX(), level.getMinY(), c.getMinBlockZ(), c.getMaxBlockX(), level.getMaxY(),
                            c.getMaxBlockZ());
                    capturing = this;
                    try {
                        pieces.get(u.piece()).postProcess(level, level.structureManager(), level.getChunkSource().getGenerator(),
                                level.getRandom(), slice, c, centre);
                    } finally {
                        capturing = null;
                    }
                }
                default -> join(chunk);
            }
        }

        /**
         * What world generation's post processing does for the fences, walls and stairs {@link Builder#set} marks: joins
         * them to their neighbours. A loaded chunk does not take such marks (it only logs a warning), so it is done here.
         */
        private void join(LevelChunk chunk) {
            ChunkPos c = chunk.getPos();
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
            for (int x = Math.max(box.minX(), c.getMinBlockX()); x <= Math.min(box.maxX(), c.getMaxBlockX()); x++) {
                for (int z = Math.max(box.minZ(), c.getMinBlockZ()); z <= Math.min(box.maxZ(), c.getMaxBlockZ()); z++) {
                    for (int y = box.minY(); y <= box.maxY(); y++) {
                        BlockState s = chunk.getBlockState(p.set(x, y, z));
                        Block b = s.getBlock();
                        if (!(b instanceof CrossCollisionBlock || b instanceof WallBlock || b instanceof StairBlock)) continue;
                        BlockState joined = Block.updateFromNeighbourShapes(s, level, p);
                        if (joined != s) level.setBlock(p, joined, FLAGS);
                    }
                }
            }
        }

        /** Flat ground as the offline preview models it ({@link StructurePreview.World}): top block, three under it, rock below. */
        private void terrain(ChunkPos c) {
            String dim = StructurePreview.dimension(site);
            BlockState top = dim.equals("hueco_mundo") ? SiteBlocks.huecoSand() : dim.equals("soul_society") ? SiteBlocks.soulGrass()
                    : Blocks.GRASS_BLOCK.defaultBlockState();
            BlockState sub = dim.equals("hueco_mundo") ? SiteBlocks.huecoSand() : dim.equals("soul_society") ? SiteBlocks.soulDirt()
                    : Blocks.DIRT.defaultBlockState();
            BlockState deep = dim.equals("hueco_mundo") ? SiteBlocks.huecoRock() : Blocks.STONE.defaultBlockState();
            boolean cavern = site.placement == Site.Placement.CAVERN;
            int ground = centre.getY() + groundTop(site);
            int yTop = Math.min(ground, box.maxY());
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
            for (int x = Math.max(box.minX(), c.getMinBlockX()); x <= Math.min(box.maxX(), c.getMaxBlockX()); x++) {
                for (int z = Math.max(box.minZ(), c.getMinBlockZ()); z <= Math.min(box.maxZ(), c.getMaxBlockZ()); z++) {
                    for (int y = box.minY(); y <= yTop; y++) {
                        BlockState s = cavern ? deep : y == ground ? top : y >= ground - 3 ? sub : deep;
                        level.setBlock(p.set(x, y, z), s, FLAGS);
                    }
                }
            }
        }

        /** Lets in the guards and residents the layouts spawned. */
        void release() {
            BleachMod.LOGGER.info("Site test {} built at {}: {} slices, {} residents", site.id, centre.toShortString(), units.size(), held.size());
            for (Entity e : held) {
                if (!e.isRemoved()) level.addFreshEntity(e);
            }
            held.clear();
        }
    }
}
