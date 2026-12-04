package com.bleachmod.combat;

import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.util.GeckoLibUtil;

/** An {@link ArtifactItem} (tooltip line) that is worn as armour and drawn as a GeckoLib model ({@link GeoArmor}). */
public class GeoArtifactArmorItem extends ArtifactItem implements GeoArmor {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    public GeoArtifactArmorItem(Properties properties) {
        super(properties);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return geoCache;
    }
}
