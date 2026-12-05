package com.bleachmod.combat;

import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;

import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.tags.TagKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.component.BlocksAttacks;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.component.Weapon;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.minecraft.world.item.equipment.Equippable;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Every item of the Combat lane. Real items go in the creative tab; projectile display items do not. */
public final class CombatItems {
    static final DeferredRegister.Items REGISTER = DeferredRegister.createItems(BleachMod.MODID);
    /** Spirit Thread mends the spirit-woven faction armour. Tag file: data/bleachmod/tags/item/repairs_spirit_cloth.json. */
    private static final TagKey<Item> SPIRIT_CLOTH_REPAIR = TagKey.create(Registries.ITEM, BleachMod.id("repairs_spirit_cloth"));

    /** Shihakusho: the black robes. Equipment asset {@code bleachmod:shihakusho}. */
    public static final ArmorMaterial SHIHAKUSHO_MATERIAL = new ArmorMaterial(CombatStats.SHIHAKUSHO_DURABILITY,
            Map.of(ArmorType.HELMET, 0, ArmorType.CHESTPLATE, CombatStats.SHIHAKUSHO_CHEST,
                    ArmorType.LEGGINGS, CombatStats.SHIHAKUSHO_LEGS, ArmorType.BOOTS, CombatStats.SHIHAKUSHO_FEET, ArmorType.BODY, 0),
            CombatStats.SHIHAKUSHO_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, 0f, 0f, ItemTags.WOOL,
            ResourceKey.create(EquipmentAssets.ROOT_ID, BleachMod.id("shihakusho")));

    /** Wool or soul silver mends the Quincy Uniform (Expansion.md 23.2). Tag file: data/bleachmod/tags/item/repairs_quincy_uniform.json. */
    private static final TagKey<Item> QUINCY_UNIFORM_REPAIR = TagKey.create(Registries.ITEM, BleachMod.id("repairs_quincy_uniform"));
    /** Quincy Uniform: tunic, trousers and mantle (Design/Paths.md). Equipment asset {@code bleachmod:quincy_uniform}. */
    public static final ArmorMaterial QUINCY_UNIFORM_MATERIAL = new ArmorMaterial(PathStats.UNIFORM_DURABILITY,
            Map.of(ArmorType.HELMET, PathStats.UNIFORM_HEAD, ArmorType.CHESTPLATE, PathStats.UNIFORM_CHEST,
                    ArmorType.LEGGINGS, PathStats.UNIFORM_LEGS, ArmorType.BOOTS, 0, ArmorType.BODY, 0),
            PathStats.UNIFORM_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, 0f, 0f, QUINCY_UNIFORM_REPAIR, asset("quincy_uniform"));
    /** Captain's Haori (Design/Factions.md). Equipment asset {@code bleachmod:captains_haori}. */
    public static final ArmorMaterial HAORI_MATERIAL = new ArmorMaterial(PathStats.HAORI_DURABILITY,
            Map.of(ArmorType.HELMET, 0, ArmorType.CHESTPLATE, PathStats.HAORI_ARMOR, ArmorType.LEGGINGS, 0, ArmorType.BOOTS, 0, ArmorType.BODY, 0),
            PathStats.ROYAL_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, PathStats.HAORI_TOUGHNESS, 0f, SPIRIT_CLOTH_REPAIR,
            asset("captains_haori"));
    /** Royal Guard Robes: the best armour of the mod. Equipment asset {@code bleachmod:royal_guard_robes}. */
    public static final ArmorMaterial ROYAL_GUARD_MATERIAL = new ArmorMaterial(PathStats.ROYAL_DURABILITY,
            Map.of(ArmorType.HELMET, 0, ArmorType.CHESTPLATE, PathStats.ROYAL_CHEST, ArmorType.LEGGINGS, PathStats.ROYAL_LEGS,
                    ArmorType.BOOTS, PathStats.ROYAL_FEET, ArmorType.BODY, 0),
            PathStats.ROYAL_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, PathStats.ROYAL_TOUGHNESS, PathStats.ROYAL_KNOCKBACK_RESISTANCE,
            SPIRIT_CLOTH_REPAIR, asset("royal_guard_robes"));
    /** Arrancar jacket and hakama (Las Noches loot). Equipment asset {@code bleachmod:arrancar_uniform}. */
    public static final ArmorMaterial ARRANCAR_MATERIAL = new ArmorMaterial(PathStats.ARRANCAR_DURABILITY,
            Map.of(ArmorType.HELMET, 0, ArmorType.CHESTPLATE, PathStats.ARRANCAR_CHEST, ArmorType.LEGGINGS, PathStats.ARRANCAR_LEGS,
                    ArmorType.BOOTS, 0, ArmorType.BODY, 0),
            PathStats.ARRANCAR_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, PathStats.ARRANCAR_TOUGHNESS, 0f, SPIRIT_CLOTH_REPAIR,
            asset("arrancar_uniform"));

    // ------------------------------------------------------------------ armour sets (Design/Expansion.md section 6)

    /** Hollow Fragments mend Hollow Bone. Tag file: data/bleachmod/tags/item/repairs_hollow_bone.json. */
    private static final TagKey<Item> HOLLOW_BONE_REPAIR = TagKey.create(Registries.ITEM, BleachMod.id("repairs_hollow_bone"));
    /** Adjuchas Fangs mend Adjuchas Hide. Tag file: data/bleachmod/tags/item/repairs_adjuchas_hide.json. */
    private static final TagKey<Item> ADJUCHAS_REPAIR = TagKey.create(Registries.ITEM, BleachMod.id("repairs_adjuchas_hide"));

