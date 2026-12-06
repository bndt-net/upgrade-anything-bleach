package com.bleachmod.world;

import static com.bleachmod.world.WorldBlocks.block;

import com.bleachmod.BleachMod;

import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.random.WeightedList;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.block.sounds.AmbientLeavesBlockSoundPlayer;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders;
import net.minecraft.world.phys.shapes.Shapes;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The second Soul Society set (added 2026-12-05): paving, foundations and lacquered wood that break up the brick walls,
 * the palace's marble and gold, three trees (Japanese cedar, momiji maple, ginkgo), five furnishings and the Soul King's
 * Crystal. Blockstates, models, loot, recipes, tags, data maps, tree features and lang are written by
 * {@code tools/world_set2_data.py}; textures by the Artist lane, the crystal's GeckoLib model by the Modeler lane.
 *
 * <p>Tree shapes live in the feature JSON ({@code worldgen/feature/cedar.json}, {@code maple.json}, {@code ginkgo.json}).
 * The ginkgo has no wood of its own: it grows on a maple log trunk.</p>
 */
public final class SoulSocietyBlocks {
    // ---- tunable numbers ----
    /** Light of the incense burner's ember. */
    public static final int INCENSE_LIGHT = 6;
    /** Light of the Soul King's Crystal. */
    public static final int CRYSTAL_LIGHT = 12;
    /** Shishi-odoshi: ticks between two clacks (a uniform pick in this range), and how near a player must be. */
    public static final int CLACK_MIN_TICKS = 300;
    public static final int CLACK_MAX_TICKS = 500;
    public static final double CLACK_PLAYER_RANGE = 24.0;
    /** Taiko drum: a deep basedrum note (pitch 0.5 = one octave down). */
    public static final float TAIKO_PITCH = 0.5f;
    public static final float TAIKO_VOLUME = 2.5f;

    // ---- trees ----
    public static final ResourceKey<Feature> CEDAR_TREE = ResourceKey.create(Registries.FEATURE, BleachMod.id("cedar"));
    public static final ResourceKey<Feature> MAPLE_TREE = ResourceKey.create(Registries.FEATURE, BleachMod.id("maple"));
    public static final ResourceKey<Feature> GINKGO_TREE = ResourceKey.create(Registries.FEATURE, BleachMod.id("ginkgo"));
    public static final TreeGrower CEDAR_GROWER = grower("bleachmod_cedar", CEDAR_TREE);
    public static final TreeGrower MAPLE_GROWER = grower("bleachmod_maple", MAPLE_TREE);
    public static final TreeGrower GINKGO_GROWER = grower("bleachmod_ginkgo", GINKGO_TREE);

    // ---- stone and plaster ----
    /** Irregular grey flagstone paving. */
    public static final DeferredBlock<Block> ISHIDATAMI = block("ishidatami", Block::new, p -> stone(p, MapColor.STONE, 1.5f, 6f));
    public static final DeferredBlock<SlabBlock> ISHIDATAMI_SLAB = block("ishidatami_slab", SlabBlock::new,
            p -> stone(p, MapColor.STONE, 1.5f, 6f));
    public static final DeferredBlock<StairBlock> ISHIDATAMI_STAIRS = block("ishidatami_stairs",
            p -> new StairBlock(ISHIDATAMI.get().defaultBlockState(), p), p -> stone(p, MapColor.STONE, 1.5f, 6f));
    /** Rounded river cobbles in mortar, for foundations. */
    public static final DeferredBlock<Block> RIVER_STONE = block("river_stone", Block::new, p -> stone(p, MapColor.STONE, 2f, 6f));
    public static final DeferredBlock<WallBlock> RIVER_STONE_WALL = block("river_stone_wall", WallBlock::new,
            p -> stone(p, MapColor.STONE, 2f, 6f).forceSolidOn());
    /** Cracked, stained white plaster with the lath showing (Rukongai, ruins). */
    public static final DeferredBlock<Block> WEATHERED_PLASTER = block("weathered_plaster", Block::new,
            p -> stone(p, MapColor.TERRACOTTA_WHITE, 1.2f, 3f).sound(SoundType.PACKED_MUD));
    /** White palace marble with faint gold veins. */
    public static final DeferredBlock<Block> SOUL_KING_MARBLE = block("soul_king_marble", Block::new,
            p -> stone(p, MapColor.QUARTZ, 2f, 6f).sound(SoundType.CALCITE));
    /** A gold-leafed beam for palace trim. */
    public static final DeferredBlock<Block> GOLD_LEAF_TRIM = block("gold_leaf_trim", Block::new,
            p -> stone(p, MapColor.GOLD, 2f, 6f).sound(SoundType.METAL));

