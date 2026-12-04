package com.bleachmod.goods;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/**
 * Squad 4 medicine (Design/Expansion.md section 15). All effects are applied on the server.
 * <ul>
 * <li>Bandage: use (1.5 s) heals 4 and stops the effects in {@link #CURED_BY_BANDAGE}; right click another living
 * being to bandage it instead (instant, short cooldown).</li>
 * <li>Healing Salve: 3 uses, each Regeneration II for 8 s.</li>
 * <li>Antidote: clears the effects in {@link #CURED_BY_ANTIDOTE}.</li>
 * <li>Moon Salve (section 21.1): one use, Regeneration III for 6 s.</li>
 * <li>Kaido Field Kit: 8 uses; heals 8 and 10 Reiatsu, yourself or (sneaking) every player within 5 blocks; 20 s
 * cooldown.</li>
 * </ul>
 * With the Squad Four Satchel in a charm slot, medicine is {@link GoodsStats#SATCHEL_STRENGTH} stronger (heal, Reiatsu,
 * effect time) and takes {@link GoodsStats#SATCHEL_SPEED} of the time to use.
 */
public class MedicineItem extends Item {
    public enum Kind {
        BANDAGE, SALVE, ANTIDOTE, FIELD_KIT, MOON_SALVE
    }

    /**
     * Mob effects a bandage stops: vanilla Wither, plus any "bleeding" effect another lane adds to
     * {@code data/bleachmod/tags/mob_effect/cured_by_bandage.json}.
     */
    public static final TagKey<MobEffect> CURED_BY_BANDAGE = TagKey.create(Registries.MOB_EFFECT, BleachMod.id("cured_by_bandage"));
    /**
     * Mob effects an antidote clears: Poison, Wither, Slowness, Nausea, plus Acidwire / Baraggan decay once another lane
     * adds them to {@code data/bleachmod/tags/mob_effect/cured_by_antidote.json}.
     */
    public static final TagKey<MobEffect> CURED_BY_ANTIDOTE = TagKey.create(Registries.MOB_EFFECT, BleachMod.id("cured_by_antidote"));

    private final Kind kind;

    public MedicineItem(Properties properties, Kind kind) {
        super(properties);
        this.kind = kind;
    }

    public Kind kind() {
        return this.kind;
    }

    static boolean hasSatchel(Player player) {
        return Charms.has(player, GoodsItems.SQUAD_FOUR_SATCHEL.get());
    }

    private static float strength(LivingEntity user) {
        return user instanceof Player player && hasSatchel(player) ? GoodsStats.SATCHEL_STRENGTH : 1f;
    }

    private float seconds() {
        return switch (this.kind) {
            case BANDAGE -> GoodsStats.BANDAGE_SECONDS;
            case SALVE -> GoodsStats.SALVE_SECONDS;
            case ANTIDOTE -> GoodsStats.ANTIDOTE_SECONDS;
            case FIELD_KIT -> GoodsStats.FIELD_KIT_SECONDS;
            case MOON_SALVE -> GoodsStats.MOON_SALVE_SECONDS;
        };
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        player.startUsingItem(hand);
        return InteractionResult.CONSUME;
    }

