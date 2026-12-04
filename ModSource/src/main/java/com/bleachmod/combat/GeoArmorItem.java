package com.bleachmod.combat;

import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.world.item.Item;

/** A plain armour item drawn as a GeckoLib model when worn ({@link GeoArmor}). */
public class GeoArmorItem extends Item implements GeoArmor {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    public GeoArmorItem(Properties properties) {
        super(properties);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return geoCache;
    }
}
