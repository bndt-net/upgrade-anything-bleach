package com.bleachmod.world;

import static com.bleachmod.world.WorldBlocks.block;

import java.util.function.Supplier;
import java.util.function.UnaryOperator;

import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders;
import net.minecraft.world.phys.shapes.Shapes;
import net.neoforged.neoforge.registries.DeferredBlock;

/**
 * Building materials and decoration for every place the mod has: Seireitei, Rukongai, Hueco Mundo and Las Noches, the
 * Human World shops and the Quincy ruins. All of it is craftable (recipes, models, loot, tags and lang are written by
 * {@code tools/decor_data.py}; textures by {@code tools/textures/decor.py} and {@code decor_banners.py}).
 *
 * <p>A material's cut shapes are registered by {@link #cuts}: {@code <stem>_stairs}, {@code <stem>_slab} and, for
 * stone, {@code <stem>_wall}. The stem drops a plural "s" ({@code seireitei_bricks} gives {@code seireitei_brick_stairs})
 * as vanilla does. Hardness and blast resistance follow the block each family is cut from.</p>
 */
public final class DecorationBlocks {
    // ---- Seireitei ----
    public static final DeferredBlock<Block> SEIREITEI_BRICKS = block("seireitei_bricks", Block::new, p -> stone(p, MapColor.SNOW, 2f, 6f));
    public static final DeferredBlock<RotatedPillarBlock> SEIREITEI_PILLAR = block("seireitei_pillar", RotatedPillarBlock::new,
            p -> stone(p, MapColor.SNOW, 2f, 6f));
    public static final DeferredBlock<Block> CHISELED_SEIREITEI_WALL = block("chiseled_seireitei_wall", Block::new,
            p -> stone(p, MapColor.SNOW, 2f, 6f));
    /** White plaster in a dark pine frame. */
    public static final DeferredBlock<Block> TIMBERED_PLASTER = block("timbered_plaster", Block::new,
            p -> stone(p, MapColor.SNOW, 1.5f, 4f).sound(SoundType.PACKED_MUD));
    /** Storehouse wall: dark tiles on the diagonal under raised plaster joints. */
    public static final DeferredBlock<Block> NAMAKO_WALL = block("namako_wall", Block::new,
            p -> stone(p, MapColor.COLOR_GRAY, 2f, 6f).sound(SoundType.DEEPSLATE_TILES));

