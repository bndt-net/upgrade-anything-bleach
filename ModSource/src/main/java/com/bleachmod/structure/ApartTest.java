package com.bleachmod.structure;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.TestData;
import net.minecraft.gametest.framework.TestEnvironmentDefinition;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.MultiNoiseBiomeSource;
import net.minecraft.world.level.biome.MultiNoiseBiomeSourceParameterList;
import net.minecraft.world.level.biome.MultiNoiseBiomeSourceParameterLists;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.NoiseSettings;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of {@link SiteApart}, run by {@code gradlew runGameTestServer}: test type {@code bleachmod:apart},
 * {@code "check": "<name>"} in {@code data/bleachmod/test_instance/apart/<name>.json}. The game-test world is flat, so the
 * checks build their own Overworld noise generator for a fixed seed and work out from the seed and the terrain noise
 * alone (no chunk is generated or loaded) where every Bleach Overworld set, and every set of vanilla or another mod that
 * stands in its way, would build over a 4096 x 4096 block square, using the placement's own {@code isStructureChunk}.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class ApartTest extends GameTestInstance {
    public static final MapCodec<ApartTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(ApartTest::data)).apply(i, ApartTest::new));

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.of(
            "registered", ApartTest::registered,
            "table", ApartTest::table,
            "spacing", ApartTest::spacing,
            "every_set_places", ApartTest::everySetPlaces);

    /** Half the side of the measured square, in chunks: 4096 x 4096 blocks. */
    static final int RADIUS = 128;
    /** The fixed seed of the spacing check; every_set_places adds two more. */
    static final long SEED = 20261204L;
    static final long[] SEEDS = {SEED, -4172144997902289642L, 77L};
    /** A set with fewer sites than this over the three seeds may lose them all by chance. */
    static final int FEW = 4;

    private final String check;

    private ApartTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<ApartTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.literal("Bleach site spacing");
    }

    @Override
    public Component describe() {
        return describeType().append(Component.literal(" " + check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) throw helper.assertionException(Component.literal("Unknown apart check: " + check));
        body.accept(helper);
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("apart"), () -> CODEC);
    }

    private static void fail(GameTestHelper helper, String text) {
        throw helper.assertionException(Component.literal(text));
    }

    // ---------------------------------------------------------------- a world worked out from its seed

    /** One site: its member, start chunk and middle. */
    record Place(SiteApart.Member member, int cx, int cz, int x, int z) {
    }

    static final class Sample {
        long seed;
        ChunkGeneratorStructureState state;
        SiteApart.Roster roster;
        SiteApart.Env env;
        /** What would be built without the rule, and what is built with it. */
        final List<Place> before = new ArrayList<>(), after = new ArrayList<>();
        final List<String> odd = new ArrayList<>();
        /** Sets of vanilla and other mods: the furthest a place was seen from the middle of its chunk, where over 8 blocks. */
        final Map<String, Integer> shifts = new TreeMap<>();
        long ms;
    }

    private static final Map<Long, Sample> SAMPLES = new ConcurrentHashMap<>();

    /** A fresh structure state for this seed on a vanilla Overworld noise generator, bound to it. */
    static Sample open(ServerLevel level, long seed) {
        RegistryAccess ra = level.registryAccess();
        Holder<NoiseGeneratorSettings> settings = ra.lookupOrThrow(Registries.NOISE_SETTINGS).getOrThrow(NoiseGeneratorSettings.OVERWORLD);
        Holder<MultiNoiseBiomeSourceParameterList> preset = ra.lookupOrThrow(Registries.MULTI_NOISE_BIOME_SOURCE_PARAMETER_LIST)
                .getOrThrow(MultiNoiseBiomeSourceParameterLists.OVERWORLD);
        NoiseBasedChunkGenerator g = new NoiseBasedChunkGenerator(MultiNoiseBiomeSource.createFromPreset(preset), settings);
        RandomState random = RandomState.create(ra.lookupOrThrow(Registries.NOISE), seed, settings.value());
        Sample s = new Sample();
        s.seed = seed;
        s.state = g.createState(ra.lookupOrThrow(Registries.STRUCTURE_SET), random, seed);
        NoiseSettings ns = settings.value().noiseSettings();
        SiteApart.bind(s.state, level, g, LevelHeightAccessor.create(ns.minY(), ns.height()));
        s.roster = SiteApart.roster(s.state);
        s.env = s.roster.env;
        return s;
    }

    /** The measured sample of a seed, worked out once per server. */
    static Sample measured(ServerLevel level, long seed) {
        return SAMPLES.computeIfAbsent(seed, k -> {
            Sample s = open(level, k);
            measure(s);
            return s;
        });
    }

    /** The candidate chunks of a member inside the square, in grid order. */
    static List<ChunkPos> candidates(SiteApart.Member m, long seed, int radius) {
        List<ChunkPos> out = new ArrayList<>();
        int sp = m.spread.spacing();
        for (int gx = Math.floorDiv(-radius, sp); gx <= Math.floorDiv(radius - 1, sp); gx++) {
            for (int gz = Math.floorDiv(-radius, sp); gz <= Math.floorDiv(radius - 1, sp); gz++) {
                ChunkPos at = m.spread.getPotentialStructureChunk(seed, gx * sp, gz * sp);
                if (at.x() >= -radius && at.x() < radius && at.z() >= -radius && at.z() < radius) out.add(at);
            }
        }
        return out;
    }

    /** Asks the rule about every candidate the way the game does, and notes the answers. */
    static void measure(Sample s) {
        long t0 = System.currentTimeMillis();
        s.roster.gaveWay = new ConcurrentHashMap<>();
        for (SiteApart.Member m : s.roster.members) {
            for (ChunkPos at : candidates(m, s.seed, RADIUS)) {
                long spot = SiteApart.spot(s.state, s.roster, s.env, m, at.x(), at.z());
                // the game's own question must give the same answer (a set that is not ours may stand underground and count as absent)
                if (!m.outside && m.spread.isStructureChunk(s.state, at.x(), at.z()) != (spot != SiteApart.NONE) && s.odd.size() < 5) {
                    s.odd.add(m.id + " " + at + ": isStructureChunk disagrees with the rule");
                }
                Long lost = s.roster.gaveWay.get(SiteApart.key(m.index, at.x(), at.z()));
                long where = spot != SiteApart.NONE ? spot : lost != null ? lost : SiteApart.NONE;
                if (where == SiteApart.NONE) continue;
                // the rule measures from the middle of the start chunk; a site elsewhere would be looked for in the wrong place
                if (!m.outside && (SiteApart.x(where) != at.getMiddleBlockX() || SiteApart.z(where) != at.getMiddleBlockZ()) && s.odd.size() < 5) {
                    s.odd.add(m.id + " " + at + ": site not on the middle of its chunk");
                }
                // the rule looks for a set that is not ours no further than its shift from the middle of the chunk
                if (m.outside) {
                    int off = (int) Math.ceil(Math.hypot(SiteApart.x(where) - at.getMiddleBlockX(), SiteApart.z(where) - at.getMiddleBlockZ()));
                    if (off > 8) s.shifts.merge(m.id, off, Math::max);
                    if (off > m.shift && s.odd.size() < 5) {
                        s.odd.add(m.id + " " + at + ": stands " + off + " blocks from the middle of its chunk, further than its shift " + m.shift);
                    }
                }
                Place p = new Place(m, at.x(), at.z(), SiteApart.x(where), SiteApart.z(where));
                s.before.add(p);
                if (spot != SiteApart.NONE) s.after.add(p);
            }
        }
        s.ms = System.currentTimeMillis() - t0;
        // For the log: what each rare site that gave way gave way to.
        StringBuilder lost = new StringBuilder();
        for (Place p : s.before) {
            if (!p.member.rare || s.after.contains(p)) continue;
            for (Place q : s.after) {
                if (q.member.index >= p.member.index) continue;
                double d = Math.hypot(p.x - q.x, p.z - q.z);
                if (d < SiteApart.ring(p.member, q.member)) {
                    lost.append(String.format(" %s <- %s (%.0f of %d)", p.member.id.substring(p.member.id.indexOf(':') + 1), q.member.id, d,
                            SiteApart.ring(p.member, q.member)));
                }
            }
        }
        BleachMod.LOGGER.info("apart gave way, seed {}:{}", s.seed, lost);
    }

    /**
     * Pairs of places of different sets nearer than the table allows, where the lower of the two is a Bleach site (two
     * places of other mods are theirs to keep apart); the tightest pair is written to {@code tightest[0]}.
     */
    static int tooClose(List<Place> places, String[] tightest) {
        int bad = 0;
        double least = Double.MAX_VALUE;
        for (int i = 0; i < places.size(); i++) {
            Place a = places.get(i);
            for (int j = i + 1; j < places.size(); j++) {
                Place b = places.get(j);
                if (a.member == b.member) continue;
                if (!(a.member.index > b.member.index ? a.member : b.member).ours) continue;
                double d = Math.hypot(a.x - b.x, a.z - b.z);
                int ring = SiteApart.ring(a.member, b.member);
                if (d < ring) bad++;
                if (tightest != null && d - ring < least) {
                    least = d - ring;
                    tightest[0] = String.format("%s at %d %d and %s at %d %d: %.0f blocks apart, %d wanted", a.member.id, a.x, a.z,
                            b.member.id, b.x, b.z, d, ring);
                }
            }
        }
        return bad;
    }

    // ---------------------------------------------------------------- the checks

    /** The placement type is registered, and the data files use it. */
    private static void registered(GameTestHelper helper) {
        Identifier type = BuiltInRegistries.STRUCTURE_PLACEMENT.getKey(ApartPlacement.CODEC);
        if (!BleachMod.id("apart").equals(type)) fail(helper, "placement type of ApartPlacement.CODEC is " + type + ", not bleachmod:apart");
        Registry<StructureSet> sets = helper.getLevel().registryAccess().lookupOrThrow(Registries.STRUCTURE_SET);
        StructureSet shrine = sets.getValue(BleachMod.id("roadside_shrine"));
        if (shrine == null || !(shrine.placement() instanceof ApartPlacement)) {
            fail(helper, "bleachmod:roadside_shrine did not load with the bleachmod:apart placement");
        }
        helper.succeed();
    }

    /**
     * The table lists every Bleach set an Overworld generator offers and nothing else, each with the apart placement,
     * once, with a half size no smaller than the site's reach; no exclusion_zone of a listed set names another listed set
     * (the rule would ask itself); every listed site stands on the middle of its chunk.
     */
    private static void table(GameTestHelper helper) {
        Sample s = open(helper.getLevel(), SEED);
        Set<String> listed = new HashSet<>();
        List<String> wrong = new ArrayList<>();
        for (SiteApart.Row row : SiteApart.TABLE) if (!listed.add(row.id())) wrong.add(row.id() + " is listed twice");
        Set<String> overworld = new HashSet<>();
        for (Holder<StructureSet> h : s.state.possibleStructureSets()) {
            String id = h.unwrapKey().map(k -> k.identifier().toString()).orElse("");
            if (!id.startsWith(BleachMod.MODID + ":")) continue;
            overworld.add(id);
            if (!listed.contains(id)) wrong.add(id + " is an Overworld set missing from SiteApart.TABLE");
            if (!(h.value().placement() instanceof ApartPlacement p)) {
                wrong.add(id + " is not bleachmod:apart");
                continue;
            }
            p.avoids().flatMap(Holder::unwrapKey).map(k -> k.identifier().toString()).filter(listed::contains)
                    .ifPresent(other -> wrong.add("loop: exclusion_zone of " + id + " names " + other));
        }
        for (SiteApart.Row row : SiteApart.TABLE) {
            if (!overworld.contains(row.id())) wrong.add(row.id() + " is in the table but not an Overworld set");
            Site site = Site.byId(row.id().substring(row.id().indexOf(':') + 1));
            if (site == null) wrong.add(row.id() + " is not a Site");
            else {
                if (row.half() < site.reach) wrong.add(row.id() + " half " + row.half() + " < reach " + site.reach);
                if (site.placement == Site.Placement.PALACE) wrong.add(row.id() + " is not placed on the middle of its chunk");
            }
        }
        // The sets of vanilla and other mods come first, the table after them in its own order.
        List<SiteApart.Member> own = new ArrayList<>();
        boolean villages = false;
        for (SiteApart.Member m : s.roster.members) {
            if (!m.outside) own.add(m);
            else {
                if (!own.isEmpty()) wrong.add(m.id + " is not ours but ranks below " + own.get(0).id);
                if (m.ours) wrong.add(m.id + " is not ours but gives way");
                if (m.id.startsWith("upgradearsenal:") || m.id.startsWith(BleachMod.MODID + ":")) wrong.add(m.id + " must not be asked about");
                if (m.id.equals("minecraft:villages")) villages = true;
                if (m.id.startsWith("minecraft:") && SiteApart.VANILLA.stream().noneMatch(o -> o.id().equals(m.id))) {
                    wrong.add(m.id + " takes part without being in SiteApart.VANILLA");
                }
            }
        }
        if (!villages) wrong.add("minecraft:villages does not take part");
        if (own.size() != SiteApart.TABLE.size()) {
            wrong.add(own.size() + " Bleach sets take part in an Overworld, the table has " + SiteApart.TABLE.size());
        }
        for (int i = 0; i < own.size(); i++) {
            if (!own.get(i).id.equals(SiteApart.TABLE.get(Math.min(i, SiteApart.TABLE.size() - 1)).id())) {
                wrong.add("rank " + i + " is " + own.get(i).id + ", not the table's line " + i);
            }
        }
        if (!wrong.isEmpty()) fail(helper, String.join("; ", wrong));
        helper.succeed();
    }

    /** Over a fixed seed and a 4096 x 4096 block square, no two sites that pass placement are closer than the table allows. */
    private static void spacing(GameTestHelper helper) {
        Sample s = measured(helper.getLevel(), SEED);
        String[] tight = {"no pair"};
        int bad = tooClose(s.after, tight);
        int was = tooClose(s.before, null);
        int ours = 0, oursWas = 0, others = 0, outsideSets = 0;
        for (Place p : s.before) if (p.member.ours) oursWas++;
        for (Place p : s.after) {
            if (p.member.ours) ours++;
            else others++;
        }
        for (SiteApart.Member m : s.roster.members) if (m.outside) outsideSets++;
        String text = String.format("seed %d: %d Bleach sites without the rule (%d pairs too close), %d with it, %d pairs too close; "
                        + "%d places of %d sets of vanilla and other mods stand in the way; tightest %s; %d ms",
                s.seed, oursWas, was, ours, bad, others, outsideSets, tight[0], s.ms);
        BleachMod.LOGGER.info("apart spacing: {}", text);
        BleachMod.LOGGER.info("apart spacing: furthest from the middle of the chunk, per set that is not ours: {}", s.shifts);
        if (!s.odd.isEmpty()) fail(helper, String.join("; ", s.odd));
        if (bad != 0 || ours == 0 || others == 0) fail(helper, text);
        helper.succeed();
    }

    /**
     * Every set still places: over three seeds (one per tick) of 4096 x 4096 blocks each, a set that had at least
     * {@link #FEW} sites without the rule keeps at least one, and all sets together keep at least a fifth. A rarer set
     * (Quincy ruins: snowy or old-growth ground, one candidate per 77 chunks) may find no spot in three squares even
     * without the rule, more so with other mods' terrain, so it is only named in the log.
     */
    private static void everySetPlaces(GameTestHelper helper) {
        Map<String, int[]> counts = new TreeMap<>(); // id -> {without the rule, with it}
        var sequence = helper.startSequence();
        for (long seed : SEEDS) {
            sequence = sequence.thenExecuteAfter(1, () -> {
                Sample s = measured(helper.getLevel(), seed);
                if (!s.odd.isEmpty()) fail(helper, String.join("; ", s.odd));
                for (SiteApart.Member m : s.roster.members) if (!m.outside) counts.computeIfAbsent(m.id, k -> new int[2]);
                for (Place p : s.before) if (!p.member.outside) counts.get(p.member.id)[0]++;
                for (Place p : s.after) if (!p.member.outside) counts.get(p.member.id)[1]++;
            });
        }
        sequence.thenExecute(() -> {
            StringBuilder line = new StringBuilder();
            List<String> gone = new ArrayList<>();
            int was = 0, now = 0;
            for (var e : counts.entrySet()) {
                line.append(' ').append(e.getKey().substring(e.getKey().indexOf(':') + 1)).append(' ').append(e.getValue()[0]).append("->")
                        .append(e.getValue()[1]);
                if (e.getValue()[0] >= FEW && e.getValue()[1] == 0) gone.add(e.getKey());
                was += e.getValue()[0];
                now += e.getValue()[1];
            }
            for (SiteApart.Row row : SiteApart.TABLE) if (!counts.containsKey(row.id())) gone.add(row.id());
            String text = "sites per set over " + SEEDS.length + " seeds, without -> with the rule:" + line;
            BleachMod.LOGGER.info("apart every_set_places: {}", text);
            if (!gone.isEmpty()) fail(helper, text + "; nothing of " + gone);
            if (now == 0 || now * 5 < was) fail(helper, text + "; fewer than a fifth of all sites are left");
        }).thenSucceed();
    }
}
