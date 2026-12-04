package com.bleachmod.goods;

import java.util.Map;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CharmItem;
import com.bleachmod.combat.GeoArmorItem;
import com.bleachmod.core.ModTab;
import com.mojang.serialization.Codec;

import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.item.consume_effects.ApplyStatusEffectsConsumeEffect;
import net.minecraft.world.item.consume_effects.RemoveStatusEffectsConsumeEffect;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Items of the goods: food, crops, utility and decoration (Design/Expansion.md section 8). */
public final class GoodsItems {
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);
    static final DeferredRegister.DataComponents COMPONENTS =
            DeferredRegister.createDataComponents(Registries.DATA_COMPONENT_TYPE, BleachMod.MODID);

    /** On a Zanpakuto: the game time until which the Fang Whetstone's +2 attack damage lasts. */
    public static final Supplier<DataComponentType<Long>> SHARPENED_UNTIL = COMPONENTS.registerComponentType("sharpened_until",
            b -> b.persistent(Codec.LONG).networkSynchronized(ByteBufCodecs.VAR_LONG));

    /** On an iron kettle item: the game time until which its water is still hot enough for the teapot. */
    public static final Supplier<DataComponentType<Long>> HOT_UNTIL = COMPONENTS.registerComponentType("hot_until",
            b -> b.persistent(Codec.LONG).networkSynchronized(ByteBufCodecs.VAR_LONG));
    /** On a cup of bitter tea: the blend it was stewed from ({@link TeaBlend} id). */
    public static final Supplier<DataComponentType<String>> TEA_BLEND = COMPONENTS.registerComponentType("tea_blend",
            b -> b.persistent(Codec.STRING).networkSynchronized(ByteBufCodecs.STRING_UTF8));

    /** Menos Cloak: chest only. Equipment asset {@code bleachmod:menos_cloak}. */
    public static final ArmorMaterial MENOS_CLOAK_MATERIAL = new ArmorMaterial(GoodsStats.MENOS_CLOAK_DURABILITY,
            Map.of(ArmorType.HELMET, 0, ArmorType.CHESTPLATE, GoodsStats.MENOS_CLOAK_ARMOR, ArmorType.LEGGINGS, 0, ArmorType.BOOTS, 0,
                    ArmorType.BODY, 0),
            GoodsStats.MENOS_CLOAK_ENCHANTABILITY, SoundEvents.ARMOR_EQUIP_LEATHER, 0f, 0f, ItemTags.WOOL,
            ResourceKey.create(EquipmentAssets.ROOT_ID, BleachMod.id("menos_cloak")));

    // ------------------------------------------------------------------ rice and food

    /** Seed and grain at once: plants the rice crop, cooks into Cooked Rice. */
    public static final DeferredItem<BlockItem> RICE = tab(ITEMS.registerItem("rice",
            p -> new BlockItem(GoodsBlocks.RICE_CROP.get(), p), p -> p.useItemDescriptionPrefix()));
    public static final DeferredItem<GoodsFoodItem> COOKED_RICE = tab(ITEMS.registerItem("cooked_rice",
            p -> new GoodsFoodItem(p, GoodsStats.COOKED_RICE_REIATSU, 0),
            p -> p.food(new FoodProperties(GoodsStats.COOKED_RICE_NUTRITION, GoodsStats.COOKED_RICE_SATURATION, false))));
    public static final DeferredItem<GoodsFoodItem> ONIGIRI = tab(ITEMS.registerItem("onigiri",
            p -> new GoodsFoodItem(p, GoodsStats.ONIGIRI_REIATSU, 0),
            p -> p.food(new FoodProperties(GoodsStats.ONIGIRI_NUTRITION, GoodsStats.ONIGIRI_SATURATION, false))));
    public static final DeferredItem<GoodsFoodItem> TAIYAKI = tab(ITEMS.registerItem("taiyaki",
            p -> new GoodsFoodItem(p, GoodsStats.TAIYAKI_REIATSU, 0),
            p -> p.food(new FoodProperties(GoodsStats.TAIYAKI_NUTRITION, GoodsStats.TAIYAKI_SATURATION, false))));
    /** Speed I for 20 s; the stick comes back. */
    public static final DeferredItem<GoodsFoodItem> DANGO = tab(ITEMS.registerItem("dango",
            p -> new GoodsFoodItem(p, GoodsStats.DANGO_REIATSU, 0),
            p -> p.food(new FoodProperties(GoodsStats.DANGO_NUTRITION, GoodsStats.DANGO_SATURATION, false), Consumables.defaultFood()
                    .onConsume(new ApplyStatusEffectsConsumeEffect(
                            new MobEffectInstance(MobEffects.SPEED,
                                    GoodsStats.DANGO_SPEED_TICKS, 0)))
                    .build()).usingConvertsTo(Items.STICK)));
    public static final DeferredItem<GoodsFoodItem> OHAGI = tab(ITEMS.registerItem("ohagi",
            p -> new GoodsFoodItem(p, GoodsStats.OHAGI_REIATSU, 0),
            p -> p.food(new FoodProperties(GoodsStats.OHAGI_NUTRITION, GoodsStats.OHAGI_SATURATION, false))));
    /** Sugared beans: Reiatsu regeneration +1 per second for 30 s. Can be eaten when full. */
    public static final DeferredItem<GoodsFoodItem> AMANATTO = tab(ITEMS.registerItem("amanatto",
            p -> new GoodsFoodItem(p, 0f, GoodsStats.AMANATTO_REGEN_SECONDS),
            p -> p.food(new FoodProperties(GoodsStats.AMANATTO_NUTRITION, GoodsStats.AMANATTO_SATURATION, true),
                    Consumables.defaultFood().consumeSeconds(0.8f).build())));

    public static final DeferredItem<FlaskItem> WATER_JUG = tab(ITEMS.registerItem("water_jug",
            p -> new FlaskItem(p, FlaskItem.Kind.WATER_JUG), p -> p.durability(GoodsStats.WATER_JUG_USES)));
    public static final DeferredItem<FlaskItem> SAKE_GOURD = tab(ITEMS.registerItem("sake_gourd",
            p -> new FlaskItem(p, FlaskItem.Kind.SAKE_GOURD), p -> p.durability(GoodsStats.SAKE_GOURD_USES).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<FlaskItem> CANDY_JAR = tab(ITEMS.registerItem("candy_jar",
            p -> new FlaskItem(p, FlaskItem.Kind.CANDY_JAR), p -> p.durability(GoodsStats.CANDY_JAR_USES).rarity(Rarity.UNCOMMON)));

    // ------------------------------------------------------------------ utility

    public static final DeferredItem<BlockItem> HOLLOW_BAIT = tab(ITEMS.registerSimpleBlockItem("hollow_bait", GoodsBlocks.HOLLOW_BAIT,
            p -> p.stacksTo(16)));
    public static final DeferredItem<FangWhetstoneItem> FANG_WHETSTONE = tab(ITEMS.registerItem("fang_whetstone",
            FangWhetstoneItem::new, p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<BlockItem> REISHI_LAMP = tab(ITEMS.registerSimpleBlockItem("reishi_lamp", GoodsBlocks.REISHI_LAMP,
            p -> p));
    public static final DeferredItem<DenreishinkiItem> DENREISHINKI = tab(ITEMS.registerItem("denreishinki", DenreishinkiItem::new,
            p -> p.stacksTo(1).useCooldown(GoodsStats.DENREISHINKI_COOLDOWN_SECONDS)));
    /** A charm: on a death that would drop the inventory, everything is kept once and the charm breaks ({@link GoodsEvents}). */
    public static final DeferredItem<CharmItem> GIGAI_CHARM = tab(ITEMS.registerItem("gigai_charm", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.EPIC)));
    public static final DeferredItem<SoulGloveItem> SOUL_GLOVE = tab(ITEMS.registerItem("soul_glove", SoulGloveItem::new,
            p -> p.durability(GoodsStats.SOUL_GLOVE_DURABILITY).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<Item> MENOS_CLOAK = tab(ITEMS.<Item>registerItem("menos_cloak", GeoArmorItem::new,
            p -> p.humanoidArmor(MENOS_CLOAK_MATERIAL, ArmorType.CHESTPLATE).rarity(Rarity.RARE)));

    // ------------------------------------------------------------------ decoration

    public static final DeferredItem<BlockItem> TATAMI = tab(ITEMS.registerSimpleBlockItem("tatami", GoodsBlocks.TATAMI, p -> p));
    public static final DeferredItem<BlockItem> PAPER_LANTERN = tab(ITEMS.registerSimpleBlockItem("paper_lantern",
            GoodsBlocks.PAPER_LANTERN, p -> p));
    public static final DeferredItem<BlockItem> DIVISION_BANNER = tab(ITEMS.registerSimpleBlockItem("division_banner",
            GoodsBlocks.DIVISION_BANNER, p -> p.stacksTo(16)));
    public static final DeferredItem<BlockItem> ZANPAKUTO_STAND = tab(ITEMS.registerSimpleBlockItem("zanpakuto_stand",
            GoodsBlocks.ZANPAKUTO_STAND, p -> p));
    public static final DeferredItem<BlockItem> KON_PLUSH = tab(ITEMS.registerSimpleBlockItem("kon_plush", GoodsBlocks.KON_PLUSH,
            p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));

    // ------------------------------------------------------------------ more crops and kitchen (Design/Expansion.md section 11)

    public static final DeferredItem<BlockItem> PERSIMMON_SAPLING = tab(ITEMS.registerSimpleBlockItem("persimmon_sapling",
            GoodsBlocks.PERSIMMON_SAPLING, p -> p));
    public static final DeferredItem<BlockItem> PERSIMMON_LEAVES = tab(ITEMS.registerSimpleBlockItem("persimmon_leaves",
            GoodsBlocks.PERSIMMON_LEAVES, p -> p));
    public static final DeferredItem<GoodsFoodItem> PERSIMMON = tab(ITEMS.registerItem("persimmon",
            p -> new GoodsFoodItem(p, 0f, 0),
            p -> p.food(new FoodProperties(GoodsStats.PERSIMMON_NUTRITION, GoodsStats.PERSIMMON_SATURATION, false))));
    /** Hoshigaki, Ichimaru's favourite: Speed I for 30 s. */
    public static final DeferredItem<GoodsFoodItem> DRIED_PERSIMMON = tab(ITEMS.registerItem("dried_persimmon",
            p -> new GoodsFoodItem(p, 0f, 0),
            p -> p.food(new FoodProperties(GoodsStats.DRIED_PERSIMMON_NUTRITION, GoodsStats.DRIED_PERSIMMON_SATURATION, false),
                    Consumables.defaultFood().onConsume(new ApplyStatusEffectsConsumeEffect(
                            new MobEffectInstance(MobEffects.SPEED, GoodsStats.DRIED_PERSIMMON_SPEED_TICKS, 0))).build())));
    /** Picked from the tea bush; also plants it. */
    public static final DeferredItem<BlockItem> TEA_LEAVES = tab(ITEMS.registerItem("tea_leaves",
            p -> new BlockItem(GoodsBlocks.TEA_BUSH.get(), p), p -> p.useItemDescriptionPrefix()));
    public static final DeferredItem<Item> DRIED_TEA = tab(ITEMS.registerSimpleItem("dried_tea", p -> p));
    /** 15 Reiatsu, clears Nausea; a slow 5 s drink. The bottle comes back. */
    public static final DeferredItem<GoodsFoodItem> GREEN_TEA = tab(ITEMS.registerItem("green_tea",
            p -> new GoodsFoodItem(p, GoodsStats.GREEN_TEA_REIATSU, 0),
            p -> p.food(new FoodProperties(1, 0.1f, true), Consumables.defaultDrink().consumeSeconds(GoodsStats.GREEN_TEA_SECONDS)
                    .onConsume(new RemoveStatusEffectsConsumeEffect(MobEffects.NAUSEA)).build())
                    .usingConvertsTo(Items.GLASS_BOTTLE).stacksTo(16)));
    /** Moon Lily tea (Expansion.md 21.1): 40 Reiatsu; a slow 5 s drink. The bottle comes back. */
    public static final DeferredItem<GoodsFoodItem> LUNAR_TEA = tab(ITEMS.registerItem("lunar_tea",
            p -> new GoodsFoodItem(p, GoodsStats.LUNAR_TEA_REIATSU, 0),
            p -> p.food(new FoodProperties(1, 0.1f, true), Consumables.defaultDrink().consumeSeconds(GoodsStats.LUNAR_TEA_SECONDS).build())
                    .usingConvertsTo(Items.GLASS_BOTTLE).stacksTo(16).rarity(Rarity.UNCOMMON)));
    /** A daikon: plants the crop, or eaten raw. */
    public static final DeferredItem<BlockItem> DAIKON = tab(ITEMS.registerItem("daikon",
            p -> new BlockItem(GoodsBlocks.DAIKON_CROP.get(), p),
            p -> p.food(new FoodProperties(GoodsStats.DAIKON_NUTRITION, GoodsStats.DAIKON_SATURATION, false)).useItemDescriptionPrefix()));
    public static final DeferredItem<GoodsFoodItem> DRIED_DAIKON = tab(ITEMS.registerItem("dried_daikon",
            p -> new GoodsFoodItem(p, 0f, 0),
            p -> p.food(new FoodProperties(GoodsStats.DRIED_DAIKON_NUTRITION, GoodsStats.DRIED_DAIKON_SATURATION, false))));
    /** Pickled daikon: for 60 s a Hollow's roar slows you half as much ({@link GoodsHooks#roarSlowMultiplier}). */
    public static final DeferredItem<GoodsFoodItem> TAKUAN = tab(ITEMS.registerItem("takuan",
            p -> new GoodsFoodItem(p, 0f, 0, GoodsFoodItem.After.TAKUAN),
            p -> p.food(new FoodProperties(GoodsStats.TAKUAN_NUTRITION, GoodsStats.TAKUAN_SATURATION, false))));
    public static final DeferredItem<BlockItem> AZUKI_BEANS = tab(ITEMS.registerItem("azuki_beans",
            p -> new BlockItem(GoodsBlocks.AZUKI_CROP.get(), p), p -> p.useItemDescriptionPrefix()));
    public static final DeferredItem<BlockItem> SOYBEANS = tab(ITEMS.registerItem("soybeans",
            p -> new BlockItem(GoodsBlocks.SOYBEAN_CROP.get(), p), p -> p.useItemDescriptionPrefix()));
    public static final DeferredItem<GoodsFoodItem> TOFU = tab(ITEMS.registerItem("tofu",
            p -> new GoodsFoodItem(p, 0f, 0),
            p -> p.food(new FoodProperties(GoodsStats.TOFU_NUTRITION, GoodsStats.TOFU_SATURATION, false))));
    /** Regeneration I for 8 s and +25% Reiatsu regeneration for 60 s; the bowl comes back. */
    public static final DeferredItem<GoodsFoodItem> MISO_SOUP = tab(ITEMS.registerItem("miso_soup",
            p -> new GoodsFoodItem(p, 0f, 0, GoodsFoodItem.After.MISO_SOUP),
            p -> p.food(new FoodProperties(GoodsStats.MISO_NUTRITION, GoodsStats.MISO_SATURATION, false),
                    Consumables.defaultFood().onConsume(new ApplyStatusEffectsConsumeEffect(
                            new MobEffectInstance(MobEffects.REGENERATION, GoodsStats.MISO_REGENERATION_TICKS, 0))).build())
                    .usingConvertsTo(Items.BOWL).stacksTo(1)));
    /** Sweet red-bean paste: an ingredient. */
    public static final DeferredItem<Item> ANKO = tab(ITEMS.registerSimpleItem("anko", p -> p));
    public static final DeferredItem<GoodsFoodItem> MOCHI = tab(ITEMS.registerItem("mochi",
            p -> new GoodsFoodItem(p, 0f, 0),
            p -> p.food(new FoodProperties(GoodsStats.MOCHI_NUTRITION, GoodsStats.MOCHI_SATURATION, false))));
    /** Mochi round anko: Absorption I for 60 s. */
    public static final DeferredItem<GoodsFoodItem> DAIFUKU = tab(ITEMS.registerItem("daifuku",
            p -> new GoodsFoodItem(p, 0f, 0),
            p -> p.food(new FoodProperties(GoodsStats.DAIFUKU_NUTRITION, GoodsStats.DAIFUKU_SATURATION, false),
                    Consumables.defaultFood().onConsume(new ApplyStatusEffectsConsumeEffect(
                            new MobEffectInstance(MobEffects.ABSORPTION, GoodsStats.DAIFUKU_ABSORPTION_TICKS, 0))).build())));
    public static final DeferredItem<Item> BENTO_BOX = tab(ITEMS.registerSimpleItem("bento_box", p -> p.stacksTo(16)));
    /** The big meal: full hunger, +25 Reiatsu, Strength I for 90 s; the box comes back. */
    public static final DeferredItem<GoodsFoodItem> BENTO = tab(ITEMS.registerItem("bento",
            p -> new GoodsFoodItem(p, GoodsStats.BENTO_REIATSU, 0),
            p -> p.food(new FoodProperties(GoodsStats.BENTO_NUTRITION, GoodsStats.BENTO_SATURATION, false),
                    Consumables.defaultFood().consumeSeconds(2.4f).onConsume(new ApplyStatusEffectsConsumeEffect(
                            new MobEffectInstance(MobEffects.STRENGTH, GoodsStats.BENTO_STRENGTH_TICKS, 0))).build())
                    .usingConvertsTo(BENTO_BOX.get()).stacksTo(1).rarity(Rarity.UNCOMMON)));
    public static final DeferredItem<BlockItem> DRYING_RACK = tab(ITEMS.registerSimpleBlockItem("drying_rack", GoodsBlocks.DRYING_RACK,
            p -> p));

    // ------------------------------------------------------------------ Squad 4 medicine (Design/Expansion.md section 15)

    /** Plants the healing herb crop; an ingredient of the medicine. */
    public static final DeferredItem<BlockItem> HEALING_HERB = tab(ITEMS.registerItem("healing_herb",
            p -> new BlockItem(GoodsBlocks.HEALING_HERB_CROP.get(), p), p -> p.useItemDescriptionPrefix()));
    public static final DeferredItem<MedicineItem> BANDAGE = tab(ITEMS.registerItem("bandage",
            p -> new MedicineItem(p, MedicineItem.Kind.BANDAGE), p -> p.stacksTo(16)));
    public static final DeferredItem<MedicineItem> HEALING_SALVE = tab(ITEMS.registerItem("healing_salve",
            p -> new MedicineItem(p, MedicineItem.Kind.SALVE), p -> p.durability(GoodsStats.SALVE_USES)));
    public static final DeferredItem<MedicineItem> ANTIDOTE = tab(ITEMS.registerItem("antidote",
            p -> new MedicineItem(p, MedicineItem.Kind.ANTIDOTE), p -> p.stacksTo(16)));
    public static final DeferredItem<MedicineItem> KAIDO_FIELD_KIT = tab(ITEMS.registerItem("kaido_field_kit",
            p -> new MedicineItem(p, MedicineItem.Kind.FIELD_KIT), p -> p.durability(GoodsStats.FIELD_KIT_USES).rarity(Rarity.UNCOMMON)));
    /** Moon Lily medicine (Expansion.md 21.1): Regeneration III for 6 s, single use. */
    public static final DeferredItem<MedicineItem> MOON_SALVE = tab(ITEMS.registerItem("moon_salve",
            p -> new MedicineItem(p, MedicineItem.Kind.MOON_SALVE), p -> p.stacksTo(16).rarity(Rarity.UNCOMMON)));
    /** A charm: medicine you use is 30% stronger and 30% faster ({@link MedicineItem}). */
    public static final DeferredItem<CharmItem> SQUAD_FOUR_SATCHEL = tab(ITEMS.registerItem("squad_four_satchel", CharmItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE)));

    // ------------------------------------------------------------------ tea set (Design/Expansion.md 23.1)

    public static final DeferredItem<KettleItem> IRON_KETTLE = tab(ITEMS.registerItem("iron_kettle",
            p -> new KettleItem(GoodsBlocks.IRON_KETTLE.get(), p), p -> p.stacksTo(1).useBlockDescriptionPrefix()));
    public static final DeferredItem<Item> UNFIRED_TEAPOT = tab(ITEMS.registerSimpleItem("unfired_teapot", p -> p.stacksTo(16)));
    public static final DeferredItem<BlockItem> TEAPOT = tab(ITEMS.registerSimpleBlockItem("teapot", GoodsBlocks.TEAPOT, p -> p.stacksTo(16)));
    public static final DeferredItem<Item> UNFIRED_TEA_CUP = tab(ITEMS.registerSimpleItem("unfired_tea_cup", p -> p));
    /** The empty yunomi: placeable decoration, and what fills at a ready teapot. */
    public static final DeferredItem<BlockItem> TEA_CUP = tab(ITEMS.registerSimpleBlockItem("tea_cup", GoodsBlocks.TEA_CUP, p -> p));
    /** Hojicha leaves: dried tea roasted in a smoker or over a campfire. */
    public static final DeferredItem<Item> ROASTED_TEA = tab(ITEMS.registerSimpleItem("roasted_tea", p -> p));
    /** Persimmon leaves dried on the drying rack. */
    public static final DeferredItem<Item> DRIED_PERSIMMON_LEAVES = tab(ITEMS.registerSimpleItem("dried_persimmon_leaves", p -> p));
    /** Moon lily petals blended with dried tea. */
    public static final DeferredItem<Item> LUNAR_TEA_LEAVES = tab(ITEMS.registerSimpleItem("lunar_tea_leaves", p -> p.rarity(Rarity.UNCOMMON)));
    /** A healing herb dried on the drying rack. */
    public static final DeferredItem<Item> DRIED_HEALING_HERB = tab(ITEMS.registerSimpleItem("dried_healing_herb", p -> p));
    public static final DeferredItem<TeaDrinkItem> CUP_OF_GREEN_TEA = tab(cup("cup_of_green_tea", TeaBlend.GREEN, false));
    public static final DeferredItem<TeaDrinkItem> CUP_OF_HOJICHA = tab(cup("cup_of_hojicha", TeaBlend.HOJICHA, true));
    public static final DeferredItem<TeaDrinkItem> CUP_OF_KAKINOHA_TEA = tab(cup("cup_of_kakinoha_tea", TeaBlend.KAKINOHA, false));
    public static final DeferredItem<TeaDrinkItem> CUP_OF_LUNAR_TEA = tab(cup("cup_of_lunar_tea", TeaBlend.LUNAR, false));
    public static final DeferredItem<TeaDrinkItem> CUP_OF_MEDICINAL_TEA = tab(cup("cup_of_medicinal_tea", TeaBlend.MEDICINAL, false));
    /** Stewed tea of any blend (component {@link #TEA_BLEND}): the blend's weaker effect. */
    public static final DeferredItem<TeaDrinkItem> CUP_OF_BITTER_TEA = tab(cup("cup_of_bitter_tea", null, false));

    // ------------------------------------------------------------------ bait variants (Design/Expansion.md 23.3)

    public static final DeferredItem<BaitItem> GILLIAN_BAIT = tab(ITEMS.registerItem("gillian_bait",
            p -> new BaitItem(GoodsBlocks.GILLIAN_BAIT.get(), p), p -> p.stacksTo(16).rarity(Rarity.UNCOMMON).useBlockDescriptionPrefix()));
    public static final DeferredItem<BaitItem> ADJUCHAS_BAIT = tab(ITEMS.registerItem("adjuchas_bait",
            p -> new BaitItem(GoodsBlocks.ADJUCHAS_BAIT.get(), p), p -> p.stacksTo(16).rarity(Rarity.RARE).useBlockDescriptionPrefix()));
    public static final DeferredItem<BaitItem> KEYED_HOLLOW_BAIT = tab(ITEMS.registerItem("keyed_hollow_bait",
            p -> new BaitItem(GoodsBlocks.KEYED_HOLLOW_BAIT.get(), p), p -> p.stacksTo(16).useBlockDescriptionPrefix()));

    // ------------------------------------------------------------------ soul silver (Design/Expansion.md 23.2)

    /** Mends cloth armour held in the other hand ({@link SewingKitItem}). */
    public static final DeferredItem<SewingKitItem> SEWING_KIT = tab(ITEMS.registerItem("sewing_kit", SewingKitItem::new,
            p -> p.durability(GoodsStats.SEWING_KIT_USES).rarity(Rarity.UNCOMMON)));

    private static DeferredItem<TeaDrinkItem> cup(String id, TeaBlend blend, boolean hearty) {
        return ITEMS.registerItem(id, p -> new TeaDrinkItem(p, blend),
                p -> p.food(new FoodProperties(hearty ? GoodsStats.HOJICHA_NUTRITION : GoodsStats.TEA_NUTRITION,
                                hearty ? GoodsStats.HOJICHA_SATURATION : GoodsStats.TEA_SATURATION, true),
                        Consumables.defaultDrink().consumeSeconds(GoodsStats.TEA_SIP_SECONDS).build())
                        .usingConvertsTo(TEA_CUP.get()).stacksTo(GoodsStats.TEA_CUP_STACK));
    }

    static void init() {
    }

    private static <I extends Item> DeferredItem<I> tab(DeferredItem<I> item) {
        return ModTab.add(item);
    }

    private GoodsItems() {
    }
}
