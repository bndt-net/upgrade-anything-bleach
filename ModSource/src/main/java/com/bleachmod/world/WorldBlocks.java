package com.bleachmod.world;

import java.util.function.Function;
import java.util.function.UnaryOperator;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.minecraft.util.ColorRGBA;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.ColoredFallingBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Blocks and items of the World lane. Ids match Design/Dimensions.md. */
public final class WorldBlocks {
    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(BleachMod.MODID);
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);

    // Hueco Mundo
    public static final DeferredBlock<ColoredFallingBlock> HUECO_SAND = block("hueco_sand",
            p -> new ColoredFallingBlock(new ColorRGBA(0xE9E6DC), p),
            p -> p.mapColor(MapColor.SNOW).instrument(NoteBlockInstrument.SNARE).strength(0.5f).sound(SoundType.SAND));
    public static final DeferredBlock<Block> HUECO_SANDSTONE = block("hueco_sandstone", Block::new,
            p -> p.mapColor(MapColor.SNOW).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(0.8f));
    public static final DeferredBlock<Block> HUECO_ROCK = block("hueco_rock", Block::new,
            p -> p.mapColor(MapColor.TERRACOTTA_WHITE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops()
                    .strength(1.5f, 6f).sound(SoundType.STONE));
    /** Tappable for Quartz Sap with a glass bottle (see {@link QuartzLogBlock}). */
    public static final DeferredBlock<QuartzLogBlock> QUARTZ_TREE_LOG = block("quartz_tree_log", QuartzLogBlock::new,
            p -> p.mapColor(MapColor.QUARTZ).strength(2f).sound(SoundType.CALCITE));
    public static final DeferredBlock<QuartzBranchBlock> QUARTZ_TREE_BRANCH = block("quartz_tree_branch", QuartzBranchBlock::new,
            p -> p.mapColor(MapColor.QUARTZ).strength(0.3f).noCollision().noOcclusion().sound(SoundType.AMETHYST_CLUSTER)
                    .pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<Block> LAS_NOCHES_STONE = block("las_noches_stone", Block::new,
            p -> p.mapColor(MapColor.SNOW).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(3f, 9f));

    // Soul Society
    public static final DeferredBlock<Block> SEIREITEI_WALL = block("seireitei_wall", Block::new,
            p -> p.mapColor(MapColor.SNOW).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(2f, 6f));
    public static final DeferredBlock<Block> SEIREITEI_ROOF = block("seireitei_roof", Block::new,
            p -> p.mapColor(MapColor.COLOR_ORANGE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(1.5f, 6f));
    public static final DeferredBlock<Block> SEIREITEI_FLOOR = block("seireitei_floor", Block::new,
            p -> p.mapColor(MapColor.STONE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(2f, 6f));
    /** Spirit-blocking stone of the Seireitei walls: very blast resistant. */
    public static final DeferredBlock<Block> SEKKISEKI = block("sekkiseki", Block::new,
            p -> p.mapColor(MapColor.QUARTZ).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(5f, 1200f)
                    .sound(SoundType.DEEPSLATE_BRICKS));
    public static final DeferredBlock<Block> RUKON_PLANKS = block("rukon_planks", Block::new,
            p -> p.mapColor(MapColor.WOOD).instrument(NoteBlockInstrument.BASS).strength(2f, 3f).sound(SoundType.WOOD).ignitedByLava());
    public static final DeferredBlock<Block> SOUL_GRASS = block("soul_grass", Block::new,
            p -> p.mapColor(MapColor.GRASS).strength(0.6f).sound(SoundType.GRASS));
    public static final DeferredBlock<Block> SOUL_DIRT = block("soul_dirt", Block::new,
            p -> p.mapColor(MapColor.DIRT).strength(0.5f).sound(SoundType.GRAVEL));

    // Senkaimon parts (Design/Dimensions.md, "Senkaimon"). senkaimon_frame is shown as "Senkaimon Pillar".
    // None of the three is a plain cube (post, roofed beam, stepped sill), so none hides the faces of its neighbours.
    public static final DeferredBlock<SenkaimonPillarBlock> SENKAIMON_FRAME = block("senkaimon_frame", SenkaimonPillarBlock::new,
            p -> p.mapColor(MapColor.COLOR_RED).instrument(NoteBlockInstrument.BASS).strength(3f, 6f).sound(SoundType.WOOD).noOcclusion());
    public static final DeferredBlock<SenkaimonLintelBlock> SENKAIMON_LINTEL = block("senkaimon_lintel", SenkaimonLintelBlock::new,
            p -> p.mapColor(MapColor.COLOR_RED).instrument(NoteBlockInstrument.BASS).strength(3f, 6f).sound(SoundType.WOOD).noOcclusion());
    public static final DeferredBlock<SenkaimonThresholdBlock> SENKAIMON_THRESHOLD = block("senkaimon_threshold", SenkaimonThresholdBlock::new,
            p -> p.mapColor(MapColor.STONE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(2f, 6f).noOcclusion());
    public static final DeferredBlock<ShojiDoorBlock> SHOJI_DOOR = block("shoji_door", ShojiDoorBlock::new,
            p -> p.mapColor(MapColor.WOOL).strength(1f).sound(SoundType.BAMBOO_WOOD).noOcclusion().ignitedByLava());
    public static final DeferredBlock<SpiritLanternBlock> SPIRIT_LANTERN = block("spirit_lantern", SpiritLanternBlock::new,
            p -> p.mapColor(MapColor.WOOL).strength(1f).sound(SoundType.BAMBOO_WOOD).noOcclusion()
                    .lightLevel(state -> WorldRules.SPIRIT_LANTERN_LIGHT).pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<Block> REISHI_CONVERTER = block("reishi_converter", Block::new,
            p -> p.mapColor(MapColor.METAL).requiresCorrectToolForDrops().strength(4f, 6f).sound(SoundType.METAL).lightLevel(state -> 5));

    /** Portal blocks have no item: they only exist inside a lit frame or an open rift. */
    public static final DeferredBlock<SenkaimonPortalBlock> SENKAIMON_PORTAL = BLOCKS.registerBlock("senkaimon_portal",
            SenkaimonPortalBlock::new,
            p -> p.noCollision().strength(-1f).sound(SoundType.BAMBOO_WOOD).lightLevel(SenkaimonPortalBlock::light).pushReaction(PushReaction.IMMOVEABLE).noLootTable());
    public static final DeferredBlock<GargantaPortalBlock> GARGANTA_PORTAL = BLOCKS.registerBlock("garganta_portal",
            GargantaPortalBlock::new,
            p -> p.noCollision().strength(-1f, 3600000f).sound(SoundType.GLASS).lightLevel(GargantaPortalBlock::light).randomTicks()
                    .pushReaction(PushReaction.IMMOVEABLE).noLootTable());

    // The Dangai (Design/Dimensions.md, "The Dangai"). Neither block has an item: they exist only in the tunnel.
    /** The Restrictive Current: unbreakable, unmovable, faintly glowing. Its slowness is applied by {@link Dangai}. */
    public static final DeferredBlock<Block> KORYU = BLOCKS.registerBlock("koryu", Block::new,
            p -> p.mapColor(MapColor.COLOR_PURPLE).strength(-1f, 3600000f).noLootTable().pushReaction(PushReaction.IMMOVEABLE)
                    .lightLevel(state -> WorldRules.KORYU_LIGHT).sound(SoundType.SCULK).isValidSpawn((state, level, pos, type) -> false));
    public static final DeferredBlock<DangaiExitBlock> DANGAI_EXIT = BLOCKS.registerBlock("dangai_exit", DangaiExitBlock::new,
            p -> p.mapColor(MapColor.SNOW).noCollision().strength(-1f, 3600000f).noLootTable().pushReaction(PushReaction.IMMOVEABLE)
                    .lightLevel(state -> WorldRules.DANGAI_EXIT_LIGHT).sound(SoundType.GLASS).noOcclusion());

    // Squad Zero (Design/Dimensions.md, "The Royal Palace and the Kakaku Cannon").
    /** The cannon mouth in the Shiba House cellar. Never craftable; very hard, drops itself. */
    public static final DeferredBlock<Block> KAKAKU_CANNON = block("kakaku_cannon", Block::new,
            p -> p.mapColor(MapColor.COLOR_GRAY).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(25f, 1200f)
                    .sound(SoundType.NETHERITE_BLOCK));
    public static final DeferredBlock<HealingSpringBlock> HEALING_SPRING = block("healing_spring", HealingSpringBlock::new,
            p -> p.mapColor(MapColor.WATER).strength(2f, 6f).requiresCorrectToolForDrops().sound(SoundType.CALCITE).noOcclusion()
                    .lightLevel(state -> WorldRules.SPRING_LIGHT));
    public static final DeferredBlock<ReforgingPoolBlock> REFORGING_POOL = block("reforging_pool", ReforgingPoolBlock::new,
            p -> p.mapColor(MapColor.STONE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(3f, 9f)
                    .sound(SoundType.DEEPSLATE_BRICKS).noOcclusion().lightLevel(state -> 7));
    /** The spirit core orb that fires the Kakaku Cannon. Craftable (recipe/reishukaku.json). */
    public static final DeferredItem<ReishukakuItem> REISHUKAKU = ModTab.add(
            ITEMS.registerItem("reishukaku", ReishukakuItem::new, p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));

    public static final DeferredItem<HellButterflyItem> HELL_BUTTERFLY = ModTab.add(
            ITEMS.registerItem("hell_butterfly", HellButterflyItem::new, p -> p.stacksTo(1).rarity(Rarity.RARE)));
    public static final DeferredItem<Item> SPIRIT_PAPER = ModTab.add(ITEMS.registerItem("spirit_paper", Item::new, p -> p));
    /** Never craftable: found in Urahara Shop loot (Structure lane). */
    public static final DeferredItem<Item> CONVERTER_CORE = ModTab.add(
            ITEMS.registerItem("converter_core", Item::new, p -> p.stacksTo(16).rarity(Rarity.RARE)));
    public static final DeferredItem<GargantaShardItem> GARGANTA_SHARD = ModTab.add(
            ITEMS.registerItem("garganta_shard", GargantaShardItem::new, p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));

    /** Registers a block plus its block item and puts the item in the creative tab. */
    static <B extends Block> DeferredBlock<B> block(String name, Function<BlockBehaviour.Properties, ? extends B> factory,
            UnaryOperator<BlockBehaviour.Properties> properties) {
        return block(name, factory, properties, p -> p);
    }

    /** As {@link #block(String, Function, UnaryOperator)}, with extra properties for the block item (fuel, compost). */
    static <B extends Block> DeferredBlock<B> block(String name, Function<BlockBehaviour.Properties, ? extends B> factory,
            UnaryOperator<BlockBehaviour.Properties> properties, UnaryOperator<Item.Properties> itemProperties) {
        DeferredBlock<B> block = BLOCKS.registerBlock(name, factory, properties);
        ModTab.add(ITEMS.registerSimpleBlockItem(block, itemProperties));
        return block;
    }

    static void register(IEventBus modBus) {
        // Load the other block classes so their entries join these registers before registration.
        HuecoResources.init();
        Ores.init();
        BuildingBlocks.init();
        DecorationBlocks.init();
        SoulSocietyBlocks.init();
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        BuildingBlocks.ENTITIES.register(modBus);
        SoulSocietyBlocks.BLOCK_ENTITIES.register(modBus);
    }

    private WorldBlocks() {
    }
}
