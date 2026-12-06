package com.bleachmod.combat;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.net.Ability;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.SkillTree;
import com.bleachmod.skill.Skills;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.bleachmod.world.Rifts;
import com.bleachmod.world.Travel;
import com.bleachmod.world.WorldRules;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * The Hollow path (Design/Paths.md, "Hollow (Arrancar)"): what each ability key does for a Hollow, the claws, the
 * Sealed Blade, the techniques' effects, Hierro, Resurrección ({@code SoulData.release == 2}, so the HUD and the VFX
 * lane's aura see it), devouring, the Encroachment (Broken Chain trial) and the stage ladder. Everything runs on the
 * server. Numbers live in {@link PathStats}.
 */
public final class Hollow {
    static final int RESURRECCION_RELEASE = 2;
    /** Palette (the VFX lane's VfxTune names): mask bone, Hollow red, Cero red, Gran Rey Cero's deeper red. */
    static final int HOLLOW_BONE = 0xEDE6D6;
    static final int HOLLOW_RED = 0xB0181E;
    static final int CERO_RED = 0xE0162B;
    static final int GRAN_REY_RED = 0xB0101E;
    private static final int SECOND = 20;
    /** A player's base attack damage and speed, which the claw modifiers are added to. */
    private static final double BASE_DAMAGE = 1.0;
    private static final double BASE_SPEED = 4.0;

    private static final Identifier CLAW_DAMAGE_ID = BleachMod.id("hollow_claw_damage");
    private static final Identifier CLAW_SPEED_ID = BleachMod.id("hollow_claw_speed");
    private static final Identifier FORM_ARMOR_ID = BleachMod.id("hollow_resurreccion_armor");
    private static final Identifier FORM_SPEED_ID = BleachMod.id("hollow_resurreccion_speed");

    private static final Set<UUID> HIERRO = new HashSet<>();
    /** Game time of the last Hierro block effect and quest trigger (at most one per {@link PathStats#HIERRO_BLOCK_INTERVAL}). */
    private static final Map<UUID, Long> HIERRO_SHOWN = new HashMap<>();
    /** The Encroachment: game time at which the trial runs out. In memory only: a logout ends it with no penalty. */
    private static final Map<UUID, Long> TRIAL = new HashMap<>();
    /** Gonzui (skill keystone): game time until which a fresh meal empowers the Hollow. */
    private static final Map<UUID, Long> GONZUI = new HashMap<>();

    // ------------------------------------------------------------------ keys

    /**
     * The stage the keys follow: the saved stage, or in Creative the top of the ladder, except that the Bound Mask held
     * in the main hand in Creative gives the stage-2 set (Roar, Cero, Lunge, Pounce).
     */
    static int stage(Player player) {
        if (Unbound.active(player) && player.getMainHandItem().is(CombatItems.BOUND_MASK.get())) {
            return Stage.SHIKAI;
        }
        return Unbound.stage(player);
    }

    /** Returns the key cooldown to apply, or 0. Techniques keep their own cooldowns. */
    static int key(ServerPlayer player, Ability ability) {
        // No item is asked for: a Hollow's mask is part of it (owner ruling 2026-12-05; the Bound Mask item is retired).
        switch (ability) {
            case RELEASE -> {
                PathTechnique art = release(player);
                if (art != null) {
                    PathTechniques.use(player, art);
                    return 0;
                }
                if (releaseKey(player)) {
                    toggleResurreccion(player);
                    return CombatStats.COOLDOWN_RELEASE;
                }
                return toggleBlade(player) ? CombatStats.COOLDOWN_RELEASE : 0;
            }
            case SPECIAL -> {
                PathTechniques.use(player, special(player));
                return 0;
            }
            case SHUNPO -> {
                PathTechniques.use(player, shunpo(player));
                return 0;
            }
            case MASK -> {
                PathTechnique art = mask(player);
                if (art == PathTechnique.HIERRO && hierroActive(player)) {
                    HIERRO.remove(player.getUUID());
                    player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.hierro_off"));
                    return PathStats.COOLDOWN_TOGGLE;
                }
                PathTechniques.use(player, art);
                return 0;
            }
            default -> {
                return 0;
            }
        }
    }

    // One set of keys (reworked 2026-12-05): the stage, the Sealed Blade in the hand and Resurrección pick what a key does.

    /** Z: the Roar before the Sealed Blade (stages 1-2); null means the blade (draw, dismiss) or the release, see {@link #releaseKey}. */
    static @org.jspecify.annotations.Nullable PathTechnique release(Player player) {
        return stage(player) < Stage.BANKAI ? PathTechnique.HOLLOW_ROAR : null;
    }

    /**
     * From stage 3, what Z does when it is not the Roar: true for Resurrección (in the form: seal it; at stage 4 with the
     * Sealed Blade in hand: release it), false for the blade itself (draw it; at stage 3, dismiss it).
     */
    static boolean releaseKey(Player player) {
        return resurreccion(player) || stage(player) >= Stage.VISORED && holdsBlade(player);
    }

    /**
     * V: Rend (stage 1), Cero (stage 2). An Arrancar's V follows the hand: Cero with the Sealed Blade drawn, Bala from
     * the bare fist. Gran Rey Cero in Resurrección.
     */
    static PathTechnique special(Player player) {
        int stage = stage(player);
        if (resurreccion(player)) {
            return PathTechnique.GRAN_REY_CERO;
        }
        if (stage < Stage.SHIKAI) {
            return PathTechnique.REND;
        }
        if (stage == Stage.SHIKAI) {
            return PathTechnique.HOLLOW_CERO;
        }
        return holdsBlade(player) ? PathTechnique.HOLLOW_CERO : PathTechnique.BALA;
    }