    // ---- lacquered wood ----
    /** Shu-red lacquered boards. */
    public static final DeferredBlock<Block> VERMILION_PLANKS = block("vermilion_planks", Block::new,
            p -> wood(p, MapColor.COLOR_RED), SoulSocietyBlocks::woodFuel);
    /** A round red lacquered post with a black foot band. */
    public static final DeferredBlock<RotatedPillarBlock> VERMILION_PILLAR = block("vermilion_pillar", RotatedPillarBlock::new,
            p -> wood(p, MapColor.COLOR_RED), SoulSocietyBlocks::woodFuel);
    /** Glossy black lacquer boards (noble houses, palace rooms). */
    public static final DeferredBlock<Block> BLACK_LACQUER_PLANKS = block("black_lacquer_planks", Block::new,
            p -> wood(p, MapColor.COLOR_BLACK), SoulSocietyBlocks::woodFuel);

    // ---- trees ----
    /** Sugi: a tall, narrow, conical Japanese cedar. */
    public static final DeferredBlock<RotatedPillarBlock> CEDAR_LOG = log("cedar_log", MapColor.TERRACOTTA_ORANGE, MapColor.TERRACOTTA_BROWN);
    public static final DeferredBlock<Block> CEDAR_PLANKS = block("cedar_planks", Block::new,
            p -> wood(p, MapColor.TERRACOTTA_ORANGE), SoulSocietyBlocks::woodFuel);
    public static final DeferredBlock<LeavesBlock> CEDAR_LEAVES = leaves("cedar_leaves", MapColor.COLOR_GREEN);
    public static final DeferredBlock<SaplingBlock> CEDAR_SAPLING = sapling("cedar_sapling", CEDAR_GROWER);
    /** Momiji: a small, wide maple with a layered umbrella crown. Its slim grey-brown log is also the ginkgo's trunk. */
    public static final DeferredBlock<RotatedPillarBlock> MAPLE_LOG = log("maple_log", MapColor.TERRACOTTA_BROWN, MapColor.TERRACOTTA_GRAY);
    public static final DeferredBlock<LeavesBlock> MAPLE_LEAVES = leaves("maple_leaves", MapColor.COLOR_RED);
    public static final DeferredBlock<SaplingBlock> MAPLE_SAPLING = sapling("maple_sapling", MAPLE_GROWER);
    /** A ginkgo with an upright oval crown of golden leaves. */
    public static final DeferredBlock<LeavesBlock> GINKGO_LEAVES = leaves("ginkgo_leaves", MapColor.COLOR_YELLOW);
    public static final DeferredBlock<SaplingBlock> GINKGO_SAPLING = sapling("ginkgo_sapling", GINKGO_GROWER);

    // ---- furnishings (model shapes in tools/world_set2_data.py; each voxel shape matches its model) ----
    /** A barrel drum on a low stand; use it with an empty hand to strike it. */
    public static final DeferredBlock<TaikoDrumBlock> TAIKO_DRUM = block("taiko_drum", TaikoDrumBlock::new,
            p -> wood(p, MapColor.COLOR_RED).noOcclusion(), SoulSocietyBlocks::woodFuel);
    /** A small bronze koro with a lid; a thin thread of smoke rises from it. */
    public static final DeferredBlock<IncenseBurnerBlock> INCENSE_BURNER = block("incense_burner", IncenseBurnerBlock::new,
            p -> p.mapColor(MapColor.TERRACOTTA_ORANGE).requiresCorrectToolForDrops().strength(1.5f, 6f).sound(SoundType.COPPER)
                    .noOcclusion().lightLevel(state -> INCENSE_LIGHT).pushReaction(PushReaction.POPPED));
    /** A low lacquered stand with three swords lying across it. */
    public static final DeferredBlock<FacingDecorBlock> SWORD_RACK = block("sword_rack",
            p -> new FacingDecorBlock(Shapes.or(Block.box(1, 0, 4, 15, 2, 11), Block.box(1, 2, 4, 15, 14, 9)), false, p),
            p -> wood(p, MapColor.COLOR_BLACK).noOcclusion(), SoulSocietyBlocks::woodFuel);
    /** A bamboo deer-scarer over a stone basin; now and then it clacks. */
    public static final DeferredBlock<ShishiOdoshiBlock> SHISHI_ODOSHI = block("shishi_odoshi", ShishiOdoshiBlock::new,
            p -> p.mapColor(MapColor.SAND).instrument(NoteBlockInstrument.BASS).strength(1f).sound(SoundType.BAMBOO_WOOD).noOcclusion()
                    .randomTicks().pushReaction(PushReaction.POPPED));
    /** A gold-painted folding screen, its panels standing in a zig-zag. */
    public static final DeferredBlock<FacingDecorBlock> BYOBU_SCREEN = block("byobu_screen",
            p -> new FacingDecorBlock(Block.box(0, 0, 6, 16, 16, 10), false, p),
            p -> p.mapColor(MapColor.GOLD).instrument(NoteBlockInstrument.BASS).strength(0.5f).sound(SoundType.BAMBOO_WOOD).noOcclusion()
                    .ignitedByLava().pushReaction(PushReaction.POPPED),
            SoulSocietyBlocks::woodFuel);

