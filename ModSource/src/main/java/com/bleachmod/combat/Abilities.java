package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.net.Ability;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.Skills;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** What the ability keys do. Installed as {@code Net.abilityHandler}; runs on the server thread. */
final class Abilities {
    private static final int SPIRIT_COLOR = 0x9FE6FF;
    private static final int MASK_CERO_COLOR = 0xFF2A2A;

    /** Game time at which each player's ability (by ordinal) is ready again. */
    private static final Map<UUID, long[]> READY = new HashMap<>();
    /** Air Shunpo taken since the player last stood on the ground (for Ulquiorra's wing bone). */
    private static final Map<UUID, Integer> AIR_SHUNPO = new HashMap<>();

    static void handle(ServerPlayer player, Ability ability) {
        long now = player.level().getGameTime();
        long[] ready = READY.computeIfAbsent(player.getUUID(), id -> new long[Ability.values().length]);
        if (now < ready[ability.ordinal()]) {
            return;
        }
        if (PathTechniques.refuseSuppressed(player)) {
            return;
        }
        SoulData data = Progression.get(player);
        // Shunko Wraps in the main hand take the special key on every path (Design/Expansion.md 9.3); a mask's Cero wins.
        if (ability == Ability.SPECIAL && Artifacts.holdsWraps(player) && !data.masked()) {
            int wraps = Artifacts.shunkoBurst(player);
            if (wraps > 0) {
                ready[ability.ordinal()] = now + wraps;
            }
            com.bleachmod.net.CooldownSyncPayload.sync(player, ready); // HUD pips
            return;
        }
        // The pack's shared power keys (empowered strikes, guard, spirit sense) work on every discipline, and for an
        // awakened player with none yet as a Soul Reaper's (Stances).
        if (ability == Ability.STRIKE || ability == Ability.GUARD || ability == Ability.SENSE) {
            int stance = Stances.key(player, ability);
            if (stance > 0) {
                ready[ability.ordinal()] = now + stance;
            }
            com.bleachmod.net.CooldownSyncPayload.sync(player, ready);
            return;
        }
        // Awakened with no discipline yet: the keys belong to a discipline, so they only say so (Creative keeps Unbound's rule).
        if (data.isUndecided() && !Unbound.active(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.paths.undecided"));
            return;
        }
        // One set of keys, routed by path: Quincy, Fullbringer and Hollow have their own; everyone else gets the Soul Reaper's.
        // In Creative the held item picks the set on every path (Unbound.keys): a Zanpakuto the Soul Reaper's, a Quincy
        // item the Quincy's, the Fullbring Focus the Fullbringer's. Outside Creative this is the player's own path.
        int keys = Unbound.keys(player);
        if (Delayed.holdingKey(player, ability)) {
            return; // the key's own repeat while a Cero gathers: keep charging (owner report 2026-12-05)
        }
        Delayed.pressing(ability); // a Cero held to charge answers to this key's release
        int cooldown;
        try {
            cooldown = keys == SoulData.PATH_QUINCY ? Quincy.key(player, ability)
                    : keys == SoulData.PATH_FULLBRINGER ? Fullbring.key(player, ability)
                    : keys == SoulData.PATH_HOLLOW ? Hollow.key(player, ability) : switch (ability) {
                case RELEASE -> releaseKey(player);
                case SPECIAL -> special(player);
                case SHUNPO -> shunpo(player);
                case MASK -> kido(player);
                case STRIKE, GUARD, SENSE -> 0; // handled above (Stances)
            };
        } finally {
            Delayed.pressing(null);
        }
        if (cooldown > 0) {
            ready[ability.ordinal()] = now + cooldown;
        }
        com.bleachmod.net.CooldownSyncPayload.sync(player, ready); // HUD pips; sends only when a cooldown changed
    }

    static void forget(Player player) {
        READY.remove(player.getUUID());
        AIR_SHUNPO.remove(player.getUUID());
        Techniques.forget(player);
        com.bleachmod.net.KeySet.forget(player);
        Arts.forget(player);
        PathEvents.forget(player);
        Unbound.forget(player);
    }

    /** Every tick: standing on the ground resets the air Shunpo count. */
    static void groundCheck(Player player) {
        if (player.onGround()) {
            AIR_SHUNPO.remove(player.getUUID());
        }
    }

    // ------------------------------------------------------------------ the Soul Reaper's key routing (shared with the HUD)

    /** Second set + Z wears or takes off the Hollow Mask once it is earned (stage 4, or any stage in Creative), or while worn. */
    static boolean maskKey(Player player, boolean sneak) {
        return sneak && (Progression.get(player).masked() || Unbound.active(player) || Progression.get(player).stage() >= Stage.VISORED);
    }

    /** Z releases (or seals) the Zanpakuto in hand when it is the player's own and has a form to give. */
    static boolean mayRelease(Player player) {
        ItemStack held = player.getMainHandItem();
        return ZanpakutoItem.formOf(held) >= 0 && Imprint.mayUse(held, player) && Unbound.maxRelease(player) != ZanpakutoItem.SEALED;
    }

    /** The released form whose techniques V answers with: the held sword matches the current release. Null when sealed. */
    static ZanpakutoSpirit.@org.jspecify.annotations.Nullable Form releasedForm(Player player) {
        ItemStack held = player.getMainHandItem();
        int form = ZanpakutoItem.formOf(held);
        int release = Unbound.release(player);
        if (release == ZanpakutoItem.SEALED || form != release || !Imprint.mayUse(held, player)) {
            return null;
        }
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(held);
        return spirit == null ? null : spirit.form(form);
    }

    /** Z off the sword: the Counter Stance. */
    static PathTechnique releaseArt() {
        return PathTechnique.COUNTER_STANCE;
    }

    /** V while sealed and unmasked: the Zanjutsu Cut; Sneak + V: Senka. */
    static PathTechnique sealedArt(boolean sneak) {
        return sneak ? PathTechnique.SENKA : PathTechnique.ZANJUTSU_CUT;
    }

    /** N: Hado by stage (Byakurai, Shakkaho, Sokatsui); Sneak + N: Bakudo by stage (Sai, Hainawa, Rikujokoro). */
    static PathTechnique kidoArt(Player player, boolean sneak) {
        int stage = Unbound.stage(player);
        if (stage >= Stage.BANKAI) {
            return sneak ? PathTechnique.RIKUJOKORO : PathTechnique.SOKATSUI;
        }
        if (stage >= Stage.SHIKAI) {
            return sneak ? PathTechnique.HAINAWA : PathTechnique.SHAKKAHO;
        }
        return sneak ? PathTechnique.SAI : PathTechnique.BYAKURAI;
    }

    private static int releaseKey(ServerPlayer player) {
        if (maskKey(player, KeySlots.second(player))) {
            return mask(player);
        }
        if (mayRelease(player)) {
            return release(player);
        }
        PathTechniques.use(player, releaseArt());
        return 0;
    }

    private static int kido(ServerPlayer player) {
        PathTechniques.use(player, kidoArt(player, KeySlots.second(player)));
        return 0;
    }

    // ------------------------------------------------------------------ Release

    /** Returns the cooldown to apply, or 0 if nothing happened. */
    private static int release(ServerPlayer player) {
        ItemStack held = player.getMainHandItem();
        if (ZanpakutoItem.formOf(held) < 0) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.hold_zanpakuto"));
            return 0;
        }
        if (!Imprint.mayUse(held, player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.not_your_blade"));
            return 0;
        }
        // Earned forms (stage and flags), or all three in Creative.
        int max = Unbound.maxRelease(player);
        if (max == ZanpakutoItem.SEALED) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.blade_silent"));
            return 0;
        }
        int release = Unbound.release(player);
        int next = release >= max ? ZanpakutoItem.SEALED : release + 1;
        float cost = next == ZanpakutoItem.SHIKAI ? CombatStats.COST_SHIKAI : next == ZanpakutoItem.BANKAI ? CombatStats.COST_BANKAI : 0f;
        if (cost > 0 && !Unbound.pay(player, cost)) {
            return 0;
        }
        Unbound.setRelease(player, next);
        CombatEvents.matchHeldSword(player);
        com.bleachmod.anim.Poses.release(player, next); // the planted release stance (anim lane)
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(player.getMainHandItem());
        if (spirit == null) {
            spirit = ZanpakutoSpirit.ZANGETSU;
        }
        player.sendOverlayMessage(next == ZanpakutoItem.SEALED ? Component.translatable("message.bleachmod.release.sealed")
                : Component.translatable(spirit.releaseCallKey(next)));
        ServerLevel level = (ServerLevel) player.level();
        // The burst itself is drawn by the VFX lane (it watches release); only the sound is played here.
        if (next == ZanpakutoItem.SEALED) {
            level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, player.getSoundSource(), 0.6f, 0.7f);
        } else {
            level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_BOOM, player.getSoundSource(), 0.5f,
                    next == ZanpakutoItem.BANKAI ? 0.6f : 1.2f);
        }
        return CombatStats.COOLDOWN_RELEASE;
    }

    // ------------------------------------------------------------------ Specials / Cero

    /** Special (X): Cero while masked, else the held sword's technique (Sneak + X: its second one). */
    private static int special(ServerPlayer player) {
        SoulData data = Progression.get(player);
        ServerLevel level = (ServerLevel) player.level();
        if (data.masked()) {
            float cost = CombatStats.COST_CERO * Skills.bonus(player, SkillStat.CERO_COST);
            boolean paid = !Unbound.free(player) && cost > 0f;
            if (!Unbound.pay(player, cost)) {
                return 0;
            }
            float damage = CombatStats.PLAYER_CERO_DAMAGE * Skills.bonus(player, SkillStat.CERO_DAMAGE);
            boolean earned = Unbound.earnedMask(data);
            // Held to charge (Delayed.hold): let go to fire; damage, burst and crater grow with the hold. Mask off: dropped.
            Delayed.hold(player, VfxKind.CERO_CHARGE, 1f, MASK_CERO_COLOR, () -> Progression.get(player).masked(), null, f -> {
                float power = Delayed.holdPower(f);
                BleachProjectile shot = Projectiles.shoot(player, ProjectileKind.CERO, damage * power, CombatStats.CERO_SPEED);
                if (shot != null) {
                    shot.setBlast(ProjectileKind.CERO.blast * power);
                    shot.setCrater(WorldDamage.ceroRadius(ProjectileKind.CERO, player) * power);
                }
                level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_BOOM, player.getSoundSource(), 0.6f + 0.4f * power,
                        1.6f - 0.4f * power);
                if (earned) {
                    Quests.trigger(player, QuestEvent.ABILITY, "cero", 1);
                }
            }, () -> {
                if (paid) {
                    PathTechniques.refund(player, cost * CombatStats.CERO_FIZZLE_REFUND);
                }
            });
            return CombatStats.COOLDOWN_CERO;
        }
        ZanpakutoSpirit.Form released = releasedForm(player);
        if (released == null) {
            // Sealed (or no sword of one's own in hand): the Zanjutsu Cut, Sneak + V Senka.
            PathTechniques.use(player, sealedArt(KeySlots.second(player)));
            return 0;
        }
        // Each technique keeps its own cooldown (see Techniques), so the key itself has none.
        Techniques.use(player, released.technique(KeySlots.second(player)), ZanpakutoItem.formOf(player.getMainHandItem()));
        return 0;
    }

    // ------------------------------------------------------------------ Shunpo

    private static int shunpo(ServerPlayer player) {
        SoulData data = Progression.get(player);
        boolean earned = data.isAwakened() && !data.isUndecided(); // no discipline yet: no flash step of any path
        if (!earned && !Unbound.active(player)) {
            return 0;
        }
        double max = (FormEffects.has(player, ZanpakutoSpirit.Trait.LONG_SHUNPO) ? CombatStats.SHUNPO_DISTANCE_BANKAI : CombatStats.SHUNPO_DISTANCE)
                + Skills.bonus(player, SkillStat.FLASH_RANGE);
        Vec3 offset = clearPath(player, player.getLookAngle(), max);
        if (offset.length() < CombatStats.SHUNPO_MIN_DISTANCE) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.shunpo_blocked"));
            return 0;
        }
        float cost = CombatStats.COST_SHUNPO * Progression.shunpoCostMultiplier(player) * ArmorSets.shunpoCostMultiplier(player)
                * Skills.bonus(player, SkillStat.FLASH_COST);
        boolean air = !player.onGround();
        int airTaken = AIR_SHUNPO.getOrDefault(player.getUUID(), 0);
        // Ulquiorra's wing bone: that many air Shunpo per airtime at the ground cost; after those, double as usual.
        if (air && airTaken >= com.bleachmod.entity.RelicEffects.extraAirShunpo(player)) {
            cost *= CombatStats.SHUNPO_AIR_COST_MULTIPLIER;
        }
        if (!Unbound.pay(player, cost)) {
            return 0;
        }
        if (air) {
            AIR_SHUNPO.put(player.getUUID(), airTaken + 1);
        }
        ServerLevel level = (ServerLevel) player.level();
        Vec3 start = player.position();
        player.teleportTo(player.getX() + offset.x, player.getY() + offset.y, player.getZ() + offset.z);
        player.resetFallDistance();
        Skills.onFlashStep(player);
        com.bleachmod.anim.Poses.play(player, com.bleachmod.anim.Pose.FLASH, 0, 1f); // the flash-step lean (anim lane)
        Vfx.play(level, start, VfxKind.SHUNPO, offset, 1f, SPIRIT_COLOR);
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, player.getSoundSource(), 0.5f, 1.9f);
        if (earned) { // a Creative-only Shunpo neither steers an Asauchi's spirit nor counts for quests
            SoulAffinity.onShunpo(player);
            Quests.trigger(player, QuestEvent.ABILITY, "shunpo", 1);
        }
        // A menuki on the forged sword shortens the cooldown (Design/Expansion.md section 10).
        return Math.round(CombatStats.COOLDOWN_SHUNPO * com.bleachmod.forge.ForgeHooks.shunpoCooldownMultiplier(player)
                * com.bleachmod.entity.EntityHooks.unboundShunpoCooldownMultiplier(player)
                * Skills.bonus(player, SkillStat.FLASH_COOLDOWN));
    }

    /**
     * The furthest offset along {@code direction}, up to {@code max} blocks, that the player's box can move to through
     * open space only. Stops at the first block in the way, so it never ends inside or beyond a wall.
     */
    static Vec3 clearPath(ServerPlayer player, Vec3 direction, double max) {
        Vec3 dir = direction.normalize();
        AABB box = player.getBoundingBox();
        Vec3 best = Vec3.ZERO;
        for (double t = CombatStats.SHUNPO_STEP; t <= max + 1.0E-6; t += CombatStats.SHUNPO_STEP) {
            Vec3 offset = dir.scale(t);
            if (!player.level().noCollision(player, box.move(offset))) {
                break;
            }
            best = offset;
        }
        return best;
    }

    // ------------------------------------------------------------------ Hollow Mask

    private static int mask(ServerPlayer player) {
        SoulData data = Progression.get(player);
        if (data.masked()) {
            Progression.set(player, data.withMasked(false));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.mask_off"));
            return CombatStats.COOLDOWN_MASK;
        }
        if (data.stage() < Stage.VISORED && !Unbound.active(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.mask_locked"));
            return 0;
        }
        if (!carriesMask(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.mask_missing"));
            return 0;
        }
        if (!Unbound.free(player) && data.reiatsu() < CombatStats.MASK_MIN_REIATSU) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.no_reiatsu"));
            return 0;
        }
        Progression.set(player, data.withMasked(true));
        ServerLevel level = (ServerLevel) player.level();
        level.playSound(null, player.blockPosition(), SoundEvents.WARDEN_SONIC_BOOM, player.getSoundSource(), 0.4f, 0.4f);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.mask_on"));
        if (Unbound.earnedMask(data)) {
            Quests.trigger(player, QuestEvent.ABILITY, "mask", 1);
        }
        return CombatStats.COOLDOWN_MASK;
    }

    /** A Hollow Mask worn on the head or anywhere in the inventory. */
    static boolean carriesMask(Player player) {
        Item mask = CombatItems.HOLLOW_MASK.get();
        if (player.getItemBySlot(EquipmentSlot.HEAD).is(mask)) {
            return true;
        }
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (inventory.getItem(slot).is(mask)) {
                return true;
            }
        }
        return false;
    }

    private Abilities() {
    }
}
