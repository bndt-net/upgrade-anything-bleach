package com.bleachmod.forge;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Stations of the forging loop (Design/Expansion.md section 10.1). Their items are in {@link ForgeItems}. */
public final class ForgeBlocks {
    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(BleachMod.MODID);
    static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, BleachMod.MODID);

    public static final DeferredBlock<SoulForgeBlock> SOUL_FORGE = BLOCKS.registerBlock("soul_forge", SoulForgeBlock::new,
            p -> p.mapColor(MapColor.DEEPSLATE).strength(3.5f, 6f).sound(SoundType.DEEPSLATE_BRICKS).requiresCorrectToolForDrops()
                    .noOcclusion().lightLevel(state -> state.getValue(SoulForgeBlock.LIT) ? 10 : 0));
    public static final DeferredBlock<ForgeAnvilBlock> FORGE_ANVIL = BLOCKS.registerBlock("forge_anvil", ForgeAnvilBlock::new,
            p -> p.mapColor(MapColor.METAL).strength(5f, 1200f).sound(SoundType.ANVIL).requiresCorrectToolForDrops().noOcclusion());
    public static final DeferredBlock<QuenchTroughBlock> QUENCH_TROUGH = BLOCKS.registerBlock("quench_trough", QuenchTroughBlock::new,
            p -> p.mapColor(MapColor.WOOD).strength(2f, 3f).sound(SoundType.WOOD).noOcclusion().ignitedByLava());

    // Great Forge (12.1)
    public static final DeferredBlock<ForgeHeartBlock> FORGE_HEART = BLOCKS.registerBlock("forge_heart", ForgeHeartBlock::new,
            p -> p.mapColor(MapColor.COLOR_LIGHT_BLUE).strength(5f, 1200f).sound(SoundType.METAL).requiresCorrectToolForDrops()
                    .lightLevel(state -> state.getValue(ForgeHeartBlock.KINDLED) ? 12 : 2));
    public static final DeferredBlock<Block> FORGE_BRICK = BLOCKS.registerSimpleBlock("forge_brick",
            p -> p.mapColor(MapColor.DEEPSLATE).strength(3.5f, 6f).sound(SoundType.DEEPSLATE_BRICKS).requiresCorrectToolForDrops());
    public static final DeferredBlock<Block> SPIRIT_STEEL_BLOCK = BLOCKS.registerSimpleBlock("spirit_steel_block",
            p -> p.mapColor(MapColor.COLOR_LIGHT_BLUE).strength(5f, 6f).sound(SoundType.METAL).requiresCorrectToolForDrops());
    public static final DeferredBlock<BellowsBlock> BELLOWS = BLOCKS.registerBlock("bellows", BellowsBlock::new,
            p -> p.mapColor(MapColor.WOOD).strength(1.5f).sound(SoundType.WOOD).noOcclusion().ignitedByLava());

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ForgeHeartBlockEntity>> FORGE_HEART_ENTITY =
            BLOCK_ENTITIES.register("forge_heart", () -> new BlockEntityType<>(ForgeHeartBlockEntity::new, FORGE_HEART.get()));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<SoulForgeBlockEntity>> SOUL_FORGE_ENTITY =
            BLOCK_ENTITIES.register("soul_forge", () -> new BlockEntityType<>(SoulForgeBlockEntity::new, SOUL_FORGE.get()));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ForgeAnvilBlockEntity>> FORGE_ANVIL_ENTITY =
            BLOCK_ENTITIES.register("forge_anvil", () -> new BlockEntityType<>(ForgeAnvilBlockEntity::new, FORGE_ANVIL.get()));

    static void init() {
    }

    private ForgeBlocks() {
    }
}