    // ---- the Soul King's Crystal (Royal Palace) ----
    static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, BleachMod.MODID);
    /** The Soul King sealed in crystal. Unbreakable, never crafted; drawn by its GeckoLib model. */
    public static final DeferredBlock<SoulKingCrystalBlock> SOUL_KING_CRYSTAL = block("soul_king_crystal", SoulKingCrystalBlock::new,
            p -> p.mapColor(MapColor.DIAMOND).strength(-1f, 3600000f).noLootTable().sound(SoundType.AMETHYST).noOcclusion()
                    .lightLevel(state -> CRYSTAL_LIGHT).pushReaction(PushReaction.IMMOVEABLE).isValidSpawn((state, level, pos, type) -> false),
            p -> p.rarity(Rarity.EPIC));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SoulKingCrystalBlockEntity>> SOUL_KING_CRYSTAL_ENTITY =
            BLOCK_ENTITIES.register("soul_king_crystal", () -> new BlockEntityType<>(SoulKingCrystalBlockEntity::new, SOUL_KING_CRYSTAL.get()));

    private static TreeGrower grower(String name, ResourceKey<Feature> tree) {
        return new TreeGrower(name, WeightedList.of(tree), WeightedList.of(), WeightedList.of(), tree);
    }

    private static DeferredBlock<RotatedPillarBlock> log(String name, MapColor top, MapColor side) {
        return block(name, RotatedPillarBlock::new,
                p -> p.mapColor(state -> state.getValue(RotatedPillarBlock.AXIS) == Direction.Axis.Y ? top : side)
                        .instrument(NoteBlockInstrument.BASS).strength(2f).sound(SoundType.WOOD).ignitedByLava(),
                SoulSocietyBlocks::woodFuel);
    }

    /** Leaves as the black pine's: coloured in the texture, so no tint. */
    private static DeferredBlock<LeavesBlock> leaves(String name, MapColor color) {
        return block(name, p -> new LeavesBlock(AmbientLeavesBlockSoundPlayer.noAmbientSound(), p),
                p -> p.mapColor(color).strength(0.2f).randomTicks().sound(SoundType.GRASS).noOcclusion()
                        .isValidSpawn(Blocks::ocelotOrParrot).isSuffocating((state, level, pos) -> false)
                        .ignitedByLava().pushReaction(PushReaction.POPPED)
                        .isRedstoneConductor((state, level, pos) -> false),
                p -> p.compostable(ContextIntProviders.COMPOSTABLE_LOW));
    }

    private static DeferredBlock<SaplingBlock> sapling(String name, TreeGrower grower) {
        return block(name, p -> new SaplingBlock(grower, p),
                p -> p.mapColor(MapColor.PLANT).noCollision().randomTicks().instabreak().sound(SoundType.GRASS).pushReaction(PushReaction.POPPED),
                p -> p.compostable(ContextIntProviders.COMPOSTABLE_LOW).cookingFuel(ContextIntProviders.COOKING_TIME_DRY_PLANTS));
    }

    private static BlockBehaviour.Properties stone(BlockBehaviour.Properties p, MapColor color, float hardness, float blast) {
        return p.mapColor(color).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(hardness, blast);
    }

    private static BlockBehaviour.Properties wood(BlockBehaviour.Properties p, MapColor color) {
        return p.mapColor(color).instrument(NoteBlockInstrument.BASS).strength(2f, 3f).sound(SoundType.WOOD).ignitedByLava();
    }

    private static Item.Properties woodFuel(Item.Properties p) {
        return p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_BLOCKS);
    }

    static void init() {
    }

    private SoulSocietyBlocks() {
    }
}
