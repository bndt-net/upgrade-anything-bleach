package com.bleachmod.entity;

import java.util.Map;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;
import com.bleachmod.core.SpiritPressure;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnPlacementTypes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * Entity lane additions of Design/Expansion.md sections 18, 20 and 21.2: Kan (coins, strings, ingots), the Privaron
 * numbers and the exile key, the mod soul pill and mod soul, Bawabawa, the wandering exiles, the expedition survivor,
 * the Rukongai merchant, their spawn eggs, the player {@link Ledger}, and the Proving Pit / band / mod soul events.
 * (The three Privaron Espada themselves are rows of {@link NpcKind}, registered by {@link EntityInit}.)
 */
public final class ExpansionInit {
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);
    static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(BleachMod.MODID);
    static final DeferredRegister<AttachmentType<?>> ATTACHMENTS = DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);

    // ------------------------------------------------------------------ Kan (section 20)
    public static final DeferredItem<Item> KAN_COIN = ModTab.add(ITEMS.registerSimpleItem("kan_coin", p -> p.stacksTo(64)));
    public static final DeferredItem<Item> KAN_STRING = ModTab.add(ITEMS.registerSimpleItem("kan_string", p -> p.stacksTo(64)));
    public static final DeferredItem<Item> KAN_INGOT = ModTab.add(ITEMS.registerSimpleItem("kan_ingot", p -> p.stacksTo(64).rarity(Rarity.UNCOMMON)));

    // ------------------------------------------------------------------ Privaron numbers, exile key (21.2)
    public static final DeferredItem<RelicItem> PRIVARON_NUMBER_103 = number(103);
    public static final DeferredItem<RelicItem> PRIVARON_NUMBER_105 = number(105);
    public static final DeferredItem<RelicItem> PRIVARON_NUMBER_107 = number(107);
    public static final DeferredItem<RelicItem> EXILE_KEY = ModTab.add(ITEMS.registerItem("exile_key", RelicItem::new,
            p -> p.stacksTo(1).rarity(Rarity.EPIC).fireResistant()));

    // ------------------------------------------------------------------ mod soul (section 18)
    public static final DeferredItem<ModSoulPillItem> MOD_SOUL_PILL = ModTab.add(ITEMS.registerItem("mod_soul_pill", ModSoulPillItem::new,
            p -> p.stacksTo(1).rarity(Rarity.RARE)));
    public static final DeferredHolder<EntityType<?>, EntityType<ModSoulEntity>> MOD_SOUL = ENTITIES.registerEntityType(ModSoulEntity.ID,
            ModSoulEntity::new, MobCategory.MISC, b -> b.sized(ModSoulEntity.WIDTH, ModSoulEntity.HEIGHT).clientTrackingRange(10));

    // ------------------------------------------------------------------ Bawabawa, traders (20, 21.2)
    public static final DeferredHolder<EntityType<?>, EntityType<BawabawaEntity>> BAWABAWA = ENTITIES.registerEntityType(BawabawaEntity.ID,
            BawabawaEntity::new, MobCategory.CREATURE, b -> b.sized(CompanionStats.BAWABAWA_WIDTH, CompanionStats.BAWABAWA_HEIGHT)
                    .clientTrackingRange(10));
    public static final DeferredHolder<EntityType<?>, EntityType<ExileEntity>> EXILE_CHISPA = exile(ExileEntity.Role.CHISPA);
    public static final DeferredHolder<EntityType<?>, EntityType<ExileEntity>> EXILE_CAPARAZON = exile(ExileEntity.Role.CAPARAZON);
    public static final DeferredHolder<EntityType<?>, EntityType<ExileEntity>> EXILE_PINTO = exile(ExileEntity.Role.PINTO);
    public static final DeferredHolder<EntityType<?>, EntityType<SurvivorEntity>> EXPEDITION_SURVIVOR = ENTITIES.registerEntityType(
            SurvivorEntity.ID, SurvivorEntity::new, MobCategory.MISC, b -> b.sized(SurvivorEntity.WIDTH, SurvivorEntity.HEIGHT).clientTrackingRange(10));
    public static final DeferredHolder<EntityType<?>, EntityType<MerchantEntity>> RUKONGAI_MERCHANT = ENTITIES.registerEntityType(
            MerchantEntity.ID, MerchantEntity::new, MobCategory.MISC, b -> b.sized(MerchantEntity.WIDTH, MerchantEntity.HEIGHT).clientTrackingRange(10));

    static {
        // No mod_soul egg: an ownerless mod soul returns to its pill at once (it only stands in for a player body).
        egg(BAWABAWA);
        egg(EXILE_CHISPA);
        egg(EXILE_CAPARAZON);
        egg(EXILE_PINTO);
        egg(EXPEDITION_SURVIVOR);
        egg(RUKONGAI_MERCHANT);
    }

    /** Body heights of the mobs registered here (for the client's stand-in models), by id. */
    public static final Map<String, Float> HEIGHTS = Map.of(
            ModSoulEntity.ID, ModSoulEntity.HEIGHT,
            ModSoulEntity.ID + "_kon", ModSoulEntity.HEIGHT,
            BawabawaEntity.ID, CompanionStats.BAWABAWA_HEIGHT,
            ExileEntity.Role.CHISPA.id, ExileEntity.Role.CHISPA.height,
            ExileEntity.Role.CAPARAZON.id, ExileEntity.Role.CAPARAZON.height,
            ExileEntity.Role.PINTO.id, ExileEntity.Role.PINTO.height,
            SurvivorEntity.ID, SurvivorEntity.HEIGHT,
            MerchantEntity.ID, MerchantEntity.HEIGHT);

    // ------------------------------------------------------------------ player record
    /** Proving Pit progress, the exiles' daily relic, the mod soul pill's rest. Saved, kept through death, not synced. */
    public static final Supplier<AttachmentType<Ledger>> LEDGER = ATTACHMENTS.register("ledger",
            () -> AttachmentType.builder(() -> Ledger.EMPTY).serialize(Ledger.CODEC).copyOnDeath().build());

    private static DeferredItem<RelicItem> number(int n) {
        return ModTab.add(ITEMS.registerItem("privaron_number_" + n, RelicItem::new, p -> p.stacksTo(1).rarity(Rarity.RARE)));
    }

    private static DeferredHolder<EntityType<?>, EntityType<ExileEntity>> exile(ExileEntity.Role role) {
        return ENTITIES.registerEntityType(role.id, ExileEntity::new, MobCategory.MISC,
                b -> b.sized(role.width, role.height).clientTrackingRange(10));
    }

    private static <T extends net.minecraft.world.entity.Mob> void egg(DeferredHolder<EntityType<?>, EntityType<T>> type) {
        ModTab.add(ITEMS.registerItem(type.getId().getPath() + "_spawn_egg", SpawnEggItem::new, p -> p.spawnEgg(type.get())));
    }

    static void init(IEventBus modBus) {
        ITEMS.register(modBus);
        ENTITIES.register(modBus);
        ATTACHMENTS.register(modBus);
        modBus.addListener(ExpansionInit::onAttributes);
        modBus.addListener(ExpansionInit::onSpawnPlacements);
        NeoForge.EVENT_BUS.addListener(ProvingPit::onServerTick);
        NeoForge.EVENT_BUS.addListener(ProvingPit::onEntityJoin);
        NeoForge.EVENT_BUS.addListener(ProvingPit::onServerStopping);
        NeoForge.EVENT_BUS.addListener(ExileBand::onLevelTick);
        NeoForge.EVENT_BUS.addListener(ModSouls::onLogout);
    }

    private static void onAttributes(EntityAttributeCreationEvent event) {
        event.put(MOD_SOUL.get(), ModSoulEntity.attributes().build());
        event.put(BAWABAWA.get(), BawabawaEntity.attributes().build());
        event.put(EXILE_CHISPA.get(), TraderEntity.attributes().build());
        event.put(EXILE_CAPARAZON.get(), TraderEntity.attributes().build());
        event.put(EXILE_PINTO.get(), TraderEntity.attributes().build());
        event.put(EXPEDITION_SURVIVOR.get(), TraderEntity.attributes().build());
        event.put(RUKONGAI_MERCHANT.get(), TraderEntity.attributes().build());
        SpiritPressure.setRating(EXILE_PINTO.get(), 40);
        SpiritPressure.setRating(EXILE_CAPARAZON.get(), 35);
        SpiritPressure.setRating(EXILE_CHISPA.get(), 30);
        SpiritPressure.setRating(EXPEDITION_SURVIVOR.get(), 20);
        SpiritPressure.setRating(BAWABAWA.get(), 25);
    }

    private static void onSpawnPlacements(RegisterSpawnPlacementsEvent event) {
        event.register(BAWABAWA.get(), SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                BawabawaEntity::canSpawn, RegisterSpawnPlacementsEvent.Operation.REPLACE);
    }

    private ExpansionInit() {
    }
}