    // ---- Rukongai ----
    public static final DeferredBlock<Block> THATCH = block("thatch", Block::new, DecorationBlocks::straw,
            p -> p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOL));
    public static final DeferredBlock<Block> EARTHEN_PLASTER = block("earthen_plaster", Block::new,
            p -> stone(p, MapColor.TERRACOTTA_YELLOW, 1.2f, 3f).sound(SoundType.PACKED_MUD));
    public static final DeferredBlock<RotatedPillarBlock> RICE_BALE = block("rice_bale", RotatedPillarBlock::new, DecorationBlocks::straw,
            p -> p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOL));
    public static final DeferredBlock<CarpetBlock> STRAW_MAT = block("straw_mat", CarpetBlock::new,
            p -> p.mapColor(MapColor.COLOR_YELLOW).strength(0.1f).sound(SoundType.MOSS_CARPET).ignitedByLava(),
            p -> p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOL_CARPETS));

    // ---- Las Noches and Hueco Mundo ----
    public static final DeferredBlock<Block> LAS_NOCHES_BRICKS = block("las_noches_bricks", Block::new, p -> stone(p, MapColor.SNOW, 3f, 9f));
    public static final DeferredBlock<RotatedPillarBlock> LAS_NOCHES_PILLAR = block("las_noches_pillar", RotatedPillarBlock::new,
            p -> stone(p, MapColor.SNOW, 3f, 9f));
    public static final DeferredBlock<Block> CHISELED_LAS_NOCHES_STONE = block("chiseled_las_noches_stone", Block::new,
            p -> stone(p, MapColor.SNOW, 3f, 9f));
    public static final DeferredBlock<Block> LAS_NOCHES_TILES = block("las_noches_tiles", Block::new, p -> stone(p, MapColor.SNOW, 3f, 9f));
    public static final DeferredBlock<Block> SMOOTH_HUECO_SANDSTONE = block("smooth_hueco_sandstone", Block::new,
            p -> stone(p, MapColor.SNOW, 2f, 6f));
    public static final DeferredBlock<Block> CUT_HUECO_SANDSTONE = block("cut_hueco_sandstone", Block::new,
            p -> stone(p, MapColor.SNOW, 0.8f, 0.8f));
    public static final DeferredBlock<Block> CHISELED_HUECO_SANDSTONE = block("chiseled_hueco_sandstone", Block::new,
            p -> stone(p, MapColor.SNOW, 0.8f, 0.8f));
    public static final DeferredBlock<Block> POLISHED_HUECO_ROCK = block("polished_hueco_rock", Block::new,
            p -> stone(p, MapColor.TERRACOTTA_WHITE, 1.5f, 6f).sound(SoundType.POLISHED_DEEPSLATE));
    public static final DeferredBlock<Block> HUECO_ROCK_BRICKS = block("hueco_rock_bricks", Block::new,
            p -> stone(p, MapColor.TERRACOTTA_WHITE, 1.5f, 6f).sound(SoundType.DEEPSLATE_BRICKS));
    public static final DeferredBlock<Block> BONE_BRICKS = block("bone_bricks", Block::new,
            p -> stone(p, MapColor.SAND, 2f, 6f).sound(SoundType.BONE_BLOCK));
    /** A heap of old bones with a skull on top. */
    public static final DeferredBlock<FacingDecorBlock> BONE_PILE = block("bone_pile",
            p -> new FacingDecorBlock(Shapes.or(Block.column(14.0, 0.0, 4.0), Block.column(6.0, 4.0, 9.0)), false, p),
            p -> p.mapColor(MapColor.SAND).strength(0.8f).sound(SoundType.BONE_BLOCK).noOcclusion().pushReaction(PushReaction.POPPED));

    // ---- Human World ----
    public static final DeferredBlock<Block> ASPHALT = block("asphalt", Block::new,
            p -> stone(p, MapColor.COLOR_BLACK, 1.8f, 6f).sound(SoundType.DEEPSLATE_TILES));
    /** Asphalt with a painted line; the line runs the way the player faces. */
    public static final DeferredBlock<FacingDecorBlock> LINED_ASPHALT = block("lined_asphalt", p -> new FacingDecorBlock(null, false, p),
            p -> stone(p, MapColor.COLOR_BLACK, 1.8f, 6f).sound(SoundType.DEEPSLATE_TILES));
    /** The sweet shop's shelves (the Urahara Shop's stock). */
    public static final DeferredBlock<FacingDecorBlock> DAGASHI_SHELF = block("dagashi_shelf", p -> new FacingDecorBlock(null, false, p),
            DecorationBlocks::wood, DecorationBlocks::woodFuel);
    /** A painted board over a shop front. */
    public static final DeferredBlock<FacingDecorBlock> SHOP_SIGNBOARD = block("shop_signboard",
            p -> new FacingDecorBlock(Block.box(0.0, 4.0, 15.0, 16.0, 12.0, 16.0), true, p),
            p -> wood(p).strength(1f).noOcclusion().noCollision().pushReaction(PushReaction.POPPED));
    /** A split cloth door curtain; walk through it. */
    public static final DeferredBlock<FacingDecorBlock> NOREN = block("noren",
            p -> new FacingDecorBlock(Block.box(0.0, 6.0, 7.0, 16.0, 16.0, 9.0), false, p),
            p -> p.mapColor(MapColor.COLOR_BLUE).strength(0.2f).sound(SoundType.WOOL).noOcclusion().noCollision().ignitedByLava()
                    .pushReaction(PushReaction.POPPED));

    // ---- Quincy ----
    public static final DeferredBlock<Block> QUINCY_STONE = block("quincy_stone", Block::new, p -> stone(p, MapColor.QUARTZ, 2f, 6f));
    public static final DeferredBlock<Block> QUINCY_BRICKS = block("quincy_bricks", Block::new, p -> stone(p, MapColor.QUARTZ, 2f, 6f));
    public static final DeferredBlock<RotatedPillarBlock> QUINCY_PILLAR = block("quincy_pillar", RotatedPillarBlock::new,
            p -> stone(p, MapColor.QUARTZ, 2f, 6f));
    public static final DeferredBlock<Block> QUINCY_CROSS_TILE = block("quincy_cross_tile", Block::new, p -> stone(p, MapColor.QUARTZ, 2f, 6f));

    // ---- Seireitei furnishings ----
    /** Wooden koshi lattice; joins like a glass pane. */
    public static final DeferredBlock<IronBarsBlock> PINE_LATTICE = block("pine_lattice", IronBarsBlock::new,
            p -> wood(p).strength(1f).noOcclusion());
    /** Split-bamboo sudare blind; joins like a glass pane. */
    public static final DeferredBlock<IronBarsBlock> BAMBOO_BLIND = block("bamboo_blind", IronBarsBlock::new,
            p -> p.mapColor(MapColor.SAND).instrument(NoteBlockInstrument.BASS).strength(0.5f).sound(SoundType.BAMBOO_WOOD).noOcclusion()
                    .ignitedByLava());
    public static final DeferredBlock<FacingDecorBlock> HANGING_SCROLL = block("hanging_scroll",
            p -> new FacingDecorBlock(Block.box(2.0, 0.0, 14.5, 14.0, 16.0, 16.0), true, p),
            p -> p.mapColor(MapColor.WOOL).strength(0.2f).sound(SoundType.WOOL).noOcclusion().noCollision().ignitedByLava()
                    .pushReaction(PushReaction.POPPED));
    /** A paper floor lamp. Light 14. */
    public static final DeferredBlock<DecorBlock> ANDON = block("andon",
            p -> new DecorBlock(Shapes.or(Block.column(10.0, 0.0, 14.0), Block.column(12.0, 14.0, 15.0)), p),
            p -> p.mapColor(MapColor.WOOL).strength(0.5f).sound(SoundType.BAMBOO_WOOD).noOcclusion().lightLevel(state -> 14)
                    .pushReaction(PushReaction.POPPED));
    /** A chest of drawers. Decorative: it stores nothing. */
    public static final DeferredBlock<FacingDecorBlock> TANSU = block("tansu", p -> new FacingDecorBlock(null, false, p),
            DecorationBlocks::wood, DecorationBlocks::woodFuel);
    public static final DeferredBlock<Block> SCROLL_SHELF = block("scroll_shelf", Block::new, DecorationBlocks::wood, DecorationBlocks::woodFuel);
    /** A straw-wrapped sake cask. */
    public static final DeferredBlock<DecorBlock> SAKE_BARREL = block("sake_barrel", p -> new DecorBlock(Block.column(14.0, 0.0, 16.0), p),
            p -> wood(p).noOcclusion(), DecorationBlocks::woodFuel);
    public static final DeferredBlock<DecorBlock> CLAY_JAR = block("clay_jar",
            p -> new DecorBlock(Shapes.or(Block.column(10.0, 0.0, 12.0), Block.column(8.0, 12.0, 16.0)), p),
            p -> p.mapColor(MapColor.TERRACOTTA_BROWN).strength(0.6f).sound(SoundType.DECORATED_POT).noOcclusion()
                    .pushReaction(PushReaction.POPPED));
    /** Flat garden stones to lay a path with. */
    public static final DeferredBlock<DecorBlock> STEPPING_STONES = block("stepping_stones", p -> new DecorBlock(Block.column(16.0, 0.0, 1.0), p),
            p -> p.mapColor(MapColor.STONE).instrument(NoteBlockInstrument.BASEDRUM).strength(1f, 6f).sound(SoundType.STONE).noOcclusion()
                    .pushReaction(PushReaction.POPPED));

    // ---- Banners (Upgrade Arsenal's flag style) ----
    public static final DeferredBlock<GoteiFlagBlock> GOTEI_BANNER = block("gotei_banner", GoteiFlagBlock::new, p -> cloth(p, MapColor.SNOW));
    public static final DeferredBlock<FlagBlock> QUINCY_BANNER = flag("quincy_banner", MapColor.SNOW);
    public static final DeferredBlock<FlagBlock> LAS_NOCHES_BANNER = flag("las_noches_banner", MapColor.SNOW);
    public static final DeferredBlock<FlagBlock> URAHARA_SHOP_BANNER = flag("urahara_shop_banner", MapColor.COLOR_GREEN);
    public static final DeferredBlock<FlagBlock> SHIBA_BANNER = flag("shiba_banner", MapColor.COLOR_BLUE);
    public static final DeferredBlock<FlagBlock> SUBSTITUTE_BANNER = flag("substitute_banner", MapColor.COLOR_BLACK);
    public static final DeferredBlock<FlagBlock> HELL_BUTTERFLY_BANNER = flag("hell_butterfly_banner", MapColor.COLOR_RED);

    static {
        // Cut shapes. Hardness follows the block each one is cut from.
        cuts("seireitei_wall", WorldBlocks.SEIREITEI_WALL, p -> stone(p, MapColor.SNOW, 2f, 6f), "seireitei_low_wall");
        cuts("seireitei_brick", SEIREITEI_BRICKS, p -> stone(p, MapColor.SNOW, 2f, 6f), "seireitei_brick_wall");
        cuts("seireitei_floor", WorldBlocks.SEIREITEI_FLOOR, p -> stone(p, MapColor.STONE, 2f, 6f), null);
        cuts("seireitei_roof", WorldBlocks.SEIREITEI_ROOF, p -> stone(p, MapColor.COLOR_ORANGE, 1.5f, 6f), null);
        // Sekkiseki bricks belong to the Combat lane; the stairs only need some full block's state, so they borrow Sekkiseki's.
        cuts("sekkiseki_brick", WorldBlocks.SEKKISEKI, p -> stone(p, MapColor.QUARTZ, 5f, 1200f).sound(SoundType.DEEPSLATE_BRICKS),
                "sekkiseki_brick_wall");

        block("rukon_stairs", p -> new StairBlock(WorldBlocks.RUKON_PLANKS.get().defaultBlockState(), p), DecorationBlocks::wood,
                DecorationBlocks::woodFuel);
        block("rukon_slab", SlabBlock::new, DecorationBlocks::wood, p -> p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_SLABS));
        block("rukon_fence", FenceBlock::new, DecorationBlocks::wood, DecorationBlocks::woodFuel);
        cuts("thatch", THATCH, DecorationBlocks::straw, null);
        cuts("earthen_plaster", EARTHEN_PLASTER, p -> stone(p, MapColor.TERRACOTTA_YELLOW, 1.2f, 3f).sound(SoundType.PACKED_MUD),
                "earthen_plaster_wall");

        cuts("las_noches_stone", WorldBlocks.LAS_NOCHES_STONE, p -> stone(p, MapColor.SNOW, 3f, 9f), "las_noches_stone_wall");
        cuts("las_noches_brick", LAS_NOCHES_BRICKS, p -> stone(p, MapColor.SNOW, 3f, 9f), "las_noches_brick_wall");
        cuts("hueco_sandstone", WorldBlocks.HUECO_SANDSTONE, p -> stone(p, MapColor.SNOW, 0.8f, 0.8f), "hueco_sandstone_wall");
        cuts("smooth_hueco_sandstone", SMOOTH_HUECO_SANDSTONE, p -> stone(p, MapColor.SNOW, 2f, 6f), null);
        block("cut_hueco_sandstone_slab", SlabBlock::new, p -> stone(p, MapColor.SNOW, 2f, 6f));
        cuts("hueco_rock", WorldBlocks.HUECO_ROCK, p -> stone(p, MapColor.TERRACOTTA_WHITE, 1.5f, 6f), "hueco_rock_wall");
        cuts("polished_hueco_rock", POLISHED_HUECO_ROCK,
                p -> stone(p, MapColor.TERRACOTTA_WHITE, 1.5f, 6f).sound(SoundType.POLISHED_DEEPSLATE), null);
        cuts("hueco_rock_brick", HUECO_ROCK_BRICKS, p -> stone(p, MapColor.TERRACOTTA_WHITE, 1.5f, 6f).sound(SoundType.DEEPSLATE_BRICKS),
                "hueco_rock_brick_wall");
        cuts("bone_brick", BONE_BRICKS, p -> stone(p, MapColor.SAND, 2f, 6f).sound(SoundType.BONE_BLOCK), "bone_brick_wall");

        block("asphalt_slab", SlabBlock::new, p -> stone(p, MapColor.COLOR_BLACK, 1.8f, 6f).sound(SoundType.DEEPSLATE_TILES));
        cuts("quincy_stone", QUINCY_STONE, p -> stone(p, MapColor.QUARTZ, 2f, 6f), "quincy_stone_wall");
        cuts("quincy_brick", QUINCY_BRICKS, p -> stone(p, MapColor.QUARTZ, 2f, 6f), "quincy_brick_wall");
    }

    /** Registers {@code <stem>_stairs}, {@code <stem>_slab} and, when {@code wallName} is given, that wall. */
    private static void cuts(String stem, Supplier<? extends Block> base, UnaryOperator<BlockBehaviour.Properties> properties,
            String wallName) {
        block(stem + "_stairs", p -> new StairBlock(base.get().defaultBlockState(), p), properties);
        block(stem + "_slab", SlabBlock::new, properties);
        if (wallName != null) {
            block(wallName, WallBlock::new, p -> properties.apply(p).forceSolidOn());
        }
    }

    private static DeferredBlock<FlagBlock> flag(String name, MapColor color) {
        return block(name, FlagBlock::new, p -> cloth(p, color));
    }

    private static BlockBehaviour.Properties stone(BlockBehaviour.Properties p, MapColor color, float hardness, float blast) {
        return p.mapColor(color).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(hardness, blast);
    }

    private static BlockBehaviour.Properties wood(BlockBehaviour.Properties p) {
        return p.mapColor(MapColor.WOOD).instrument(NoteBlockInstrument.BASS).strength(2f, 3f).sound(SoundType.WOOD).ignitedByLava();
    }

    private static BlockBehaviour.Properties straw(BlockBehaviour.Properties p) {
        return p.mapColor(MapColor.COLOR_YELLOW).instrument(NoteBlockInstrument.BANJO).strength(0.5f).sound(SoundType.GRASS).ignitedByLava();
    }

    private static BlockBehaviour.Properties cloth(BlockBehaviour.Properties p, MapColor color) {
        return p.mapColor(color).strength(0.4f).sound(SoundType.WOOL).noOcclusion().noCollision().ignitedByLava()
                .pushReaction(PushReaction.POPPED);
    }

    private static Item.Properties woodFuel(Item.Properties p) {
        return p.cookingFuel(ContextIntProviders.COOKING_TIME_WOOD_BLOCKS);
    }

    static void init() {
    }

    private DecorationBlocks() {
    }
}
