package com.bleachmod.world;

import static com.bleachmod.world.WorldBlocks.ITEMS;
import static com.bleachmod.world.WorldBlocks.block;

import com.bleachmod.core.ModTab;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.event.level.block.BreakBlockEvent;

import net.minecraft.util.valueproviders.ConstantInt;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DropExperienceBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Ores and their materials (Design/Expansion.md 23.2). Generation is data (tools/world_data.py: configured and placed
 * features, the Overworld biome modifiers, the Soul Society and Hueco Mundo biome files). Drops are loot tables (Silk
 * Touch gives the ore, Fortune works). Uses of the materials live in the lanes that own those items: Reishi Crystal
 * and Sekkiseki shards (Combat), soul silver (Combat's Ginto and Quincy gear, the goods' Sewing Kit), Negacion crystal
 * (Combat's Caja Negacion; the lamp and block are here).
 */
public final class Ores {
    // ------------------------------------------------------------------ Reishi ore (Overworld)
    public static final DeferredBlock<DropExperienceBlock> REISHI_ORE = block("reishi_ore",
            p -> new DropExperienceBlock(UniformInt.of(WorldRules.REISHI_ORE_XP_MIN, WorldRules.REISHI_ORE_XP_MAX), p),
            p -> p.mapColor(MapColor.STONE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(3f, 3f)
                    .lightLevel(state -> WorldRules.REISHI_ORE_LIGHT));
    public static final DeferredBlock<DropExperienceBlock> DEEPSLATE_REISHI_ORE = block("deepslate_reishi_ore",
            p -> new DropExperienceBlock(UniformInt.of(WorldRules.REISHI_ORE_XP_MIN, WorldRules.REISHI_ORE_XP_MAX), p),
            p -> p.mapColor(MapColor.DEEPSLATE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(4.5f, 3f)
                    .sound(SoundType.DEEPSLATE).lightLevel(state -> WorldRules.REISHI_ORE_LIGHT));
    /** Nine Reishi Crystals: a faintly glowing storage block. */
    public static final DeferredBlock<Block> REISHI_CRYSTAL_BLOCK = block("reishi_crystal_block", Block::new,
            p -> p.mapColor(MapColor.DIAMOND).requiresCorrectToolForDrops().strength(3f, 6f).sound(SoundType.AMETHYST)
                    .lightLevel(state -> WorldRules.REISHI_BLOCK_LIGHT));

    // ------------------------------------------------------------------ Sekkiseki ore (Soul Society)
    /** In {@code #bleachmod:sekkiseki}: seals spirit power nearby like the stone. Drops raw Sekkiseki. */
    public static final DeferredBlock<DropExperienceBlock> SEKKISEKI_ORE = block("sekkiseki_ore",
            p -> new DropExperienceBlock(UniformInt.of(WorldRules.SEKKISEKI_ORE_XP_MIN, WorldRules.SEKKISEKI_ORE_XP_MAX), p),
            p -> p.mapColor(MapColor.QUARTZ).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops()
                    .strength(4.5f, WorldRules.SEKKISEKI_ORE_BLAST_RESISTANCE).sound(SoundType.DEEPSLATE_BRICKS));
    /** Smelts into a Sekkiseki shard (Combat lane material). */
    public static final DeferredItem<Item> RAW_SEKKISEKI = ModTab.add(ITEMS.registerItem("raw_sekkiseki", Item::new, p -> p));

    // ------------------------------------------------------------------ soul silver (snowy and mountain Overworld)
    public static final DeferredBlock<DropExperienceBlock> SOUL_SILVER_ORE = block("soul_silver_ore",
            p -> new DropExperienceBlock(ConstantInt.of(0), p),
            p -> p.mapColor(MapColor.STONE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(3f, 3f));
    public static final DeferredBlock<DropExperienceBlock> DEEPSLATE_SOUL_SILVER_ORE = block("deepslate_soul_silver_ore",
            p -> new DropExperienceBlock(ConstantInt.of(0), p),
            p -> p.mapColor(MapColor.DEEPSLATE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(4.5f, 3f)
                    .sound(SoundType.DEEPSLATE));
    public static final DeferredItem<Item> RAW_SOUL_SILVER = ModTab.add(ITEMS.registerItem("raw_soul_silver", Item::new, p -> p));
    public static final DeferredItem<Item> SOUL_SILVER_INGOT = ModTab.add(ITEMS.registerItem("soul_silver_ingot", Item::new,
            p -> p.rarity(Rarity.UNCOMMON)));
    public static final DeferredBlock<Block> SOUL_SILVER_BLOCK = block("soul_silver_block", Block::new,
            p -> p.mapColor(MapColor.METAL).instrument(NoteBlockInstrument.BELL).requiresCorrectToolForDrops().strength(5f, 6f)
                    .sound(SoundType.METAL));
    public static final DeferredBlock<Block> RAW_SOUL_SILVER_BLOCK = block("raw_soul_silver_block", Block::new,
            p -> p.mapColor(MapColor.METAL).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(5f, 6f));

    // ------------------------------------------------------------------ Negacion crystal (Hueco Mundo deep stone)
    public static final DeferredBlock<DropExperienceBlock> NEGACION_ORE = block("negacion_ore",
            p -> new DropExperienceBlock(UniformInt.of(WorldRules.NEGACION_ORE_XP_MIN, WorldRules.NEGACION_ORE_XP_MAX), p),
            p -> p.mapColor(MapColor.TERRACOTTA_WHITE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops()
                    .strength(4.5f, 6f).sound(SoundType.DEEPSLATE).lightLevel(state -> WorldRules.NEGACION_ORE_LIGHT));
    public static final DeferredItem<Item> NEGACION_CRYSTAL = ModTab.add(ITEMS.registerItem("negacion_crystal", Item::new,
            p -> p.rarity(Rarity.UNCOMMON)));
    public static final DeferredBlock<Block> NEGACION_CRYSTAL_BLOCK = block("negacion_crystal_block", Block::new,
            p -> p.mapColor(MapColor.GOLD).requiresCorrectToolForDrops().strength(3f, 6f).sound(SoundType.AMETHYST)
                    .lightLevel(state -> WorldRules.NEGACION_BLOCK_LIGHT));
    /** Decorative light: a lantern of yellow Negacion glass. */
    public static final DeferredBlock<Block> NEGACION_LAMP = block("negacion_lamp", Block::new,
            p -> p.mapColor(MapColor.GOLD).strength(0.3f).sound(SoundType.GLASS).lightLevel(state -> WorldRules.NEGACION_LAMP_LIGHT));

    static void init() {
    }

    private Ores() {
    }

    /** Tells the quest lane which of the mod's ores a player mined: {@code ABILITY "mined_<ore>"} (deepslate counts as the plain ore). */
    static void onBreak(BreakBlockEvent event) {
        if (event.isCanceled() || !(event.getPlayer() instanceof ServerPlayer player)) {
            return;
        }
        BlockState state = event.getState();
        if (state.is(REISHI_ORE) || state.is(DEEPSLATE_REISHI_ORE) || state.is(SEKKISEKI_ORE) || state.is(SOUL_SILVER_ORE)
                || state.is(DEEPSLATE_SOUL_SILVER_ORE) || state.is(NEGACION_ORE)) {
            String path = BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
            Quests.trigger(player, QuestEvent.ABILITY, "mined_" + (path.startsWith("deepslate_") ? path.substring(10) : path), 1);
        }
    }
}
