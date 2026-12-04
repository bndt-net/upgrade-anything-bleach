package com.bleachmod.combat;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.effect.MobEffectCategory;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Combat mob effects. */
public final class CombatEffects {
    static final DeferredRegister<MobEffect> REGISTER = DeferredRegister.create(Registries.MOB_EFFECT, BleachMod.MODID);

    /** From a Spirit Thread: every Imprint gain is doubled while it lasts. The doubling is in {@link Imprint}. */
    public static final DeferredHolder<MobEffect, MobEffect> RESONANCE = REGISTER.register("resonance", Resonance::new);

    /** Ice techniques: no walking and no jumping while it lasts. Applied together with Slowness IV. */
    public static final DeferredHolder<MobEffect, MobEffect> FROZEN = REGISTER.register("frozen", Frozen::new);

    /**
     * Royal Feast from the Gatonden: +{@link PathStats#ROYAL_FEAST_REIATSU} max Reiatsu while it lasts. The bonus is
     * read through {@link FactionGear#reiatsuBonusFlat}.
     */
    public static final DeferredHolder<MobEffect, MobEffect> ROYAL_FEAST = REGISTER.register("royal_feast", RoyalFeast::new);

    /**
     * Sekkiseki Cuffs (Expansion.md 9.1): cannot release, use techniques, Cero or Shunpo. Ends early after
     * {@link CombatStats#BOUND_BREAK_DAMAGE} damage ({@link Binding}). Read by other lanes through {@link CombatHooks}.
     */
    public static final DeferredHolder<MobEffect, MobEffect> BOUND = REGISTER.register("bound", () -> new Marker(MobEffectCategory.HARMFUL, 0xD8D4C8));

    /** Sekkiseki Dagger on a Hollow: no Cero while it lasts. Read through {@link CombatHooks#sealed}. */
    public static final DeferredHolder<MobEffect, MobEffect> SEALED = REGISTER.register("sealed", () -> new Marker(MobEffectCategory.HARMFUL, 0xA9A49A));

    /**
     * Caja Negacion (Expansion.md 23.2): held in place, untouchable, not targeting and not targeted. Movement is taken
     * away here; damage and targeting are refused by {@link Negacion}. Read by other lanes through {@link CombatHooks#negacion}.
     */
    public static final DeferredHolder<MobEffect, MobEffect> NEGACION = REGISTER.register("negacion", NegacionEffect::new);

    private static final class NegacionEffect extends MobEffect {
        NegacionEffect() {
            super(MobEffectCategory.NEUTRAL, CombatStats.NEGACION_COLOR);
            addAttributeModifier(Attributes.MOVEMENT_SPEED, BleachMod.id("negacion_speed"), -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
            addAttributeModifier(Attributes.JUMP_STRENGTH, BleachMod.id("negacion_jump"), -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
            addAttributeModifier(Attributes.FLYING_SPEED, BleachMod.id("negacion_flying"), -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
            addAttributeModifier(Attributes.KNOCKBACK_RESISTANCE, BleachMod.id("negacion_knockback"), 1.0, AttributeModifier.Operation.ADD_VALUE);
        }

        @Override
        public boolean shouldApplyEffectTickThisTick(int tickCount, int amplification) {
            return true;
        }

        @Override
        public boolean applyEffectTick(net.minecraft.server.level.ServerLevel level, net.minecraft.world.entity.LivingEntity mob, int amplification) {
            Negacion.hold(level, mob);
            return true;
        }
    }

    /** An effect that does nothing by itself; the rules that read it live elsewhere. */
    private static final class Marker extends MobEffect {
        Marker(MobEffectCategory category, int color) {
            super(category, color);
        }
    }

    private static final class RoyalFeast extends MobEffect {
        private static final int COLOR = 0xFFD27A;

        RoyalFeast() {
            super(MobEffectCategory.BENEFICIAL, COLOR);
        }
    }

    private static final class Frozen extends MobEffect {
        private static final int COLOR = 0xBFEFFF;

        Frozen() {
            super(MobEffectCategory.HARMFUL, COLOR);
            addAttributeModifier(Attributes.MOVEMENT_SPEED, BleachMod.id("frozen_speed"), -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
            addAttributeModifier(Attributes.JUMP_STRENGTH, BleachMod.id("frozen_jump"), -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
            addAttributeModifier(Attributes.FLYING_SPEED, BleachMod.id("frozen_flying"), -1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        }
    }

    private static final class Resonance extends MobEffect {
        private static final int COLOR = 0x8FD8FF;

        Resonance() {
            super(MobEffectCategory.BENEFICIAL, COLOR);
        }
    }

    private CombatEffects() {
    }
}
