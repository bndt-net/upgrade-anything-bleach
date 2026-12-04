package com.bleachmod.entity;

import java.util.List;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.progression.Progression;

import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * What the boss relics do (Design/Expansion.md section 13.1), server side. Charm relics work from a charm slot
 * ({@link Charms#has}). Effects that live in other lanes are offered as read-only hooks at the bottom (Ulquiorra's extra
 * air Shunpo, the White's Reiatsu bonus); everything else is here.
 */
public final class RelicEffects {
    private static final Identifier HEART_SPEED = BleachMod.id("runuganga_heart_speed");
    private static final Identifier NUMBER_103_SPEED = BleachMod.id("privaron_number_103_speed");
    private static final Identifier NUMBER_107_ATTACK = BleachMod.id("privaron_number_107_attack_speed");

    private RelicEffects() {
    }

    static boolean wears(Player player, Item item) {
        return Charms.has(player, item);
    }

    // ------------------------------------------------------------------ hooks for other lanes (read-only)

    /** Grand Fisher's lure: Hollows notice the wearer from 25% farther. Multiplier on notice range (1 without it). */
    public static double noticeMultiplier(Player player) {
        return wears(player, BossDrops.GRAND_FISHER_LURE.get()) ? EncounterStats.LURE_NOTICE_MULTIPLIER : 1.0;
    }

    /** Ulquiorra's wing bone: air Shunpo per airtime that Combat charges at the ground cost instead of double. */
    public static int extraAirShunpo(Player player) {
        return wears(player, BossDrops.VASTO_WING_BONE.get()) ? EncounterStats.WING_EXTRA_AIR_SHUNPO : 0;
    }

    /** The White's pale mask: multiplier on max Reiatsu (Systems/Combat should multiply the gear bonus by it). */
    public static float reiatsuMultiplier(Player player) {
        return wears(player, BossDrops.VASTO_PALE_MASK.get()) ? EncounterStats.PALE_MASK_REIATSU : 1f;
    }

    /** True if the player wears the Crown of Hueco Mundo on their head. */
    public static boolean crowned(Player player) {
        return player.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.HEAD).is(BossDrops.CROWN_OF_HUECO_MUNDO.get());
    }

    // ------------------------------------------------------------------ events

    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !(player.level() instanceof ServerLevel level) || !player.isAlive()) return;
        int t = player.tickCount;
        if (t % 2 == 0) heartSpeed(player);
        if (t % 10 == 0) {
            // Privaron numbers as charms (Design/Expansion.md 21.2).
            setModifier(player.getAttribute(Attributes.MOVEMENT_SPEED), NUMBER_103_SPEED,
                    wears(player, ExpansionInit.PRIVARON_NUMBER_103.get()) ? CompanionStats.NUMBER_103_SPEED : 0);
            setModifier(player.getAttribute(Attributes.ATTACK_SPEED), NUMBER_107_ATTACK,
                    wears(player, ExpansionInit.PRIVARON_NUMBER_107.get()) ? CompanionStats.NUMBER_107_ATTACK_SPEED : 0);
        }
        if (t % 5 == 0 && wears(player, ExpansionInit.PRIVARON_NUMBER_105.get()) && !player.onGround() && player.isShiftKeyDown()
                && !player.isInWater() && player.getDeltaMovement().y < 0) {
            refresh(player, MobEffects.SLOW_FALLING, 0);
        }
        if (t % 5 == 0) {
            if (wears(player, BossDrops.VASTO_SHARK_TOOTH.get()) && player.isInWater()) {
                refresh(player, MobEffects.WATER_BREATHING, 0);
                refresh(player, MobEffects.DOLPHINS_GRACE, 0);
            }
            if (wears(player, BossDrops.VASTO_WING_BONE.get()) && !player.onGround() && !player.isShiftKeyDown()
                    && player.fallDistance > EncounterStats.WING_FALL_TRIGGER) {
                refresh(player, MobEffects.SLOW_FALLING, 0);
            }
        }
        if (t % EncounterStats.DECAY_INTERVAL == 0 && wears(player, BossDrops.VASTO_CROWN_SHARD.get())) decayAura(level, player);
        if (t % EncounterStats.LURE_INTERVAL == 0 && wears(player, BossDrops.GRAND_FISHER_LURE.get())) lure(level, player);
    }

    private static void refresh(Player player, Holder<MobEffect> effect, int amplifier) {
        MobEffectInstance now = player.getEffect(effect);
        if (now == null || now.getDuration() < EncounterStats.RELIC_EFFECT_TICKS / 2) {
            player.addEffect(new MobEffectInstance(effect, EncounterStats.RELIC_EFFECT_TICKS, amplifier, true, false, true));
        }
    }

    private static void setModifier(AttributeInstance attr, Identifier id, double amount) {
        if (attr == null) return;
        AttributeModifier current = attr.getModifier(id);
        if (amount == 0) {
            if (current != null) attr.removeModifier(id);
        } else if (current == null || current.amount() != amount) {
            attr.addOrUpdateTransientModifier(new AttributeModifier(id, amount, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
    }

    /** Runuganga's heart: cancels the slowdown of soul sand (and any block with a speed factor below 1). */
    private static void heartSpeed(ServerPlayer player) {
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) return;
        double bonus = 0;
        if (wears(player, BossDrops.RUNUGANGA_HEART.get())) {
            float here = player.level().getBlockState(player.blockPosition()).getBlock().getSpeedFactor();
            float factor = here < 1f ? here
                    : player.level().getBlockState(player.getBlockPosBelowThatAffectsMyMovement()).getBlock().getSpeedFactor();
            if (factor > 0f && factor < 1f && !player.isInWater()) bonus = Math.min(EncounterStats.HEART_MAX_SPEED_BONUS, 1.0 / factor - 1.0);
        }
        AttributeModifier current = speed.getModifier(HEART_SPEED);
        if (bonus <= 0) {
            if (current != null) speed.removeModifier(HEART_SPEED);
        } else if (current == null || current.amount() != bonus) {
            speed.addOrUpdateTransientModifier(new AttributeModifier(HEART_SPEED, bonus, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
    }

    /** Baraggan's crown shard: hostile mobs close by decay. */
    private static void decayAura(ServerLevel level, ServerPlayer player) {
        double r = EncounterStats.DECAY_RADIUS;
        List<LivingEntity> near = level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(r),
                e -> e instanceof Enemy && e.isAlive() && !(e instanceof Player) && e.distanceToSqr(player) <= r * r);
        for (LivingEntity e : near) e.hurtServer(level, level.damageSources().wither(), EncounterStats.DECAY_DAMAGE);
    }

    /** Grand Fisher's lure: Plus souls and passive mobs close by walk to the wearer. */
    private static void lure(ServerLevel level, ServerPlayer player) {
        double r = EncounterStats.LURE_RADIUS, stop = EncounterStats.LURE_STOP_DISTANCE;
        List<PathfinderMob> near = level.getEntitiesOfClass(PathfinderMob.class, player.getBoundingBox().inflate(r),
                m -> m.isAlive() && (m instanceof PlusSoul || m.getType().getCategory() == MobCategory.CREATURE)
                        && m.distanceToSqr(player) <= r * r && m.distanceToSqr(player) > stop * stop);
        for (PathfinderMob m : near) m.getNavigation().moveTo(player, EncounterStats.LURE_SPEED);
    }

    /** Runuganga's heart: half fall damage. */
    static void onFall(LivingFallEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && wears(p, BossDrops.RUNUGANGA_HEART.get())) {
            event.setDamageMultiplier(event.getDamageMultiplier() * EncounterStats.HEART_FALL_MULTIPLIER);
        }
    }

    /** The Horned Hollow's horn: +10% damage dealt while masked. */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (event.getEntity().level().isClientSide()) return;
        if (event.getSource().getEntity() instanceof ServerPlayer p && wears(p, BossDrops.VASTO_HORN.get()) && Progression.get(p).masked()) {
            event.setAmount(event.getAmount() * EncounterStats.HORN_MASKED_DAMAGE);
        }
    }

    /** Acid coat: a melee hit with a coated weapon poisons and uses up one charge. */
    static void onDamagePost(LivingDamageEvent.Post event) {
        DamageSource source = event.getSource();
        if (!(source.getEntity() instanceof ServerPlayer p) || source.getDirectEntity() != p) return;
        // Privaron number 103: a sprinting melee hit kicks the target away.
        if (p.isSprinting() && event.getHealthDamage() > 0 && wears(p, ExpansionInit.PRIVARON_NUMBER_103.get())) {
            LivingEntity victim = event.getEntity();
            victim.knockback(CompanionStats.NUMBER_103_KNOCKBACK, p.getX() - victim.getX(), p.getZ() - victim.getZ(), source, 0f);
            victim.syncVelocity = true;
        }
        ItemStack weapon = p.getMainHandItem();
        Integer left = weapon.get(BossDrops.ACID_COAT.get());
        if (left == null || left <= 0 || event.getHealthDamage() <= 0) return;
        event.getEntity().addEffect(new MobEffectInstance(MobEffects.POISON, EncounterStats.ACID_POISON_TICKS,
                EncounterStats.ACID_POISON_AMPLIFIER), p);
        if (left <= 1) weapon.remove(BossDrops.ACID_COAT.get());
        else weapon.set(BossDrops.ACID_COAT.get(), left - 1);
    }

    /** Client tooltip for a coated weapon (the event only fires on the client; no client classes are touched). */
    static void onTooltip(ItemTooltipEvent event) {
        Integer left = event.getItemStack().get(BossDrops.ACID_COAT.get());
        if (left != null && left > 0) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.acid_coat", left).withStyle(ChatFormatting.DARK_GREEN));
        }
    }
}
