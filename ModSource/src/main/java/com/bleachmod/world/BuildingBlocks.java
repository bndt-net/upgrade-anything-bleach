package com.bleachmod.world;

import static com.bleachmod.world.WorldBlocks.BLOCKS;
import static com.bleachmod.world.WorldBlocks.ITEMS;
import static com.bleachmod.world.WorldBlocks.block;

import java.util.function.UnaryOperator;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.random.WeightedList;
import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.block.sounds.AmbientLeavesBlockSoundPlayer;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The Soul Society building set (Design/Expansion.md 19). Sakura is vanilla cherry: nothing is added for it.
 *
 * <p>Black pine is a full wood set. Its doors and trapdoors use the block set type {@link #BLACK_PINE_SET} (wooden sounds,
 * opened by hand). No wood type is registered: in 26.3 a {@code WoodType} only feeds signs, hanging signs and boats,
 * none of which this set has, and the fence gate takes its sounds directly. Stripping is the NeoForge
 * {@code transformables} data map, flammability the {@code flammable} data map, fuel and compost item properties
 * (all written by {@code tools/world_data.py}).</p>
 */
public final class BuildingBlocks {
    public static final BlockSetType BLACK_PINE_SET = BlockSetType.register(new BlockSetType("bleachmod_black_pine"));
    /** The black pine tree, {@code data/bleachmod/worldgen/feature/black_pine.json}. */
    public static final ResourceKey<Feature> BLACK_PINE_TREE = ResourceKey.create(Registries.FEATURE, BleachMod.id("black_pine"));
    public static final TreeGrower BLACK_PINE_GROWER = new TreeGrower("bleachmod_black_pine", WeightedList.of(BLACK_PINE_TREE),
            WeightedList.of(), WeightedList.of(), BLACK_PINE_TREE);

