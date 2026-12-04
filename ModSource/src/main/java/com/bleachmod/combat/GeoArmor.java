package com.bleachmod.combat;

import java.util.function.Consumer;
import java.util.function.Function;

import com.geckolib.animatable.GeoItem;
import com.geckolib.animatable.client.GeoRenderProvider;
import com.geckolib.animatable.manager.AnimatableManager;

import net.minecraft.world.item.Item;

/**
 * An armour item whose worn look is a GeckoLib model ({@code assets/bleachmod/geckolib/models/armor/<item>.geo.json}
 * with {@code textures/armor/<item>.png}, both written by {@code ModSource/tools/models/armor/geo_armor.py}) rather
 * than the flat vanilla armour layer. The model holds the painted shell and every 3D part, so it is drawn on any
 * humanoid that wears the piece: players, mobs and armour stands alike.
 *
 * <p>To make an armour item one of these, give it a class that implements this interface and returns its own
 * {@code GeckoLibUtil.createInstanceCache(this)} from {@code getAnimatableInstanceCache()} ({@link GeoArmorItem} is
 * the plain one). Nothing else: the renderer comes from the client through {@link Client#providerFactory}, so this
 * interface is safe on a dedicated server.
 */
public interface GeoArmor extends GeoItem {
    /** Filled in by the client ({@code client/armor/ArmorClient}) before anything is drawn. */
    final class Client {
        /** Makes the {@code GeoRenderProvider} of one armour item. Null on a dedicated server. */
        public static volatile Function<Item, Object> providerFactory;

        private Client() {
        }
    }

    /** The cloth is moved by the renderer from the wearer's pose, not by animation controllers. */
    @Override
    default void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
    }

    @Override
    default void createGeoRenderer(Consumer<GeoRenderProvider> consumer) {
        Function<Item, Object> factory = Client.providerFactory;
        if (factory != null && this instanceof Item item) {
            consumer.accept((GeoRenderProvider) factory.apply(item));
        }
    }
}
