package com.bleachmod.structure;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.WeakHashMap;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.mojang.serialization.MapCodec;

import net.minecraft.core.Holder;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.WorldgenRandom;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacement;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.server.ServerLifecycleHooks;

/**
 * Keeps the Bleach Overworld sites apart: no two sites of different structure sets are built close together
 * (Design/Structures.md, "Keeping sites apart").
 *
 * <p><b>The rule.</b> Every set in {@link #TABLE} has a rank (its line) and a half size. A set with the placement
 * {@code bleachmod:apart} ({@link ApartPlacement}) builds in a chunk only if no set of a higher rank actually builds a
 * site whose middle is nearer than {@link #ring}: the two half sizes plus {@link #GAP}, never less than {@link #LEAST}.
 * "Actually builds" means the other chunk passes its own placement (this rule included) and its structure finds a spot
 * there ({@code findValidGenerationPoint}: biome, dry and level ground), the way the game works it out when it reaches
 * that chunk. A candidate that would never be built blocks nothing.
 *
 * <p>A set only asks about sets above it, so the question climbs the table and stops at the top; the answer depends on
 * the seed and terrain noise alone, never on which chunks exist, so it is the same in any generation order. Answers are
 * remembered per world ({@link Roster#memo}).
 *
 * <p>The pack's own mod (Upgrade Arsenal) has the same rule for its sets, ranks Bleach's above its own and asks these
 * placements whether a Bleach site builds; nothing here refers to it. Without the world's generator (no server, which
 * worldgen never is) a chunk is refused when any higher set has a candidate in reach: fewer sites, never a pair too close.
 *
 * <p>Only chunks generated after this rule was added follow it.
 */
public final class SiteApart {
    private SiteApart() {
    }

    static final DeferredRegister<MapCodec<? extends StructurePlacement>> PLACEMENTS =
            DeferredRegister.create(Registries.STRUCTURE_PLACEMENT, BleachMod.MODID);
    static final Supplier<MapCodec<RandomSpreadStructurePlacement>> APART = PLACEMENTS.register("apart", () -> ApartPlacement.CODEC);

    /** Open ground between two footprints, in blocks. */
    static final int GAP = 48;
    /** Least distance between the middles of two sites, in blocks, however small they are. */
    static final int LEAST = 96;

    /** One structure set: its id and half the width of its site in blocks (at least {@link Site#reach}). */
    record Row(String id, int half) {
    }

    /**
     * Every Overworld set, highest rank first: when two are too close, the upper one is built. Ranked by rarity and
     * importance, rarest first, so rare and progression sites never give way to common filler (only the dense Hollow den
     * and roadside shrine yield much). The pack's mod only asks each placement whether it builds, so it does not depend
     * on this order. Halves are Site.reach rounded up (visored 23, quincy 19, shop 16, xcution 13, burial 13, clinic 10,
     * torii 17, den 26, roadside 6).
     */
    static final List<Row> TABLE = List.of(
            new Row("bleachmod:visored_warehouse", 24),
            new Row("bleachmod:quincy_ruins", 20),
            new Row("bleachmod:urahara_shop", 16),
            new Row("bleachmod:xcution_hideout", 14),
            new Row("bleachmod:soul_burial_ground", 14),
            new Row("bleachmod:abandoned_clinic", 12),
            new Row("bleachmod:torii_shrine", 18),
            new Row("bleachmod:hollow_den", 26),
            new Row("bleachmod:roadside_shrine", 8));

    /** A set with the apart placement that is not in the table: lowest rank, this half size. */
    static final int DEFAULT_HALF = 24;

    public static void init(IEventBus modBus) {
        PLACEMENTS.register(modBus);
    }

    /** Least distance between the middles of a site of each set, in blocks. */
    static int ring(int halfA, int halfB) {
        return Math.max(LEAST, halfA + halfB + GAP);
    }

    static int ring(Member a, Member b) {
        return ring(a.half, b.half);
    }

    // ---------------------------------------------------------------- who takes part in a world

    /** One set of the table as it is in a world. */
    static final class Member {
        final String id;
        final StructureSet set;
        final RandomSpreadStructurePlacement spread;
        final int half;
        /** True for a set with the apart placement: it gives way. A set changed back to random_spread only stands in the way. */
        final boolean ours;
        final int line;
        /** Rank in this world, 0 highest. */
        int index;

