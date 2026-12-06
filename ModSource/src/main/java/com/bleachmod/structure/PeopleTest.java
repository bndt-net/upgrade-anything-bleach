package com.bleachmod.structure;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.TestData;
import net.minecraft.gametest.framework.TestEnvironmentDefinition;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game test of the people placed in the sites on 2026-12-05 (Design/Structures.md "People in the sites"), test type
 * {@code bleachmod:site_people} ({@code data/bleachmod/test_instance/site_people/placed.json}). Each site is laid out with
 * {@link SitePiece#layout} into the offline preview's {@link StructurePreview.World} (no level is touched) for several
 * seeds; every one must place its person exactly once, at its spot, on something solid with room to stand, and the
 * person's entity type must be registered.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class PeopleTest extends GameTestInstance {
    public static final MapCodec<PeopleTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(PeopleTest::data)).apply(i, PeopleTest::new));

    /** Must match StructurePreview's CENTRE_Y: the World measures its ground and marks from it. */
    private static final int CENTRE_Y = 80;
    private static final long[] SEEDS = {1L, 20261205L, -7L, 424242L};

    private record Person(Site site, List<String> ids, int[] spot) {
    }

    private static final List<Person> PEOPLE = List.of(
            new Person(Site.VISORED_WAREHOUSE, Site.SHINJI, Site.SHINJI_SPOT),
            new Person(Site.XCUTION_HIDEOUT, Site.GINJO, Site.GINJO_SPOT),
            new Person(Site.QUINCY_RUINS, Site.QUINCY, Site.QUINCY_SPOT),
            new Person(Site.PROVING_PIT, Site.PIT_MASTER, Site.PIT_MASTER_SPOT),
            new Person(Site.SHIBA_HOUSE, Site.KUKAKU, Site.KUKAKU_SPOT),
            new Person(Site.ABANDONED_CLINIC, Site.DOCTOR, Site.DOCTOR_SPOT));

    private final String check;

    private PeopleTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<PeopleTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.literal("Bleach people in the sites");
    }

    @Override
    public Component describe() {
        return describeType().append(Component.literal(" " + check)).append(describeInfo());
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("site_people"), () -> CODEC);
    }

    @Override
    public void run(GameTestHelper helper) {
        if (!check.equals("placed")) throw helper.assertionException(Component.literal("Unknown site_people check: " + check));
        List<String> wrong = new ArrayList<>();
        for (Person p : PEOPLE) {
            String id = p.ids().getFirst();
            if (p.ids().size() != 1) wrong.add(p.site().id + " picks from " + p.ids());
            Identifier key = Identifier.tryParse(id);
            if (key == null || !BuiltInRegistries.ENTITY_TYPE.containsKey(key)) wrong.add(id + " is not a registered entity");
            for (long seed : SEEDS) check(p, id, seed, wrong);
        }
        if (!wrong.isEmpty()) throw helper.assertionException(Component.literal(String.join("; ", wrong)));
        helper.succeed();
    }

    private static void check(Person p, String id, long seed, List<String> wrong) {
        Site s = p.site();
        StructurePreview.World w = new StructurePreview.World(s, "flat");
        BlockPos centre = new BlockPos(0, CENTRE_Y, 0);
        for (int part = 0; part < s.parts().size(); part++) {
            Site.Part pt = s.parts().get(part);
            BoundingBox box = new BoundingBox(pt.x1(), CENTRE_Y + pt.y1(), pt.z1(), pt.x2(), CENTRE_Y + pt.y2(), pt.z2());
            SitePiece.layout(new Builder(w, box, centre, Rotation.NONE, seed), s, part);
        }
        int found = 0;
        for (String[] m : w.marks) {
            if (!m[0].equals("mob") || !m[1].equals(id)) continue;
            found++;
            int x = Integer.parseInt(m[2]), y = Integer.parseInt(m[3]), z = Integer.parseInt(m[4]);
            int[] at = p.spot();
            if (x != at[0] || y != at[1] || z != at[2]) wrong.add(s.id + " seed " + seed + ": " + id + " at " + x + " " + y + " " + z);
        }
        if (found != 1) {
            wrong.add(s.id + " seed " + seed + ": " + found + " " + id);
            return;
        }
        int[] at = p.spot();
        BlockPos feet = new BlockPos(at[0], CENTRE_Y + at[1], at[2]);
        if (shape(w.get(feet.below())).isEmpty()) wrong.add(s.id + " seed " + seed + ": nothing under " + id + " (" + w.get(feet.below()) + ")");
        VoxelShape low = shape(w.get(feet));
        if (!low.isEmpty() && low.max(Direction.Axis.Y) > 0.5) wrong.add(s.id + " seed " + seed + ": " + id + " stands in " + w.get(feet));
        // room for the whole body: every block the hitbox reaches above the feet block is clear
        float height = BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.parse(id)).getDimensions().height();
        for (int up = 1; up < Math.ceil(height + (low.isEmpty() ? 0 : low.max(Direction.Axis.Y))); up++) {
            if (!shape(w.get(feet.above(up))).isEmpty()) wrong.add(s.id + " seed " + seed + ": " + id + "'s head is in " + w.get(feet.above(up)));
        }
    }

    private static VoxelShape shape(BlockState state) {
        return state.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
    }
}
