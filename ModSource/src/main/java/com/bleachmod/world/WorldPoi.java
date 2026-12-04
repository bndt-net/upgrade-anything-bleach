package com.bleachmod.world;

import java.util.Set;
import java.util.stream.Collectors;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.ai.village.poi.PoiType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Points of interest of the World lane. The game keeps a point-of-interest index per level: every block change adds or
 * removes the record, it is saved with the region files ({@code poi/}), and a chunk section that has no record yet is
 * scanned for these block states when it loads. So a lookup never has to scan blocks.
 */
public final class WorldPoi {
    static final DeferredRegister<PoiType> POI_TYPES = DeferredRegister.create(Registries.POINT_OF_INTEREST_TYPE, BleachMod.MODID);

    /**
     * A fully open (lit) Senkaimon cell. Only the {@code slide = 2} states count, so a gate whose doors are still sliding
     * is not found until they are aside, and a gate that closes (cells back to Shoji Doors) drops out at once.
     * No tickets: nothing claims a gate (as for the vanilla Nether portal type).
     */
    public static final DeferredHolder<PoiType, PoiType> OPEN_SENKAIMON = POI_TYPES.register("open_senkaimon",
            () -> new PoiType(openPortalStates(), 0, 1));

    private static Set<net.minecraft.world.level.block.state.BlockState> openPortalStates() {
        return WorldBlocks.SENKAIMON_PORTAL.get().getStateDefinition().getPossibleStates().stream()
                .filter(SenkaimonPortalBlock::isOpen)
                .collect(Collectors.toUnmodifiableSet());
    }

    static void register(IEventBus modBus) {
        POI_TYPES.register(modBus);
    }

    private WorldPoi() {
    }
}
