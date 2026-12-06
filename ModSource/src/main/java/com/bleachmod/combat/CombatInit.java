package com.bleachmod.combat;

import com.bleachmod.net.Net;
import com.bleachmod.world.ReforgingPoolBlock;

import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;

/** Combat lane: Zanpakuto items, releases, abilities, projectiles. */
public final class CombatInit {
    public static void init(IEventBus modBus) {
        CombatItems.init();
        CombatBlocks.init();
        CombatBlocks.REGISTER.register(modBus);
        CombatBlocks.BLOCK_ENTITIES.register(modBus);
        CombatItems.REGISTER.register(modBus);
        CombatComponents.REGISTER.register(modBus);
        CombatEffects.REGISTER.register(modBus);
        CombatPotions.REGISTER.register(modBus); // Spring Water potions; brewing mixes are data (recipe/brewing/)
        CombatEntities.REGISTER.register(modBus);
        CombatAttachments.REGISTER.register(modBus);
        WorldDamage.GAME_RULES.register(modBus); // bleachmod:zanpakuto_terrain
        com.bleachmod.quest.MultiblockGuide.register(Summoning::guide); // handbook Structures tab
        com.bleachmod.quest.MultiblockGuide.register(SurrenderShrine::guide);
        modBus.addListener(HollowSense::registerPayloads);
        modBus.addListener(Goggles::registerPayloads);
        modBus.addListener(CombatEntities::onAttributes);

        Net.abilityHandler = Abilities::handle;
        Net.chargeReleaseHandler = Delayed::release; // a Cero held to charge fires when its key is let go
        ReforgingPoolBlock.reforgeHandler = Reforge::reforge;

        NeoForge.EVENT_BUS.addListener(CombatEvents::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(CombatEvents::onDeath);
        // a Hollow player's kill leaves its soul (lowest: after anything that cancels the death)
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.LOWEST, HollowSoul::onDeath);
        NeoForge.EVENT_BUS.addListener(MaskMastery::onDeath);
        NeoForge.EVENT_BUS.addListener(CombatEvents::onIncomingDamage);
        NeoForge.EVENT_BUS.addListener(CombatPotions::onIncomingDamage); // Hollow Ward
        NeoForge.EVENT_BUS.addListener(CombatEvents::onLogout);
        NeoForge.EVENT_BUS.addListener(Delayed::onServerTick);
        NeoForge.EVENT_BUS.addListener(CombatInit::onServerStopped);
        NeoForge.EVENT_BUS.addListener(SoulAffinity::onEntityInteract);
        SpiritRoll.init(); // the Zanpakuto roll: tick check, reveal, the Asauchi's whisper (Design/Zanpakuto.md)
        NeoForge.EVENT_BUS.addListener(KikanshinkiItem::onChangeTarget);
        // Caja Negacion (Design/Expansion.md 23.2): a boxed mob takes no damage and neither hunts nor is hunted.
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGHEST, Negacion::onIncomingDamage);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOW, Negacion::onChangeTarget);
        // The Counter Stance and Cero Doble turn a blow or a shot aside before anything else sees it.
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, Arts::onIncomingDamage);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, Hollow::onIncomingDamage);
        // One sword per player, armour-set bonuses (Design/Expansion.md sections 6 and 8).
        NeoForge.EVENT_BUS.addListener(OneSword::onPickup);
        NeoForge.EVENT_BUS.addListener(ArmorSets::onFall);
        NeoForge.EVENT_BUS.addListener(ArmorSets::onEffectApplicable);
        NeoForge.EVENT_BUS.addListener(ArmorSets::onTooltip); // client only: the "Full set: ..." line
        // Section 9 charms: Omamori double drops, Kenpachi's Bells kill XP.
        NeoForge.EVENT_BUS.addListener(CharmEffects::onDrops);
        NeoForge.EVENT_BUS.addListener(CharmEffects::onDeath);
        // Section 12.3 Bond, section 16 training gear, section 17 bone craft.
        NeoForge.EVENT_BUS.addListener(Bond::onDamaged);
        NeoForge.EVENT_BUS.addListener(Bond::onDeath);
        NeoForge.EVENT_BUS.addListener(Bond::onBroken);
        NeoForge.EVENT_BUS.addListener(Bond::onTooltip); // fires on the client only
        NeoForge.EVENT_BUS.addListener(Unbound::onTooltip); // client only: "answers to anyone in Creative"
        NeoForge.EVENT_BUS.addListener(TrainingGear::onDamagePre);
        NeoForge.EVENT_BUS.addListener(BoneCraft::onBreakSpeed);
        NeoForge.EVENT_BUS.addListener(BoneCraft::onDrops);

        // Quincy and Fullbringer paths (Design/Paths.md).
        NeoForge.EVENT_BUS.addListener(PathEvents::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(PathEvents::onContainerClose);
        NeoForge.EVENT_BUS.addListener(PathEvents::onToss);
        NeoForge.EVENT_BUS.addListener(PathEvents::onJoin);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, PathEvents::onEntityInteract);
        NeoForge.EVENT_BUS.addListener(PathEvents::onDrops);
        NeoForge.EVENT_BUS.addListener(PathEvents::onClone);
        NeoForge.EVENT_BUS.addListener(PathEvents::onIncomingDamage);
        NeoForge.EVENT_BUS.addListener(PathEvents::onFall);
        NeoForge.EVENT_BUS.addListener(PathEvents::onDeath);
        // Leaving the Hollow path (Progression.forsake): Devoured points back to 0, Hierro, trial and claws gone.
        com.bleachmod.progression.Progression.onForsake(player -> {
            CombatAttachments.setDevoured(player, 0);
            Hollow.forget(player);
            Hollow.clear(player);
        });

        // The pack's shared power keys: empowered strikes, guard, spirit sense (Stances).
        NeoForge.EVENT_BUS.addListener(Stances::onSwing);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, Stances::onStrikeDamage);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOW, Stances::onGuardDamage);
        NeoForge.EVENT_BUS.addListener(Stances::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(Stances::onDeath);
        NeoForge.EVENT_BUS.addListener(Stances::onRespawn);
        NeoForge.EVENT_BUS.addListener(Stances::onLogout);
        // Reiatsu Goggles (Design/MobAttacks.md section 6): sight, true-depth auras and the readout while worn.
        NeoForge.EVENT_BUS.addListener(Goggles::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(Goggles::onLogout);
    }

    private CombatInit() {
    }

    /** Static combat state outlives a world in single player: clear it when the server stops. */
    private static void onServerStopped(ServerStoppedEvent event) {
        Delayed.clear();
        Binding.clear();
        Unbound.clear();
        WorldDamage.clear();
        Stances.clearAll();
        Goggles.clearAll();
        Hollow.clearAll();
        Arts.clear();
    }
}
