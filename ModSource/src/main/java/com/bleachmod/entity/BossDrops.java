package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;
import com.mojang.serialization.Codec;

import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Boss drops (Design/Expansion.md section 13.1): one mask trophy block per Hollow kind ({@code <kind>_mask}), the relics,
 * the Hooleer watcher block, the hide bedroll, the Crown of Hueco Mundo, the thrown leech and the acid coat component.
 * Relic effects are in {@link RelicEffects}; first-kill handouts in {@link Encounters}.
 */
public final class BossDrops {
    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(BleachMod.MODID);
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);
    static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(BleachMod.MODID);
    static final DeferredRegister.DataComponents COMPONENTS = DeferredRegister.createDataComponents(Registries.DATA_COMPONENT_TYPE, BleachMod.MODID);

    /** Every mask trophy, as an item tag (four of them craft a Hollow mask shard). */
    public static final TagKey<Item> HOLLOW_MASKS = TagKey.create(Registries.ITEM, BleachMod.id("hollow_masks"));

    // ------------------------------------------------------------------ mask trophies

    private static final Map<HollowKind, DeferredBlock<MaskTrophyBlock>> MASK_BLOCKS = new EnumMap<>(HollowKind.class);
    private static final Map<HollowKind, DeferredItem<BlockItem>> MASKS = new EnumMap<>(HollowKind.class);

    static {
        for (HollowKind k : HollowKind.values()) {
            if (!k.isHollow()) continue;
            String id = maskId(k);
            DeferredBlock<MaskTrophyBlock> block = BLOCKS.registerBlock(id, MaskTrophyBlock::new,
                    p -> p.mapColor(MapColor.TERRACOTTA_WHITE).strength(1.0f, 3f).sound(SoundType.BONE_BLOCK).noOcclusion()
                            .pushReaction(PushReaction.POPPED));
            MASK_BLOCKS.put(k, block);
            MASKS.put(k, ModTab.add(ITEMS.registerSimpleBlockItem(id, block, p -> p.rarity(k.tier >= 3 ? Rarity.RARE : Rarity.UNCOMMON))));
        }
    }

    // ------------------------------------------------------------------ relics

    public static final DeferredItem<RelicItem> GRAND_FISHER_LURE = relic("grand_fisher_lure", Rarity.UNCOMMON);
    public static final DeferredItem<ShriekerLeechItem> SHRIEKER_LEECH = ModTab.add(ITEMS.registerItem("shrieker_leech",
            ShriekerLeechItem::new, p -> p.stacksTo(EncounterStats.LEECH_STACK)));
    public static final DeferredItem<AcidwireGlandItem> ACIDWIRE_GLAND = ModTab.add(ITEMS.registerItem("acidwire_gland",
            AcidwireGlandItem::new, p -> p.stacksTo(16)));
    public static final DeferredItem<RelicItem> HOOLEER_EYE = relic("hooleer_eye", Rarity.RARE);
    public static final DeferredItem<RelicItem> RUNUGANGA_HEART = relic("runuganga_heart", Rarity.RARE);
    public static final DeferredItem<RelicItem> GILLIAN_MASK_PLATE = ModTab.add(ITEMS.registerItem("gillian_mask_plate", RelicItem::new,
            p -> p.stacksTo(64)));
    public static final DeferredItem<RelicItem> ADJUCHAS_HORN = ModTab.add(ITEMS.registerItem("adjuchas_horn", RelicItem::new,
            p -> p.stacksTo(64).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<RelicItem> ADJUCHAS_PELT = ModTab.add(ITEMS.registerItem("adjuchas_pelt", RelicItem::new,
            p -> p.stacksTo(64).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<RelicItem> VASTO_CROWN_SHARD = relic("vasto_crown_shard", Rarity.EPIC);
    public static final DeferredItem<RelicItem> VASTO_SHARK_TOOTH = relic("vasto_shark_tooth", Rarity.EPIC);
    public static final DeferredItem<RelicItem> VASTO_WING_BONE = relic("vasto_wing_bone", Rarity.EPIC);
    public static final DeferredItem<RelicItem> VASTO_HORN = relic("vasto_horn", Rarity.EPIC);
    public static final DeferredItem<RelicItem> VASTO_PALE_MASK = relic("vasto_pale_mask", Rarity.EPIC);

    /** Crown of Hueco Mundo: a trophy helmet (3 armour); Hollows below Adjuchas never attack the wearer. */
    public static final ArmorMaterial CROWN_MATERIAL = new ArmorMaterial(EncounterStats.CROWN_DURABILITY,
            Map.of(ArmorType.HELMET, EncounterStats.CROWN_ARMOR, ArmorType.CHESTPLATE, 0, ArmorType.LEGGINGS, 0, ArmorType.BOOTS, 0,
                    ArmorType.BODY, 0),
            EncounterStats.CROWN_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_TURTLE, 0f, 0f, HOLLOW_MASKS,
            ResourceKey.create(EquipmentAssets.ROOT_ID, BleachMod.id("crown_of_hueco_mundo")));
    public static final DeferredItem<RelicItem> CROWN_OF_HUECO_MUNDO = ModTab.add(ITEMS.<RelicItem>registerItem("crown_of_hueco_mundo", GeoRelicItem::new,
            p -> p.humanoidArmor(CROWN_MATERIAL, ArmorType.HELMET).rarity(Rarity.EPIC).fireResistant()));

    // ------------------------------------------------------------------ blocks made from relics

    public static final DeferredBlock<HooleerWatcherBlock> HOOLEER_WATCHER_BLOCK = BLOCKS.registerBlock("hooleer_watcher",
            HooleerWatcherBlock::new, p -> p.mapColor(MapColor.TERRACOTTA_WHITE).strength(1.5f, 6f).sound(SoundType.BONE_BLOCK));
    public static final DeferredItem<BlockItem> HOOLEER_WATCHER = ModTab.add(ITEMS.registerSimpleBlockItem("hooleer_watcher",
            HOOLEER_WATCHER_BLOCK, p -> p));
    public static final DeferredBlock<HideBedrollBlock> HIDE_BEDROLL_BLOCK = BLOCKS.registerBlock("hide_bedroll", HideBedrollBlock::new,
            p -> p.mapColor(MapColor.COLOR_BROWN).sound(SoundType.WOOL).strength(0.2f).noOcclusion().ignitedByLava()
                    .pushReaction(PushReaction.POPPED));
    public static final DeferredItem<BlockItem> HIDE_BEDROLL = ModTab.add(ITEMS.registerSimpleBlockItem("hide_bedroll",
            HIDE_BEDROLL_BLOCK, p -> p.stacksTo(1)));

    // ------------------------------------------------------------------ thrown leech, acid coat

    public static final DeferredHolder<EntityType<?>, EntityType<ShriekerLeech>> LEECH_ENTITY = ENTITIES.registerEntityType("shrieker_leech",
            ShriekerLeech::new, MobCategory.MISC, b -> b.sized(0.25f, 0.25f).clientTrackingRange(4).updateInterval(2));

    /** Acid coat on a weapon: melee hits left that add Poison II. */
    public static final Supplier<DataComponentType<Integer>> ACID_COAT = COMPONENTS.registerComponentType("acid_coat",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));

    private static DeferredItem<RelicItem> relic(String id, Rarity rarity) {
        return ModTab.add(ITEMS.registerItem(id, RelicItem::new, p -> p.stacksTo(1).rarity(rarity)));
    }

    static void init(IEventBus modBus) {
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        ENTITIES.register(modBus);
        COMPONENTS.register(modBus);
    }

    // ------------------------------------------------------------------ lookups

    public static String maskId(HollowKind kind) {
        return kind.id + "_mask";
    }

    /** The mask trophy item of a Hollow kind (null for the Plus). */
    public static Item mask(HollowKind kind) {
        DeferredItem<BlockItem> item = MASKS.get(kind);
        return item == null ? null : item.get();
    }

    public static Map<HollowKind, DeferredItem<BlockItem>> masks() {
        return MASKS;
    }

    /** The relic(s) a first kill of this kind hands out (empty for Fishbone D and Hexapodus). */
    public static List<ItemStack> firstKillRelics(HollowKind kind) {
        List<ItemStack> out = new ArrayList<>(2);
        switch (kind) {
            case GRAND_FISHER -> out.add(new ItemStack(GRAND_FISHER_LURE.get()));
            case SHRIEKER -> out.add(new ItemStack(SHRIEKER_LEECH.get(), EncounterStats.FIRST_KILL_LEECHES));
            case ACIDWIRE -> out.add(new ItemStack(ACIDWIRE_GLAND.get()));
            case HOOLEER -> out.add(new ItemStack(HOOLEER_EYE.get()));
            case RUNUGANGA -> out.add(new ItemStack(RUNUGANGA_HEART.get()));
            case GILLIAN, FOREST_GILLIAN, EVOLVING_GILLIAN -> out.add(new ItemStack(GILLIAN_MASK_PLATE.get()));
            case ADJUCHAS_GRIMMJOW, ADJUCHAS_SHAWLONG, ADJUCHAS_YYLFORDT, ADJUCHAS_APACCI, ADJUCHAS_SUNG_SUN -> {
                out.add(new ItemStack(ADJUCHAS_HORN.get()));
                out.add(new ItemStack(ADJUCHAS_PELT.get()));
            }
            case VASTO_BARAGGAN -> out.add(new ItemStack(VASTO_CROWN_SHARD.get()));
            case VASTO_HARRIBEL -> out.add(new ItemStack(VASTO_SHARK_TOOTH.get()));
            case VASTO_ULQUIORRA -> out.add(new ItemStack(VASTO_WING_BONE.get()));
            case VASTO_HORNED -> out.add(new ItemStack(VASTO_HORN.get()));
            case VASTO_WHITE -> out.add(new ItemStack(VASTO_PALE_MASK.get()));
            default -> {
            }
        }
        return out;
    }

    private BossDrops() {
    }
}
