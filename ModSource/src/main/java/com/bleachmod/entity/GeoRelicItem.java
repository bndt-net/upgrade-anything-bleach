package com.bleachmod.entity;

import com.bleachmod.combat.GeoArmor;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.util.GeckoLibUtil;

/** A relic armour item drawn as a GeckoLib model when worn ({@link GeoArmor}). */
public class GeoRelicItem extends RelicItem implements GeoArmor {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    public GeoRelicItem(Properties properties) {
        super(properties);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return geoCache;
    }
}