    @Override
    public ItemUseAnimation getUseAnimation(ItemStack stack) {
        return this.kind == Kind.ANTIDOTE ? ItemUseAnimation.DRINK : ItemUseAnimation.BRUSH;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity user) {
        float speed = user instanceof Player player && hasSatchel(player) ? GoodsStats.SATCHEL_SPEED : 1f;
        return Math.max(1, Math.round(seconds() * speed * 20));
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
        if (!(level instanceof ServerLevel server)) {
            return stack;
        }
        float strength = strength(entity);
        switch (this.kind) {
            case BANDAGE -> bandage(entity, strength);
            case SALVE -> entity.addEffect(new MobEffectInstance(MobEffects.REGENERATION,
                    Math.round(GoodsStats.SALVE_REGENERATION_TICKS * strength), GoodsStats.SALVE_REGENERATION_AMPLIFIER));
            case ANTIDOTE -> clear(entity, CURED_BY_ANTIDOTE);
            case MOON_SALVE -> entity.addEffect(new MobEffectInstance(MobEffects.REGENERATION,
                    Math.round(GoodsStats.MOON_SALVE_REGENERATION_TICKS * strength), GoodsStats.MOON_SALVE_REGENERATION_AMPLIFIER));
            case FIELD_KIT -> {
                List<LivingEntity> patients = new ArrayList<>();
                if (entity.isShiftKeyDown()) {
                    patients.addAll(server.getEntitiesOfClass(Player.class, new AABB(entity.blockPosition()).inflate(GoodsStats.FIELD_KIT_RANGE),
                            p -> p.isAlive() && !p.isSpectator() && p.distanceTo(entity) <= GoodsStats.FIELD_KIT_RANGE));
                }
                if (!patients.contains(entity)) {
                    patients.add(entity);
                }
                for (LivingEntity patient : patients) {
                    patient.heal(GoodsStats.FIELD_KIT_HEAL * strength);
                    if (patient instanceof ServerPlayer patientPlayer) {
                        GoodsEvents.addReiatsu(patientPlayer, GoodsStats.FIELD_KIT_REIATSU * strength);
                    }
                }
                if (entity instanceof Player player) {
                    player.getCooldowns().addCooldown(stack, GoodsStats.FIELD_KIT_COOLDOWN);
                }
            }
        }
        server.playSound(null, entity.getX(), entity.getY(), entity.getZ(),
                this.kind == Kind.ANTIDOTE ? SoundEvents.GENERIC_DRINK.value() : SoundEvents.WOOL_PLACE, SoundSource.PLAYERS, 0.7f, 1.1f);
        boolean infinite = entity instanceof Player player && player.hasInfiniteMaterials();
        if (!infinite) {
            if (stack.isDamageableItem()) {
                stack.hurtAndBreak(1, entity, entity.getUsedItemHand());
            } else {
                stack.consume(1, entity);
            }
        }
        return stack;
    }

    /** A bandage on another living being: instant, then a short cooldown. */
    @Override
    public InteractionResult interactLivingEntity(ItemStack stack, Player player, LivingEntity target, InteractionHand hand) {
        if (this.kind != Kind.BANDAGE || target == player || !target.isAlive()) {
            return InteractionResult.PASS;
        }
        if (player.level() instanceof ServerLevel server) {
            bandage(target, strength(player));
            server.playSound(null, target.getX(), target.getY(), target.getZ(), SoundEvents.WOOL_PLACE, SoundSource.PLAYERS, 0.7f, 1.1f);
            player.getCooldowns().addCooldown(stack, GoodsStats.BANDAGE_OTHER_COOLDOWN);
            stack.consume(1, player);
        }
        return InteractionResult.SUCCESS;
    }

    private static void bandage(LivingEntity patient, float strength) {
        patient.heal(GoodsStats.BANDAGE_HEAL * strength);
        clear(patient, CURED_BY_BANDAGE);
    }

    /** Removes every active effect in the tag. */
    static void clear(LivingEntity patient, TagKey<MobEffect> tag) {
        List<MobEffectInstance> active = new ArrayList<>(patient.getActiveEffects());
        for (MobEffectInstance effect : active) {
            if (effect.getEffect().is(tag)) {
                patient.removeEffect(effect.getEffect());
            }
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod." + this.kind.name().toLowerCase(Locale.ROOT)).withStyle(ChatFormatting.GRAY));
        if (stack.isDamageableItem()) {
            int left = stack.getMaxDamage() - stack.getDamageValue();
            builder.accept(Component.translatable("tooltip.bleachmod.uses_left", left, stack.getMaxDamage()).withStyle(ChatFormatting.DARK_GRAY));
        }
    }
}
