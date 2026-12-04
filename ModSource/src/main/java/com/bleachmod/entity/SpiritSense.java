package com.bleachmod.entity;

import java.util.Collection;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatHooks;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;

/**
 * Spirit sense (Design/Expansion.md section 2, Creature part) and the small shared rules of this lane:
 * <ul>
 * <li>Anything in {@code #bleachmod:hollows} never targets and never damages a player who is not
 * {@link SpiritPressure#noticeable noticeable}, and that player's attacks do nothing to it (no damage, no knockback).
 * Exception: a grudge Hollow and its maker. A Bone Charm wearer is only noticed from half the follow range.</li>
 * <li>Sekkiseki: mobs cannot fire spirit shots (Cero and the like) from within its range.</li>
 * <li>Melee tracking for Nnoitra's Hierro, and the Upgrade Arsenal exemption tag.</li>
 * </ul>
 * Items of other lanes are looked up by id; a missing id means nobody has one.
 */
public final class SpiritSense {
    /**
     * Upgrade Arsenal (References/UpgradeAnything, {@code Scaling}) buffs every {@code Mob & Enemy} one tick after it
     * joins a level unless the mob's scoreboard tags contain this string; it adds the tag itself once it has judged a
     * mob. Carrying it from construction means our mobs are never rescaled (owner decision 1). Plain string, no dependency.
     */
    public static final String SCALING_EXEMPT_TAG = "upgradearsenal.scaled";
    public static final Identifier BONE_CHARM = BleachMod.id("bone_charm");
    public static final Identifier REISHI_WARD = BleachMod.id("reishi_ward");
    private static final Identifier SEKKISEKI = BleachMod.id("sekkiseki");
    /** A Bone Charm wearer is noticed only within this share of a Hollow's follow range. */
    public static final double BONE_CHARM_NOTICE_SHARE = 0.5;
    /** Client: an unnoticing player sees Hollows and Plus souls at this alpha (0..255, 15%). */
    public static final int FAINT_ALPHA = 38;

    /** Game time of each player's last melee swing (AttackEntityEvent), for Hierro. */
    private static final Map<UUID, Long> SWINGS = new HashMap<>();

    private SpiritSense() {
    }

    // ------------------------------------------------------------------ queries

    public static boolean isHollow(Entity e) {
        return e != null && e.is(ModKeys.HOLLOWS);
    }

    /** True if the player perceives (and is perceived by) this Hollow: noticeable, or the Hollow's grudge maker. */
    public static boolean senses(Entity hollow, Player player) {
        if (hollow instanceof HollowEntity h && h.isGrudgeOf(player)) return true;
        return SpiritPressure.noticeable(player);
    }

    /** True if this registered item (by id) sits in one of the player's charm slots. */
    public static boolean wears(Player player, Identifier itemId) {
        Item item = BuiltInRegistries.ITEM.getOptional(itemId).orElse(Items.AIR);
        return item != Items.AIR && Charms.has(player, item);
    }

    /**
     * Multiplier on the distance from which Hollows notice this player: Bone Charm 0.5, Kenpachi's Bells 1.5
     * ({@link CombatHooks#noticeRangeMultiplier}), Grand Fisher's lure 1.25 ({@link RelicEffects#noticeMultiplier}).
     */
    public static double noticeMultiplier(Player player) {
        double m = wears(player, BONE_CHARM) ? BONE_CHARM_NOTICE_SHARE : 1.0;
        return m * CombatHooks.noticeRangeMultiplier(player) * RelicEffects.noticeMultiplier(player);
    }

    /** Within the notice range: the follow range times {@link #noticeMultiplier} (farther than follow range: {@link #noticeFar}). */
    static boolean withinNotice(Mob hollow, Player player) {
        double m = noticeMultiplier(player);
        if (m >= 1.0) return true;
        double r = hollow.getAttributeValue(Attributes.FOLLOW_RANGE) * m;
        return hollow.distanceToSqr(player) <= r * r;
    }

