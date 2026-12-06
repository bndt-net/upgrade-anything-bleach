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
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * The pack's three shared power keys for Reiatsu users (Soul Reaper, Quincy, Fullbringer), mirroring Upgrade Arsenal's
 * Punch, Reinforce and Sight so every power in the pack plays by the same rules:
 * <ul>
 *   <li>STRIKE, empowered strikes: every real melee swing spends Reiatsu and hits harder (Reiatsu-clad strikes,
 *       Blut Arterie, Bringer strike). Blut Arterie and Blut Vene never flow together.</li>
 *   <li>GUARD: Reiatsu Guard / Bringer Guard cuts damage taken; for a Quincy the key is Blut Vene.</li>
 *   <li>SENSE, Reikaku: the spiritual pressure of everything near, drawn as auras for this viewer only.</li>
 * </ul>
 * Server decides everything; the bits are synced to the owning client ({@link CombatAttachments#STANCES}) for the HUD.
 * Not saved: a relog, a death or a respawn starts with everything off. Numbers live in {@link CombatStats}.
 */
public final class Stances {
    private static final int STRIKE_BIT = 1;
    private static final int GUARD_BIT = 2;
    private static final int SENSE_BIT = 4;
    private static final Identifier GUARD_KNOCKBACK = BleachMod.id("guard_knockback");

    /** The swing being resolved: who swung at which entity on which tick (AttackEntityEvent comes before the damage). */
    private record Swing(int target, long tick) {
    }

    private static final Map<UUID, Swing> SWINGS = new HashMap<>();
    private static final Set<UUID> STRIKE = new HashSet<>();
    /** Game time the guard went up, by player. */
    private static final Map<UUID, Long> GUARD = new HashMap<>();
    private static final Set<UUID> SENSE = new HashSet<>();

    // ------------------------------------------------------------------ state (both sides)

    /** Empowered strikes are on. Server: the live state; client: the synced state of the local player. */
    public static boolean strike(Player player) {
        return (bits(player) & STRIKE_BIT) != 0;
    }

    /** Guard is up: Reiatsu / Bringer Guard, or Blut Vene for a Quincy. */
    public static boolean guard(Player player) {
        return (bits(player) & GUARD_BIT) != 0;
    }

    /** Reikaku (spirit sense) is open. */
    public static boolean sense(Player player) {
        return (bits(player) & SENSE_BIT) != 0;
    }

    private static int bits(Player player) {
        if (player.level().isClientSide()) {
            return player.getData(CombatAttachments.STANCES);
        }
        UUID id = player.getUUID();
        return (STRIKE.contains(id) ? STRIKE_BIT : 0) | (GUARD.containsKey(id) || Quincy.veneActive(player) ? GUARD_BIT : 0)
                | (SENSE.contains(id) ? SENSE_BIT : 0);
    }

    /** Sends the bits to the owner if they changed. */
    private static void sync(ServerPlayer player) {
        int want = bits(player);
        if (want != 0 || player.hasData(CombatAttachments.STANCES)) {
            if (player.getData(CombatAttachments.STANCES) != want) {
                player.setData(CombatAttachments.STANCES, want);
            }
        }
    }

    // ------------------------------------------------------------------ keys (from Abilities.handle)

    /** STRIKE, GUARD or SENSE pressed. Returns the key cooldown, or 0 if nothing happened. */
    static int key(ServerPlayer player, Ability ability) {
        int keys = Unbound.keys(player);
        int cooldown = switch (ability) {
            case STRIKE -> toggleStrike(player, keys);
            case GUARD -> keys == SoulData.PATH_QUINCY ? quincyGuard(player) : toggleGuard(player, keys);
            case SENSE -> toggleSense(player, keys);
            default -> 0;
        };
        sync(player);
        return cooldown;
    }

    /** Awakened, or in Creative (every gate open). */
    private static boolean allowed(Player player) {
        return Unbound.active(player) || Progression.get(player).isAwakened();
    }

    private static String discipline(int keys) {
        return keys == SoulData.PATH_QUINCY ? "quincy" : keys == SoulData.PATH_FULLBRINGER ? "fullbringer"
                : keys == SoulData.PATH_HOLLOW ? "hollow" : "soul_reaper";
    }

    /** The stance's name for this discipline, e.g. {@code stance.bleachmod.strike.quincy} (Blut Arterie). */
    private static Component name(String stance, int keys) {
        return Component.translatable("stance.bleachmod." + stance + "." + discipline(keys));
    }

    private static void say(ServerPlayer player, String key, Object... args) {
        player.sendOverlayMessage(Component.translatable("message.bleachmod.stance." + key, args));
    }

    /** Share of the way from spirit level 0 to {@link CombatStats#STANCE_FULL_LEVEL} (was the level cap until 2026-12-05). */
    private static float levelShare(Player player) {
        return Math.clamp(Progression.get(player).level() / (float) CombatStats.STANCE_FULL_LEVEL, 0f, 1f);
    }

    // ------------------------------------------------------------------ STRIKE

    static float strikeCost(ServerPlayer player) {
        return Math.max(CombatStats.STRIKE_COST_MIN, Progression.maxReiatsu(player) * CombatStats.STRIKE_COST_SHARE);
    }

    static float strikeBonus(Player player) {
        return CombatStats.STRIKE_BONUS_MIN + (CombatStats.STRIKE_BONUS_MAX - CombatStats.STRIKE_BONUS_MIN) * levelShare(player);
    }

    private static int toggleStrike(ServerPlayer player, int keys) {
        if (STRIKE.remove(player.getUUID())) {
            say(player, "strike_off", name("strike", keys));
            return CombatStats.COOLDOWN_STANCE;
        }
        if (!allowed(player)) {
            say(player, "unawakened");
            return 0;
        }
        float cost = strikeCost(player);
        if (!Unbound.free(player) && Progression.get(player).reiatsu() < cost) {
            say(player, "strike_low", name("strike", keys), Math.round(cost));
            return 0;
        }
        STRIKE.add(player.getUUID());
        int bonus = Math.round(strikeBonus(player) * 100);
        // Canon: Blut Arterie and Blut Vene cannot both flow. Turning one on turns the other off.
        if (keys == SoulData.PATH_QUINCY && Quincy.endVene(player)) {
            say(player, "arterie_over_vene", Math.round(cost), bonus);
        } else {
            say(player, "strike_on", name("strike", keys), Math.round(cost), bonus);
        }
        ServerLevel level = player.level();
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG, player.getSoundSource(), 0.5f, 1.4f);
        return CombatStats.COOLDOWN_STANCE;
    }

    /** Blut Vene went up (Quincy): Blut Arterie gives way. */
    static void onVeneOn(ServerPlayer player) {
        if (STRIKE.remove(player.getUUID())) {
            say(player, "vene_over_arterie");
            sync(player);
        }
    }

    /** Hierro went up (Hollow): the Reiatsu Guard gives way. */
    static void onHierroOn(ServerPlayer player) {
        if (GUARD.containsKey(player.getUUID())) {
            guardOff(player, null, SoulData.PATH_HOLLOW);
            say(player, "hierro_over_guard");
        }
    }

    private static void strikeOff(ServerPlayer player, String why, int keys) {
        if (STRIKE.remove(player.getUUID()) && why != null) {
            say(player, why, name("strike", keys));
        }
        sync(player);
    }

    /** A melee swing is starting: remember its target so the damage that follows this tick can be told from a technique's. */
    static void onSwing(AttackEntityEvent event) {
        if (event.getEntity() instanceof ServerPlayer player && STRIKE.contains(player.getUUID())) {
            SWINGS.put(player.getUUID(), new Swing(event.getTarget().getId(), player.level().getGameTime()));
        }
    }

    /** HIGH priority: a real melee hit of a player with strikes on spends Reiatsu and hits harder. */
    static void onStrikeDamage(LivingIncomingDamageEvent event) {
        LivingEntity victim = event.getEntity();
        if (!(victim.level() instanceof ServerLevel level)) {
            return;
        }
        DamageSource source = event.getSource();
        if (!(source.getEntity() instanceof ServerPlayer player) || source.getDirectEntity() != player || victim == player
                || Techniques.dealing) {
            return;
        }
        UUID id = player.getUUID();
        Swing swing = SWINGS.get(id);
        // Only a real swing at this very entity: technique damage dealt "by the player" looks like melee otherwise.
        if (swing == null || swing.target() != victim.getId() || level.getGameTime() - swing.tick() > CombatStats.STRIKE_SWING_WINDOW) {
            return;
        }
        SWINGS.remove(id);
        if (!STRIKE.contains(id) || event.getAmount() <= 0) {
            return;
        }
        int keys = Unbound.keys(player);
        float cost = strikeCost(player);
        boolean free = Unbound.free(player);
        if (!free) {
            SoulData data = Progression.get(player);
            if (data.reiatsu() < cost) {
                strikeOff(player, "strike_dry", keys);
                return;
            }
            Progression.set(player, data.withReiatsu(data.reiatsu() - cost));
        }
        float bonus = strikeBonus(player);
        event.setAmount(event.getAmount() * (1f + bonus));
        impact(level, player, victim, keys, bonus);
        com.bleachmod.anim.Poses.empowered(player); // the heavy follow-through (anim lane)
        if (!free && Progression.get(player).reiatsu() < cost) {
            strikeOff(player, "strike_dry", keys);
        }
    }

    /** The Soul Reaper's colour: the held Zanpakuto's spirit, Reiatsu blue without one, black-red while masked. */
    private static int reiatsuColor(Player player) {
        if (Progression.get(player).masked()) {
            return CombatStats.STANCE_MASK_COLOR;
        }
        ItemStack held = player.getMainHandItem();
        ZanpakutoSpirit spirit = ZanpakutoItem.formOf(held) >= 0 ? ZanpakutoItem.spiritOf(held) : null;
        return spirit != null ? spirit.color() : CombatStats.STANCE_REIATSU_COLOR;
    }

    /**
     * The impact of an empowered hit, a different combination per discipline, sized by the bonus:
     * Soul Reaper a cut and a small Getsuga flare with its ring (black Getsuga while masked); Quincy a Reishi ring with
     * streaks driven through the target and the Blut veins; Fullbringer a green flash burst and a black-edged wave.
     */
    private static void impact(ServerLevel level, ServerPlayer player, LivingEntity victim, int keys, float bonus) {
        Vec3 at = victim.position().add(0, victim.getBbHeight() * 0.6, 0);
        Vec3 dir = at.subtract(player.getEyePosition());
        dir = dir.lengthSqr() > 1.0E-4 ? dir.normalize() : player.getLookAngle();
        float size = CombatStats.STRIKE_VFX_BASE + bonus * CombatStats.STRIKE_VFX_PER_BONUS;
        SoundEvent sound;
        float pitch;
        if (keys == SoulData.PATH_QUINCY) {
            Vfx.play(level, at.subtract(dir.scale(victim.getBbWidth() * 0.5)), VfxKind.EMPOWERED_HIT, dir.scale(VfxKind.HIT_QUINCY), size,
                    CombatStats.STANCE_QUINCY_COLOR);
            sound = SoundEvents.AMETHYST_CLUSTER_BREAK;
            pitch = 1.1f + bonus * 0.2f;
        } else if (keys == SoulData.PATH_FULLBRINGER) {
            Vfx.play(level, at.subtract(dir.scale(victim.getBbWidth() * 0.5)), VfxKind.EMPOWERED_HIT, dir.scale(VfxKind.HIT_FULLBRINGER), size,
                    CombatStats.STANCE_BRINGER_COLOR);
            sound = SoundEvents.IRON_GOLEM_ATTACK;
            pitch = 1.2f + bonus * 0.2f;
        } else if (keys == SoulData.PATH_HOLLOW) {
            Vfx.play(level, at.subtract(dir.scale(victim.getBbWidth() * 0.5)), VfxKind.EMPOWERED_HIT, dir.scale(VfxKind.HIT_HOLLOW), size,
                    CombatStats.STANCE_HOLLOW_COLOR);
            sound = SoundEvents.RAVAGER_ATTACK;
            pitch = 1.0f + bonus * 0.2f;
        } else {
            boolean masked = Progression.get(player).masked();
            int color = reiatsuColor(player);
            Vfx.play(level, at.subtract(dir.scale(victim.getBbWidth() * 0.5)), VfxKind.EMPOWERED_HIT,
                    dir.scale(masked ? VfxKind.HIT_SOUL_REAPER_MASKED : VfxKind.HIT_SOUL_REAPER), size, color);
            sound = SoundEvents.PLAYER_ATTACK_CRIT;
            pitch = (masked ? 0.55f : 0.7f) + bonus * 0.2f;
        }
        level.playSound(null, victim.blockPosition(), sound, player.getSoundSource(), 0.9f, pitch);
    }

    // ------------------------------------------------------------------ GUARD

    /** Share of incoming damage the guard takes away now. */
    static float guardShare(Player player) {
        return CombatStats.GUARD_MIN + (CombatStats.GUARD_MAX - CombatStats.GUARD_MIN) * levelShare(player);
    }

    /** Reiatsu drained this second after {@code seconds} of being up: it ramps the longer the guard is held. */
    static float guardDrain(ServerPlayer player, long seconds) {
        float percent = CombatStats.GUARD_DRAIN_PERCENT + CombatStats.GUARD_DRAIN_RAMP_PERCENT * Math.max(0, seconds);
        return Math.max(CombatStats.GUARD_DRAIN_MIN, Progression.maxReiatsu(player) * percent / 100f);
    }

    static float guardHitCost(ServerPlayer player) {
        return Math.max(CombatStats.GUARD_HIT_MIN, Progression.maxReiatsu(player) * CombatStats.GUARD_HIT_PERCENT / 100f);
    }

    /** A Quincy's guard is Blut Vene: the same toggle as N, not a second guard. */
    private static int quincyGuard(ServerPlayer player) {
        boolean was = Quincy.veneActive(player);
        int cooldown = Quincy.toggleVene(player);
        if (cooldown > 0) {
            return cooldown;
        }
        return Quincy.veneActive(player) != was ? CombatStats.COOLDOWN_STANCE : 0;
    }

    private static int toggleGuard(ServerPlayer player, int keys) {
        if (GUARD.containsKey(player.getUUID())) {
            guardOff(player, "guard_off", keys);
            return CombatStats.COOLDOWN_STANCE;
        }
        if (!allowed(player)) {
            say(player, "unawakened");
            return 0;
        }
        if (!Unbound.free(player) && Progression.get(player).reiatsu() < guardDrain(player, 0) * CombatStats.GUARD_RAISE_SECONDS) {
            say(player, "guard_low", name("guard", keys));
            return 0;
        }
        ServerLevel level = player.level();
        if (Hollow.endHierro(player)) { // Hierro and the Guard never run together
            say(player, "guard_over_hierro");
        }
        GUARD.put(player.getUUID(), level.getGameTime());
        AttributeInstance knockback = player.getAttribute(Attributes.KNOCKBACK_RESISTANCE);
        if (knockback != null) {
            knockback.addOrUpdateTransientModifier(new AttributeModifier(GUARD_KNOCKBACK, CombatStats.GUARD_KNOCKBACK_RESISTANCE,
                    AttributeModifier.Operation.ADD_VALUE));
        }
        level.playSound(null, player.blockPosition(), SoundEvents.BEACON_ACTIVATE, player.getSoundSource(), 0.5f, 1.6f);
        guardAura(level, player, keys, CombatStats.GUARD_AURA_RAISE);
        say(player, "guard_on", name("guard", keys), Math.round(guardShare(player) * 100));
        return CombatStats.COOLDOWN_STANCE;
    }

    private static void guardOff(ServerPlayer player, String why, int keys) {
        if (GUARD.remove(player.getUUID()) == null) {
            return;
        }
        AttributeInstance knockback = player.getAttribute(Attributes.KNOCKBACK_RESISTANCE);
        if (knockback != null) {
            knockback.removeModifier(GUARD_KNOCKBACK);
        }
        if (why != null) {
            player.level().playSound(null, player.blockPosition(), SoundEvents.BEACON_DEACTIVATE, player.getSoundSource(), 0.4f, 1.6f);
            say(player, why, name("guard", keys));
        }
        sync(player);
    }

    /** A faint shimmer of the guard's colour round the body. */
    private static void guardAura(ServerLevel level, ServerPlayer player, int keys, float strength) {
        int color = keys == SoulData.PATH_FULLBRINGER ? CombatStats.STANCE_BRINGER_COLOR
                : keys == SoulData.PATH_HOLLOW ? CombatStats.STANCE_HOLLOW_COLOR : reiatsuColor(player);
        Vfx.play(level, player.position(), VfxKind.AURA, Vec3.ZERO, strength, color);
    }

    /** LOW priority (after the other damage rules): the guard takes its share; each blocked hit costs Reiatsu. */
    static void onGuardDamage(LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !GUARD.containsKey(player.getUUID())) {
            return;
        }
        if (event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY) || event.getAmount() <= 0) {
            return;
        }
        int keys = Unbound.keys(player);
        if (keys == SoulData.PATH_QUINCY) {
            return; // a Quincy guards with Blut Vene; the tick drops this one
        }
        event.setAmount(event.getAmount() * (1f - guardShare(player)));
        if (Unbound.free(player)) {
            return;
        }
        float cost = guardHitCost(player);
        SoulData data = Progression.get(player);
        float left = Math.max(0f, data.reiatsu() - cost);
        Progression.set(player, data.withReiatsu(left));
        if (left < cost) {
            guardOff(player, "guard_dry", keys);
        }
    }

    // ------------------------------------------------------------------ SENSE (Reikaku)

    private static int toggleSense(ServerPlayer player, int keys) {
        ServerLevel level = player.level();
        if (SENSE.remove(player.getUUID())) {
            level.playSound(null, player.blockPosition(), SoundEvents.BEACON_POWER_SELECT, player.getSoundSource(), 0.5f, 0.7f);
            say(player, "sense_off", name("sense", keys));
            return CombatStats.COOLDOWN_STANCE;
        }
        if (!allowed(player)) {
            say(player, "unawakened");
            return 0;
        }
        SENSE.add(player.getUUID());
        level.playSound(null, player.blockPosition(), SoundEvents.BEACON_ACTIVATE, player.getSoundSource(), 0.5f, 1.9f);
        say(player, "sense_on", name("sense", keys));
        render(player, level, Goggles.worn(player));
        return CombatStats.COOLDOWN_STANCE;
    }

    /**
     * The spiritual pressure Reikaku reads off a being, 0 for none: an awakened, unsuppressed player's rating; a Hollow's
     * or Plus soul's (always at least 1); any other mob's rating (a plain animal has 0).
     */
    static int senseRating(LivingEntity entity) {
        if (entity instanceof Player other) {
            if (!Progression.get(other).isAwakened() || SpiritPressure.suppressed(other)) {
                return 0;
            }
            return Math.max(1, SpiritPressure.rating(other));
        }
        int rating = SpiritPressure.rating(entity);
        boolean spirit = entity.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS)
                || entity.getType().builtInRegistryHolder().is(ModKeys.PLUS_SOULS);
        return spirit ? Math.max(1, rating) : rating;
    }

    private static int senseColor(LivingEntity entity) {
        if (entity instanceof Player other) {
            int keys = Unbound.keys(other);
            return keys == SoulData.PATH_QUINCY ? CombatStats.STANCE_QUINCY_COLOR
                    : keys == SoulData.PATH_FULLBRINGER ? CombatStats.STANCE_BRINGER_COLOR
                    : keys == SoulData.PATH_HOLLOW ? CombatStats.STANCE_HOLLOW_COLOR : reiatsuColor(other);
        }
        if (entity.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS)) {
            return CombatStats.SENSE_HOLLOW_COLOR;
        }
        if (entity.getType().builtInRegistryHolder().is(ModKeys.PLUS_SOULS)) {
            return CombatStats.SENSE_PLUS_COLOR;
        }
        return SpiritPressure.indicates(entity) ? CombatStats.SENSE_SPIRIT_COLOR : CombatStats.SENSE_OTHER_COLOR;
    }

    /** Aura size: faint for a weak spirit, large for the heaviest. */
    static float senseScale(int rating) {
        float share = Math.clamp(rating / CombatStats.SENSE_RATING_FULL, 0f, 1f);
        return CombatStats.SENSE_SCALE_MIN + (CombatStats.SENSE_SCALE_MAX - CombatStats.SENSE_SCALE_MIN) * (float) Math.pow(share, 0.8);
    }

    /**
     * Draws every nearby aura for this viewer only. {@code trueSight} (Reiatsu Goggles, {@link Goggles}): every being
     * is read by its true rating ({@link Goggles#trueRating}), so a hidden or sealed presence still shows, in
     * {@link CombatStats#GOGGLES_HIDDEN_COLOR}. Reikaku and the goggles share this one pass: a viewer with both gets
     * one set of auras.
     */
    static void render(ServerPlayer viewer, ServerLevel level, boolean trueSight) {
        double range = CombatStats.SENSE_RANGE;
        AABB box = viewer.getBoundingBox().inflate(range);
        for (LivingEntity entity : level.getEntitiesOfClass(LivingEntity.class, box,
                e -> e != viewer && e.isAlive() && !e.isSpectator() && e.distanceToSqr(viewer) <= range * range)) {
            int rating = trueSight ? Goggles.trueRating(entity) : senseRating(entity);
            if (rating <= 0 || !SpiritPressure.perceives.test(viewer, entity)) {
                continue;
            }
            int color = trueSight && Goggles.hidden(entity) ? CombatStats.GOGGLES_HIDDEN_COLOR : senseColor(entity);
            Vfx.play(level, entity.position(), VfxKind.AURA, Vec3.ZERO, senseScale(rating), color, p -> p == viewer);
        }
    }

    // ------------------------------------------------------------------ every tick

    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        UUID id = player.getUUID();
        if (STRIKE.contains(id) || GUARD.containsKey(id) || SENSE.contains(id)) {
            tickStances(player, id);
        }
        sync(player);
    }

    private static void tickStances(ServerPlayer player, UUID id) {
        int keys = Unbound.keys(player);
        if (!player.isAlive()) {
            clear(player);
            return;
        }
        if (!allowed(player) || CombatHooks.bound(player) || SpiritPressure.suppressed(player)) {
            boolean any = STRIKE.remove(id) | SENSE.remove(id);
            boolean guarded = GUARD.containsKey(id);
            guardOff(player, null, keys);
            if (any || guarded) {
                say(player, "sealed");
            }
            return;
        }
        ServerLevel level = player.level();
        if (STRIKE.contains(id) && keys == SoulData.PATH_QUINCY && Quincy.veneActive(player)) {
            onVeneOn(player); // Blut Vene is up (e.g. the held item changed the key set in Creative): Arterie gives way
        }
        Long since = GUARD.get(id);
        if (since != null) {
            if (keys == SoulData.PATH_QUINCY) {
                guardOff(player, "guard_off", SoulData.PATH_SOUL_REAPER); // a Quincy guards with Blut Vene
            } else {
                long held = level.getGameTime() - since;
                if (held > 0 && held % 20 == 0 && !Unbound.free(player)) {
                    float cost = guardDrain(player, held / 20);
                    SoulData data = Progression.get(player);
                    if (data.reiatsu() < cost) {
                        Progression.set(player, data.withReiatsu(0f));
                        guardOff(player, "guard_dry", keys);
                    } else {
                        Progression.set(player, data.withReiatsu(data.reiatsu() - cost));
                    }
                }
                if (GUARD.containsKey(id) && held > 0 && held % CombatStats.GUARD_AURA_INTERVAL == 0) {
                    guardAura(level, player, keys, CombatStats.GUARD_AURA_HELD);
                }
            }
        }
        if (SENSE.contains(id) && player.tickCount % CombatStats.SENSE_INTERVAL == 0) {
            render(player, level, Goggles.worn(player)); // with goggles on, one pass with true sight (Goggles skips its own)
        }
    }

    /** Everything off without a word (death, logout). */
    private static void clear(ServerPlayer player) {
        UUID id = player.getUUID();
        STRIKE.remove(id);
        SENSE.remove(id);
        SWINGS.remove(id);
        guardOff(player, null, SoulData.PATH_SOUL_REAPER);
        sync(player);
    }

    static void onDeath(LivingDeathEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            clear(player);
        }
    }

    static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            clear(player);
        }
    }

    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        UUID id = event.getEntity().getUUID();
        STRIKE.remove(id);
        GUARD.remove(id);
        SENSE.remove(id);
        SWINGS.remove(id);
    }

    /** Static state outlives a world in single player. */
    static void clearAll() {
        STRIKE.clear();
        GUARD.clear();
        SENSE.clear();
        SWINGS.clear();
    }

    private Stances() {
    }
}
