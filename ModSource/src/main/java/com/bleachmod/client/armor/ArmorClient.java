package com.bleachmod.client.armor;

import java.util.function.Supplier;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.GeoArmor;
import com.geckolib.animatable.GeoItem;
import com.geckolib.animatable.client.GeoRenderProvider;
import com.geckolib.renderer.GeoArmorRenderer;
import com.google.common.base.Suppliers;

import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/**
 * Client wiring of worn armour: hands every {@link GeoArmor} item its {@link SoulArmorRenderer}. GeckoLib asks an
 * item for its renderer the first time the item is drawn, so the factory only has to be in place before the first
 * frame. Self-registers; physical client only.
 */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class ArmorClient {
    static {
        GeoArmor.Client.providerFactory = ArmorClient::provider;
    }

    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event) {
        GeoArmor.Client.providerFactory = ArmorClient::provider;
    }

    private static Object provider(Item item) {
        if (!(item instanceof GeoItem)) {
            return GeoRenderProvider.DEFAULT;
        }
        return providerFor((Item & GeoItem) item);
    }

    private static <T extends Item & GeoItem> GeoRenderProvider providerFor(T item) {
        return new GeoRenderProvider() {
            private final Supplier<GeoArmorRenderer<?, ?>> renderer = Suppliers.memoize(() -> new SoulArmorRenderer<>(item));

            @Override
            public @Nullable GeoArmorRenderer<?, ?> getGeoArmorRenderer(ItemStack itemStack, EquipmentSlot equipmentSlot) {
                return renderer.get();
            }
        };
    }

    private ArmorClient() {
    }
}