    /** B: the Lunge, Sonído from stage 3. */
    static PathTechnique shunpo(Player player) {
        return stage(player) >= Stage.BANKAI ? PathTechnique.SONIDO : PathTechnique.HOLLOW_LUNGE;
    }

    /** N: Acid Spit (stage 1), Pounce (stage 2), Hierro from stage 3; Bala in Resurrección (the form is its own armour). */
    static PathTechnique mask(Player player) {
        if (resurreccion(player)) {
            return PathTechnique.BALA;
        }
        int stage = stage(player);
        return stage >= Stage.BANKAI ? PathTechnique.HIERRO : stage == Stage.SHIKAI ? PathTechnique.POUNCE : PathTechnique.ACID_SPIT;
    }

    /**
     * Using the Sealed Blade (the item's right click, {@link SealedBladeItem}): held up, it swallows the next shot and
     * answers with a Cero (Cero Doble); sneaking, it tears a Garganta open (Descorrer).
     */
    static void useBlade(ServerPlayer player) {
        PathTechniques.use(player, player.isShiftKeyDown() ? PathTechnique.DESCORRER : PathTechnique.CERO_DOBLE);
    }

    // ------------------------------------------------------------------ claws and the Sealed Blade

    static boolean holdsBlade(Player player) {
        return player.getMainHandItem().getItem() instanceof SealedBladeItem;
    }

    /** The hand a Hollow strikes with: empty (claws), the Sealed Blade, or in Creative the Bound Mask held up. */
    private static boolean clawHand(Player player) {
        ItemStack held = player.getMainHandItem();
        return held.isEmpty() || held.getItem() instanceof SealedBladeItem
                || Unbound.active(player) && held.is(CombatItems.BOUND_MASK.get());
    }

    /** Bare claws: the main hand empty, or the Bound Mask held up in Creative. */
    private static boolean bareClaws(Player player) {
        ItemStack held = player.getMainHandItem();
        return held.isEmpty() || Unbound.active(player) && held.is(CombatItems.BOUND_MASK.get());
    }

    /**
     * True if this player's melee blow is a Hollow's claw or Sealed Blade blow, which the skill tree counts as a sword
     * blow and not a bare-handed one (Design/Paths.md, "Path rules"). Server side.
     */
    public static boolean meleeIsSword(Player player) {
        return Unbound.keys(player) == SoulData.PATH_HOLLOW && clawHand(player);
    }

    /** Who may draw and keep the Sealed Blade: a Hollow of stage 3 or more, or anyone in Creative. */
    static boolean mayHoldBlade(Player player) {
        if (Unbound.active(player)) {
            return true;
        }
        SoulData data = Progression.get(player);
        return data.isHollow() && data.stage() >= Stage.BANKAI;
    }

