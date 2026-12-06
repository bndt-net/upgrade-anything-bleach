package com.bleachmod.entity;

import java.util.EnumMap;
import java.util.Map;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModTab;
import com.bleachmod.core.SpiritPressure;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnPlacementTypes;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.EventPriority;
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
 * Entity lane: the 20 Hollows and the Plus soul (with natural spawning), the Gotei 13 / Las Noches NPCs and the
 * Kototsu (placed by structures and the World lane, never spawned naturally): types, attributes, spawn eggs.
 */
public final class EntityInit {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(BleachMod.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(BleachMod.MODID);

    private static final Map<HollowKind, DeferredHolder<EntityType<?>, EntityType<HollowEntity>>> HOLLOWS = new EnumMap<>(HollowKind.class);
    private static final Map<HollowKind, DeferredItem<SpawnEggItem>> EGGS = new EnumMap<>(HollowKind.class);

    static {
        for (HollowKind k : HollowKind.values()) {
            if (!k.isHollow()) continue;
            // Vasto Lordes get the boss-bar subclass; every other Hollow is the plain HollowEntity.
            EntityType.EntityFactory<HollowEntity> factory = k.isBoss() ? VastoLordeEntity::new : HollowEntity::new;
            HOLLOWS.put(k, ENTITIES.registerEntityType(k.id, factory, MobCategory.MONSTER,
                    b -> b.sized(k.width, k.height).clientTrackingRange(k.tier >= 2 ? 16 : 10).notInPeaceful()));
        }
    }

    public static final DeferredHolder<EntityType<?>, EntityType<PlusSoul>> PLUS = ENTITIES.registerEntityType(HollowKind.PLUS.id,
            PlusSoul::new, MobCategory.AMBIENT, b -> b.sized(HollowKind.PLUS.width, HollowKind.PLUS.height).clientTrackingRange(8));

    static {
        for (HollowKind k : HollowKind.values()) {
            if (!k.isHollow()) continue;
            DeferredHolder<EntityType<?>, EntityType<HollowEntity>> type = HOLLOWS.get(k);
            EGGS.put(k, ModTab.add(ITEMS.registerItem(k.eggId(), SpawnEggItem::new, p -> p.spawnEgg(type.get()))));
        }
    }

    public static final DeferredItem<SpawnEggItem> PLUS_EGG = ModTab.add(ITEMS.registerItem(HollowKind.PLUS.eggId(), SpawnEggItem::new,
            p -> p.spawnEgg(PLUS.get())));

    // ------------------------------------------------------------------ Gotei 13, Las Noches, Dangai (NpcKind)

    private static final Map<NpcKind, DeferredHolder<EntityType<?>, EntityType<NpcEntity>>> NPCS = new EnumMap<>(NpcKind.class);

    static {
        for (NpcKind k : NpcKind.values()) {
            if (k == NpcKind.KOTOTSU) continue;
            EntityType.EntityFactory<NpcEntity> factory = switch (k.role) {
                case CAPTAIN -> CaptainEntity::new;
                case ESPADA -> EspadaEntity::new;
                case ARRANCAR -> HostileNpc::new;
                case ROYAL_GUARD -> RoyalGuardEntity::new;
                case VISORED, FULLBRINGER, QUINCY, PIT_MASTER, TOWNSFOLK -> FolkEntity::new;
                default -> NpcEntity::new;
            };
            NPCS.put(k, ENTITIES.registerEntityType(k.id, factory, MobCategory.MISC,
                    b -> b.sized(k.width, k.height).clientTrackingRange(k.isBoss() || k.role == NpcKind.Role.GATEKEEPER ? 12 : 10)));
        }
    }

    public static final DeferredHolder<EntityType<?>, EntityType<KototsuEntity>> KOTOTSU = ENTITIES.registerEntityType(NpcKind.KOTOTSU.id,
            KototsuEntity::new, MobCategory.MISC, b -> b.sized(NpcKind.KOTOTSU.width, NpcKind.KOTOTSU.height).fireImmune()
                    .clientTrackingRange(16).updateInterval(2));

    static {
        for (NpcKind k : NpcKind.values()) {
            if (k == NpcKind.KOTOTSU) continue;
            DeferredHolder<EntityType<?>, EntityType<NpcEntity>> type = NPCS.get(k);
            ModTab.add(ITEMS.registerItem(k.eggId(), SpawnEggItem::new, p -> p.spawnEgg(type.get())));
        }
    }

    public static final DeferredItem<SpawnEggItem> KOTOTSU_EGG = ModTab.add(ITEMS.registerItem(NpcKind.KOTOTSU.eggId(), SpawnEggItem::new,
            p -> p.spawnEgg(KOTOTSU.get())));

    // ------------------------------------------------------------------ Kisuke Urahara (trader)

    public static final DeferredHolder<EntityType<?>, EntityType<UraharaEntity>> URAHARA = ENTITIES.registerEntityType(UraharaEntity.ID,
            UraharaEntity::new, MobCategory.MISC, b -> b.sized(UraharaEntity.WIDTH, UraharaEntity.HEIGHT).clientTrackingRange(10));
    public static final DeferredItem<SpawnEggItem> URAHARA_EGG = ModTab.add(ITEMS.registerItem(UraharaEntity.ID + "_spawn_egg",
            SpawnEggItem::new, p -> p.spawnEgg(URAHARA.get())));

    // ------------------------------------------------------------------ duel history on the player

    public static final DeferredRegister<AttachmentType<?>> ATTACHMENTS = DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);
    /** Captains beaten and duel retry times. Saved, kept through death, not synced (the server decides). */
    public static final Supplier<AttachmentType<DuelRecord>> DUEL_RECORD = ATTACHMENTS.register("duel_record",
            () -> AttachmentType.builder(() -> DuelRecord.EMPTY).serialize(DuelRecord.CODEC).copyOnDeath().build());
    /** Grudge Hollows: the player's grudge counter. Saved, kept through death, not synced. */
    public static final Supplier<AttachmentType<Grudges.Data>> GRUDGE = ATTACHMENTS.register("grudge",
            () -> AttachmentType.builder(() -> Grudges.Data.EMPTY).serialize(Grudges.Data.CODEC).copyOnDeath().build());