    // ---- Black pine wood set ----
    public static final DeferredBlock<RotatedPillarBlock> PINE_LOG = log("pine_log", MapColor.COLOR_BROWN, MapColor.TERRACOTTA_BLACK);
    public static final DeferredBlock<RotatedPillarBlock> STRIPPED_PINE_LOG = log("stripped_pine_log", MapColor.COLOR_BROWN, MapColor.COLOR_BROWN);
    public static final DeferredBlock<RotatedPillarBlock> PINE_WOOD = log("pine_wood", MapColor.TERRACOTTA_BLACK, MapColor.TERRACOTTA_BLACK);
    public static final DeferredBlock<RotatedPillarBlock> STRIPPED_PINE_WOOD = log("stripped_pine_wood", MapColor.COLOR_BROWN, MapColor.COLOR_BROWN);
    public static final DeferredBlock<Block> PINE_PLANKS = block("pine_planks", Block::new, BuildingBlocks::pineWood, BuildingBlocks::woodFuel);
    public static final DeferredBlock<StairBlock> PINE_STAIRS = block("pine_stairs",
            p -> new StairBlock(PINE_PLANKS.get().defaultBlockState(), p), BuildingBlocks::pineWood, BuildingBlocks::woodFuel);
    public static final DeferredBlock<SlabBlock> PINE_SLAB = block("pine_slab", SlabBlock::new, BuildingBlocks::pineWood,
            p -> p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_SLABS));
    public static final DeferredBlock<FenceBlock> PINE_FENCE = block("pine_fence", FenceBlock::new, BuildingBlocks::pineWood,
            BuildingBlocks::woodFuel);
    public static final DeferredBlock<FenceGateBlock> PINE_FENCE_GATE = block("pine_fence_gate",
            p -> new FenceGateBlock(p, SoundEvents.FENCE_GATE_OPEN, SoundEvents.FENCE_GATE_CLOSE), p -> pineWood(p).forceSolidOn(),
            BuildingBlocks::woodFuel);
    public static final DeferredBlock<DoorBlock> PINE_DOOR = door("pine_door",
            p -> p.mapColor(MapColor.COLOR_BROWN).instrument(NoteBlockInstrument.BASS).strength(3f).noOcclusion().ignitedByLava()
                    .pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<TrapDoorBlock> PINE_TRAPDOOR = block("pine_trapdoor", p -> new TrapDoorBlock(BLACK_PINE_SET, p),
            p -> p.mapColor(MapColor.COLOR_BROWN).instrument(NoteBlockInstrument.BASS).strength(3f).noOcclusion()
                    .isValidSpawn((state, level, pos, type) -> false).ignitedByLava(),
            BuildingBlocks::woodFuel);
    public static final DeferredBlock<SaplingBlock> PINE_SAPLING = block("pine_sapling", p -> new SaplingBlock(BLACK_PINE_GROWER, p),
            p -> p.mapColor(MapColor.PLANT).noCollision().randomTicks().instabreak().sound(SoundType.GRASS).pushReaction(PushReaction.POPPED),
            p -> p.compostable(ContextIntProviders.COMPOSTABLE_LOW).cookingFuel(ContextIntProviders.COOKING_TIME_DRY_PLANTS));
    public static final DeferredBlock<LeavesBlock> PINE_LEAVES = block("pine_leaves",
            p -> new LeavesBlock(AmbientLeavesBlockSoundPlayer.noAmbientSound(), p),
            p -> p.mapColor(MapColor.PLANT).strength(0.2f).randomTicks().sound(SoundType.GRASS).noOcclusion()
                    .isValidSpawn(Blocks::ocelotOrParrot).isSuffocating((state, level, pos) -> false)
                    .ignitedByLava().pushReaction(PushReaction.POPPED)
                    .isRedstoneConductor((state, level, pos) -> false),
            p -> p.compostable(ContextIntProviders.COMPOSTABLE_LOW));

    // ---- Persimmon wood ----
    // The tree's trunk and limbs (the leaves, sapling and fruit are the goods package's). Pale wood with a black heart.
    // Models, loot, recipe, tags, stripping and flammability: tools/persimmon_data.py.
    public static final DeferredBlock<RotatedPillarBlock> PERSIMMON_LOG = log("persimmon_log", MapColor.SAND, MapColor.TERRACOTTA_GRAY);
    public static final DeferredBlock<RotatedPillarBlock> STRIPPED_PERSIMMON_LOG = log("stripped_persimmon_log", MapColor.SAND, MapColor.SAND);
    public static final DeferredBlock<Block> PERSIMMON_PLANKS = block("persimmon_planks", Block::new,
            p -> pineWood(p).mapColor(MapColor.SAND), BuildingBlocks::woodFuel);

    // ---- Soul Society furnishings ----
    /** Paper wall on a wooden lattice; joins like a glass pane and lets light through. */
    public static final DeferredBlock<IronBarsBlock> SHOJI_SCREEN = block("shoji_screen", IronBarsBlock::new,
            p -> p.mapColor(MapColor.WOOL).instrument(NoteBlockInstrument.BASS).strength(0.5f).sound(SoundType.BAMBOO_WOOD).noOcclusion()
                    .ignitedByLava());
    /** Painted paper sliding door (opens like a door; the Senkaimon's Shoji Door stays a separate block). */
    public static final DeferredBlock<DoorBlock> FUSUMA_DOOR = door("fusuma_door",
            p -> p.mapColor(MapColor.WOOL).instrument(NoteBlockInstrument.BASS).strength(2f).sound(SoundType.BAMBOO_WOOD).noOcclusion()
                    .ignitedByLava().pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<Block> BLUE_KAWARA_TILES = block("blue_kawara_tiles", Block::new,
            p -> tiles(p, MapColor.COLOR_GRAY));
    public static final DeferredBlock<StairBlock> BLUE_KAWARA_TILE_STAIRS = block("blue_kawara_tile_stairs",
            p -> new StairBlock(BLUE_KAWARA_TILES.get().defaultBlockState(), p), p -> tiles(p, MapColor.COLOR_GRAY));
    public static final DeferredBlock<SlabBlock> BLUE_KAWARA_TILE_SLAB = block("blue_kawara_tile_slab", SlabBlock::new,
            p -> tiles(p, MapColor.COLOR_GRAY));
    public static final DeferredBlock<Block> ORANGE_KAWARA_TILES = block("orange_kawara_tiles", Block::new,
            p -> tiles(p, MapColor.COLOR_ORANGE));
    public static final DeferredBlock<StairBlock> ORANGE_KAWARA_TILE_STAIRS = block("orange_kawara_tile_stairs",
            p -> new StairBlock(ORANGE_KAWARA_TILES.get().defaultBlockState(), p), p -> tiles(p, MapColor.COLOR_ORANGE));
    public static final DeferredBlock<SlabBlock> ORANGE_KAWARA_TILE_SLAB = block("orange_kawara_tile_slab", SlabBlock::new,
            p -> tiles(p, MapColor.COLOR_ORANGE));
    /** Polished veranda boards. */
    public static final DeferredBlock<Block> ENGAWA_PLANKS = block("engawa_planks", Block::new, BuildingBlocks::pineWood,
            BuildingBlocks::woodFuel);
    /** A stone toro lantern: base, post, fire box, roof, finial. Light 15. */
    public static final DeferredBlock<DecorBlock> STONE_LANTERN = block("stone_lantern",
            p -> new DecorBlock(Shapes.or(Block.column(12.0, 0.0, 2.0), Block.column(4.0, 2.0, 7.0), Block.column(10.0, 7.0, 12.0),
                    Block.column(14.0, 12.0, 14.0), Block.column(4.0, 14.0, 16.0)), p),
            p -> p.mapColor(MapColor.STONE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(1.5f, 6f)
                    .sound(SoundType.STONE).noOcclusion().lightLevel(state -> 15).pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<BonsaiBlock> BONSAI = block("bonsai", BonsaiBlock::new,
            p -> p.mapColor(MapColor.TERRACOTTA_BROWN).strength(0.5f).sound(SoundType.DECORATED_POT).noOcclusion()
                    .pushReaction(PushReaction.POPPED));
    /** A stone basin that looks filled with water and koi. Decorative: it holds no real water. */
    public static final DeferredBlock<DecorBlock> KOI_POND_BASIN = block("koi_pond_basin",
            p -> new DecorBlock(Shapes.join(Block.column(16.0, 0.0, 8.0), Block.column(12.0, 2.0, 8.0), BooleanOp.ONLY_FIRST), p),
            p -> p.mapColor(MapColor.STONE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(1.5f, 6f)
                    .sound(SoundType.STONE).noOcclusion());
    /** A low chabudai tea table. */
    public static final DeferredBlock<DecorBlock> TEA_TABLE = block("tea_table",
            p -> new DecorBlock(Shapes.or(Block.column(14.0, 6.0, 8.0), Block.box(2, 0, 2, 4, 6, 4), Block.box(12, 0, 2, 14, 6, 4),
                    Block.box(2, 0, 12, 4, 6, 14), Block.box(12, 0, 12, 14, 6, 14)), p),
            p -> pineWood(p).noOcclusion(), BuildingBlocks::woodFuel);
    /** A floor cushion; use it with an empty hand to sit ({@link SeatEntity}). */
    public static final DeferredBlock<ZabutonBlock> ZABUTON = block("zabuton", ZabutonBlock::new,
            p -> p.mapColor(MapColor.COLOR_PURPLE).strength(0.2f).sound(SoundType.WOOL).ignitedByLava().noOcclusion(),
            p -> p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOL_CARPETS));

    // ---- Seat (the zabuton's invisible rider anchor) ----
    static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(BleachMod.MODID);
    /** No renderer of its own: the client registers a {@code NoopRenderer} for it. Never saved to the chunk. */
    public static final DeferredHolder<EntityType<?>, EntityType<SeatEntity>> SEAT = ENTITIES.registerEntityType("seat",
            SeatEntity::new, MobCategory.MISC, b -> b.sized(0.4f, 0.2f).passengerAttachments(0f).noSummon().clientTrackingRange(8));

    private static DeferredBlock<RotatedPillarBlock> log(String name, MapColor top, MapColor side) {
        return block(name, RotatedPillarBlock::new,
                p -> p.mapColor(state -> state.getValue(RotatedPillarBlock.AXIS) == Direction.Axis.Y ? top : side)
                        .instrument(NoteBlockInstrument.BASS).strength(2f).sound(SoundType.WOOD).ignitedByLava(),
                BuildingBlocks::woodFuel);
    }

    /** A door with a two-block-high item, using the black pine block set's sounds. */
    private static DeferredBlock<DoorBlock> door(String name, UnaryOperator<BlockBehaviour.Properties> properties) {
        DeferredBlock<DoorBlock> door = BLOCKS.registerBlock(name, p -> new DoorBlock(BLACK_PINE_SET, p), properties);
        ModTab.add(ITEMS.registerItem(name, p -> new DoubleHighBlockItem(door.get(), p),
                p -> p.useBlockDescriptionPrefix().cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_ITEMS_LARGE)));
        return door;
    }

    private static BlockBehaviour.Properties pineWood(BlockBehaviour.Properties p) {
        return p.mapColor(MapColor.COLOR_BROWN).instrument(NoteBlockInstrument.BASS).strength(2f, 3f).sound(SoundType.WOOD).ignitedByLava();
    }

    private static net.minecraft.world.item.Item.Properties woodFuel(net.minecraft.world.item.Item.Properties p) {
        return p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_BLOCKS);
    }

    private static BlockBehaviour.Properties tiles(BlockBehaviour.Properties p, MapColor color) {
        return p.mapColor(color).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(2f, 6f).sound(SoundType.DECORATED_POT);
    }

    static void init() {
    }

    private BuildingBlocks() {
    }
}