    /** Draws the Sealed Blade into an empty main hand, or dismisses it if held. Returns true if something changed. */
    private static boolean toggleBlade(ServerPlayer player) {
        Inventory inventory = player.getInventory();
        int selected = inventory.getSelectedSlot();
        if (holdsBlade(player)) {
            inventory.setItem(selected, ItemStack.EMPTY);
            player.level().playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_IRON.value(), player.getSoundSource(), 0.6f, 0.7f);
            return true;
        }
        if (PathTechniques.refuseSuppressed(player)) {
            return false;
        }
        if (!inventory.getItem(selected).isEmpty()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.hands_full"));
            return false;
        }
        inventory.setItem(selected, new ItemStack(CombatItems.ARRANCAR_ZANPAKUTO.get()));
        player.level().playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_NETHERITE.value(), player.getSoundSource(), 1f, 0.8f);
        return true;
    }

    /** Claw damage and attack speed while the hand strikes with claws; taken off otherwise. */
    private static void claws(ServerPlayer player) {
        boolean bare = bareClaws(player);
        boolean form = resurreccion(player);
        int stage = Math.clamp(stage(player), 1, PathStats.CLAW_DAMAGE.length - 1);
        double damage = !bare ? 0 : (form ? PathStats.RESURRECCION_CLAW_DAMAGE : PathStats.CLAW_DAMAGE[stage]) - BASE_DAMAGE;
        double speed = !bare ? 0 : (form ? PathStats.RESURRECCION_CLAW_SPEED : PathStats.CLAW_SPEED) - BASE_SPEED;
        setModifier(player, Attributes.ATTACK_DAMAGE, CLAW_DAMAGE_ID, damage, AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.ATTACK_SPEED, CLAW_SPEED_ID, speed, AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.ARMOR, FORM_ARMOR_ID, form ? PathStats.RESURRECCION_ARMOR : 0, AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.MOVEMENT_SPEED, FORM_SPEED_ID, form ? PathStats.RESURRECCION_SPEED : 0,
                AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    }

    // ------------------------------------------------------------------ technique checks (PathTechnique checks)

    /** Cero, Bala, Rend and Gran Rey Cero need the hand empty or holding the Sealed Blade. */
    static boolean canClaw(ServerPlayer player, ServerLevel level) {
        if (!clawHand(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.need_claws"));
            return false;
        }
        return true;
    }

    static boolean canCero(ServerPlayer player, ServerLevel level) {
        if (hierroActive(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.hierro_no_cero"));
            return false;
        }
        return canClaw(player, level);
    }

    static boolean canLunge(ServerPlayer player, ServerLevel level) {
        return PathTechniques.canDash(player, player.getLookAngle(), PathStats.LUNGE_DISTANCE + Skills.bonus(player, SkillStat.FLASH_RANGE));
    }

    static boolean canSonido(ServerPlayer player, ServerLevel level) {
        if (hierroActive(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.hierro_no_sonido"));
            return false;
        }
        return PathTechniques.canDash(player, player.getLookAngle(), PathStats.SONIDO_DISTANCE + Skills.bonus(player, SkillStat.FLASH_RANGE));
    }

    static boolean canHierro(ServerPlayer player, ServerLevel level) {
        if (!Unbound.free(player) && Progression.get(player).reiatsu() < PathStats.HIERRO_DRAIN) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.no_reiatsu"));
            return false;
        }
        return true;
    }

    static boolean canDescorrer(ServerPlayer player, ServerLevel level) {
        if (Travel.sealed(level)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.garganta_sealed"));
            return false;
        }
        return true;
    }

    static boolean canResurreccion(ServerPlayer player, ServerLevel level) {
        if (!holdsBlade(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.need_blade"));
            return false;
        }
        return true;
    }

    /** Gran Rey Cero's blood price: 4 health, less with the Hollow tab's node; nothing in Creative. */
    private static float bloodPrice(ServerPlayer player) {
        return Unbound.active(player) ? 0f : Math.max(0f, PathStats.GRAN_REY_CERO_BLOOD + Skills.bonus(player, SkillStat.BLOOD_PRICE));
    }

    static boolean canGranReyCero(ServerPlayer player, ServerLevel level) {
        if (!canCero(player, level)) {
            return false;
        }
        float price = bloodPrice(player);
        if (price > 0 && player.getHealth() <= price) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.blood_price", Math.round(price)));
            return false;
        }
        return true;
    }

    // ------------------------------------------------------------------ technique effects (PathTechnique acts)

    static void lunge(ServerPlayer player, ServerLevel level) {
        // HOLLOW_LUNGE in Hollow red.
        PathTechniques.dash(player, player.getLookAngle(), PathStats.LUNGE_DISTANCE + Skills.bonus(player, SkillStat.FLASH_RANGE),
                VfxKind.HOLLOW_LUNGE, HOLLOW_RED);
        level.playSound(null, player.blockPosition(), SoundEvents.RAVAGER_ATTACK, player.getSoundSource(), 0.6f, 1.4f);
    }

    static void sonido(ServerPlayer player, ServerLevel level) {
        // SONIDO in bone white.
        PathTechniques.dash(player, player.getLookAngle(), PathStats.SONIDO_DISTANCE + Skills.bonus(player, SkillStat.FLASH_RANGE),
                VfxKind.SONIDO, HOLLOW_BONE);
    }

    static void rend(ServerPlayer player, ServerLevel level) {
        float damage = (stage(player) >= Stage.SHIKAI ? PathStats.REND_DAMAGE_ADJUCHAS : PathStats.REND_DAMAGE) * gonzuiMelee(player);
        for (LivingEntity target : Techniques.inCone(player, PathStats.REND_RANGE, PathStats.REND_HALF_ANGLE)) {
            Techniques.hurt(player, target, damage);
        }
        Vec3 look = player.getLookAngle();
        // REND: the claw sweep, in Hollow red, scaled to the reach.
        Vfx.play(level, player.position().add(0, player.getBbHeight() * 0.7, 0), VfxKind.REND, look, (float) (PathStats.REND_RANGE / 3.5), HOLLOW_RED);
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, player.getSoundSource(), 1f, 0.6f);
        level.playSound(null, player.blockPosition(), SoundEvents.RAVAGER_ATTACK, player.getSoundSource(), 0.7f, 1.1f);
    }

    /** The Cero grows with the stage (PathStats.HOLLOW_CERO_*): size, damage, blast, crater and wind-up. */
    static void cero(ServerPlayer player, ServerLevel level) {
        int stage = Math.clamp(stage(player), Stage.SHIKAI, PathStats.HOLLOW_CERO_SIZE.length - 1);
        float size = PathStats.HOLLOW_CERO_SIZE[stage];
        float damage = PathStats.HOLLOW_CERO_DAMAGE[stage] * Skills.bonus(player, SkillStat.CERO_DAMAGE);
        float refund = PathTechniques.paidNow() * CombatStats.CERO_FIZZLE_REFUND;
        // Held to charge (Delayed.hold): let go to fire; damage, burst and crater grow with the hold.
        Delayed.hold(player, VfxKind.CERO_CHARGE, size, CERO_RED, () -> true, null, f -> {
            float power = Delayed.holdPower(f);
            // the one Cero path every Cero takes (mobs pass their own colour; the player's red is drawn untinted)
            BleachProjectile shot = Projectiles.shootCero(player, null, player.getLookAngle(), damage * power, CERO_RED, size);
            if (shot != null) {
                shot.setBlast(ProjectileKind.CERO.blast * size * power);
                shot.setCrater(WorldDamage.ceroRadius(ProjectileKind.CERO, player) * size * power);
            }
            level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_BOOM, player.getSoundSource(),
                    0.8f + 0.4f * (size * power - 1f), 1.4f - 0.4f * (size * power - 1f)); // a bigger Cero sounds louder and deeper
        }, () -> PathTechniques.refund(player, refund));
    }

    static void bala(ServerPlayer player, ServerLevel level) {
        BleachProjectile shot = Projectiles.shoot(player, ProjectileKind.BALA, PathStats.BALA_DAMAGE, PathStats.BALA_SPEED);
        if (shot != null) {
            shot.setLifetime(PathStats.BALA_LIFETIME);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.BLAZE_SHOOT, player.getSoundSource(), 0.7f, 1.7f);
    }

    static void hierroOn(ServerPlayer player, ServerLevel level) {
        HIERRO.add(player.getUUID());
        Stances.onHierroOn(player); // Hierro and the Reiatsu Guard never run together
        // HIERRO_ON: the skin hardening.
        Vfx.play(level, player.position(), VfxKind.HIERRO_ON, Vec3.ZERO, 1f, Vfx.DEFAULT_COLOR);
        level.playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_IRON.value(), player.getSoundSource(), 1f, 0.6f);
    }

    static boolean hierroActive(Player player) {
        return HIERRO.contains(player.getUUID());
    }

    /** Ends Hierro (the Guard going up, {@link Stances}). Returns true if it was on. */
    static boolean endHierro(Player player) {
        return HIERRO.remove(player.getUUID());
    }

    static void descorrer(ServerPlayer player, ServerLevel level) {
        Direction facing = player.getDirection();
        BlockPos ahead = player.blockPosition().relative(facing, WorldRules.RIFT_DISTANCE);
        if (!Rifts.openRift(level, ahead, facing.getClockWise().getAxis(), WorldRules.SHARD_RIFT_TICKS, player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.garganta_no_room"));
            PathTechniques.abort(); // refunded, no cooldown
            return;
        }
        if (Unbound.earned(player, PathTechnique.DESCORRER)) {
            Quests.trigger(player, QuestEvent.OPEN_GATE, "garganta", 1); // the same trigger as a Garganta Shard
        }
    }

    /** In Resurrección: a Hollow's own ({@code SoulData.release}), or one borrowed in Creative (Unbound). */
    static boolean resurreccion(Player player) {
        return Unbound.pathForm(player, SoulData.PATH_HOLLOW) == RESURRECCION_RELEASE;
    }

    private static void toggleResurreccion(ServerPlayer player) {
        if (resurreccion(player)) {
            Unbound.setPathForm(player, SoulData.PATH_HOLLOW, 0);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.resurreccion_off"));
            return;
        }
        PathTechniques.use(player, PathTechnique.RESURRECCION);
    }

    static void resurreccionOn(ServerPlayer player, ServerLevel level) {
        // The Sealed Blade is taken into the body. Not in Creative for a borrower: the blade in hand is what lends the keys.
        if (holdsBlade(player) && Progression.get(player).isHollow()) {
            player.getInventory().setItem(player.getInventory().getSelectedSlot(), ItemStack.EMPTY);
        }
        Unbound.setPathForm(player, SoulData.PATH_HOLLOW, RESURRECCION_RELEASE);
        if (HIERRO.remove(player.getUUID())) { // the form has no Hierro key: N is Bala there
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.hierro_off"));
        }
        level.playSound(null, player.blockPosition(), SoundEvents.WITHER_SPAWN, player.getSoundSource(), 0.6f, 1.4f);
    }

    static void granReyCero(ServerPlayer player, ServerLevel level) {
        float price = bloodPrice(player);
        if (price > 0) {
            player.setHealth(player.getHealth() - price); // taken now, not given back if the charge is broken
        }
        float damage = PathStats.GRAN_REY_CERO_DAMAGE * Skills.bonus(player, SkillStat.CERO_DAMAGE);
        float refund = PathTechniques.paidNow() * CombatStats.CERO_FIZZLE_REFUND; // the blood price is not given back
        // Held to charge (Delayed.hold), slowed (no longer rooted) while it gathers; let go to fire.
        Delayed.hold(player, VfxKind.GRAN_REY_CERO_CHARGE, 1f, GRAN_REY_RED, () -> true,
                () -> player.addEffect(new MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOWNESS, 3, CombatStats.GRAN_REY_HOLD_SLOW_AMPLIFIER, false, false, true)),
                f -> {
                    float power = Delayed.holdPower(f);
                    BleachProjectile shot = Projectiles.shoot(player, ProjectileKind.GRAN_REY_CERO, damage * power, PathStats.GRAN_REY_CERO_SPEED,
                            PathStats.GRAN_REY_CERO_SIZE);
                    if (shot != null) {
                        // Drawn larger than any Cero, but the burst and crater are Gran Rey Cero's own, grown by the hold.
                        shot.setBlast(PathStats.GRAN_REY_CERO_BLAST * power);
                        shot.setCrater(WorldDamage.ceroRadius(ProjectileKind.GRAN_REY_CERO, player) * power);
                    }
                    level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_BOOM, player.getSoundSource(), 1.2f, 0.6f);
                }, () -> PathTechniques.refund(player, refund));
    }

    // ------------------------------------------------------------------ the keyed arts (appended 2026-12-04)

    /** Cero Doble: game time until which a Cero (any shot) striking this Hollow is swallowed and fired back. */
    private static final Map<UUID, Long> DOBLE = new HashMap<>();

    /** The Hollow's Roar: a cone of sound that hurts, slows and weakens; stronger in Resurrección. */
    static void roar(ServerPlayer player, ServerLevel level) {
        float mult = resurreccion(player) ? PathStats.HOLLOW_ROAR_RELEASED : 1f;
        for (LivingEntity target : Techniques.inCone(player, PathStats.HOLLOW_ROAR_RANGE * mult, PathStats.HOLLOW_ROAR_HALF_ANGLE)) {
            if (Techniques.hurt(player, target, PathStats.HOLLOW_ROAR_DAMAGE * mult)) {
                target.addEffect(new MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOWNESS, PathStats.HOLLOW_ROAR_SLOW_TICKS, 1), player);
                target.addEffect(new MobEffectInstance(net.minecraft.world.effect.MobEffects.WEAKNESS, PathStats.HOLLOW_ROAR_SLOW_TICKS, 0), player);
            }
        }
        // HOLLOW_ROAR in Hollow red.
        Vfx.play(level, player.position().add(0, player.getBbHeight() * 0.8, 0), VfxKind.HOLLOW_ROAR, player.getLookAngle(), mult, HOLLOW_RED);
        level.playSound(null, player.blockPosition(), SoundEvents.RAVAGER_ROAR, player.getSoundSource(), 1.2f, resurreccion(player) ? 0.7f : 1f);
    }

    /** Acid Spit: a gob of acid that poisons (the Hollow mobs' own projectile). */
    static void acidSpit(ServerPlayer player, ServerLevel level) {
        Projectiles.shoot(player, ProjectileKind.ACID_SPIT, PathStats.ACID_SPIT_DAMAGE, PathStats.ACID_SPIT_SPEED);
        level.playSound(null, player.blockPosition(), SoundEvents.LLAMA_SPIT, player.getSoundSource(), 1f, 0.7f);
    }

    static boolean hasPounceTarget(ServerPlayer player, ServerLevel level) {
        return Arts.needTarget(player, PathStats.POUNCE_RANGE);
    }

    /** Pounce: a leap onto the foe in sight, landing claws first. */
    static void pounce(ServerPlayer player, ServerLevel level) {
        LivingEntity target = Arts.lineTarget(player, PathStats.POUNCE_RANGE);
        if (target == null) {
            PathTechniques.abort();
            return;
        }
        Vec3 start = player.position();
        Vec3 toward = target.position().subtract(start);
        double reach = Math.max(0, toward.length() - (target.getBbWidth() / 2 + 0.6));
        Vec3 offset = FlashStep.offsetOrStay(player, toward, reach); // lands on footing next to the foe, up or down
        player.teleportTo(start.x + offset.x, start.y + offset.y, start.z + offset.z);
        player.resetFallDistance();
        // HOLLOW_LUNGE in Hollow red, then REND at the target.
        Vfx.play(level, start, VfxKind.HOLLOW_LUNGE, offset, 1f, HOLLOW_RED);
        Techniques.hurt(player, target, PathStats.POUNCE_DAMAGE * gonzuiMelee(player));
        Vfx.play(level, new Vec3(target.getX(), target.getY(0.6), target.getZ()), VfxKind.REND, toward, 0.8f, HOLLOW_RED);
        level.playSound(null, player.blockPosition(), SoundEvents.RAVAGER_ATTACK, player.getSoundSource(), 1f, 1.2f);
    }

    /** Cero Doble: the mouth opens; the next shot that strikes within the window is swallowed and spat back as a Cero. */
    static void ceroDoble(ServerPlayer player, ServerLevel level) {
        DOBLE.put(player.getUUID(), level.getGameTime() + PathStats.CERO_DOBLE_WINDOW_TICKS);
        // CERO_DOBLE_OPEN: the open mouth waiting to swallow a shot, in Cero red.
        Vfx.play(level, player.getEyePosition().add(player.getLookAngle().scale(0.6)), VfxKind.CERO_DOBLE_OPEN, player.getLookAngle(), 0.7f, CERO_RED);
        level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_CHARGE, player.getSoundSource(), 0.8f, 1.6f);
    }

    /**
     * Cero Doble's window closed with nothing swallowed: the gathered Reiatsu leaves anyway as a weaker Cero along the
     * look (owner request 2026-12-05: "cero doble isn't doing anything"), so the cast is never wasted.
     */
    private static void doubleClosed(ServerPlayer player) {
        Long until = DOBLE.get(player.getUUID());
        if (until == null || player.level().getGameTime() <= until) {
            return;
        }
        DOBLE.remove(player.getUUID());
        if (!player.isAlive() || CombatHooks.bound(player) || SpiritPressure.suppressed(player)) {
            return;
        }
        ServerLevel level = player.level();
        Projectiles.shoot(player, ProjectileKind.CERO, PathStats.CERO_DOBLE_EMPTY_DAMAGE * Skills.bonus(player, SkillStat.CERO_DAMAGE),
                CombatStats.CERO_SPEED);
        level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_BOOM, player.getSoundSource(), 0.7f, 1.5f);
    }

    /** A shot striking a Hollow whose Cero Doble is open: swallowed and fired back at the shooter. */
    static void onIncomingDamage(net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        Long until = DOBLE.get(player.getUUID());
        if (until == null) {
            return;
        }
        ServerLevel level = player.level();
        if (level.getGameTime() > until) {
            DOBLE.remove(player.getUUID());
            return;
        }
        if (!(event.getSource().getDirectEntity() instanceof Projectile shot)) {
            return;
        }
        DOBLE.remove(player.getUUID());
        if (CombatHooks.bound(player) || SpiritPressure.suppressed(player)) {
            return;
        }
        event.setCanceled(true);
        Entity shooter = shot.getOwner();
        shot.discard();
        float damage = Math.clamp(event.getAmount() * PathStats.CERO_DOBLE_MULTIPLIER, PathStats.CERO_DOBLE_MIN_DAMAGE, PathStats.CERO_DOBLE_MAX_DAMAGE);
        if (shooter != null && shooter != player && shooter.isAlive() && shooter.level() == level) {
            Projectiles.shootAt(player, ProjectileKind.CERO, damage, CombatStats.CERO_SPEED, shooter);
        } else {
            Projectiles.shoot(player, ProjectileKind.CERO, damage, CombatStats.CERO_SPEED);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_BOOM, player.getSoundSource(), 1f, 1.2f);
    }

    // ------------------------------------------------------------------ the skill tab's hooks (PathTechniques.use)

    /** Cost multiplier from the Hollow tab: Cero Efficiency (Cero, Gran Rey Cero), Bala, Gonzui (Cero, Bala). 1 otherwise. */
    static float costMultiplier(ServerPlayer player, PathTechnique technique) {
        float m = switch (technique) {
            case HOLLOW_CERO, GRAN_REY_CERO -> Skills.bonus(player, SkillStat.CERO_COST);
            case BALA -> Skills.bonus(player, SkillStat.BALA_COST);
            default -> 1f;
        };
        if ((technique == PathTechnique.HOLLOW_CERO || technique == PathTechnique.BALA) && gonzui(player)) {
            m *= 1f - SkillTree.GONZUI_COST;
        }
        return m;
    }

    /** Cooldown multiplier from the Hollow tab (Descorrer). 1 otherwise. */
    static float cooldownMultiplier(ServerPlayer player, PathTechnique technique) {
        return technique == PathTechnique.DESCORRER ? Skills.bonus(player, SkillStat.DESCORRER_COOLDOWN) : 1f;
    }

    private static boolean gonzui(Player player) {
        Long until = GONZUI.get(player.getUUID());
        return until != null && player.level().getGameTime() < until && Skills.bonus(player, SkillStat.GONZUI) > 0;
    }

    private static float gonzuiMelee(Player player) {
        return gonzui(player) ? 1f + SkillTree.GONZUI_DAMAGE : 1f;
    }

    /** A Hollow's real melee blow (claws or Sealed Blade): Gonzui's bonus. Returns the damage to deal. */
    static float onMelee(ServerPlayer player, float amount) {
        return Progression.get(player).isHollow() && clawHand(player) ? amount * gonzuiMelee(player) : amount;
    }

    // ------------------------------------------------------------------ devouring

    /** A Hollow (tier 1 to 4) killed by this player: the Encroachment's goal, or a Hollow's meal. */
    static void onHollowKilled(ServerPlayer player, LivingEntity victim, int tier) {
        if (TRIAL.containsKey(player.getUUID())) {
            completeEncroachment(player);
            return;
        }
        if (Progression.get(player).isHollow()) {
            int t = Math.clamp(tier, 1, PathStats.DEVOUR_POINTS.length - 1);
            feed(player, victim.position().add(0, victim.getBbHeight() * 0.5, 0), PathStats.DEVOUR_REIATSU[t], PathStats.DEVOUR_HEALTH[t],
                    PathStats.DEVOUR_POINTS[t]);
        }
    }

    /**
     * A Hollow player uses an empty main hand on a Plus soul (not in Soul Society): it is eaten. Returns true if it was,
     * so the caller cancels the interaction.
     */
    static boolean devourPlus(ServerPlayer player, Entity soul) {
        if (!Progression.get(player).isHollow() || !player.getMainHandItem().isEmpty()) {
            return false;
        }
        if (player.level().dimension() == ModKeys.SOUL_SOCIETY) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.no_devour_here"));
            return true;
        }
        Vec3 at = soul.position().add(0, soul.getBbHeight() * 0.5, 0);
        soul.discard();
        feed(player, at, PathStats.PLUS_DEVOUR_REIATSU, 0f, PathStats.PLUS_DEVOUR_POINTS);
        Progression.awardXp(player, PathStats.PLUS_DEVOUR_XP);
        return true;
    }

    private static void feed(ServerPlayer player, Vec3 at, float reiatsu, float health, int points) {
        float gain = Skills.bonus(player, SkillStat.DEVOUR_GAIN);
        SoulData data = Progression.get(player);
        float max = Math.max(data.reiatsu(), Progression.maxReiatsu(player));
        Progression.set(player, data.withReiatsu(Math.min(max, data.reiatsu() + reiatsu * gain)));
        if (health > 0) {
            player.heal(health * gain);
        }
        int total = CombatAttachments.devoured(player) + points;
        CombatAttachments.setDevoured(player, total);
        ServerLevel level = player.level();
        if (Skills.bonus(player, SkillStat.GONZUI) > 0) {
            GONZUI.put(player.getUUID(), level.getGameTime() + SkillTree.GONZUI_TICKS);
        }
        // DEVOUR: drawn from the meal toward the Hollow.
        Vfx.play(level, at, VfxKind.DEVOUR, player.position().add(0, player.getBbHeight() * 0.7, 0).subtract(at), 1f, HOLLOW_RED);
        level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_EAT.value(), player.getSoundSource(), 1f, 0.6f);
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_BURP, player.getSoundSource(), 0.5f, 0.7f);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.devoured", points, total));
        Quests.trigger(player, QuestEvent.ABILITY, "devour", 1);
    }

    // ------------------------------------------------------------------ the Encroachment (Broken Chain)

    /** A Human with no path (or awakened with none yet) uses the Broken Chain: the 60-second trial starts. */
    static boolean startEncroachment(ServerPlayer player, ItemStack chain) {
        SoulData data = Progression.get(player);
        if (data.isHollow()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.already_hollow"));
            return false;
        }
        if (Paths.taken(data, SoulData.PATH_HOLLOW)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.path_taken"));
            return false;
        }
        if (TRIAL.containsKey(player.getUUID())) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.encroachment_running"));
            return false;
        }
        // The pack's one-path gate, asked now (its confirm runs within seconds), not at the kill a minute later.
        if (!data.isAwakened() && !player.isCreative()) {
            Component refusal = Progression.awakenGate.apply(player, SoulData.PATH_HOLLOW);
            if (refusal != null) {
                player.sendSystemMessage(refusal);
                return false;
            }
        }
        ServerLevel level = player.level();
        TRIAL.put(player.getUUID(), level.getGameTime() + PathStats.ENCROACHMENT_TICKS);
        player.sendSystemMessage(Component.translatable("message.bleachmod.hollow.encroachment_start", PathStats.ENCROACHMENT_TICKS / SECOND)
                .withStyle(ChatFormatting.DARK_RED));
        level.playSound(null, player.blockPosition(), SoundEvents.CHAIN_BREAK, player.getSoundSource(), 1f, 0.6f);
        Vfx.play(level, player.position().add(0, player.getBbHeight() * 0.7, 0), VfxKind.ENCROACHMENT, Vec3.ZERO, 1f, Vfx.DEFAULT_COLOR);
        return true;
    }

    /** The trial is running for this player. */
    static boolean inTrial(Player player) {
        return TRIAL.containsKey(player.getUUID());
    }

    private static void completeEncroachment(ServerPlayer player) {
        TRIAL.remove(player.getUUID());
        if (!Paths.choosePath(player, SoulData.PATH_HOLLOW)) {
            return; // refused (the gate or another path, already told); nothing changes
        }
        Paths.take(player, CombatItems.BROKEN_CHAIN.get(), 1);
        // No mask is handed over: it has grown on the face (the worn look is drawn from the synced path and stage).
        ServerLevel level = player.level();
        Vfx.play(level, player.getEyePosition(), VfxKind.MASK_ON, player.getLookAngle(), 1f, HOLLOW_BONE);
        level.playSound(null, player.blockPosition(), SoundEvents.RAVAGER_ROAR, player.getSoundSource(), 1f, 0.8f);
        player.sendSystemMessage(Component.translatable("message.bleachmod.hollow.encroachment_won").withStyle(ChatFormatting.DARK_RED));
    }

    /** Every tick for a player in the trial: the pulse, and the penalty when the time runs out. */
    static void tickEncroachment(ServerPlayer player) {
        Long end = TRIAL.get(player.getUUID());
        if (end == null) {
            return;
        }
        ServerLevel level = player.level();
        long now = level.getGameTime();
        if (now >= end) {
            TRIAL.remove(player.getUUID());
            float damage = Math.min(PathStats.ENCROACHMENT_FAIL_DAMAGE, player.getHealth() - 1f); // never the killing blow
            if (damage > 0) {
                player.hurtServer(level, player.damageSources().magic(), damage);
            }
            player.getCooldowns().addCooldown(new ItemStack(CombatItems.BROKEN_CHAIN.get()), PathStats.ENCROACHMENT_RETRY_TICKS);
            Vfx.play(level, player.position().add(0, player.getBbHeight() * 0.7, 0), VfxKind.ENCROACHMENT,
                    new Vec3(0, VfxKind.ENCROACHMENT_FAILED, 0), 1f, Vfx.DEFAULT_COLOR);
            player.sendSystemMessage(Component.translatable("message.bleachmod.hollow.encroachment_failed",
                    PathStats.ENCROACHMENT_RETRY_TICKS / SECOND / 60).withStyle(ChatFormatting.GRAY));
            return;
        }
        if ((end - now) % PathStats.ENCROACHMENT_PULSE_TICKS == 0) {
            Vfx.play(level, player.position().add(0, player.getBbHeight() * 0.7, 0), VfxKind.ENCROACHMENT,
                    new Vec3(0, 1.0 - (double) (end - now) / PathStats.ENCROACHMENT_TICKS, 0), 1f, Vfx.DEFAULT_COLOR);
            level.playSound(null, player.blockPosition(), SoundEvents.CHAIN_BREAK, player.getSoundSource(), 0.5f, 0.5f);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.encroachment_left", (end - now + SECOND - 1) / SECOND));
        }
    }

    // ------------------------------------------------------------------ every tick

    /**
     * Every tick for a Hollow, and for a Creative player borrowing the Hollow keys ({@code own} false: claws and the
     * borrowed form run, but nothing about the ladder does).
     */
    static void tick(ServerPlayer player, SoulData data, boolean own) {
        claws(player);
        doubleClosed(player);
        if (player.tickCount % SECOND != 0) {
            return;
        }
        UUID id = player.getUUID();
        if (hierroActive(player) && (CombatHooks.bound(player) || SpiritPressure.suppressed(player))) {
            HIERRO.remove(id);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.hierro_off"));
        }
        float drain = (hierroActive(player) ? PathStats.HIERRO_DRAIN * Skills.bonus(player, SkillStat.HIERRO_DRAIN) : 0f)
                + (resurreccion(player) && own
                        ? Paths.extraDrain(player, data, PathStats.RESURRECCION_DRAIN * Skills.bonus(player, SkillStat.RELEASE_UPKEEP), false) : 0f);
        data = Paths.drain(player, data, drain);
        if (!own) {
            // Borrowed in Creative: the ladder is not this player's. An empty Reiatsu bar still ends Hierro (Unbound.settle
            // ends the borrowed Resurrección).
            if (hierroActive(player) && !Unbound.free(player) && data.reiatsu() <= 0f) {
                HIERRO.remove(id);
                player.sendOverlayMessage(Component.translatable("message.bleachmod.exhausted"));
            }
            return;
        }
        if (!player.isCreative()) {
            // The retired Bound Mask of an older save: the inventory copy removes itself (BoundMaskItem), a charm slot's here.
            com.bleachmod.charm.Charms.remove(player, CombatItems.BOUND_MASK.get());
        }
        if (data.reiatsu() <= 0f && (hierroActive(player) || data.release() != 0)) {
            HIERRO.remove(id);
            Progression.set(player, data.withRelease(0));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.exhausted"));
        }
        int points = CombatAttachments.devoured(player);
        int before = Progression.get(player).stage();
        SoulData now = Progression.get(player);
        Paths.advance(player, next -> switch (next) {
            case Stage.SHIKAI -> points >= PathStats.HOLLOW_STAGE2_DEVOURED;
            case Stage.BANKAI -> now.hasFlag(SoulData.FLAG_VASTO_SLAIN);
            case Stage.VISORED -> now.hasFlag(SoulData.FLAG_INNER_HOLLOW);
            default -> false;
        });
        if (before < Stage.BANKAI && Progression.get(player).stage() >= Stage.BANKAI) {
            // The mask breaks: the Arrancar.
            ServerLevel level = player.level();
            Vfx.play(level, player.getEyePosition(), VfxKind.MASK_BREAK, player.getLookAngle(), 1f, HOLLOW_BONE);
            Vfx.play(level, player.position(), VfxKind.LEVEL_UP, Vec3.ZERO, 1f, HOLLOW_RED);
            player.sendSystemMessage(Component.translatable("message.bleachmod.hollow.mask_broken").withStyle(ChatFormatting.DARK_RED));
        }
    }

    /**
     * Out of Creative (from {@link Unbound#settle}): a Hollow's Resurrección or Hierro that only Creative's open gates
     * allowed ends now. A no-op for anyone else and for what the Hollow has earned.
     */
    static void dropUnearned(ServerPlayer player) {
        SoulData data = Progression.get(player);
        if (!data.isHollow()) {
            return;
        }
        if (data.release() == RESURRECCION_RELEASE && data.stage() < PathTechnique.RESURRECCION.stage()) {
            Progression.set(player, data.withRelease(0));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.resurreccion_off"));
        }
        if (hierroActive(player) && data.stage() < PathTechnique.HIERRO.stage()) {
            HIERRO.remove(player.getUUID());
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.hierro_off"));
        }
    }

    /**
     * Hierro: 40% less from melee blows and projectiles; nothing off magic, fire, falls or explosions. Each blocked hit
     * shows the effect and fires the quest trigger, at most once per {@link PathStats#HIERRO_BLOCK_INTERVAL} ticks.
     */
    static float onHurt(ServerPlayer victim, DamageSource source, float amount) {
        if (!hierroActive(victim) || amount <= 0) {
            return amount;
        }
        if (source.is(DamageTypeTags.IS_FIRE) || source.is(DamageTypeTags.IS_EXPLOSION) || source.is(DamageTypeTags.IS_FALL)
                || source.is(DamageTypes.MAGIC) || source.is(DamageTypes.INDIRECT_MAGIC)) {
            return amount;
        }
        Entity direct = source.getDirectEntity();
        boolean blow = direct instanceof LivingEntity && direct != victim;
        boolean shot = direct instanceof Projectile || source.is(DamageTypeTags.IS_PROJECTILE);
        if (!blow && !shot) {
            return amount;
        }
        ServerLevel level = victim.level();
        long now = level.getGameTime();
        if (now - HIERRO_SHOWN.getOrDefault(victim.getUUID(), Long.MIN_VALUE / 2) >= PathStats.HIERRO_BLOCK_INTERVAL) {
            HIERRO_SHOWN.put(victim.getUUID(), now);
            // HIERRO_BLOCK where the blow was turned.
            Vfx.play(level, direct == null ? victim.getBoundingBox().getCenter()
                    : victim.getBoundingBox().getCenter().add(direct.position().subtract(victim.position()).horizontal().normalize().scale(0.4)),
                    VfxKind.HIERRO_BLOCK, direct == null ? Vec3.ZERO : victim.position().subtract(direct.position()), 1f, Vfx.DEFAULT_COLOR);
            level.playSound(null, victim.blockPosition(), SoundEvents.ANVIL_LAND, victim.getSoundSource(), 0.3f, 1.8f);
            if (!Unbound.active(victim) || Unbound.earned(victim, PathTechnique.HIERRO)) {
                Quests.trigger(victim, QuestEvent.ABILITY, "hierro_block", 1);
            }
        }
        return amount * PathStats.HIERRO_DAMAGE_TAKEN;
    }

    /** The Hollow died: Resurrección and Hierro end. */
    static void onOwnDeath(ServerPlayer player) {
        HIERRO.remove(player.getUUID());
        TRIAL.remove(player.getUUID());
        SoulData data = Progression.get(player);
        if (data.isHollow() && data.release() != 0) {
            Progression.set(player, data.withRelease(0));
        }
    }

    /** Removes every Hollow modifier (a player who no longer has the Hollow keys). */
    static void clear(ServerPlayer player) {
        for (Identifier id : new Identifier[] {CLAW_DAMAGE_ID, CLAW_SPEED_ID, FORM_ARMOR_ID, FORM_SPEED_ID}) {
            for (Holder<Attribute> attribute : java.util.List.of(Attributes.ATTACK_DAMAGE, Attributes.ATTACK_SPEED, Attributes.ARMOR,
                    Attributes.MOVEMENT_SPEED)) {
                AttributeInstance instance = player.getAttribute(attribute);
                if (instance != null && instance.hasModifier(id)) {
                    instance.removeModifier(id);
                }
            }
        }
    }

    private static void setModifier(ServerPlayer player, Holder<Attribute> attribute, Identifier id, double amount, AttributeModifier.Operation op) {
        AttributeInstance instance = player.getAttribute(attribute);
        if (instance == null) {
            return;
        }
        if (amount != 0) {
            AttributeModifier now = instance.getModifier(id);
            if (now == null || now.amount() != amount || now.operation() != op) {
                instance.addOrUpdateTransientModifier(new AttributeModifier(id, amount, op));
            }
        } else if (instance.hasModifier(id)) {
            instance.removeModifier(id);
        }
    }

    /** Hierro and Gonzui end when the player is no longer a Hollow; the trial is kept (it is the way in). */
    static void forgetPath(Player player) {
        HIERRO.remove(player.getUUID());
        HIERRO_SHOWN.remove(player.getUUID());
        GONZUI.remove(player.getUUID());
    }

    /** Logout, or leaving the path: everything in memory goes, the trial too (no penalty). */
    static void forget(Player player) {
        forgetPath(player);
        TRIAL.remove(player.getUUID());
        DOBLE.remove(player.getUUID());
    }

    static void clearAll() {
        DOBLE.clear();
        HIERRO.clear();
        HIERRO_SHOWN.clear();
        TRIAL.clear();
        GONZUI.clear();
    }

    private Hollow() {
    }
}