    /**
     * A Hollow with no target looks past its follow range for players whose notice multiplier is above 1 (Bells, lure)
     * and that it can see. Called about once a second by {@link HollowEntity}.
     */
    static void noticeFar(HollowEntity hollow) {
        double follow = hollow.getAttributeValue(Attributes.FOLLOW_RANGE);
        Player best = null;
        double bestD = Double.MAX_VALUE;
        for (Player p : hollow.level().players()) {
            if (p.isSpectator() || p.isCreative() || !p.isAlive()) continue;
            double m = noticeMultiplier(p);
            if (m <= 1.0) continue;
            double d = hollow.distanceToSqr(p), r = follow * m;
            if (d <= follow * follow || d > r * r || d >= bestD) continue;
            if (!senses(hollow, p) || crownSpares(hollow, p) || !hollow.hasLineOfSight(p)) continue;
            best = p;
            bestD = d;
        }
        if (best != null) hollow.setTarget(best);
    }

    /** Crown of Hueco Mundo: Hollows below Adjuchas never attack its wearer. */
    public static boolean crownSpares(Entity hollow, Player player) {
        return hollow instanceof HollowEntity h && h.kind().tier < EncounterStats.CROWN_SPARES_BELOW_TIER && RelicEffects.crowned(player);
    }

    /** True if a Sekkiseki block is within {@link SpiritPressure#SEKKISEKI_RANGE} of the mob (loaded blocks only). */
    public static boolean sealed(Entity mob) {
        Block block = BuiltInRegistries.BLOCK.getOptional(SEKKISEKI).orElse(Blocks.AIR);
        if (block == Blocks.AIR) return false;
        Level level = mob.level();
        BlockPos c = mob.blockPosition();
        int r = SpiritPressure.SEKKISEKI_RANGE;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int x = -r; x <= r; x++) {
            for (int z = -r; z <= r; z++) {
                p.set(c.getX() + x, c.getY(), c.getZ() + z);
                if (!level.isLoaded(p)) continue;
                for (int y = -r; y <= r; y++) {
                    p.setY(c.getY() + y);
                    if (level.getBlockState(p).is(block)) return true;
                }
            }
        }
        return false;
    }

    /** A melee blow: a mob's bite or swing, or a player's swing this tick. Techniques, arrows and spells are not. */
    static boolean meleeBlow(DamageSource source, Level level) {
        if (source.is(DamageTypes.MOB_ATTACK) || source.is(DamageTypes.MOB_ATTACK_NO_AGGRO)) return true;
        if (!source.is(DamageTypes.PLAYER_ATTACK) || !(source.getEntity() instanceof Player p)) return false;
        Long at = SWINGS.get(p.getUUID());
        return at != null && at == level.getGameTime();
    }

    /** Keeps a boss bar's audience to the players among {@code seen} who sense this mob. Call about once a second. */
    static void syncBar(ServerBossEvent bar, Entity mob, Collection<ServerPlayer> seen) {
        for (ServerPlayer p : seen) {
            if (!isHollow(mob) || senses(mob, p)) bar.addPlayer(p);
            else bar.removePlayer(p);
        }
    }

    // ------------------------------------------------------------------ events (NeoForge bus)

    static void onChangeTarget(LivingChangeTargetEvent event) {
        LivingEntity mob = event.getEntity();
        if (mob.level().isClientSide() || !isHollow(mob) || !(event.getNewAboutToBeSetTarget() instanceof Player p)) return;
        if (!senses(mob, p) || crownSpares(mob, p)) {
            event.setCanceled(true);
        } else if (mob instanceof Mob m && m.getTarget() != p && m.getLastHurtByMob() != p && !withinNotice(m, p)) {
            event.setCanceled(true);
        }
    }

    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim.level().isClientSide()) return;
        Entity attacker = event.getSource().getEntity();
        if (victim instanceof Player p && isHollow(attacker) && (!senses(attacker, p) || crownSpares(attacker, p))) {
            event.setCanceled(true);
        } else if (isHollow(victim) && attacker instanceof Player p && !senses(victim, p)) {
            event.setCanceled(true);
        }
    }

    static void onAttack(AttackEntityEvent event) {
        Player player = event.getEntity();
        if (player.level().isClientSide()) return;
        if (isHollow(event.getTarget()) && !senses(event.getTarget(), player)) {
            event.setCanceled(true); // the blade passes through: no damage, no knockback, no sweep
            return;
        }
        SWINGS.put(player.getUUID(), player.level().getGameTime());
    }

    static void onLogout(net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedOutEvent event) {
        SWINGS.remove(event.getEntity().getUUID());
    }
}
