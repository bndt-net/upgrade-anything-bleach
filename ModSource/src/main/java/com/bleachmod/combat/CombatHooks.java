package com.bleachmod.combat;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;

import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Block;

/**
 * Read-only hooks the Combat lane offers other lanes for the Sekkiseki gear and the section 9 charms
 * (Design/Expansion.md section 9). Safe to call on either side; effects are synced, charms are read through
 * {@link Charms}.
 */
public final class CombatHooks {
    /**
     * Blocks that count as Sekkiseki: the stone, its bricks and its bars. Ability projectiles stop on them without effect;
     * spirit suppression should look for this tag. Tag file: data/bleachmod/tags/block/sekkiseki.json.
     */
    public static final TagKey<Block> SEKKISEKI = TagKey.create(Registries.BLOCK, BleachMod.id("sekkiseki"));

    /** Bound by Sekkiseki Cuffs: no release, techniques, Cero or Shunpo; spiritual pressure should count as 0. */
    public static boolean bound(LivingEntity entity) {
        return entity.hasEffect(CombatEffects.BOUND);
    }

    /** Sealed (Sekkiseki Dagger), Bound or in a Caja Negacion: a Hollow in this state cannot fire a Cero. */
    public static boolean sealed(LivingEntity entity) {
        return entity.hasEffect(CombatEffects.SEALED) || entity.hasEffect(CombatEffects.BOUND) || entity.hasEffect(CombatEffects.NEGACION);
    }

    /** Held in a Caja Negacion (Expansion.md 23.2): frozen, untouchable, out of every fight for 30 s. */
    public static boolean negacion(LivingEntity entity) {
        return entity.hasEffect(CombatEffects.NEGACION);
    }

    /** Sekkiseki Pendant in a charm slot: others' spiritual pressure is felt this many bands less (0 without it). */
    public static int pressureBandReduction(Player player) {
        return Charms.has(player, CombatItems.SEKKISEKI_PENDANT.get()) ? CombatStats.PENDANT_BAND_REDUCTION : 0;
    }

    /** Kenpachi's Bells in a charm slot: Hollows always notice this player, whatever the spirit sense says. */
    public static boolean alwaysNoticed(Player player) {
        return Charms.has(player, CombatItems.KENPACHI_BELLS.get());
    }

    /**
     * Reiatsu Goggles on the head: this player sees Hollows and Plus souls (they are sent to them), whatever their
     * spirit sense, path or awakening. Sight only, not contact: whether Hollows notice or can touch the wearer is
     * unchanged. Both sides (the head slot is synced to every client).
     */
    public static boolean seesSpirits(Player player) {
        return Goggles.worn(player);
    }

    /**
     * Multiplier on the distance from which Hollows notice this player: 1.5 with Kenpachi's Bells, times 0.75 in all
     * four pieces of Urahara's outfit, else 1.
     */
    public static float noticeRangeMultiplier(Player player) {
        float multiplier = alwaysNoticed(player) ? CombatStats.BELLS_NOTICE_MULTIPLIER : 1f;
        return ArmorSets.wearsUrahara(player) ? multiplier * CombatStats.URAHARA_NOTICE_MULTIPLIER : multiplier;
    }

    /** Technique ready times (game time) of a player, read-only; null when none. Used by the cooldown HUD sync. */
    public static java.util.Map<Technique, Long> techniqueReadyTimes(java.util.UUID player) {
        return Techniques.readyTimes(player);
    }

    /** Read-only: game time at which each of the player's path techniques is ready again (for the HUD cooldown sync). Null if none. */
    public static java.util.Map<PathTechnique, Long> pathReadyTimes(java.util.UUID player) {
        return PathTechniques.readyTimes(player);
    }

    /**
     * Deals {@code amount} to {@code target} whatever its hurt cooldown, and leaves that cooldown as it was: the mod's
     * multi-hit rule (Design/Balance.md, "Multi-hit rule"), for attacks whose every hit is meant to land. In 26.3 the
     * cooldown is {@code LivingEntity.damageCooldownTime}; {@code Entity.setInvulnerableTime(0)} does not reset it.
     * Server only. Returns what {@code hurtServer} returned.
     */
    public static boolean hurtIgnoringCooldown(net.minecraft.server.level.ServerLevel level, LivingEntity target,
                                               net.minecraft.world.damagesource.DamageSource source, float amount) {
        return Techniques.hurtFull(level, target, source, amount);
    }

    private CombatHooks() {
    }
}
