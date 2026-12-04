package com.bleachmod.structure;

import java.util.function.Function;
import java.util.function.UnaryOperator;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Blocks only structures place: the Proving Pit gong and the Las Noches vault's seal and walls. All three are
 * unbreakable in survival (destroy time -1, bedrock blast resistance) and drop nothing; their items exist for creative
 * and the test gallery.
 */
public final class StructureBlocks {
    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(BleachMod.MODID);
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);

    /** Bedrock's blast resistance. */
    static final float UNBREAKABLE_RESISTANCE = 3_600_000F;

    public static final DeferredBlock<PitGongBlock> PIT_GONG = block("pit_gong", PitGongBlock::new,
            p -> p.mapColor(MapColor.GOLD).strength(-1F, UNBREAKABLE_RESISTANCE).sound(SoundType.ANVIL).noLootTable()
                    .pushReaction(PushReaction.IMMOVEABLE));
    public static final DeferredBlock<VaultSealBlock> VAULT_SEAL = block("vault_seal", VaultSealBlock::new,
            p -> p.mapColor(MapColor.COLOR_PURPLE).strength(-1F, UNBREAKABLE_RESISTANCE).sound(SoundType.AMETHYST).noLootTable()
                    .lightLevel(s -> 7).pushReaction(PushReaction.IMMOVEABLE));
    public static final DeferredBlock<Block> VAULT_STONE = block("vault_stone", Block::new,
            p -> p.mapColor(MapColor.QUARTZ).strength(-1F, UNBREAKABLE_RESISTANCE).sound(SoundType.DEEPSLATE_BRICKS).noLootTable()
                    .pushReaction(PushReaction.IMMOVEABLE));

    private static <B extends Block> DeferredBlock<B> block(String name, Function<BlockBehaviour.Properties, ? extends B> factory,
            UnaryOperator<BlockBehaviour.Properties> properties) {
        DeferredBlock<B> block = BLOCKS.registerBlock(name, factory, properties);
        ModTab.add(ITEMS.registerSimpleBlockItem(block));
        return block;
    }

    static void init(IEventBus modBus) {
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
    }

    private StructureBlocks() {
    }
}
