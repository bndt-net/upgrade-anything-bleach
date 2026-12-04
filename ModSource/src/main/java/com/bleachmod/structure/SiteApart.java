package com.bleachmod.structure;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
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
import net.minecraft.world.level.levelgen.Heightmap;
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
 * site whose middle is nearer than {@link #ring}: the two half sizes plus a gap, never less than a least distance
 * ({@link #GAP} and {@link #LEAST} when a common site gives way, {@link #RARE_GAP} and {@link #RARE_LEAST} when a rare one
 * does). "Actually builds" means the other chunk passes its own placement (this rule included) and its structure finds
 * a spot there ({@code findValidGenerationPoint}: biome, dry and level ground), the way the game works it out when it
 * reaches that chunk. A candidate that would never be built blocks nothing.
 *
 * <p><b>Other mods and vanilla.</b> The places of other mods and vanilla's surface places ({@link #VANILLA}) cannot give
 * way, so they rank above every Bleach set and every Bleach site keeps clear of them the same way. They are found in
 * the world's own list of structure sets: every plain {@code minecraft:random_spread} set whose namespace is not ours,
 * not vanilla's and not in {@link #NEVER_ASKED}. One that starts deep underground ({@link #DEEP}) takes no part.
 *
 * <p>A set only asks about sets above it, so the question climbs the table and stops at the top; the answer depends on
 * the seed and terrain noise alone, never on which chunks exist, so it is the same in any generation order. Answers are
 * remembered per world ({@link Roster#memo}).
 *
 * <p>The pack's own mod (Upgrade Arsenal) has the same rule for its sets, ranks Bleach's above its own and asks these
 * placements whether a Bleach site builds; this rule therefore never asks about its sets ({@link #NEVER_ASKED}), or the
 * two would ask each other without end. Without the world's generator (no server, which worldgen never is) a chunk is
 * refused when any higher set has a candidate in reach: fewer sites, never a pair too close.
 *
 * <p>Only chunks generated after this rule was added follow it.
 */
public final class SiteApart {
    private SiteApart() {
    }

    static final DeferredRegister<MapCodec<? extends StructurePlacement>> PLACEMENTS =
            DeferredRegister.create(Registries.STRUCTURE_PLACEMENT, BleachMod.MODID);
    static final Supplier<MapCodec<RandomSpreadStructurePlacement>> APART = PLACEMENTS.register("apart", () -> ApartPlacement.CODEC);

    /** Open ground between two footprints, in blocks, when a common site gives way. */
    static final int GAP = 64;
    /** Least distance between the middles of two sites, in blocks, however small they are, when a common site gives way. */
    static final int LEAST = 128;
    /** The same two numbers when a rare site gives way: at the common distances the rare sets lost too many of their few sites. */
    static final int RARE_GAP = 32, RARE_LEAST = 80;

    /**
     * One structure set: its id, half the width of its site in blocks (at least {@link Site#reach}) and whether it is a
     * rare site (shorter distances when it is the one that gives way).
     */
    record Row(String id, int half, boolean rare) {
    }

    /**
     * A set that is not ours and stands in the way. half: half the width of its largest structure. shift: how far the
     * point it reports can be from the middle of its start chunk (a village starts on the corner of its chunk); only
     * used to know how far to look.
     */
    record Outside(String id, int half, int shift) {
    }

    /** Vanilla's places on the surface. The rest of vanilla (mineshafts, wrecks, ruined portals, everything below ground) takes no part. */
    static final List<Outside> VANILLA = List.of(
            new Outside("minecraft:villages", 48, 32),
            new Outside("minecraft:woodland_mansions", 56, 32),
            new Outside("minecraft:pillager_outposts", 24, 32),
            new Outside("minecraft:desert_pyramids", 12, 8),
            new Outside("minecraft:jungle_temples", 10, 8),
            new Outside("minecraft:swamp_huts", 6, 8),
            new Outside("minecraft:igloos", 6, 8));

    /** A set of another mod: half width and shift (see {@link Outside}) in blocks. */
    static final int OUTSIDE_HALF = 24, OUTSIDE_SHIFT = 96;
    /** Sets of other mods that take no part: Terralith's two dense underground sets. */
    static final Set<String> IGNORED = Set.of("terralith:underground", "terralith:underground_dungeon");
    /**
     * Namespaces whose sets are never asked about. The pack's own mod: its sets give way to ours and ask ours whether
     * they build (its cavern entrances too), so asking back would never end.
     */
    static final Set<String> NEVER_ASKED = Set.of("upgradearsenal");
    /**
     * A place of another mod that starts this many blocks or more below the ground (the sea bed counts as ground) is
     * underground: a site above it is no cluster to a player, so it takes no part.
     */
    static final int DEEP = 24;

    /**
     * Every Overworld set, highest rank first: when two are too close, the upper one is built. Ranked by rarity and
     * importance, rarest first, so rare and progression sites never give way to common filler (only the dense Hollow den
     * and roadside shrine yield much). The pack's mod only asks each placement whether it builds, so it does not depend
     * on this order. Halves are Site.reach rounded up (visored 23, quincy 19, shop 16, xcution 13, burial 13, clinic 10,
     * torii 17, den 26, roadside 6, rift 16). The first seven are the rare sites; the last three are the common ones.
     */
    static final List<Row> TABLE = List.of(
            new Row("bleachmod:visored_warehouse", 24, true),
            new Row("bleachmod:quincy_ruins", 20, true),
            new Row("bleachmod:urahara_shop", 16, true),
            new Row("bleachmod:xcution_hideout", 14, true),
            new Row("bleachmod:menos_rift", 16, true),
            new Row("bleachmod:soul_burial_ground", 14, true),
            new Row("bleachmod:abandoned_clinic", 12, true),
            new Row("bleachmod:torii_shrine", 18, false),
            new Row("bleachmod:hollow_den", 26, false),
            new Row("bleachmod:roadside_shrine", 8, false));

    /** A set with the apart placement that is not in the table: lowest rank, this half size. */
    static final int DEFAULT_HALF = 24;

    public static void init(IEventBus modBus) {
        PLACEMENTS.register(modBus);
    }

    /** Least distance between the middles of two sites with these half sizes, in blocks; rare: the one that gives way is a rare site. */
    static int ring(int halfA, int halfB, boolean rare) {
        return Math.max(rare ? RARE_LEAST : LEAST, halfA + halfB + (rare ? RARE_GAP : GAP));
    }

    /** The same for two sets of a world: the lower of the two is the one that gives way. */
    static int ring(Member a, Member b) {
        Member low = a.index > b.index ? a : b;
        return ring(a.half, b.half, low.rare);
    }

    // ---------------------------------------------------------------- who takes part in a world

    /** One set of the table as it is in a world. */
    static final class Member {
        final String id;
        final StructureSet set;
        final RandomSpreadStructurePlacement spread;
        final int half;
        /** How far the point the set reports can be from the middle of its start chunk; 0 for a Bleach site. */
        final int shift;
        /** True for a set with the apart placement: it gives way. A set changed back to random_spread only stands in the way. */
        final boolean ours;
        /** True for a rare site: the shorter distances when it gives way. */
        final boolean rare;
        /** True for a set of vanilla or another mod. */
        final boolean outside;
        /** True for a set of another mod: it takes no part where it starts deep underground. */
        final boolean mayBeDeep;
        /** Line in the table; -1 for a set of vanilla or another mod, past the end for an apart set the table does not name. */
        final int line;
        /** Rank in this world, 0 highest. */
        int index;

        Member(String id, StructureSet set, RandomSpreadStructurePlacement spread, int half, int shift, boolean rare, int line,
                boolean mayBeDeep) {
            this.id = id;
            this.set = set;
            this.spread = spread;
            this.half = half;
            this.shift = shift;
            this.ours = spread instanceof ApartPlacement;
            this.rare = rare;
            this.outside = line < 0;
            this.mayBeDeep = mayBeDeep;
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
            if (line >= 0) {
                out.add(new Member(id, holder.value(), spread, TABLE.get(line).half(), 0, TABLE.get(line).rare(), line, false));
            } else if (spread instanceof ApartPlacement) {
                out.add(new Member(id, holder.value(), spread, DEFAULT_HALF, 0, false, TABLE.size(), false));
            } else if (spread.getClass() == RandomSpreadStructurePlacement.class) {
                // Only a plain random_spread: a placement with a rule of its own may be one that asks about ours.
                String namespace = id.substring(0, id.indexOf(':'));
                if (namespace.equals(BleachMod.MODID) || NEVER_ASKED.contains(namespace) || IGNORED.contains(id)) continue;
                if (namespace.equals("minecraft")) {
                    for (Outside o : VANILLA) {
                        if (o.id().equals(id)) out.add(new Member(id, holder.value(), spread, o.half(), o.shift(), false, -1, false));
                    }
                } else {
                    out.add(new Member(id, holder.value(), spread, OUTSIDE_HALF, OUTSIDE_SHIFT, false, -1, true));
                }
            }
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
    private static final int MEMO = 1 << 16;
    private static final AtomicBoolean OUTSIDE_FAILED = new AtomicBoolean();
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
     * Every Bleach Overworld site stands on the middle of its start chunk (SiteStructure), so a higher Bleach candidate
     * is looked for within {@link #ring} of this site's middle, measured to the middle of the candidate chunk; a set of
     * vanilla or another mod is looked for its shift further out, and measured to the point it reports.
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
            int reach = ring + t.shift;
            int sp = t.spread.spacing();
            int gx1 = Math.floorDiv(ox + reach >> 4, sp), gz1 = Math.floorDiv(oz + reach >> 4, sp);
            for (int gx = Math.floorDiv(ox - reach >> 4, sp); gx <= gx1; gx++) {
                for (int gz = Math.floorDiv(oz - reach >> 4, sp); gz <= gz1; gz++) {
                    ChunkPos at = t.spread.getPotentialStructureChunk(seed, gx * sp, gz * sp);
                    if (!within(at.getMiddleBlockX() - ox, at.getMiddleBlockZ() - oz, reach)) continue;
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
            int ring = ring(m, t) + t.shift;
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
        if (!m.outside) return choose(state, env, m, cx, cz);
        try {
            return choose(state, env, m, cx, cz);
        } catch (RuntimeException e) {
            // Another mod's structure could not be asked this way: take it that it stands there, the careful answer.
            if (OUTSIDE_FAILED.compareAndSet(false, true)) {
                BleachMod.LOGGER.warn("SiteApart could not ask structure set {} where it builds; its candidates count as built", m.id, e);
            }
            return pack((cx << 4) + 8, (cz << 4) + 8);
        }
    }

    private static long choose(ChunkGeneratorStructureState state, Env env, Member m, int cx, int cz) {
        ChunkPos at = new ChunkPos(cx, cz);
        Climate.Sampler climate = state.randomState().createClimateSampler(SamplerContext.builder().enableCaches().build());
        List<StructureSet.StructureSelectionEntry> all = m.set.structures();
        if (all.size() == 1) {
            long only = point(state, env, climate, all.get(0).structure().value(), at, m.mayBeDeep);
            return only == BURIED ? NONE : only;
        }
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
            long p = point(state, env, climate, picked.structure().value(), at, m.mayBeDeep);
            // The game builds the first structure of the set that finds a spot; one that is underground ends the choice too.
            if (p != NONE) return p == BURIED ? NONE : p;
        }
        return NONE;
    }

    /** Only inside {@link #choose}: the structure the game builds here starts deep underground. */
    private static final long BURIED = Long.MIN_VALUE + 1;

    private static long point(ChunkGeneratorStructureState state, Env env, Climate.Sampler climate, Structure s, ChunkPos at,
            boolean mayBeDeep) {
        Optional<Structure.GenerationStub> found = s.findValidGenerationPoint(new Structure.GenerationContext(env.registries(),
                env.generator(), env.biomes(), climate, state.randomState(), env.templates(), state.getLevelSeed(), at, env.heights(),
                s.biomes()::contains));
        if (found.isEmpty()) return NONE;
        int x = found.get().position().getX(), y = found.get().position().getY(), z = found.get().position().getZ();
        if (mayBeDeep && y + DEEP <= env.generator().getFirstOccupiedHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, env.heights(),
                state.randomState())) {
            return BURIED;
        }
        return pack(x, z);
    }
}