        Member(String id, StructureSet set, RandomSpreadStructurePlacement spread, int half, int line) {
            this.id = id;
            this.set = set;
            this.spread = spread;
            this.half = half;
            this.ours = spread instanceof ApartPlacement;
            this.line = line;
        }

        /** Grid, frequency and the file's own exclusion zone; not this rule. */
        boolean raw(ChunkGeneratorStructureState state, int cx, int cz) {
            return spread instanceof ApartPlacement a ? a.raw(state, cx, cz) : spread.isStructureChunk(state, cx, cz);
        }
    }

    /** What is needed to ask a structure whether it would be built in a chunk. */
    record Env(ChunkGenerator generator, BiomeSource biomes, RegistryAccess registries, StructureTemplateManager templates,
            LevelHeightAccessor heights) {
    }

    /** The members of one world (one generator state) and what has been worked out for it. */
    static final class Roster {
        final Member[] members;
        final Map<StructurePlacement, Member> byPlacement = new IdentityHashMap<>();
        /** Member and chunk to the packed block x, z of the site built from there, or NONE. */
        final ConcurrentHashMap<Long, Long> memo = new ConcurrentHashMap<>();
        volatile Env env;
        /** True once an answer was worked out with a borrowed generator (a state that belongs to no level). */
        volatile boolean borrowed;
        /** Test only: member and chunk to the middle of the site that would have been built there but gave way. */
        volatile Map<Long, Long> gaveWay;

        Roster(List<Member> list) {
            members = list.toArray(new Member[0]);
            for (int i = 0; i < members.length; i++) {
                members[i].index = i;
                byPlacement.put(members[i].spread, members[i]);
            }
        }
    }

    private static final Map<ChunkGeneratorStructureState, Roster> ROSTERS = Collections.synchronizedMap(new WeakHashMap<>());

    static Roster roster(ChunkGeneratorStructureState state) {
        Roster r = ROSTERS.get(state);
        if (r == null) {
            r = new Roster(members(state));
            ROSTERS.put(state, r);
        }
        return r;
    }

    private static List<Member> members(ChunkGeneratorStructureState state) {
        List<Member> out = new ArrayList<>();
        for (Holder<StructureSet> holder : state.possibleStructureSets()) {
            if (!(holder.value().placement() instanceof RandomSpreadStructurePlacement spread)) continue;
            String id = holder.unwrapKey().map(k -> k.identifier().toString()).orElse(null);
            if (id == null) continue;
            int line = -1;
            for (int i = 0; i < TABLE.size() && line < 0; i++) if (TABLE.get(i).id().equals(id)) line = i;
            if (line >= 0) out.add(new Member(id, holder.value(), spread, TABLE.get(line).half(), line));
            else if (spread instanceof ApartPlacement) out.add(new Member(id, holder.value(), spread, DEFAULT_HALF, TABLE.size()));
        }
        out.sort(Comparator.<Member>comparingInt(m -> m.line).thenComparing(m -> m.id));
        return out;
    }

    /** Test only: the generator of a state that belongs to no level. */
    static void bind(ChunkGeneratorStructureState state, ServerLevel level, ChunkGenerator generator, LevelHeightAccessor heights) {
        Roster r = roster(state);
        r.env = new Env(generator, generator.getBiomeSource(), level.registryAccess(), level.getServer().getStructureTemplateManager(), heights);
        r.memo.clear();
    }

    /** The generator this state generates with; a state of no level borrows the Overworld's. Null without a server. */
    static Env env(ChunkGeneratorStructureState state, Roster r) {
        Env e = r.env;
        if (e != null) return e;
        MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
        if (server == null) return null;
        try {
            ServerLevel level = null;
            for (ServerLevel l : server.getAllLevels()) {
                if (l.getChunkSource().getGeneratorState() == state) {
                    level = l;
                    break;
                }
            }
            boolean own = level != null;
            if (!own) level = server.overworld();
            if (level == null) return null;
            ChunkGenerator g = level.getChunkSource().getGenerator();
            e = new Env(g, g.getBiomeSource(), level.registryAccess(), server.getStructureTemplateManager(),
                    LevelHeightAccessor.create(level.getMinY(), level.getHeight()));
            if (own) {
                // What was worked out with a borrowed generator while the level was being made does not count.
                if (r.borrowed) r.memo.clear();
                r.env = e;
            } else {
                r.borrowed = true;
            }
            return e;
        } catch (RuntimeException ex) {
            return null; // the list of levels is being changed (server start): the careful answer for now
        }
    }

