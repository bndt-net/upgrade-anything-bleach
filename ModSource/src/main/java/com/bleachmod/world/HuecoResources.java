package com.bleachmod.world;

import static com.bleachmod.world.WorldBlocks.ITEMS;
import static com.bleachmod.world.WorldBlocks.block;

import java.util.List;

import com.bleachmod.core.ModTab;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.component.Consumable;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.item.consume_effects.ApplyStatusEffectsConsumeEffect;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.properties.NoteBlockInstrument;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Hueco Mundo's only-here resources (Design/Expansion.md 21.1). What uses them belongs to other lanes: the forge (Menos
 * Ember as white-heat fuel, Hierro armour, the Great Forge's Heart from a Pure Reishi Core), the goods (Moon Salve, Lunar
 * Tea from the Moon Lily) and Combat (the Reiraku Compass finding Reishi Geodes).
 */
public final class HuecoResources {
    /** Glowing knots on the Menos Forest's giant quartz trunks. Burns like a blaze rod in a vanilla furnace. */
    public static final DeferredBlock<Block> MENOS_EMBER = block("menos_ember", Block::new,
            p -> p.mapColor(MapColor.COLOR_ORANGE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(3f, 6f)
                    .sound(SoundType.CALCITE).lightLevel(state -> WorldRules.MENOS_EMBER_LIGHT),
            p -> p.cookingFuel(ContextIntProviders.COOKING_TIME_BLAZE_ROD));
    /** Rare veins in the Menos Forest's stone. Needs an iron pickaxe. */
    public static final DeferredBlock<Block> HIERRO_ORE = block("hierro_ore", Block::new,
            p -> p.mapColor(MapColor.TERRACOTTA_WHITE).instrument(NoteBlockInstrument.BASEDRUM).requiresCorrectToolForDrops().strength(4.5f, 6f)
                    .sound(SoundType.DEEPSLATE));
    public static final DeferredItem<Item> RAW_HIERRO = ModTab.add(ITEMS.registerItem("raw_hierro", Item::new, p -> p));
    /** Blasted from Hierro ore or raw Hierro. The Hierro armour set is forged from it (Combat / Forge lanes). */
    public static final DeferredItem<Item> HIERRO_PLATE = ModTab.add(ITEMS.registerItem("hierro_plate", Item::new, p -> p.rarity(Rarity.UNCOMMON)));

    /** The pale blue crust and lining of a Reishi Geode. */
    public static final DeferredBlock<Block> REISHI_GEODE_SHELL = block("reishi_geode_shell", Block::new,
            p -> p.mapColor(MapColor.COLOR_LIGHT_BLUE).requiresCorrectToolForDrops().strength(1.5f, 6f).sound(SoundType.CALCITE));
    /** A crystal node inside a Reishi Geode: drops Reishi Crystals and sometimes a Pure Reishi Core (loot table). */
    public static final DeferredBlock<Block> REISHI_GEODE = block("reishi_geode", Block::new,
            p -> p.mapColor(MapColor.DIAMOND).requiresCorrectToolForDrops().strength(1.5f, 6f).sound(SoundType.AMETHYST)
                    .lightLevel(state -> WorldRules.REISHI_GEODE_LIGHT));
    public static final DeferredItem<Item> PURE_REISHI_CORE = ModTab.add(
            ITEMS.registerItem("pure_reishi_core", Item::new, p -> p.stacksTo(16).rarity(Rarity.RARE)));

    /** Grows only on Hueco Sand under open sky in Hueco Mundo. Its item is the bulb that plants it. */
    public static final DeferredBlock<MoonLilyBlock> MOON_LILY = block("moon_lily", MoonLilyBlock::new,
            p -> p.mapColor(MapColor.SNOW).noCollision().randomTicks().instabreak().sound(SoundType.SPORE_BLOSSOM)
                    .lightLevel(state -> state.getValue(MoonLilyBlock.AGE) == MoonLilyBlock.MAX_AGE ? 5 : 0).pushReaction(PushReaction.POPPED),
            p -> p.compostable(ContextIntProviders.COMPOSTABLE_MEDIUM));

    /** Tapped from a quartz tree trunk with a glass bottle. Drink: Night Vision for 3 minutes. */
    public static final DeferredItem<Item> QUARTZ_SAP = ModTab.add(ITEMS.registerItem("quartz_sap", Item::new,
            p -> p.stacksTo(16).craftRemainder(Items.GLASS_BOTTLE).usingConvertsTo(Items.GLASS_BOTTLE)
                    .component(DataComponents.CONSUMABLE, sapDrink())));

    private static Consumable sapDrink() {
        return Consumables.defaultDrink()
                .onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
                        new MobEffectInstance(MobEffects.NIGHT_VISION, WorldRules.QUARTZ_SAP_NIGHT_VISION_TICKS))))
                .build();
    }

    static void init() {
    }

    private HuecoResources() {
    }
}
