package com.bleachmod.structure;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.TestData;
import net.minecraft.gametest.framework.TestEnvironmentDefinition;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of the one-per-world sites and their talismans ({@link UniqueSites}, {@link SiteTalismanItem}), run by
 * {@code gradlew runGameTestServer}: test type {@code bleachmod:unique}, {@code "check": "<name>"} in
 * {@code data/bleachmod/test_instance/unique/<name>.json}.
 * <ul>
 * <li>{@code sets}: only the origin sets place Seireitei and Las Noches, and they offer chunk (0, 0); one set places the palace.</li>
 * <li>{@code start_rule}: each unique site may start in its one chunk and in no other (the next region over included).</li>
 * <li>{@code talisman_dimension}: each talisman works in its site's dimension and refuses the Overworld and the other one.</li>
 * </ul>
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class UniqueTest extends GameTestInstance {
    public static final MapCodec<UniqueTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(UniqueTest::data)).apply(i, UniqueTest::new));

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.of(
            "sets", UniqueTest::sets,
            "start_rule", UniqueTest::startRule,
            "talisman_dimension", UniqueTest::talismanDimension);

    private final String check;

    private UniqueTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<UniqueTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.literal("Bleach one-per-world sites");
    }

    @Override
    public Component describe() {
        return describeType().append(Component.literal(" " + check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) throw helper.assertionException(Component.literal("Unknown unique check: " + check));
        body.accept(helper);
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("unique"), () -> CODEC);
    }

    private static void sets(GameTestHelper helper) {
        Registry<StructureSet> sets = helper.getLevel().registryAccess().lookupOrThrow(Registries.STRUCTURE_SET);
        List<String> wrong = new ArrayList<>();
        Map<String, String> only = Map.of("bleachmod:seireitei", "bleachmod:seireitei_origin", "bleachmod:las_noches", "bleachmod:las_noches_origin",
                "bleachmod:royal_palace", "bleachmod:royal_palace");
        Map<String, Integer> found = new java.util.HashMap<>();
        for (var e : sets.entrySet()) {
            String setId = e.getKey().identifier().toString();
            for (StructureSet.StructureSelectionEntry entry : e.getValue().structures()) {
                String id = entry.structure().unwrapKey().map(k -> k.identifier().toString()).orElse("");
                if (!only.containsKey(id)) continue;
                found.merge(id, 1, Integer::sum);
                if (!only.get(id).equals(setId)) wrong.add(id + " is also placed by " + setId);
            }
        }
        for (String id : only.keySet()) if (found.getOrDefault(id, 0) != 1) wrong.add(id + " is placed by " + found.getOrDefault(id, 0) + " sets, not 1");
        for (String origin : List.of("seireitei_origin", "las_noches_origin")) {
            StructureSet set = sets.getValue(BleachMod.id(origin));
            if (set == null || !(set.placement() instanceof RandomSpreadStructurePlacement p)) {
                wrong.add(origin + " is missing or not random_spread");
                continue;
            }
            for (long seed : new long[] {0L, 20261205L, -77L}) {
                ChunkPos at = p.getPotentialStructureChunk(seed, 0, 0);
                if (at.x() != 0 || at.z() != 0) wrong.add(origin + " offers " + at + " in region 0 for seed " + seed);
            }
        }
        if (!wrong.isEmpty()) throw helper.assertionException(Component.literal(String.join("; ", wrong)));
        helper.succeed();
    }

    private static void startRule(GameTestHelper helper) {
        List<String> wrong = new ArrayList<>();
        ChunkPos origin = new ChunkPos(0, 0);
        ChunkPos nextRegion = new ChunkPos(Site.ORIGIN_REGION, 0);
        for (Site site : List.of(Site.SEIREITEI, Site.LAS_NOCHES)) {
            if (!UniqueSites.mayStart(site, origin)) wrong.add(site.id + " may not start at the origin");
            for (ChunkPos c : List.of(nextRegion, new ChunkPos(0, -Site.ORIGIN_REGION), new ChunkPos(5, 5), new ChunkPos(80, 0))) {
                if (UniqueSites.mayStart(site, c)) wrong.add(site.id + " may start at " + c);
            }
        }
        ChunkPos palace = UniqueSites.PALACE_START;
        if (palace.x() != 32 || palace.z() != 36) wrong.add("palace start chunk is " + palace + ", not (32, 36)");
        if (palace.x() % 4 != 0 || palace.z() % 4 != 0) wrong.add("palace start chunk is off the set's 4-chunk grid");
        if (!UniqueSites.mayStart(Site.ROYAL_PALACE, palace)) wrong.add("the palace may not start at " + palace);
        int region = Site.PALACE_GRID >> 4;
        for (ChunkPos c : List.of(new ChunkPos(palace.x() + region, palace.z()), new ChunkPos(palace.x(), palace.z() - region),
                new ChunkPos(palace.x() - region, palace.z() + region), origin)) {
            if (UniqueSites.mayStart(Site.ROYAL_PALACE, c)) wrong.add("the palace may start at " + c);
        }
        if (!UniqueSites.mayStart(Site.SENKAIMON_SHRINE, new ChunkPos(123, -45)) || !UniqueSites.mayStart(Site.SHIBA_HOUSE, nextRegion)) {
            wrong.add("a repeating site is held to one chunk");
        }
        if (!wrong.isEmpty()) throw helper.assertionException(Component.literal(String.join("; ", wrong)));
        helper.succeed();
    }

    private static void talismanDimension(GameTestHelper helper) {
        List<String> wrong = new ArrayList<>();
        for (SiteTalismanItem.Target t : SiteTalismanItem.Target.values()) {
            var home = t.dimension();
            var away = home == ModKeys.SOUL_SOCIETY ? ModKeys.HUECO_MUNDO : ModKeys.SOUL_SOCIETY;
            if (SiteTalismanItem.refusal(t, home) != null) wrong.add(t + " refuses its own dimension " + home.identifier());
            for (var other : List.of(Level.OVERWORLD, Level.NETHER, away)) {
                Component no = SiteTalismanItem.refusal(t, other);
                String dim = home == ModKeys.SOUL_SOCIETY ? "soul_society" : "hueco_mundo";
                if (no == null) wrong.add(t + " works in " + other.identifier());
                else if (!(no.getContents() instanceof TranslatableContents tc) || !tc.getKey().equals("message.bleachmod.talisman.elsewhere")
                        || tc.getArgs().length != 1 || !(tc.getArgs()[0] instanceof Component arg)
                        || !(arg.getContents() instanceof TranslatableContents d) || !d.getKey().endsWith(dim)) {
                    wrong.add(t + " refusal in " + other.identifier() + " does not name " + dim);
                }
            }
        }
        if (SiteTalismanItem.Target.SEIREITEI.dimension() != ModKeys.SOUL_SOCIETY || SiteTalismanItem.Target.ROYAL_PALACE.dimension() != ModKeys.SOUL_SOCIETY
                || SiteTalismanItem.Target.LAS_NOCHES.dimension() != ModKeys.HUECO_MUNDO) {
            wrong.add("a talisman belongs to the wrong dimension");
        }
        if (!Talismans.SEIREITEI.isBound() || !Talismans.ROYAL_PALACE.isBound() || !Talismans.LAS_NOCHES.isBound()) wrong.add("a talisman item is not registered");
        if (!wrong.isEmpty()) throw helper.assertionException(Component.literal(String.join("; ", wrong)));
        helper.succeed();
    }
}