    /** First encounters: Hollow kinds met and killed. Saved, kept through death, synced to its own player (handbook). */
    public static final Supplier<AttachmentType<Bestiary>> BESTIARY = ATTACHMENTS.register("bestiary",
            () -> AttachmentType.builder(() -> Bestiary.EMPTY).serialize(Bestiary.CODEC)
                    .sync((holder, to) -> holder == to, Bestiary.STREAM_CODEC).copyOnDeath().build());

    public static void init(IEventBus modBus) {
        ENTITIES.register(modBus);
        ITEMS.register(modBus);
        ATTACHMENTS.register(modBus);
        CreatureSoundEvents.init(modBus); // creature sound events (CreatureSounds)
        com.bleachmod.quest.HandbookHooks.met = Bestiary::visibleInHandbook; // handbook Index, beings
        BossDrops.init(modBus);
        ExpansionInit.init(modBus);
        Wildlife.init(modBus); // Soul Society wildlife: Hell Butterfly, Spirit Koi, Rukongai Sweetfish
        modBus.addListener(EntityInit::onAttributes);
        modBus.addListener(EntityInit::onSpawnPlacements);
        NeoForge.EVENT_BUS.addListener(HollowSpawns::onPotentialSpawns);
        NeoForge.EVENT_BUS.addListener(Duels::onLivingDeath);
        SpiritSense.register(); // spirit sense: targeting, contact, effects, blasts, sight refresh
        // The Royal Guard's pressure is veiled both ways: a player's pressure never slows or shoos them off their post.
        var friendly = SpiritPressure.friendly;
        // Kukaku and the doctor (townsfolk) are friends of players too: a player's pressure never presses them.
        SpiritPressure.friendly = e -> e instanceof RoyalGuardEntity || e instanceof FolkEntity f && f.kind().peaceful() || friendly.test(e);
        NeoForge.EVENT_BUS.addListener(FolkEntity::onLivingDeath); // Shinji's spar: nobody dies
        NeoForge.EVENT_BUS.addListener(BossInsight::onDrops); // Upgrade Arsenal's Awakening Insight from our bosses
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, Grudges::onLivingDeath);
        NeoForge.EVENT_BUS.addListener(Grudges::onServerTick);
        NeoForge.EVENT_BUS.addListener(EspadaReturns::onLevelTick);
        // First encounters and boss drops (Design/Expansion.md section 13).
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, Encounters::onChangeTarget);
        NeoForge.EVENT_BUS.addListener(Encounters::onDamagePost);
        NeoForge.EVENT_BUS.addListener(Encounters::onServerTick);
        NeoForge.EVENT_BUS.addListener(Encounters::onServerStopping);
        NeoForge.EVENT_BUS.addListener(RelicEffects::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(RelicEffects::onFall);
        NeoForge.EVENT_BUS.addListener(RelicEffects::onIncomingDamage);
        NeoForge.EVENT_BUS.addListener(RelicEffects::onDamagePost);
        NeoForge.EVENT_BUS.addListener(RelicEffects::onTooltip);
    }

    /** The registered entity type of a Hollow kind (not the Plus: use {@link #PLUS}). */
    public static EntityType<HollowEntity> type(HollowKind kind) {
        return HOLLOWS.get(kind).get();
    }

    /** Every Hollow entity type holder, by kind. */
    public static Map<HollowKind, DeferredHolder<EntityType<?>, EntityType<HollowEntity>>> hollowTypes() {
        return HOLLOWS;
    }

    /** Every NPC entity type holder (not the Kototsu: use {@link #KOTOTSU}), by kind. */
    public static Map<NpcKind, DeferredHolder<EntityType<?>, EntityType<NpcEntity>>> npcTypes() {
        return NPCS;
    }

    /** The registered entity type of an NPC kind (not the Kototsu). */
    public static EntityType<NpcEntity> npcType(NpcKind kind) {
        return NPCS.get(kind).get();
    }

    /** The kind of a registered Hollow or Plus entity type, or null. */
    public static HollowKind kindOf(EntityType<?> type) {
        return HollowKind.byId(BuiltInRegistries.ENTITY_TYPE.getKey(type).getPath());
    }

    private static void onAttributes(EntityAttributeCreationEvent event) {
        HOLLOWS.forEach((k, type) -> event.put(type.get(), HollowEntity.attributes(k).build()));
        event.put(PLUS.get(), PlusSoul.attributes().build());
        NPCS.forEach((k, type) -> event.put(type.get(), NpcEntity.attributes(k).build()));
        // Spiritual pressure ratings (Design/Factions.md); Hollows use the tier default.
        NPCS.forEach((k, type) -> SpiritPressure.setRating(type.get(), k.pressure));
        event.put(URAHARA.get(), UraharaEntity.attributes().build());
        SpiritPressure.setRating(URAHARA.get(), UraharaEntity.PRESSURE);
    }

    private static void onSpawnPlacements(RegisterSpawnPlacementsEvent event) {
        HOLLOWS.forEach((k, type) -> event.register(type.get(), SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                HollowSpawns::canHollowSpawn, RegisterSpawnPlacementsEvent.Operation.REPLACE));
        event.register(PLUS.get(), SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                HollowSpawns::canPlusSpawn, RegisterSpawnPlacementsEvent.Operation.REPLACE);
    }

    private EntityInit() {
    }
}
