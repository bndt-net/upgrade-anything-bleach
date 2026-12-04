package com.bleachmod.world;

import com.bleachmod.BleachMod;
import com.mojang.serialization.MapCodec;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Feature types of the World lane. In 26.3 the feature-type registry is {@code worldgen/feature_type} (a registry of
 * codecs) and configured features are {@code worldgen/feature} JSON files.
 */
public final class WorldFeatures {
    static final DeferredRegister<MapCodec<? extends Feature>> FEATURE_TYPES = DeferredRegister.create(Registries.FEATURE_TYPE, BleachMod.MODID);

    /** A giant Menos Forest quartz trunk ({@link MenosTrunkFeature}). */
    public static final DeferredHolder<MapCodec<? extends Feature>, MapCodec<MenosTrunkFeature>> MENOS_TRUNK =
            FEATURE_TYPES.register("menos_trunk", () -> MenosTrunkFeature.CODEC);

    static void register(IEventBus modBus) {
        FEATURE_TYPES.register(modBus);
    }

    private WorldFeatures() {
    }
}