    // ---------------------------------------------------------------- the rule

    static final long NONE = Long.MIN_VALUE;
    private static final int MEMO = 1 << 15;
    /** How often the rule may be entered again from inside itself (through a file's exclusion zone) before it gives up. */
    private static final int REENTER = 6;
    private static final ThreadLocal<int[]> ENTERED = ThreadLocal.withInitial(() -> new int[1]);
    private static final AtomicBoolean COMPLAINED = new AtomicBoolean();

    static long pack(int x, int z) {
        return (long) x << 32 | z & 0xFFFFFFFFL;
    }

    static int x(long packed) {
        return (int) (packed >> 32);
    }

    static int z(long packed) {
        return (int) packed;
    }

    static long key(int member, int cx, int cz) {
        return (long) member << 44 | (cx & 0x3FFFFFL) << 22 | cz & 0x3FFFFFL;
    }

    /** Called by the placement for the chunk of its grid cell: does this set build here? */
    static boolean builds(ApartPlacement placement, ChunkGeneratorStructureState state, int cx, int cz) {
        Roster r = roster(state);
        Member m = r.byPlacement.get(placement);
        // A set this world does not list (no biome for it here): nothing to compare with.
        if (m == null) return placement.raw(state, cx, cz);
        int[] entered = ENTERED.get();
        if (entered[0] >= REENTER) {
            if (COMPLAINED.compareAndSet(false, true)) {
                BleachMod.LOGGER.error("Structure set {} is asked about itself: an exclusion_zone of a set in SiteApart.TABLE points "
                        + "back into the table. It builds nothing until that is removed.", m.id);
            }
            return false;
        }
        entered[0]++;
        try {
            Env env = env(state, r);
            if (env == null) return placement.raw(state, cx, cz) && !crowdedBlind(state, r, m, cx, cz);
            return spot(state, r, env, m, cx, cz) != NONE;
        } finally {
            entered[0]--;
        }
    }

    /** For /locate: the rule in the level whose structure state lists this placement, the Overworld first. */
    static boolean buildsForLocate(ApartPlacement placement, int cx, int cz, long seed) {
        MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
        if (server == null) return true;
        try {
            List<ServerLevel> levels = new ArrayList<>();
            if (server.overworld() != null) levels.add(server.overworld());
            for (ServerLevel l : server.getAllLevels()) if (l != server.overworld()) levels.add(l);
            for (ServerLevel l : levels) {
                ChunkGeneratorStructureState state = l.getChunkSource().getGeneratorState();
                if (state.getLevelSeed() != seed || !roster(state).byPlacement.containsKey(placement)) continue;
                return placement.isStructureChunk(state, cx, cz);
            }
        } catch (RuntimeException ex) {
            return true; // levels are being changed: what vanilla would say
        }
        return true;
    }

    /** Where this member builds from this chunk (packed block x, z of the middle), or NONE. */
    static long spot(ChunkGeneratorStructureState state, Roster r, Env env, Member m, int cx, int cz) {
        Long key = key(m.index, cx, cz);
        Long known = r.memo.get(key);
        if (known != null) return known;
        long out = find(state, r, env, m, cx, cz);
        if (r.memo.size() >= MEMO) r.memo.clear();
        r.memo.put(key, out);
        return out;
    }