    /** Academy Uniform: kosode and hakama. Equipment asset {@code bleachmod:academy_uniform}. */
    public static final ArmorMaterial ACADEMY_MATERIAL = new ArmorMaterial(CombatStats.ACADEMY_DURABILITY,
            Map.of(ArmorType.HELMET, 0, ArmorType.CHESTPLATE, CombatStats.ACADEMY_CHEST, ArmorType.LEGGINGS, CombatStats.ACADEMY_LEGS,
                    ArmorType.BOOTS, 0, ArmorType.BODY, 0),
            CombatStats.ACADEMY_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, 0f, 0f, ItemTags.WOOL, asset("academy_uniform"));
    /** Hollow Bone. Equipment asset {@code bleachmod:hollow_bone}. */
    public static final ArmorMaterial HOLLOW_BONE_MATERIAL = new ArmorMaterial(CombatStats.BONE_DURABILITY,
            Map.of(ArmorType.HELMET, CombatStats.BONE_HEAD, ArmorType.CHESTPLATE, CombatStats.BONE_CHEST, ArmorType.LEGGINGS, CombatStats.BONE_LEGS,
                    ArmorType.BOOTS, CombatStats.BONE_FEET, ArmorType.BODY, 0),
            CombatStats.BONE_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_TURTLE, CombatStats.BONE_TOUGHNESS, 0f, HOLLOW_BONE_REPAIR,
            asset("hollow_bone"));
    /** Onmitsukido Garb (loot only). Equipment asset {@code bleachmod:onmitsukido}. */
    public static final ArmorMaterial ONMITSU_MATERIAL = new ArmorMaterial(CombatStats.ONMITSU_DURABILITY,
            Map.of(ArmorType.HELMET, CombatStats.ONMITSU_HEAD, ArmorType.CHESTPLATE, CombatStats.ONMITSU_CHEST,
                    ArmorType.LEGGINGS, CombatStats.ONMITSU_LEGS, ArmorType.BOOTS, CombatStats.ONMITSU_FEET, ArmorType.BODY, 0),
            CombatStats.ONMITSU_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, 0f, 0f, SPIRIT_CLOTH_REPAIR, asset("onmitsukido"));
    /** Kido Corps Robes (loot only). Equipment asset {@code bleachmod:kido_corps}. */
    public static final ArmorMaterial KIDO_MATERIAL = new ArmorMaterial(CombatStats.KIDO_DURABILITY,
            Map.of(ArmorType.HELMET, CombatStats.KIDO_HEAD, ArmorType.CHESTPLATE, CombatStats.KIDO_CHEST,
                    ArmorType.LEGGINGS, CombatStats.KIDO_LEGS, ArmorType.BOOTS, 0, ArmorType.BODY, 0),
            CombatStats.KIDO_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, 0f, 0f, SPIRIT_CLOTH_REPAIR, asset("kido_corps"));
    /** Adjuchas Hide. Equipment asset {@code bleachmod:adjuchas_hide}. */
    public static final ArmorMaterial ADJUCHAS_MATERIAL = new ArmorMaterial(CombatStats.ADJUCHAS_DURABILITY,
            Map.of(ArmorType.HELMET, CombatStats.ADJUCHAS_HEAD, ArmorType.CHESTPLATE, CombatStats.ADJUCHAS_CHEST,
                    ArmorType.LEGGINGS, CombatStats.ADJUCHAS_LEGS, ArmorType.BOOTS, CombatStats.ADJUCHAS_FEET, ArmorType.BODY, 0),
            CombatStats.ADJUCHAS_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, CombatStats.ADJUCHAS_TOUGHNESS, 0f, ADJUCHAS_REPAIR,
            asset("adjuchas_hide"));
    /** Hierro Plates mend Hierro. Tag file: data/bleachmod/tags/item/repairs_hierro.json. */
    private static final TagKey<Item> HIERRO_REPAIR = TagKey.create(Registries.ITEM, BleachMod.id("repairs_hierro"));
    /** Hierro (Expansion.md 21.1): bone-white, forged from Hierro Plates. Equipment asset {@code bleachmod:hierro}. */
    public static final ArmorMaterial HIERRO_MATERIAL = new ArmorMaterial(CombatStats.HIERRO_DURABILITY,
            Map.of(ArmorType.HELMET, CombatStats.HIERRO_HEAD, ArmorType.CHESTPLATE, CombatStats.HIERRO_CHEST,
                    ArmorType.LEGGINGS, CombatStats.HIERRO_LEGS, ArmorType.BOOTS, CombatStats.HIERRO_FEET, ArmorType.BODY, 0),
            CombatStats.HIERRO_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_NETHERITE, CombatStats.HIERRO_TOUGHNESS, 0f, HIERRO_REPAIR,
            asset("hierro"));
    /** Urahara's outfit: hat, haori over a green samue, trousers, geta (Urahara Shop loot). Equipment asset {@code bleachmod:urahara}. */
    public static final ArmorMaterial URAHARA_MATERIAL = new ArmorMaterial(CombatStats.URAHARA_DURABILITY,
            Map.of(ArmorType.HELMET, CombatStats.URAHARA_HEAD, ArmorType.CHESTPLATE, CombatStats.URAHARA_CHEST,
                    ArmorType.LEGGINGS, CombatStats.URAHARA_LEGS, ArmorType.BOOTS, CombatStats.URAHARA_FEET, ArmorType.BODY, 0),
            CombatStats.URAHARA_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, 0f, 0f, ItemTags.WOOL, asset("urahara"));

    // ------------------------------------------------------------------ swords

