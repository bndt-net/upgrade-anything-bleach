package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.alchemy.Potion;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Spring Water potions: vanilla {@link Potion}s, so the potion, splash, lingering and tipped arrow items all work.
 * {@code bleachmod:spring_water} comes only from a glass bottle used on the White Bone Hell spring (World lane, looked
 * up by id); it is never brewed from plain water. Brewing is data-driven in 26.3: the mixes and the gunpowder / dragon's
 * breath container changes are recipe files under {@code data/bleachmod/recipe/brewing/}, written by
 * {@code ModSource/tools/spring_water_data.py}. Numbers in {@link CombatStats}.
 */
public final class CombatPotions {
    static final DeferredRegister<Potion> REGISTER = DeferredRegister.create(Registries.POTION, BleachMod.MODID);

    /** Potion names give the lang keys: {@code item.minecraft.potion.effect.<name>} and the splash/lingering/arrow forms. */
    private static final String SPRING_WATER_NAME = "bleachmod.spring_water";
    private static final String REISHI_INFUSION_NAME = "bleachmod.reishi_infusion";
    private static final String HOLLOW_WARD_NAME = "bleachmod.hollow_ward";

    public static final DeferredHolder<Potion, Potion> SPRING_WATER = REGISTER.register("spring_water",
            () -> new Potion(SPRING_WATER_NAME, new MobEffectInstance(CombatEffects.WHITE_BONE_HELL, CombatStats.SPRING_WATER_TICKS)));
    public static final DeferredHolder<Potion, Potion> LONG_SPRING_WATER = REGISTER.register("long_spring_water",
            () -> new Potion(SPRING_WATER_NAME, new MobEffectInstance(CombatEffects.WHITE_BONE_HELL, CombatStats.LONG_SPRING_WATER_TICKS)));
    public static final DeferredHolder<Potion, Potion> STRONG_SPRING_WATER = REGISTER.register("strong_spring_water",
            () -> new Potion(SPRING_WATER_NAME, new MobEffectInstance(CombatEffects.WHITE_BONE_HELL, CombatStats.STRONG_SPRING_WATER_TICKS, 1)));

    /** Spring Water + Reishi Dust. Instant, so it has no long form (like vanilla Healing). */
    public static final DeferredHolder<Potion, Potion> REISHI_INFUSION = REGISTER.register("reishi_infusion",
            () -> new Potion(REISHI_INFUSION_NAME, new MobEffectInstance(CombatEffects.REISHI_INFUSION, 1)));
    public static final DeferredHolder<Potion, Potion> STRONG_REISHI_INFUSION = REGISTER.register("strong_reishi_infusion",
            () -> new Potion(REISHI_INFUSION_NAME, new MobEffectInstance(CombatEffects.REISHI_INFUSION, 1, 1)));

    /** Spring Water + Hollow Fragment. */
    public static final DeferredHolder<Potion, Potion> HOLLOW_WARD = REGISTER.register("hollow_ward",
            () -> new Potion(HOLLOW_WARD_NAME, new MobEffectInstance(CombatEffects.HOLLOW_WARD, CombatStats.HOLLOW_WARD_TICKS)));
    public static final DeferredHolder<Potion, Potion> LONG_HOLLOW_WARD = REGISTER.register("long_hollow_ward",
            () -> new Potion(HOLLOW_WARD_NAME, new MobEffectInstance(CombatEffects.HOLLOW_WARD, CombatStats.LONG_HOLLOW_WARD_TICKS)));

    /** Reiatsu regeneration multiplier from White Bone Hell; 1 without it. Multiplied in by {@link FactionGear#regenMultiplier}. */
    public static float regenMultiplier(Player player) {
        MobEffectInstance effect = player.getEffect(CombatEffects.WHITE_BONE_HELL);
        if (effect == null) {
            return 1f;
        }
        float[] table = CombatStats.SPRING_WATER_REGEN_MULTIPLIER;
        return table[Math.clamp(effect.getAmplifier(), 0, table.length - 1)];
    }

    /** White Bone Hell starting: every harmful effect is washed off, as in the spring. Server only. */
    static void clearHarmful(LivingEntity mob) {
        List<Holder<MobEffect>> harmful = new ArrayList<>();
        for (MobEffectInstance effect : mob.getActiveEffects()) {
            if (effect.getEffect().value().getCategory() == MobEffectCategory.HARMFUL) {
                harmful.add(effect.getEffect());
            }
        }
        harmful.forEach(mob::removeEffect);
    }

    /** Reishi Infusion: restore a share of max Reiatsu, scaled by a splash's distance. Nothing while Sekkiseki-suppressed. */
    static void restoreReiatsu(LivingEntity mob, int amplifier, double scale) {
        if (!(mob instanceof ServerPlayer player) || SpiritPressure.suppressed(player)) {
            return;
        }
        SoulData data = Progression.get(player);
        if (!data.isAwakened()) {
            return;
        }
        float max = Progression.maxReiatsu(player);
        float gain = (float) (max * CombatStats.REISHI_INFUSION_SHARE * (amplifier + 1) * scale);
        if (gain > 0f && data.reiatsu() < max) {
            Progression.set(player, data.withReiatsu(Math.min(max, data.reiatsu() + gain)));
        }
    }

    /** Hollow Ward: less damage from a Hollow, whether it struck in person or its shot did. */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        LivingEntity target = event.getEntity();
        if (target.level().isClientSide() || !target.hasEffect(CombatEffects.HOLLOW_WARD)) {
            return;
        }
        Entity attacker = event.getSource().getEntity();
        if (attacker != null && attacker.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS)) {
            event.setAmount(event.getAmount() * CombatStats.HOLLOW_WARD_DAMAGE_MULTIPLIER);
        }
    }

    private CombatPotions() {
    }
}
