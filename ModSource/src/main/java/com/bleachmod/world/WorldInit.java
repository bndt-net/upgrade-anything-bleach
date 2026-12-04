package com.bleachmod.world;

import com.bleachmod.core.ModKeys;

import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

/** World lane: blocks, dimensions and travel between them. Dimensions themselves are data (data/bleachmod/dimension). */
public final class WorldInit {
    public static void init(IEventBus modBus) {
        WorldBlocks.register(modBus);
        WorldAttachments.register(modBus);
        WorldFeatures.register(modBus);
        com.bleachmod.quest.MultiblockGuide.register(SenkaimonShape::guide); // handbook Structures tab
        // The Hollow tide (Design/Expansion.md 21.2): ticked from onLevelTick.
        NeoForge.EVENT_BUS.addListener(HollowTide::onServerStopped);
        NeoForge.EVENT_BUS.addListener(WorldInit::onLevelTick);
        // The Dangai.
        NeoForge.EVENT_BUS.addListener(Dangai::onServerTick);
        NeoForge.EVENT_BUS.addListener(Dangai::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(Dangai::onBreak);
        NeoForge.EVENT_BUS.addListener(Ores::onBreak);
        NeoForge.EVENT_BUS.addListener(Dangai::onPlace);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, Dangai::onDeath);
        NeoForge.EVENT_BUS.addListener(Dangai::onChangedDimension);
        NeoForge.EVENT_BUS.addListener(Dangai::onLogin);
        NeoForge.EVENT_BUS.addListener(Dangai::onLogout);
        NeoForge.EVENT_BUS.addListener(Dangai::onEntityJoin);
        // The Kakaku Cannon, the palace fall and the healing spring.
        NeoForge.EVENT_BUS.addListener(KakakuCannon::onServerTick);
        NeoForge.EVENT_BUS.addListener(KakakuCannon::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(KakakuCannon::onFall);
        NeoForge.EVENT_BUS.addListener(KakakuCannon::onLogout);
        // Lowest priority so a listener that cancels the death runs first (cancelled deaths are not delivered).
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, WorldInit::onLivingDeath);
    }

    /** An ordinary Hollow killed by a player in the Overworld may leave an open Garganta behind (Design/Dimensions.md). */
    private static void onLivingDeath(LivingDeathEvent event) {
        LivingEntity dead = event.getEntity();
        if (!(dead.level() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD) {
            return;
        }
        if (ModKeys.tierOf(dead) != 1 || !(event.getSource().getEntity() instanceof Player)) {
            return;
        }
        if (dead.getRandom().nextFloat() < WorldRules.HOLLOW_RIFT_CHANCE) {
            Direction.Axis axis = dead.getDirection().getClockWise().getAxis();
            Rifts.openRift(level, dead.blockPosition(), axis, WorldRules.HOLLOW_RIFT_TICKS);
        }
    }

    private static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level)) {
            return;
        }
        if (Dangai.isDangai(level)) {
            Dangai.tickLevel(level);
        }
        if (level.dimension() == ModKeys.HUECO_MUNDO || level.dimension() == ModKeys.SOUL_SOCIETY || Dangai.isDangai(level)) {
            // Neither world has weather. Weather is shared server-wide in 26.x, so clear it locally every tick.
            level.setRainLevel(0f);
            level.setThunderLevel(0f);
        }
        if (level.dimension() == ModKeys.HUECO_MUNDO) {
            HollowTide.tick(level);
        }
        if (level.getGameTime() % WorldRules.RIFT_SWEEP_INTERVAL == 0) {
            Rifts.sweep(level);
        }
    }

    private WorldInit() {
    }
}