    /**
     * Every Bleach Overworld site stands on the middle of its start chunk (SiteStructure), so a higher candidate is
     * looked for within {@link #ring} of this site's middle, measured to the middle of the candidate chunk.
     */
    private static long find(ChunkGeneratorStructureState state, Roster r, Env env, Member m, int cx, int cz) {
        if (!m.raw(state, cx, cz)) return NONE;
        long own = stub(state, env, m, cx, cz);
        if (own == NONE || !m.ours) return own;
        int ox = x(own), oz = z(own);
        long seed = state.getLevelSeed();
        for (int i = 0; i < m.index; i++) {
            Member t = r.members[i];
            int ring = ring(m, t);
            int sp = t.spread.spacing();
            int gx1 = Math.floorDiv(ox + ring >> 4, sp), gz1 = Math.floorDiv(oz + ring >> 4, sp);
            for (int gx = Math.floorDiv(ox - ring >> 4, sp); gx <= gx1; gx++) {
                for (int gz = Math.floorDiv(oz - ring >> 4, sp); gz <= gz1; gz++) {
                    ChunkPos at = t.spread.getPotentialStructureChunk(seed, gx * sp, gz * sp);
                    if (!within(at.getMiddleBlockX() - ox, at.getMiddleBlockZ() - oz, ring)) continue;
                    long there = spot(state, r, env, t, at.x(), at.z());
                    if (there != NONE && within(x(there) - ox, z(there) - oz, ring)) {
                        Map<Long, Long> trace = r.gaveWay;
                        if (trace != null) trace.put(key(m.index, cx, cz), own);
                        return NONE;
                    }
                }
            }
        }
        return own;
    }

    static boolean within(long dx, long dz, long distance) {
        return dx * dx + dz * dz < distance * distance;
    }

    /** Without a generator: is a candidate of a higher set in reach, built or not? */
    private static boolean crowdedBlind(ChunkGeneratorStructureState state, Roster r, Member m, int cx, int cz) {
        int ox = (cx << 4) + 8, oz = (cz << 4) + 8;
        long seed = state.getLevelSeed();
        for (int i = 0; i < m.index; i++) {
            Member t = r.members[i];
            int ring = ring(m, t);
            int sp = t.spread.spacing();
            int gx1 = Math.floorDiv(ox + ring >> 4, sp), gz1 = Math.floorDiv(oz + ring >> 4, sp);
            for (int gx = Math.floorDiv(ox - ring >> 4, sp); gx <= gx1; gx++) {
                for (int gz = Math.floorDiv(oz - ring >> 4, sp); gz <= gz1; gz++) {
                    ChunkPos at = t.spread.getPotentialStructureChunk(seed, gx * sp, gz * sp);
                    if (within(at.getMiddleBlockX() - ox, at.getMiddleBlockZ() - oz, ring) && t.raw(state, at.x(), at.z())) return true;
                }
            }
        }
        return false;
    }

    /**
     * The middle of the site the game would start in this chunk for this set, or NONE: the same choice among the set's
     * structures, in the same order, as ChunkGenerator.createStructures.
     */
    static long stub(ChunkGeneratorStructureState state, Env env, Member m, int cx, int cz) {
        ChunkPos at = new ChunkPos(cx, cz);
        Climate.Sampler climate = state.randomState().createClimateSampler(SamplerContext.builder().enableCaches().build());
        List<StructureSet.StructureSelectionEntry> all = m.set.structures();
        if (all.size() == 1) return point(state, env, climate, all.get(0).structure().value(), at);
        List<StructureSet.StructureSelectionEntry> left = new ArrayList<>(all);
        WorldgenRandom random = new WorldgenRandom(new LegacyRandomSource(0L));
        random.setLargeFeatureSeed(state.getLevelSeed(), cx, cz);
        int total = 0;
        for (StructureSet.StructureSelectionEntry e : left) total += e.weight();
        while (!left.isEmpty()) {
            int choice = random.nextInt(total);
            int index = 0;
            for (StructureSet.StructureSelectionEntry e : left) {
                choice -= e.weight();
                if (choice < 0) break;
                index++;
            }
            StructureSet.StructureSelectionEntry picked = left.remove(index);
            total -= picked.weight();
            long p = point(state, env, climate, picked.structure().value(), at);
            if (p != NONE) return p;
        }
        return NONE;
    }

    private static long point(ChunkGeneratorStructureState state, Env env, Climate.Sampler climate, Structure s, ChunkPos at) {
        Optional<Structure.GenerationStub> found = s.findValidGenerationPoint(new Structure.GenerationContext(env.registries(),
                env.generator(), env.biomes(), climate, state.randomState(), env.templates(), state.getLevelSeed(), at, env.heights(),
                s.biomes()::contains));
        return found.map(g -> pack(g.position().getX(), g.position().getZ())).orElse(NONE);
    }
}
