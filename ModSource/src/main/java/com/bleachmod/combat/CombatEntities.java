package com.bleachmod.combat;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import com.bleachmod.BleachMod;

/** Combat entity types. */
public final class CombatEntities {
    static final DeferredRegister.Entities REGISTER = DeferredRegister.createEntities(BleachMod.MODID);

    /** Every Getsuga, Cero, acid spit and leech bomb. The kind is carried by its display item. */
    public static final DeferredHolder<EntityType<?>, EntityType<BleachProjectile>> PROJECTILE = REGISTER.registerEntityType(
            "spirit_projectile", BleachProjectile::new, MobCategory.MISC,
            b -> b.sized(0.5f, 0.5f).clientTrackingRange(8).updateInterval(2));

    /** The Training Dummy (section 16): an unbreakable armour stand that shows the damage it takes. */
    public static final DeferredHolder<EntityType<?>, EntityType<TrainingDummy>> TRAINING_DUMMY = REGISTER.registerEntityType(
            "training_dummy", TrainingDummy::new, MobCategory.MISC,
            b -> b.sized(0.5f, 1.975f).eyeHeight(1.7775f).clientTrackingRange(10));

    /** The soul a Hollow player's kill leaves behind ({@link HollowSoul}); drawn as soul-fire particles only. */
    public static final DeferredHolder<EntityType<?>, EntityType<HollowSoul>> HOLLOW_SOUL = REGISTER.registerEntityType(
            "hollow_soul", HollowSoul::new, MobCategory.MISC,
            b -> b.sized(0.4f, 0.4f).clientTrackingRange(6).updateInterval(10).noSave());

    static void onAttributes(EntityAttributeCreationEvent event) {
        event.put(TRAINING_DUMMY.get(), ArmorStand.createAttributes().build());
    }

    private CombatEntities() {
    }
}
