package com.bleachmod.forge;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.minecraft.core.registries.Registries;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ToolMaterial;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Items of the forging loop: steel, station items, workpieces, fittings and spirit steel tools (Expansion.md 10). */
public final class ForgeItems {
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);

    /** Any hammer that strikes at the Forge Anvil. Tag file: data/bleachmod/tags/item/forge_hammers.json. */
    public static final TagKey<Item> FORGE_HAMMERS = TagKey.create(Registries.ITEM, BleachMod.id("forge_hammers"));
    /** Repairs spirit steel tools. Tag file: data/bleachmod/tags/item/spirit_steel_tool_materials.json. */
    public static final TagKey<Item> SPIRIT_STEEL_TOOL_MATERIALS = TagKey.create(Registries.ITEM, BleachMod.id("spirit_steel_tool_materials"));

    /** Diamond-level mining with iron enchantability. */
    public static final ToolMaterial SPIRIT_STEEL = new ToolMaterial(BlockTags.INCORRECT_FOR_DIAMOND_TOOL, ForgeStats.TOOL_DURABILITY,
            ForgeStats.TOOL_SPEED, ForgeStats.TOOL_DAMAGE_BONUS, ForgeStats.TOOL_ENCHANTABILITY, SPIRIT_STEEL_TOOL_MATERIALS);

    // ------------------------------------------------------------------ materials and stations

    public static final DeferredItem<Item> RAW_SPIRIT_STEEL = tab(ITEMS.registerSimpleItem("raw_spirit_steel", p -> p));
    public static final DeferredItem<Item> SPIRIT_STEEL_INGOT = tab(ITEMS.registerSimpleItem("spirit_steel_ingot", p -> p));
    public static final DeferredItem<BlockItem> SOUL_FORGE = tab(ITEMS.registerSimpleBlockItem("soul_forge", ForgeBlocks.SOUL_FORGE, p -> p));
    public static final DeferredItem<BlockItem> FORGE_ANVIL = tab(ITEMS.registerSimpleBlockItem("forge_anvil", ForgeBlocks.FORGE_ANVIL, p -> p));
    public static final DeferredItem<BlockItem> QUENCH_TROUGH = tab(ITEMS.registerSimpleBlockItem("quench_trough", ForgeBlocks.QUENCH_TROUGH,
            p -> p));

    public static final DeferredItem<BlockItem> SPIRIT_STEEL_BLOCK = tab(ITEMS.registerSimpleBlockItem("spirit_steel_block",
            ForgeBlocks.SPIRIT_STEEL_BLOCK, p -> p));
    public static final DeferredItem<BlockItem> FORGE_BRICK = tab(ITEMS.registerSimpleBlockItem("forge_brick", ForgeBlocks.FORGE_BRICK, p -> p));
    public static final DeferredItem<BlockItem> FORGE_HEART = tab(ITEMS.registerSimpleBlockItem("forge_heart", ForgeBlocks.FORGE_HEART,
            p -> p.rarity(Rarity.EPIC)));
    public static final DeferredItem<BlockItem> BELLOWS = tab(ITEMS.registerSimpleBlockItem("bellows", ForgeBlocks.BELLOWS, p -> p));
    /** Takes a glowing piece from the hearth or anvil and carries it; lays it on the anvil; quenches it. */
    public static final DeferredItem<ForgeTongsItem> FORGE_TONGS = tab(ITEMS.registerItem("forge_tongs", ForgeTongsItem::new,
            p -> p.stacksTo(1)));
    /** 8 Reishi Crystal pressed together: half the crystal of an Asauchi billet (a crafting grid holds only nine). */
    public static final DeferredItem<Item> CONDENSED_REISHI = tab(ITEMS.registerSimpleItem("condensed_reishi", p -> p.rarity(Rarity.UNCOMMON)));

    // ------------------------------------------------------------------ workpieces

    /** Temper billets, tier 1..5 (index 0..4). */
    public static final List<DeferredItem<WorkpieceItem>> TEMPER_BILLETS = new ArrayList<>();
    /** Temper plates, tier 1..5 (index 0..4). */
    public static final List<DeferredItem<FittingItem>> TEMPER_PLATES = new ArrayList<>();

    static {
        for (int tier = 1; tier <= ForgeStats.TIERS; tier++) {
            int t = tier;
            TEMPER_BILLETS.add(tab(ITEMS.registerItem("temper_billet_" + t, p -> new WorkpieceItem(p, WorkpieceItem.Kind.TEMPER, t),
                    p -> p.stacksTo(1).rarity(t >= 4 ? Rarity.RARE : Rarity.UNCOMMON))));
        }
    }

    public static final DeferredItem<WorkpieceItem> TSUBA_BLANK = tab(ITEMS.registerItem("tsuba_blank",
            p -> new WorkpieceItem(p, WorkpieceItem.Kind.TSUBA, 0), p -> p.stacksTo(1)));
    public static final DeferredItem<WorkpieceItem> HILT_WRAP_BLANK = tab(ITEMS.registerItem("hilt_wrap_blank",
            p -> new WorkpieceItem(p, WorkpieceItem.Kind.WRAP, 0), p -> p.stacksTo(1)));
    public static final DeferredItem<WorkpieceItem> MENUKI_BLANK = tab(ITEMS.registerItem("menuki_blank",
            p -> new WorkpieceItem(p, WorkpieceItem.Kind.MENUKI, 0), p -> p.stacksTo(1)));
    public static final DeferredItem<WorkpieceItem> PICKAXE_BLANK = tab(ITEMS.registerItem("spirit_steel_pickaxe_blank",
            p -> new WorkpieceItem(p, WorkpieceItem.Kind.PICKAXE, 0), p -> p.stacksTo(1)));
    public static final DeferredItem<WorkpieceItem> AXE_BLANK = tab(ITEMS.registerItem("spirit_steel_axe_blank",
            p -> new WorkpieceItem(p, WorkpieceItem.Kind.AXE, 0), p -> p.stacksTo(1)));
    public static final DeferredItem<WorkpieceItem> SHOVEL_BLANK = tab(ITEMS.registerItem("spirit_steel_shovel_blank",
            p -> new WorkpieceItem(p, WorkpieceItem.Kind.SHOVEL, 0), p -> p.stacksTo(1)));
    public static final DeferredItem<WorkpieceItem> HOE_BLANK = tab(ITEMS.registerItem("spirit_steel_hoe_blank",
            p -> new WorkpieceItem(p, WorkpieceItem.Kind.HOE, 0), p -> p.stacksTo(1)));

    /** 12.2: the endgame billet that becomes an Asauchi (white heat, nine strikes, Reforging Pool, Bankai-stage smith). */
    public static final DeferredItem<WorkpieceItem> ASAUCHI_BILLET = tab(ITEMS.registerItem("asauchi_billet",
            p -> new WorkpieceItem(p, WorkpieceItem.Kind.ASAUCHI, 0), p -> p.stacksTo(1).rarity(Rarity.EPIC)));

    // ------------------------------------------------------------------ fittings

    static {
        for (int tier = 1; tier <= ForgeStats.TIERS; tier++) {
            int t = tier;
            TEMPER_PLATES.add(tab(ITEMS.registerItem("temper_plate_" + t, p -> new FittingItem(p, FittingItem.Kind.TEMPER_PLATE, t),
                    p -> p.stacksTo(16).rarity(t >= 4 ? Rarity.RARE : Rarity.UNCOMMON))));
        }
    }

    public static final DeferredItem<FittingItem> TSUBA = tab(ITEMS.registerItem("tsuba",
            p -> new FittingItem(p, FittingItem.Kind.TSUBA, 0), p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<FittingItem> HILT_WRAP = tab(ITEMS.registerItem("hilt_wrap",
            p -> new FittingItem(p, FittingItem.Kind.WRAP, 0), p -> p.stacksTo(16)));
    public static final DeferredItem<FittingItem> MENUKI = tab(ITEMS.registerItem("menuki",
            p -> new FittingItem(p, FittingItem.Kind.MENUKI, 0), p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));

    // ------------------------------------------------------------------ spirit steel tools (iron's attack numbers)

    public static final DeferredItem<Item> PICKAXE = tab(ITEMS.registerSimpleItem("spirit_steel_pickaxe",
            p -> p.pickaxe(SPIRIT_STEEL, 1.0f, -2.8f)));
    public static final DeferredItem<Item> AXE = tab(ITEMS.registerSimpleItem("spirit_steel_axe",
            p -> p.axe(SPIRIT_STEEL, 5.5f, -3.05f)));
    public static final DeferredItem<Item> SHOVEL = tab(ITEMS.registerSimpleItem("spirit_steel_shovel",
            p -> p.shovel(SPIRIT_STEEL, 1.5f, -3.0f)));
    public static final DeferredItem<Item> HOE = tab(ITEMS.registerSimpleItem("spirit_steel_hoe",
            p -> p.hoe(SPIRIT_STEEL, -2.5f, -0.5f)));

    /** True for the four spirit steel tools. */
    public static boolean isSpiritSteelTool(net.minecraft.world.item.ItemStack stack) {
        return stack.is(PICKAXE.get()) || stack.is(AXE.get()) || stack.is(SHOVEL.get()) || stack.is(HOE.get());
    }

    static void init() {
    }

    private static <I extends Item> DeferredItem<I> tab(DeferredItem<I> item) {
        return ModTab.add(item);
    }

    private ForgeItems() {
    }
}
