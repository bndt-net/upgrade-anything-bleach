package com.bleachmod.goods;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Blocks and block entities of the goods (Design/Expansion.md section 8). Their items are in {@link GoodsItems}. */
public final class GoodsBlocks {
    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(BleachMod.MODID);
    static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, BleachMod.MODID);

    /** The rice plant. Its item (seed and grain at once) is {@code bleachmod:rice}. */
    public static final DeferredBlock<RiceCropBlock> RICE_CROP = BLOCKS.registerBlock("rice_crop", RiceCropBlock::new,
            p -> p.mapColor(MapColor.PLANT).noCollision().randomTicks().instabreak().sound(SoundType.CROP).pushReaction(PushReaction.POPPED));

    // ------------------------------------------------------------------ more crops (Design/Expansion.md sections 11 and 15)

    public static final DeferredBlock<SaplingBlock> PERSIMMON_SAPLING = BLOCKS.registerBlock("persimmon_sapling",
            p -> new SaplingBlock(PersimmonTree.GROWER, p),
            p -> p.mapColor(MapColor.PLANT).noCollision().randomTicks().instabreak().sound(SoundType.GRASS).pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<PersimmonLeavesBlock> PERSIMMON_LEAVES = BLOCKS.registerBlock("persimmon_leaves",
            PersimmonLeavesBlock::new,
            p -> p.mapColor(MapColor.PLANT).strength(0.2f).randomTicks().sound(SoundType.GRASS).noOcclusion()
                    .isValidSpawn((state, level, pos, type) -> false).isSuffocating((state, level, pos) -> false) .ignitedByLava()
                    .pushReaction(PushReaction.POPPED).isRedstoneConductor((state, level, pos) -> false));
    public static final DeferredBlock<TeaBushBlock> TEA_BUSH = BLOCKS.registerBlock("tea_bush", TeaBushBlock::new,
            p -> p.mapColor(MapColor.PLANT).randomTicks().noCollision().sound(SoundType.SWEET_BERRY_BUSH).pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<FourStageCropBlock> DAIKON_CROP = BLOCKS.registerBlock("daikon_crop",
            p -> new FourStageCropBlock(() -> GoodsItems.DAIKON.get(), p), GoodsBlocks::crop);
    public static final DeferredBlock<SixStageCropBlock> AZUKI_CROP = BLOCKS.registerBlock("azuki_crop",
            p -> new SixStageCropBlock(() -> GoodsItems.AZUKI_BEANS.get(), p), GoodsBlocks::crop);
    public static final DeferredBlock<SixStageCropBlock> SOYBEAN_CROP = BLOCKS.registerBlock("soybean_crop",
            p -> new SixStageCropBlock(() -> GoodsItems.SOYBEANS.get(), p), GoodsBlocks::crop);
    public static final DeferredBlock<FourStageCropBlock> HEALING_HERB_CROP = BLOCKS.registerBlock("healing_herb_crop",
            p -> new FourStageCropBlock(() -> GoodsItems.HEALING_HERB.get(), p), GoodsBlocks::crop);
    public static final DeferredBlock<DryingRackBlock> DRYING_RACK = BLOCKS.registerBlock("drying_rack", DryingRackBlock::new,
            p -> p.mapColor(MapColor.WOOD).strength(1f).sound(SoundType.BAMBOO_WOOD).noOcclusion().ignitedByLava());

    public static final DeferredBlock<ReishiLampBlock> REISHI_LAMP = BLOCKS.registerBlock("reishi_lamp", ReishiLampBlock::new,
            p -> p.mapColor(MapColor.DIAMOND).strength(1.5f, 6f).sound(SoundType.LANTERN).noOcclusion()
                    .lightLevel(state -> GoodsStats.REISHI_LAMP_LIGHT).pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<HollowBaitBlock> HOLLOW_BAIT = BLOCKS.registerBlock("hollow_bait", HollowBaitBlock::new,
            p -> p.mapColor(MapColor.TERRACOTTA_WHITE).strength(0.3f).sound(SoundType.BONE_BLOCK).noOcclusion().noCollision()
                    .pushReaction(PushReaction.POPPED));

    public static final DeferredBlock<CarpetBlock> TATAMI = BLOCKS.registerBlock("tatami", CarpetBlock::new,
            p -> p.mapColor(MapColor.COLOR_LIGHT_GREEN).strength(0.2f).sound(SoundType.GRASS).ignitedByLava());
    public static final DeferredBlock<PaperLanternBlock> PAPER_LANTERN = BLOCKS.registerBlock("paper_lantern", PaperLanternBlock::new,
            p -> p.mapColor(MapColor.COLOR_RED).strength(0.5f).sound(SoundType.BAMBOO_WOOD).noOcclusion().ignitedByLava()
                    .lightLevel(state -> GoodsStats.PAPER_LANTERN_LIGHT).pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<DivisionBannerBlock> DIVISION_BANNER = BLOCKS.registerBlock("division_banner", DivisionBannerBlock::new,
            p -> p.mapColor(MapColor.WOOL).strength(1f).sound(SoundType.WOOL).noOcclusion().noCollision().ignitedByLava());
    public static final DeferredBlock<ZanpakutoStandBlock> ZANPAKUTO_STAND = BLOCKS.registerBlock("zanpakuto_stand", ZanpakutoStandBlock::new,
            p -> p.mapColor(MapColor.COLOR_BLACK).strength(1.5f, 3f).sound(SoundType.WOOD).noOcclusion().ignitedByLava());
    public static final DeferredBlock<KonPlushBlock> KON_PLUSH = BLOCKS.registerBlock("kon_plush", KonPlushBlock::new,
            p -> p.mapColor(MapColor.COLOR_YELLOW).strength(0.3f).sound(SoundType.WOOL).noOcclusion().ignitedByLava());

    // ------------------------------------------------------------------ tea set and bait variants (Design/Expansion.md 23)

    public static final DeferredBlock<KettleBlock> IRON_KETTLE = BLOCKS.registerBlock("iron_kettle", KettleBlock::new,
            p -> p.mapColor(MapColor.COLOR_BLACK).strength(1.5f, 4f).sound(SoundType.LANTERN).noOcclusion().pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<TeapotBlock> TEAPOT = BLOCKS.registerBlock("teapot", TeapotBlock::new,
            p -> p.mapColor(MapColor.TERRACOTTA_BROWN).strength(0.6f).sound(SoundType.DECORATED_POT).noOcclusion().pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<TeaCupBlock> TEA_CUP = BLOCKS.registerBlock("tea_cup", TeaCupBlock::new,
            p -> p.mapColor(MapColor.TERRACOTTA_WHITE).strength(0.3f).sound(SoundType.DECORATED_POT).noOcclusion().pushReaction(PushReaction.POPPED));
    public static final DeferredBlock<LureBaitBlock> GILLIAN_BAIT = BLOCKS.registerBlock("gillian_bait",
            p -> new LureBaitBlock(p, LureBaitBlock.Lure.GILLIAN), GoodsBlocks::bait);
    public static final DeferredBlock<LureBaitBlock> ADJUCHAS_BAIT = BLOCKS.registerBlock("adjuchas_bait",
            p -> new LureBaitBlock(p, LureBaitBlock.Lure.ADJUCHAS), GoodsBlocks::bait);
    public static final DeferredBlock<KeyedBaitBlock> KEYED_HOLLOW_BAIT = BLOCKS.registerBlock("keyed_hollow_bait", KeyedBaitBlock::new,
            GoodsBlocks::bait);

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<TeapotBlockEntity>> TEAPOT_ENTITY =
            BLOCK_ENTITIES.register("teapot", () -> new BlockEntityType<>(TeapotBlockEntity::new, TEAPOT.get()));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ReishiLampBlockEntity>> REISHI_LAMP_ENTITY =
            BLOCK_ENTITIES.register("reishi_lamp", () -> new BlockEntityType<>(ReishiLampBlockEntity::new, REISHI_LAMP.get()));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ZanpakutoStandBlockEntity>> ZANPAKUTO_STAND_ENTITY =
            BLOCK_ENTITIES.register("zanpakuto_stand", () -> new BlockEntityType<>(ZanpakutoStandBlockEntity::new, ZANPAKUTO_STAND.get()));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<DryingRackBlockEntity>> DRYING_RACK_ENTITY =
            BLOCK_ENTITIES.register("drying_rack", () -> new BlockEntityType<>(DryingRackBlockEntity::new, DRYING_RACK.get()));

    private static net.minecraft.world.level.block.state.BlockBehaviour.Properties bait(
            net.minecraft.world.level.block.state.BlockBehaviour.Properties p) {
        return p.mapColor(MapColor.TERRACOTTA_WHITE).strength(0.3f).sound(SoundType.BONE_BLOCK).noOcclusion().noCollision()
                .pushReaction(PushReaction.POPPED);
    }

    private static net.minecraft.world.level.block.state.BlockBehaviour.Properties crop(
            net.minecraft.world.level.block.state.BlockBehaviour.Properties p) {
        return p.mapColor(MapColor.PLANT).noCollision().randomTicks().instabreak().sound(SoundType.CROP).pushReaction(PushReaction.POPPED);
    }

    static void init() {
    }

    private GoodsBlocks() {
    }
}