    public static final DeferredItem<AsauchiItem> ASAUCHI = tab(REGISTER.registerItem("asauchi", AsauchiItem::new,
            p -> sword(p, CombatStats.ASAUCHI_DAMAGE, CombatStats.ASAUCHI_SPEED).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<ZanpakutoItem> ZANPAKUTO_SEALED = tab(REGISTER.registerItem("zanpakuto_sealed",
            p -> new ZanpakutoItem(p, ZanpakutoItem.SEALED, ZanpakutoSpirit.ZANGETSU),
            p -> sword(p, CombatStats.SEALED_DAMAGE, CombatStats.SEALED_SPEED).rarity(Rarity.RARE)));
    public static final DeferredItem<ZanpakutoItem> ZANGETSU = tab(REGISTER.registerItem("zangetsu",
            p -> new ZanpakutoItem(p, ZanpakutoItem.SHIKAI, ZanpakutoSpirit.ZANGETSU),
            p -> sword(p, CombatStats.SHIKAI_DAMAGE, CombatStats.SHIKAI_SPEED).rarity(Rarity.RARE)));
    public static final DeferredItem<ZanpakutoItem> TENSA_ZANGETSU = tab(REGISTER.registerItem("tensa_zangetsu",
            p -> new ZanpakutoItem(p, ZanpakutoItem.BANKAI, ZanpakutoSpirit.ZANGETSU),
            p -> sword(p, CombatStats.BANKAI_DAMAGE, CombatStats.BANKAI_SPEED).rarity(Rarity.EPIC)));

    /** Every spirit's three forms, by {@link ZanpakutoItem#SEALED} / SHIKAI / BANKAI. Zangetsu uses the items above. */
    private static final Map<ZanpakutoSpirit, List<DeferredItem<ZanpakutoItem>>> SWORDS = registerSpiritSwords();

    // ------------------------------------------------------------------ worn

    /** Worn on the head it draws its own item model on the face (no equipment asset). */
    public static final DeferredItem<Item> HOLLOW_MASK = tab(REGISTER.registerSimpleItem("hollow_mask",
            p -> p.stacksTo(1).rarity(Rarity.EPIC).fireResistant().equippable(EquipmentSlot.HEAD)));
    /**
     * Reiatsu Goggles (Design/MobAttacks.md section 6): an Urahara Shop gadget, craftable. Head slot, no armour; the
     * worn look is a GeckoLib model ({@link GeoArmor}). The equipment asset only stops the game drawing the item itself
     * on the head. What it does while worn: {@link Goggles}.
     */
    public static final DeferredItem<Item> REIATSU_GOGGLES = tab(REGISTER.<Item>registerItem("reiatsu_goggles", GogglesItem::new,
            p -> p.stacksTo(1).rarity(Rarity.UNCOMMON).component(DataComponents.EQUIPPABLE, Equippable.builder(EquipmentSlot.HEAD)
                    .setEquipSound(SoundEvents.ARMOR_EQUIP_LEATHER).setAsset(asset("reiatsu_goggles")).build())));
    public static final DeferredItem<Item> SHIHAKUSHO_KOSODE = tab(REGISTER.<Item>registerItem("shihakusho_kosode", GeoArmorItem::new,
            p -> p.humanoidArmor(SHIHAKUSHO_MATERIAL, ArmorType.CHESTPLATE)));
    public static final DeferredItem<Item> SHIHAKUSHO_HAKAMA = tab(REGISTER.<Item>registerItem("shihakusho_hakama", GeoArmorItem::new,
            p -> p.humanoidArmor(SHIHAKUSHO_MATERIAL, ArmorType.LEGGINGS)));
    public static final DeferredItem<Item> SHIHAKUSHO_WARAJI = tab(REGISTER.<Item>registerItem("shihakusho_waraji", GeoArmorItem::new,
            p -> p.humanoidArmor(SHIHAKUSHO_MATERIAL, ArmorType.BOOTS)));

    // ------------------------------------------------------------------ consumables

    public static final DeferredItem<CatalystItem> REISHI_CRYSTAL = tab(REGISTER.registerItem("reishi_crystal",
            p -> new CatalystItem(p, CombatStats.IMPRINT_REISHI_CRYSTAL, CombatStats.AFFINITY_REISHI_CRYSTAL), p -> p.rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<SpiritThreadItem> SPIRIT_THREAD = tab(REGISTER.registerItem("spirit_thread",
            SpiritThreadItem::new, p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<CatalystItem> TEMPERING_STONE = tab(REGISTER.registerItem("tempering_stone",
            p -> new CatalystItem(p, CombatStats.IMPRINT_TEMPERING_STONE, CombatStats.AFFINITY_TEMPERING_STONE), p -> p.stacksTo(16).rarity(Rarity.RARE)));
    public static final DeferredItem<TenshintaiItem> TENSHINTAI = tab(REGISTER.registerItem("tenshintai",
            TenshintaiItem::new, p -> p.stacksTo(1).rarity(Rarity.EPIC)));

    // ------------------------------------------------------------------ Soul Reaper tools (Design/Zanpakuto.md)

    public static final DeferredItem<NameSlipItem> NAME_SLIP = tab(REGISTER.registerItem("name_slip", NameSlipItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE)));
    public static final DeferredItem<SoulCandyItem> SOUL_CANDY = tab(REGISTER.registerItem("soul_candy", SoulCandyItem::new,
            p -> p.food(new FoodProperties(1, 0.1f, true), Consumables.defaultFood().consumeSeconds(0.8f).build())
                    .useCooldown(CombatStats.SOUL_CANDY_COOLDOWN_SECONDS).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<SubstituteBadgeItem> SUBSTITUTE_BADGE = tab(REGISTER.registerItem("substitute_badge",
            SubstituteBadgeItem::new, p -> p.stacksTo(1).rarity(Rarity.EPIC).useCooldown(CombatStats.BADGE_COOLDOWN_SECONDS)));
    public static final DeferredItem<KikanshinkiItem> KIKANSHINKI = tab(REGISTER.registerItem("kikanshinki", KikanshinkiItem::new,
            p -> p.durability(CombatStats.KIKANSHINKI_USES).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<Item> REISHI_DUST = tab(REGISTER.registerSimpleItem("reishi_dust"));

    // ------------------------------------------------------------------ Hollow drops

    public static final DeferredItem<Item> HOLLOW_FRAGMENT = tab(REGISTER.registerSimpleItem("hollow_fragment"));
    public static final DeferredItem<Item> MENOS_SHARD = tab(REGISTER.registerSimpleItem("menos_shard", p -> p.rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<Item> ADJUCHAS_FANG = tab(REGISTER.registerSimpleItem("adjuchas_fang", p -> p.rarity(Rarity.RARE)));
    public static final DeferredItem<Item> VASTO_CORE = tab(REGISTER.registerSimpleItem("vasto_core", p -> p.rarity(Rarity.EPIC)));

    // ------------------------------------------------------------------ Quincy (Design/Paths.md)

    public static final DeferredItem<QuincyCrossItem> QUINCY_CROSS = tab(REGISTER.registerItem("quincy_cross", QuincyCrossItem::new,
            p -> p.stacksTo(1).rarity(Rarity.EPIC)));
    /** Reishi bows: exist only while held in the main hand (see {@link ReishiBowItem}); not in the tab. */
    public static final DeferredItem<ReishiBowItem> KOJAKU = REGISTER.registerItem("kojaku", ReishiBowItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE));
    public static final DeferredItem<ReishiBowItem> GINREI_KOJAKU = REGISTER.registerItem("ginrei_kojaku", ReishiBowItem::new,
            p -> p.stacksTo(1).rarity(Rarity.EPIC));
    public static final DeferredItem<SeeleSchneiderItem> SEELE_SCHNEIDER = tab(REGISTER.registerItem("seele_schneider",
            SeeleSchneiderItem::new, p -> sword(p, PathStats.SEELE_SCHNEIDER_DAMAGE, PathStats.SEELE_SCHNEIDER_SPEED)
                    .durability(PathStats.SEELE_SCHNEIDER_DURABILITY).rarity(Rarity.RARE)));
    /** The empty base tube the four spell tubes are crafted from (Design/Expansion.md section 14). */
    public static final DeferredItem<GintoItem> GINTO = tab(REGISTER.registerItem("ginto", p -> new GintoItem(p, null),
            p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));
    /** The base tube filled with Reishi at a water source ({@link GintoItem}); the spell tubes are crafted from it. */
    public static final DeferredItem<GintoItem> GINTO_FILLED = tab(REGISTER.registerItem("ginto_filled", p -> new GintoItem(p, null, true),
            p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<GintoItem> GINTO_HEIZEN = ginto("ginto_heizen", GintoSpell.HEIZEN);
    public static final DeferredItem<GintoItem> GINTO_GRITZ = ginto("ginto_gritz", GintoSpell.GRITZ);
    public static final DeferredItem<GintoItem> GINTO_WOLKE = ginto("ginto_wolke", GintoSpell.WOLKE);
    public static final DeferredItem<GintoItem> GINTO_SPRENGER = ginto("ginto_sprenger", GintoSpell.SPRENGER);
    public static final DeferredItem<Item> QUINCY_MANTLE = tab(REGISTER.<Item>registerItem("quincy_mantle", GeoArmorItem::new,
            p -> p.humanoidArmor(QUINCY_UNIFORM_MATERIAL, ArmorType.HELMET)));
    public static final DeferredItem<Item> QUINCY_TUNIC = tab(REGISTER.<Item>registerItem("quincy_tunic", GeoArmorItem::new,
            p -> p.humanoidArmor(QUINCY_UNIFORM_MATERIAL, ArmorType.CHESTPLATE)));
    public static final DeferredItem<Item> QUINCY_TROUSERS = tab(REGISTER.<Item>registerItem("quincy_trousers", GeoArmorItem::new,
            p -> p.humanoidArmor(QUINCY_UNIFORM_MATERIAL, ArmorType.LEGGINGS)));

    // ------------------------------------------------------------------ Fullbringer

    public static final DeferredItem<MementoItem> MEMENTO = tab(REGISTER.registerItem("memento", MementoItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE)));
    public static final DeferredItem<FullbringFocusItem> FULLBRING_FOCUS = tab(REGISTER.registerItem("fullbring_focus",
            FullbringFocusItem::new, p -> p.stacksTo(1).rarity(Rarity.EPIC).fireResistant()));

    // ------------------------------------------------------------------ Hollow (Design/Paths.md, "Hollow (Arrancar)"); never craftable

    /** A Human with no path uses it to start the Encroachment ({@link Hollow#startEncroachment}). Loot only. */
    public static final DeferredItem<BrokenChainItem> BROKEN_CHAIN = tab(REGISTER.registerItem("broken_chain", BrokenChainItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE)));
    /** The Hollow's own mask: soul-bound, kept on death, must be carried; "Mask Remnant" from stage 3. A charm. */
    public static final DeferredItem<BoundMaskItem> BOUND_MASK = tab(REGISTER.registerItem("bound_mask", BoundMaskItem::new,
            p -> p.stacksTo(1).rarity(Rarity.EPIC).fireResistant()));
    /** The Sealed Blade: drawn into the main hand with the release key like Kojaku; never loot, not a Zanpakuto. */
    public static final DeferredItem<SealedBladeItem> ARRANCAR_ZANPAKUTO = tab(REGISTER.registerItem("arrancar_zanpakuto", SealedBladeItem::new,
            p -> sword(p, PathStats.SEALED_BLADE_DAMAGE, PathStats.SEALED_BLADE_SPEED).rarity(Rarity.EPIC)));

    // ------------------------------------------------------------------ faction gear (Design/Factions.md, Dimensions.md); never craftable

    public static final DeferredItem<Item> CAPTAINS_HAORI = tab(REGISTER.<Item>registerItem("captains_haori", GeoArmorItem::new,
            p -> p.humanoidArmor(HAORI_MATERIAL, ArmorType.CHESTPLATE).rarity(Rarity.EPIC)));
    /**
     * An armband: +2 armour in the off hand or the chest slot (draws nothing on the body), or from a charm slot; +20 max
     * Reiatsu wherever it is worn ({@link CharmEffects}).
     */
    public static final DeferredItem<CharmItem> LIEUTENANTS_BADGE = tab(REGISTER.registerItem("lieutenants_badge", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE).equippable(EquipmentSlot.CHEST).attributes(ItemAttributeModifiers.builder()
                    .add(Attributes.ARMOR, new AttributeModifier(BleachMod.id("lieutenants_badge_offhand"), PathStats.BADGE_ARMOR,
                            AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.OFFHAND)
                    .add(Attributes.ARMOR, new AttributeModifier(BleachMod.id("lieutenants_badge_chest"), PathStats.BADGE_ARMOR,
                            AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.CHEST)
                    .build())));
    /**
     * Kenpachi's eyepatch: the trophy of the first win against him (the Entity lane gives it by this id). In a charm
     * slot: -25% max Reiatsu, +25% melee damage.
     */
    public static final DeferredItem<CharmItem> KENPACHI_EYEPATCH = tab(REGISTER.registerItem("kenpachi_eyepatch", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.EPIC)));
    /** Espada Sigils by Espada number; four open the Las Noches vault. Each is also a charm. */
    private static final Map<Integer, DeferredItem<Item>> ESPADA_SIGILS = registerSigils(6, 5, 4, 1);
    public static final DeferredItem<CharmItem> HOGYOKU = tab(REGISTER.registerItem("hogyoku", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.EPIC).fireResistant()));

    // ------------------------------------------------------------------ charms (Design/Expansion.md section 1)

    /** Hollows notice the wearer from half the distance. Read by the Creature lane by id. */
    public static final DeferredItem<CharmItem> BONE_CHARM = tab(REGISTER.registerItem("bone_charm", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.UNCOMMON)));
    /** No grudge Hollow rises from the wearer's kills. Read by the Creature lane by id. */
    public static final DeferredItem<CharmItem> REISHI_WARD = tab(REGISTER.registerItem("reishi_ward", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE)));
    /** Keeps one random charm on death, then breaks. Done by the Systems lane's charm code, by this id. */
    public static final DeferredItem<CharmItem> SOUL_CHAIN_LINK = tab(REGISTER.registerItem("soul_chain_link", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.EPIC)));

    // ------------------------------------------------------------------ armour sets (Design/Expansion.md section 6)

    public static final DeferredItem<Item> ACADEMY_KOSODE = armor("academy_kosode", ACADEMY_MATERIAL, ArmorType.CHESTPLATE, Rarity.COMMON);
    public static final DeferredItem<Item> ACADEMY_HAKAMA = armor("academy_hakama", ACADEMY_MATERIAL, ArmorType.LEGGINGS, Rarity.COMMON);
    public static final DeferredItem<Item> BONE_HELM = armor("bone_helm", HOLLOW_BONE_MATERIAL, ArmorType.HELMET, Rarity.UNCOMMON);
    public static final DeferredItem<Item> BONE_CUIRASS = armor("bone_cuirass", HOLLOW_BONE_MATERIAL, ArmorType.CHESTPLATE, Rarity.UNCOMMON);
    public static final DeferredItem<Item> BONE_GREAVES = armor("bone_greaves", HOLLOW_BONE_MATERIAL, ArmorType.LEGGINGS, Rarity.UNCOMMON);
    public static final DeferredItem<Item> BONE_SABATONS = armor("bone_sabatons", HOLLOW_BONE_MATERIAL, ArmorType.BOOTS, Rarity.UNCOMMON);
    public static final DeferredItem<Item> ONMITSU_HOOD = armor("onmitsu_hood", ONMITSU_MATERIAL, ArmorType.HELMET, Rarity.RARE);
    public static final DeferredItem<Item> ONMITSU_GARB = armor("onmitsu_garb", ONMITSU_MATERIAL, ArmorType.CHESTPLATE, Rarity.RARE);
    public static final DeferredItem<Item> ONMITSU_LEGGINGS = armor("onmitsu_leggings", ONMITSU_MATERIAL, ArmorType.LEGGINGS, Rarity.RARE);
    public static final DeferredItem<Item> ONMITSU_TABI = armor("onmitsu_tabi", ONMITSU_MATERIAL, ArmorType.BOOTS, Rarity.RARE);
    public static final DeferredItem<Item> KIDO_HOOD = armor("kido_hood", KIDO_MATERIAL, ArmorType.HELMET, Rarity.RARE);
    public static final DeferredItem<Item> KIDO_ROBE = armor("kido_robe", KIDO_MATERIAL, ArmorType.CHESTPLATE, Rarity.RARE);
    public static final DeferredItem<Item> KIDO_SASH = armor("kido_sash", KIDO_MATERIAL, ArmorType.LEGGINGS, Rarity.RARE);
    public static final DeferredItem<Item> ADJUCHAS_MASK = armor("adjuchas_mask", ADJUCHAS_MATERIAL, ArmorType.HELMET, Rarity.RARE);
    public static final DeferredItem<Item> ADJUCHAS_MANTLE = armor("adjuchas_mantle", ADJUCHAS_MATERIAL, ArmorType.CHESTPLATE, Rarity.RARE);
    public static final DeferredItem<Item> ADJUCHAS_LEGGINGS = armor("adjuchas_leggings", ADJUCHAS_MATERIAL, ArmorType.LEGGINGS, Rarity.RARE);
    public static final DeferredItem<Item> ADJUCHAS_CLAWS = armor("adjuchas_claws", ADJUCHAS_MATERIAL, ArmorType.BOOTS, Rarity.RARE);
    public static final DeferredItem<Item> HIERRO_HELM = armor("hierro_helm", HIERRO_MATERIAL, ArmorType.HELMET, Rarity.RARE);
    public static final DeferredItem<Item> HIERRO_CUIRASS = armor("hierro_cuirass", HIERRO_MATERIAL, ArmorType.CHESTPLATE, Rarity.RARE);
    public static final DeferredItem<Item> HIERRO_GREAVES = armor("hierro_greaves", HIERRO_MATERIAL, ArmorType.LEGGINGS, Rarity.RARE);
    public static final DeferredItem<Item> HIERRO_SABATONS = armor("hierro_sabatons", HIERRO_MATERIAL, ArmorType.BOOTS, Rarity.RARE);
    /**
     * Urahara's outfit (loot only, never crafted). All four worn: Hollows notice the wearer from three quarters of the
     * usual distance ({@link CombatHooks#noticeRangeMultiplier}). His cane is the sealed Benihime, which already exists.
     */
    public static final DeferredItem<ArtifactItem> URAHARA_HAT = outfit("urahara_hat", ArmorType.HELMET);
    public static final DeferredItem<ArtifactItem> URAHARA_HAORI = outfit("urahara_haori", ArmorType.CHESTPLATE);
    public static final DeferredItem<ArtifactItem> URAHARA_SAMUE = outfit("urahara_samue", ArmorType.LEGGINGS);
    public static final DeferredItem<ArtifactItem> URAHARA_GETA = outfit("urahara_geta", ArmorType.BOOTS);
    /** Use: a gust that shoves what stands in front of the holder back a step ({@link FoldingFanItem}). */
    public static final DeferredItem<FoldingFanItem> URAHARA_FAN = tab(REGISTER.registerItem("urahara_fan", FoldingFanItem::new,
            p -> p.durability(CombatStats.FAN_USES).useCooldown(CombatStats.FAN_COOLDOWN_SECONDS).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<RoyalFeastItem> ROYAL_FEAST =tab(REGISTER.registerItem("royal_feast", RoyalFeastItem::new,
            p -> p.rarity(Rarity.EPIC).food(new FoodProperties(PathStats.ROYAL_FEAST_NUTRITION, PathStats.ROYAL_FEAST_SATURATION, true))));
    public static final DeferredItem<Item> ROYAL_GUARD_ROBE = tab(REGISTER.<Item>registerItem("royal_guard_robe", GeoArmorItem::new,
            p -> p.humanoidArmor(ROYAL_GUARD_MATERIAL, ArmorType.CHESTPLATE).rarity(Rarity.EPIC).fireResistant()));
    public static final DeferredItem<Item> ROYAL_GUARD_HAKAMA = tab(REGISTER.<Item>registerItem("royal_guard_hakama", GeoArmorItem::new,
            p -> p.humanoidArmor(ROYAL_GUARD_MATERIAL, ArmorType.LEGGINGS).rarity(Rarity.EPIC).fireResistant()));
    public static final DeferredItem<Item> ROYAL_GUARD_ZORI = tab(REGISTER.<Item>registerItem("royal_guard_zori", GeoArmorItem::new,
            p -> p.humanoidArmor(ROYAL_GUARD_MATERIAL, ArmorType.BOOTS).rarity(Rarity.EPIC).fireResistant()));
    public static final DeferredItem<Item> ARRANCAR_JACKET = tab(REGISTER.<Item>registerItem("arrancar_jacket", GeoArmorItem::new,
            p -> p.humanoidArmor(ARRANCAR_MATERIAL, ArmorType.CHESTPLATE).rarity(Rarity.RARE)));
    public static final DeferredItem<Item> ARRANCAR_HAKAMA = tab(REGISTER.<Item>registerItem("arrancar_hakama", GeoArmorItem::new,
            p -> p.humanoidArmor(ARRANCAR_MATERIAL, ArmorType.LEGGINGS).rarity(Rarity.RARE)));
    public static final DeferredItem<Item> HOLLOW_MASK_SHARD = tab(REGISTER.registerSimpleItem("hollow_mask_shard",
            p -> p.rarity(Rarity.RARE)));

    // ------------------------------------------------------------------ Sekkiseki gear (Design/Expansion.md section 9.1)

    /** The Tentoken. Equipment asset {@code bleachmod:tentoken}; Spirit Thread mends it. */
    public static final ArmorMaterial TENTOKEN_MATERIAL = new ArmorMaterial(CombatStats.TENTOKEN_DURABILITY,
            Map.of(ArmorType.HELMET, 0, ArmorType.CHESTPLATE, CombatStats.TENTOKEN_ARMOR, ArmorType.LEGGINGS, 0, ArmorType.BOOTS, 0, ArmorType.BODY, 0),
            CombatStats.TENTOKEN_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_ELYTRA, 0f, 0f, SPIRIT_CLOTH_REPAIR, asset("tentoken"));

    /** Caja Negacion (Expansion.md 23.2): one use; boxes a non-boss mob for 30 s ({@link Negacion}). */
    public static final DeferredItem<CajaNegacionItem> CAJA_NEGACION = tab(REGISTER.registerItem("caja_negacion", CajaNegacionItem::new,
            p -> p.stacksTo(16).rarity(Rarity.RARE)));
    public static final DeferredItem<Item> SEKKISEKI_SHARD = tab(REGISTER.registerSimpleItem("sekkiseki_shard"));
    public static final DeferredItem<SekkisekiCuffsItem> SEKKISEKI_CUFFS = tab(REGISTER.registerItem("sekkiseki_cuffs", SekkisekiCuffsItem::new,
            p -> p.durability(CombatStats.CUFFS_USES).rarity(Rarity.UNCOMMON)));
    /** Not a Zanpakuto (not a {@link BladeItem}, not in {@code #bleachmod:zanpakuto}): the one-sword rule ignores it. */
    public static final DeferredItem<SekkisekiDaggerItem> SEKKISEKI_DAGGER = tab(REGISTER.registerItem("sekkiseki_dagger", SekkisekiDaggerItem::new,
            p -> weapon(p, CombatStats.DAGGER_DAMAGE, CombatStats.DAGGER_SPEED).durability(CombatStats.DAGGER_DURABILITY)
                    .component(DataComponents.WEAPON, new Weapon(1)).rarity(Rarity.UNCOMMON)));
    /** Off-hand shield: lets half of melee through; ability projectiles and Cero do nothing while raised ({@link Artifacts}). */
    public static final DeferredItem<ArtifactItem> SEKKISEKI_BUCKLER = tab(REGISTER.registerItem("sekkiseki_buckler", ArtifactItem::new,
            p -> p.durability(CombatStats.BUCKLER_DURABILITY).equippableUnswappable(EquipmentSlot.OFFHAND).rarity(Rarity.UNCOMMON)
                    .delayedComponent(DataComponents.BLOCKS_ATTACKS, context -> new BlocksAttacks(0.25f, 1f,
                            List.of(new BlocksAttacks.DamageReduction(90f, Optional.empty(), 0f, CombatStats.BUCKLER_MELEE_BLOCKED)),
                            new BlocksAttacks.ItemDamageFunction(3f, 1f, 1f), Optional.of(context.getOrThrow(DamageTypeTags.BYPASSES_SHIELD)),
                            Optional.of(SoundEvents.SHIELD_BLOCK), Optional.of(SoundEvents.SHIELD_BREAK)))
                    .component(DataComponents.BREAK_SOUND, SoundEvents.SHIELD_BREAK)));
    /** Charm: pressure felt one band less ({@link CombatHooks#pressureBandReduction}); max Reiatsu -10% ({@link FactionGear}). */
    public static final DeferredItem<CharmItem> SEKKISEKI_PENDANT = charm("sekkiseki_pendant", Rarity.UNCOMMON);

    // ------------------------------------------------------------------ craftable artifacts (section 9.3)

    /** The Heavenly Cloak: hover and glide while jump is held in the air ({@link Artifacts#tentoken}). */
    public static final DeferredItem<ArtifactItem> TENTOKEN = tab(REGISTER.<ArtifactItem>registerItem("tentoken", GeoArtifactArmorItem::new,
            p -> p.humanoidArmor(TENTOKEN_MATERIAL, ArmorType.CHESTPLATE).rarity(Rarity.EPIC)));
    /** Held: 8 damage / 2.6 speed, fists not a sword. Special key: wind burst ({@link Artifacts#shunkoBurst}). Not a Zanpakuto. */
    public static final DeferredItem<ArtifactItem> SHUNKO_WRAPS = tab(REGISTER.registerItem("shunko_wraps", ArtifactItem::new,
            p -> weapon(p, CombatStats.SHUNKO_DAMAGE, CombatStats.SHUNKO_SPEED).component(DataComponents.WEAPON, new Weapon(0)).rarity(Rarity.EPIC)));
    public static final DeferredItem<ReirakuCompassItem> REIRAKU_COMPASS = tab(REGISTER.registerItem("reiraku_compass", ReirakuCompassItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE)));
    public static final DeferredItem<RecallTalismanItem> RECALL_TALISMAN = tab(REGISTER.registerItem("recall_talisman", RecallTalismanItem::new,
            p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<SoulForgeHammerItem> SOUL_FORGE_HAMMER = tab(REGISTER.registerItem("soul_forge_hammer", SoulForgeHammerItem::new,
            p -> p.durability(CombatStats.HAMMER_USES).rarity(Rarity.RARE)));
    /** In the inventory: Reishi bow shots cost 25% less ({@link Artifacts#quiverMultiplier}). */
    public static final DeferredItem<ArtifactItem> SPIRIT_ARROW_QUIVER = tab(REGISTER.registerItem("spirit_arrow_quiver", ArtifactItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE)));

    // ------------------------------------------------------------------ more charms (section 9.4); effects in CharmEffects

    public static final DeferredItem<CharmItem> LIMITER_SEAL = charm("limiter_seal", Rarity.RARE);
    public static final DeferredItem<CharmItem> FANG_NECKLACE = charm("fang_necklace", Rarity.RARE);
    public static final DeferredItem<CharmItem> CHAPPY_KEYCHAIN = charm("chappy_keychain", Rarity.UNCOMMON);
    public static final DeferredItem<CharmItem> MASK_FRAGMENT_CHARM = charm("mask_fragment_charm", Rarity.RARE);
    /** Loot only (Roadside Shrine, Torii Shrine). */
    public static final DeferredItem<CharmItem> OMAMORI = charm("omamori", Rarity.RARE);
    /** Loot only (Seireitei barracks). */
    public static final DeferredItem<CharmItem> KENPACHI_BELLS = charm("kenpachi_bells", Rarity.EPIC);

    // ------------------------------------------------------------------ training gear (section 16)

    /** Wooden practice sword: 3 damage, never kills ({@link TrainingGear}); carries Bond like any ordinary sword. */
    public static final DeferredItem<Item> BOKKEN = tab(REGISTER.registerSimpleItem("bokken",
            p -> p.sword(ToolMaterial.WOOD, CombatStats.BOKKEN_DAMAGE_BASELINE, CombatStats.BOKKEN_SPEED_BASELINE)));
    public static final DeferredItem<TrainingDummyItem> TRAINING_DUMMY = tab(REGISTER.registerItem("training_dummy", TrainingDummyItem::new,
            p -> p.stacksTo(16)));
    /**
     * Worn in the leg slot (draws nothing on the body) or carried in a charm slot: damage -15% and speed -10% (item
     * modifiers on the legs; {@link CharmEffects} adds the same from a charm slot), spirit XP and Imprint +30%.
     */
    public static final DeferredItem<CharmItem> REIATSU_WEIGHTS = tab(REGISTER.registerItem("reiatsu_weights", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.UNCOMMON).equippable(EquipmentSlot.LEGS).attributes(ItemAttributeModifiers.builder()
                    .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(BleachMod.id("reiatsu_weights_damage"), CombatStats.WEIGHTS_DAMAGE,
                            AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL), EquipmentSlotGroup.LEGS)
                    .add(Attributes.MOVEMENT_SPEED, new AttributeModifier(BleachMod.id("reiatsu_weights_speed"), CombatStats.WEIGHTS_SPEED,
                            AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL), EquipmentSlotGroup.LEGS)
                    .build())));

    // ------------------------------------------------------------------ bone craft (section 17)

    /** Iron-level, fast, low durability; Hollow Fragments mend it. */
    public static final ToolMaterial BONE_TOOL_MATERIAL = new ToolMaterial(BlockTags.INCORRECT_FOR_IRON_TOOL, CombatStats.BONE_TOOL_DURABILITY,
            CombatStats.BONE_TOOL_SPEED, CombatStats.BONE_TOOL_DAMAGE_BONUS, CombatStats.BONE_TOOL_ENCHANTABILITY, HOLLOW_BONE_REPAIR);
    /** Fast, 4 damage; Hollows it kills drop 20% more Hollow Fragments ({@link BoneCraft}). */
    public static final DeferredItem<Item> BONE_KNIFE = tab(REGISTER.registerSimpleItem("bone_knife",
            p -> weapon(p, CombatStats.BONE_KNIFE_DAMAGE, CombatStats.BONE_KNIFE_SPEED).durability(CombatStats.BONE_TOOL_DURABILITY)
                    .repairable(HOLLOW_BONE_REPAIR).enchantable(CombatStats.BONE_TOOL_ENCHANTABILITY).component(DataComponents.WEAPON, new Weapon(1))));
    public static final DeferredItem<BoneSpearItem> BONE_SPEAR = tab(REGISTER.registerItem("bone_spear", BoneSpearItem::new,
            p -> weapon(p, CombatStats.BONE_SPEAR_MELEE_DAMAGE, CombatStats.BONE_SPEAR_SPEED).durability(CombatStats.BONE_TOOL_DURABILITY)
                    .repairable(HOLLOW_BONE_REPAIR).enchantable(CombatStats.BONE_TOOL_ENCHANTABILITY).component(DataComponents.WEAPON, new Weapon(1))));
    /** Bone tools mine 25% faster in Hueco Mundo ({@link BoneCraft}). Attack numbers are iron's. */
    public static final DeferredItem<Item> BONE_PICKAXE = tab(REGISTER.registerSimpleItem("bone_pickaxe",
            p -> p.pickaxe(BONE_TOOL_MATERIAL, 1.0f, -2.8f)));
    public static final DeferredItem<Item> BONE_AXE = tab(REGISTER.registerSimpleItem("bone_axe",
            p -> p.axe(BONE_TOOL_MATERIAL, 6.0f, -3.1f)));
    public static final DeferredItem<Item> BONE_SHOVEL = tab(REGISTER.registerSimpleItem("bone_shovel",
            p -> p.shovel(BONE_TOOL_MATERIAL, 1.5f, -3.0f)));
    public static final DeferredItem<MenosHideBundleItem> MENOS_HIDE_BUNDLE = tab(REGISTER.registerItem("menos_hide_bundle",
            MenosHideBundleItem::new, p -> p.stacksTo(1).rarity(Rarity.UNCOMMON)));

    // ------------------------------------------------------------------ projectile display items (not in the tab)

    public static final DeferredItem<Item> GETSUGA_TENSHO = REGISTER.registerSimpleItem("getsuga_tensho");
    public static final DeferredItem<Item> GETSUGA_TENSHO_BLACK = REGISTER.registerSimpleItem("getsuga_tensho_black");
    public static final DeferredItem<Item> CERO = REGISTER.registerSimpleItem("cero");
    public static final DeferredItem<Item> CERO_GREEN = REGISTER.registerSimpleItem("cero_green");
    public static final DeferredItem<Item> CERO_BLACK = REGISTER.registerSimpleItem("cero_black");
    public static final DeferredItem<Item> ACID_SPIT = REGISTER.registerSimpleItem("acid_spit");
    public static final DeferredItem<Item> LEECH_BOMB = REGISTER.registerSimpleItem("leech_bomb");
    public static final DeferredItem<Item> ICE_DRAGON = REGISTER.registerSimpleItem("ice_dragon");
    public static final DeferredItem<Item> RYUSENKA = REGISTER.registerSimpleItem("ryusenka");
    public static final DeferredItem<Item> FLAME_WAVE = REGISTER.registerSimpleItem("flame_wave");
    public static final DeferredItem<Item> NAKE = REGISTER.registerSimpleItem("nake");
    public static final DeferredItem<Item> HIKOTSU_TAIHO = REGISTER.registerSimpleItem("hikotsu_taiho");
    public static final DeferredItem<Item> RAIKOBEN_MISSILE = REGISTER.registerSimpleItem("raikoben_missile");
    public static final DeferredItem<Item> HEILIG_PFEIL = REGISTER.registerSimpleItem("heilig_pfeil");
    public static final DeferredItem<Item> BRINGER_BLAST = REGISTER.registerSimpleItem("bringer_blast");
    public static final DeferredItem<Item> BRINGER_BLADE = REGISTER.registerSimpleItem("bringer_blade");
    public static final DeferredItem<Item> BALA = REGISTER.registerSimpleItem("bala");
    public static final DeferredItem<Item> LUZ_DE_LA_LUNA = REGISTER.registerSimpleItem("luz_de_la_luna");
    public static final DeferredItem<Item> GRAN_REY_CERO = REGISTER.registerSimpleItem("gran_rey_cero");
    /** Kido Hado 31 Shakkaho's ball (display item of ProjectileKind.SHAKKAHO). */
    public static final DeferredItem<Item> SHAKKAHO = REGISTER.registerSimpleItem("shakkaho");

    static {
        ModTab.setIcon(ZANGETSU);
    }

    /** Called from {@link CombatInit} so this class (and its static registrations) loads in time. */
    static void init() {
    }

    /** The item of a spirit's form ({@link ZanpakutoItem#SEALED}, SHIKAI or BANKAI). */
    public static ZanpakutoItem sword(ZanpakutoSpirit spirit, int form) {
        return SWORDS.get(spirit).get(Math.clamp(form, ZanpakutoItem.SEALED, ZanpakutoItem.BANKAI)).get();
    }

    private static Map<ZanpakutoSpirit, List<DeferredItem<ZanpakutoItem>>> registerSpiritSwords() {
        Map<ZanpakutoSpirit, List<DeferredItem<ZanpakutoItem>>> map = new EnumMap<>(ZanpakutoSpirit.class);
        map.put(ZanpakutoSpirit.ZANGETSU, List.of(ZANPAKUTO_SEALED, ZANGETSU, TENSA_ZANGETSU));
        for (ZanpakutoSpirit spirit : ZanpakutoSpirit.values()) {
            if (spirit == ZanpakutoSpirit.ZANGETSU) {
                continue;
            }
            DeferredItem<ZanpakutoItem> sealed = spiritSword(spirit, ZanpakutoItem.SEALED, Rarity.RARE);
            DeferredItem<ZanpakutoItem> shikai = spiritSword(spirit, ZanpakutoItem.SHIKAI, Rarity.RARE);
            DeferredItem<ZanpakutoItem> bankai = spiritSword(spirit, ZanpakutoItem.BANKAI, Rarity.EPIC);
            map.put(spirit, List.of(sealed, shikai, bankai));
        }
        return map;
    }

    private static DeferredItem<ZanpakutoItem> spiritSword(ZanpakutoSpirit spirit, int form, Rarity rarity) {
        return tab(REGISTER.registerItem(spirit.itemId(form), p -> new ZanpakutoItem(p, form, spirit),
                p -> sword(p, spirit.damage(form), spirit.speed(form)).rarity(rarity)));
    }

    /** The Espada Sigil of an Espada number (6, 5, 4 or 1), or null for any other number. */
    public static @Nullable Item espadaSigil(int number) {
        DeferredItem<Item> sigil = ESPADA_SIGILS.get(number);
        return sigil == null ? null : sigil.get();
    }

    private static Map<Integer, DeferredItem<Item>> registerSigils(int... numbers) {
        Map<Integer, DeferredItem<Item>> map = new LinkedHashMap<>();
        for (int number : numbers) {
            map.put(number, tab(REGISTER.<Item>registerItem("espada_sigil_" + number, CharmItem::new, p -> p.stacksTo(16).rarity(Rarity.EPIC))));
        }
        return map;
    }

    private static DeferredItem<Item> armor(String id, ArmorMaterial material, ArmorType type, Rarity rarity) {
        return tab(REGISTER.<Item>registerItem(id, GeoArmorItem::new, p -> p.humanoidArmor(material, type).rarity(rarity)));
    }

    /** A piece of Urahara's outfit: armour that also shows the outfit's tooltip line ({@link ArtifactItem}). */
    private static DeferredItem<ArtifactItem> outfit(String id, ArmorType type) {
        return tab(REGISTER.<ArtifactItem>registerItem(id, GeoArtifactArmorItem::new, p -> p.humanoidArmor(URAHARA_MATERIAL, type).rarity(Rarity.RARE)));
    }

    private static ResourceKey<EquipmentAsset> asset(String id) {
        return ResourceKey.create(EquipmentAssets.ROOT_ID, BleachMod.id(id));
    }

    private static <I extends Item> DeferredItem<I> tab(DeferredItem<I> item) {
        return ModTab.add(item);
    }

    private static DeferredItem<GintoItem> ginto(String id, GintoSpell spell) {
        return tab(REGISTER.registerItem(id, p -> new GintoItem(p, spell),
                p -> p.stacksTo(16).rarity(Rarity.UNCOMMON).useCooldown(PathStats.GINTO_COOLDOWN_SECONDS)));
    }

    private static DeferredItem<CharmItem> charm(String id, Rarity rarity) {
        return tab(REGISTER.registerItem(id, CharmItem::new, p -> p.stacksTo(1).rarity(rarity)));
    }

    /** A one-handed weapon that is not a sword of the soul: given damage and speed, durability set by the caller. */
    private static Item.Properties weapon(Item.Properties p, float damage, float speed) {
        return p.stacksTo(1)
                .attributes(ItemAttributeModifiers.builder()
                        .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(Item.BASE_ATTACK_DAMAGE_ID,
                                damage - CombatStats.PLAYER_BASE_DAMAGE, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                        .add(Attributes.ATTACK_SPEED, new AttributeModifier(Item.BASE_ATTACK_SPEED_ID,
                                speed - CombatStats.PLAYER_BASE_SPEED, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                        .build());
    }

    /**
     * A sword with the given total attack damage and attack speed (as shown in the tooltip). Never breaks, so the
     * Imprint and owner are never lost. Enchantable.
     */
    private static Item.Properties sword(Item.Properties p, float damage, float speed) {
        return p.stacksTo(1)
                .enchantable(CombatStats.SWORD_ENCHANTABILITY)
                .component(DataComponents.WEAPON, new Weapon(0))
                .attributes(ItemAttributeModifiers.builder()
                        .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(Item.BASE_ATTACK_DAMAGE_ID,
                                damage - CombatStats.PLAYER_BASE_DAMAGE, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                        .add(Attributes.ATTACK_SPEED, new AttributeModifier(Item.BASE_ATTACK_SPEED_ID,
                                speed - CombatStats.PLAYER_BASE_SPEED, AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
                        .build());
    }

    private CombatItems() {
    }
}
