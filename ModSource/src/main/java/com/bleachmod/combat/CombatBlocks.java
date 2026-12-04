package com.bleachmod.combat;

import java.util.function.Function;
import java.util.function.UnaryOperator;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** The Combat lane's blocks (Design/Expansion.md sections 9.1 and 9.2). Block items go in {@link CombatItems#REGISTER}. */
public final class CombatBlocks {
    static final DeferredRegister.Blocks REGISTER = DeferredRegister.createBlocks(BleachMod.MODID);

    /** Pale grey building block; counts as Sekkiseki ({@link CombatHooks#SEKKISEKI}). */
    public static final DeferredBlock<Block> SEKKISEKI_BRICKS = block("sekkiseki_bricks", Block::new,
            p -> p.mapColor(MapColor.QUARTZ).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops()
                    .strength(CombatStats.SEKKISEKI_HARDNESS, CombatStats.SEKKISEKI_BLAST_RESISTANCE).sound(SoundType.DEEPSLATE_BRICKS));
    /** Cell bars; counts as Sekkiseki. */
    public static final DeferredBlock<IronBarsBlock> SEKKISEKI_BARS = block("sekkiseki_bars", IronBarsBlock::new,
            p -> p.mapColor(MapColor.QUARTZ).requiresCorrectToolForDrops()
                    .strength(CombatStats.SEKKISEKI_HARDNESS, CombatStats.SEKKISEKI_BLAST_RESISTANCE).sound(SoundType.DEEPSLATE_BRICKS).noOcclusion());
    /** Centre of the summoning circle. Lit (pale flame) while the circle around it is complete. */
    public static final DeferredBlock<SummoningBrazierBlock> SUMMONING_BRAZIER = block("summoning_brazier", SummoningBrazierBlock::new,
            p -> p.mapColor(MapColor.METAL).requiresCorrectToolForDrops().strength(3.5f, 6f).sound(SoundType.METAL).noOcclusion()
                    .lightLevel(state -> state.getValue(SummoningBrazierBlock.LIT) ? CombatStats.BRAZIER_LIGHT : 0));

    /** Meditation Mat (section 16): Jinzen on it is 25% faster; crouching on it doubles Reiatsu regeneration ({@link TrainingGear}). */
    public static final DeferredBlock<CarpetBlock> MEDITATION_MAT = block("meditation_mat", CarpetBlock::new,
            p -> p.mapColor(MapColor.COLOR_LIGHT_GREEN).strength(0.1f).sound(SoundType.WOOL).ignitedByLava());

    /**
     * Ice raised by techniques (spikes, pillars, ridges): packed ice to look at, no drops, no item, shatters by itself
     * ({@link SpiritIceBlock}, {@link WorldDamage}).
     */
    public static final DeferredBlock<SpiritIceBlock> SPIRIT_ICE = REGISTER.registerBlock("spirit_ice", SpiritIceBlock::new,
            p -> p.mapColor(MapColor.ICE).instrument(NoteBlockInstrument.CHIME).friction(0.98f).strength(0.5f).sound(SoundType.GLASS)
                    .noLootTable().randomTicks());
    /** Hyorinmaru's walking frost: a thin white film that melts by itself ({@link SpiritFrostBlock}). No drops, no item. */
    public static final DeferredBlock<SpiritFrostBlock> SPIRIT_FROST = REGISTER.registerBlock("spirit_frost", SpiritFrostBlock::new,
            p -> p.mapColor(MapColor.SNOW).strength(0.1f).sound(SoundType.SNOW).noLootTable().randomTicks().replaceable());

    /** Called from {@link CombatInit} before the registers are hooked up, so this class loads in time. */
    static void init() {
    }

    private static <B extends Block> DeferredBlock<B> block(String name, Function<BlockBehaviour.Properties, ? extends B> factory,
            UnaryOperator<BlockBehaviour.Properties> properties) {
        DeferredBlock<B> block = REGISTER.registerBlock(name, factory, properties);
        DeferredItem<BlockItem> item = CombatItems.REGISTER.registerSimpleBlockItem(block);
        ModTab.add(item);
        return block;
    }

    private CombatBlocks() {
    }
}
