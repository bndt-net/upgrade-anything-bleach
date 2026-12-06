package com.bleachmod.combat;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.net.Ability;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.Skills;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * The Quincy path (Design/Paths.md): what each ability key does for a Quincy, the Reishi bow, the techniques'
 * effects, Blut Vene, Vollständig, Sklaverei and the stage ladder. Everything runs on the server.
 * Vollständig is stored as {@code SoulData.release == 2} so the HUD and the VFX lane's aura see it.
 */
final class Quincy {
    static final int VOLLSTANDIG_RELEASE = 2;
    private static final int REISHI_COLOR = 0xBFE8FF;
    private static final int SECOND = 20;

    private static final Set<UUID> VENE = new HashSet<>();
    /** Game time at which Sklaverei ends. */
    private static final Map<UUID, Long> SKLAVEREI = new HashMap<>();
    /** Game time until which the Quincy regenerates no Reiatsu (after Sklaverei). */
    private static final Map<UUID, Long> EXHAUSTED = new HashMap<>();
    /** Vollständig flight hops left before landing. */
    private static final Map<UUID, Integer> HOPS = new HashMap<>();
    /** Whether jump was held on the last tick, so a hop needs a fresh press. */
    private static final Set<UUID> JUMP_HELD = new HashSet<>();

    /** Draw power (0..1) of the shot being fired; set by {@link ReishiBowItem} around {@link PathTechniques#use}. */
    static float drawPower = 1f;

    // ------------------------------------------------------------------ keys

    /** Returns the key cooldown to apply, or 0. Techniques keep their own cooldowns. */
    static int key(ServerPlayer player, Ability ability) {
        int stage = Unbound.stage(player); // every stage gate is open in Creative
        switch (ability) {
            case RELEASE -> {
                if (releaseKey(player)) {
                    toggleVollstandig(player);
                } else {
                    toggleBow(player);
                }
                return CombatStats.COOLDOWN_RELEASE;
            }
            case SPECIAL -> {
                PathTechniques.use(player, special(player));
                return 0;
            }
            case SHUNPO -> {
                PathTechniques.use(player, PathTechnique.HIRENKYAKU);
                return 0;
            }
            case MASK -> {
                PathTechnique art = mask(player);
                if (art == PathTechnique.BLUT_VENE) {
                    return toggleVene(player);
                }
                PathTechniques.use(player, art);
                return 0;
            }
        }
        return 0;
    }

    /** Blut Vene on or off (N, and the guard key for a Quincy, {@link Stances}). Returns the key cooldown, or 0. */
    static int toggleVene(ServerPlayer player) {
        if (veneActive(player)) {
            VENE.remove(player.getUUID());
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.vene_off"));
            return PathStats.COOLDOWN_TOGGLE;
        }
        PathTechniques.use(player, PathTechnique.BLUT_VENE);
        return 0;
    }

    // One set of keys (reworked 2026-12-05): the stage, what is in the hand and Vollständig pick what a key does.

    /**
     * Z: true for Vollständig (from stage 3 with the bow already in hand: enter it, or leave it), false for the bow
     * (draw it; below stage 3, dismiss it).
     */
    static boolean releaseKey(Player player) {
        return Unbound.stage(player) >= Stage.BANKAI && holdsBow(player);
    }

    /** V: Pfeil Burst at stage 1, Licht Regen from stage 2 (wider in Vollständig); with a Seele Schneider in the main hand, its cut. */
    static PathTechnique special(Player player) {
        if (player.getMainHandItem().is(CombatItems.SEELE_SCHNEIDER.get())) {
            return PathTechnique.SEELE_SLASH;
        }
        if (Unbound.stage(player) < Stage.SHIKAI) {
            return PathTechnique.PFEIL_BURST;
        }
        return vollstandig(player) ? PathTechnique.LICHT_REGEN_VOLLSTANDIG : PathTechnique.LICHT_REGEN;
    }

    /**
     * N: Blut Vene (Heizen while it is still locked below its level); in Vollständig, Sankt Zwinger (Blut Vene is still
     * on the guard key there, {@link Stances}). Gritz is the Ginto tube only. Sklaverei opens Vollständig at stage 4
     * ({@link #vollstandigOn}).
     */
    static PathTechnique mask(Player player) {
        if (vollstandig(player)) {
            return PathTechnique.SANKT_ZWINGER;
        }
        boolean veneOpen = Unbound.active(player) || Progression.get(player).level() >= PathStats.BLUT_VENE_LEVEL;
        return veneOpen || veneActive(player) ? PathTechnique.BLUT_VENE : PathTechnique.HEIZEN;
    }

    // ------------------------------------------------------------------ the bow

    /** The bow a Quincy of this stage draws: Kojaku, or Ginrei Kojaku from stage 2 (always in Creative). */
    static Item bowFor(Player player) {
        return Unbound.stage(player) >= Stage.SHIKAI ? CombatItems.GINREI_KOJAKU.get() : CombatItems.KOJAKU.get();
    }

    /** Who may draw and keep a Reishi bow: a Quincy, or anyone in Creative (Unbound). */
    static boolean mayHoldBow(Player player) {
        return Progression.get(player).isQuincy() || Unbound.active(player);
    }

    static boolean holdsBow(Player player) {
        return player.getMainHandItem().getItem() instanceof ReishiBowItem;
    }

    /** Draws the bow into the main hand (moving what was there), or dismisses it if it is already held. */
    static void toggleBow(ServerPlayer player) {
        Inventory inventory = player.getInventory();
        int selected = inventory.getSelectedSlot();
        if (holdsBow(player)) {
            inventory.setItem(selected, ItemStack.EMPTY);
            player.level().playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_BREAK, player.getSoundSource(), 0.6f, 1.6f);
            return;
        }
        if (PathTechniques.refuseSuppressed(player)) {
            return;
        }
        if (!Unbound.active(player) && !Paths.carries(player, CombatItems.QUINCY_CROSS.get())) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.need_cross"));
            return;
        }
        ItemStack held = inventory.getItem(selected);
        if (!held.isEmpty()) {
            int free = inventory.getFreeSlot();
            if (free < 0) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.hands_full"));
                return;
            }
            inventory.setItem(free, held);
        }
        inventory.setItem(selected, new ItemStack(bowFor(player)));
        player.level().playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, player.getSoundSource(), 1f, 1.4f);
    }

    /** Called by the bow on release: a Seele Schneider in the off hand is fired instead of a Heilig Pfeil. */
    static void fire(ServerPlayer player, float power) {
        drawPower = power;
        try {
            PathTechniques.use(player, hasSeeleAmmo(player, player.level()) ? PathTechnique.SEELE_SCHNEIDER_SHOT : PathTechnique.HEILIG_PFEIL);
        } finally {
            drawPower = 1f;
        }
    }

    /** Arrow damage after the Quincy Uniform set bonus, Sklaverei and the skill tree (Blut Arterie). */
    private static float arrowDamage(ServerPlayer player, float base) {
        float damage = base * Skills.bonus(player, SkillStat.ARROW_DAMAGE);
        if (wearsUniform(player)) {
            damage *= PathStats.UNIFORM_ARROW_BONUS;
        }
        if (sklavereiActive(player)) {
            damage *= PathStats.SKLAVEREI_DAMAGE_BONUS;
        }
        return damage;
    }

    static boolean wearsUniform(Player player) {
        return player.getItemBySlot(EquipmentSlot.HEAD).is(CombatItems.QUINCY_MANTLE.get())
                && player.getItemBySlot(EquipmentSlot.CHEST).is(CombatItems.QUINCY_TUNIC.get())
                && player.getItemBySlot(EquipmentSlot.LEGS).is(CombatItems.QUINCY_TROUSERS.get());
    }

    private static BleachProjectile arrow(ServerPlayer player, float damage, float speed, Vec3 direction) {
        BleachProjectile shot = Projectiles.shoot(player, ProjectileKind.HEILIG_PFEIL, damage, speed, direction);
        if (shot != null && vollstandig(player)) {
            shot.setPiercing(true);
        }
        return shot;
    }

    // ------------------------------------------------------------------ technique effects (PathTechnique acts)

    static void heiligPfeil(ServerPlayer player, ServerLevel level) {
        int stage = Math.clamp(Unbound.stage(player), 1, PathStats.HEILIG_DAMAGE.length - 1);
        float damage = arrowDamage(player, PathStats.HEILIG_DAMAGE[stage] * drawPower);
        BleachProjectile shot = arrow(player, damage, PathStats.HEILIG_SPEED * drawPower, player.getLookAngle());
        if (shot != null) {
            shot.setBasic(true); // the bow is the Quincy's sword: no technique power (CombatStats.techniquePower)
        }
        level.playSound(null, player.blockPosition(), SoundEvents.ARROW_SHOOT, player.getSoundSource(), 1f, 1.4f + drawPower * 0.4f);
    }

    static boolean hasSeeleAmmo(ServerPlayer player, ServerLevel level) {
        return player.getOffhandItem().is(CombatItems.SEELE_SCHNEIDER.get());
    }

    static void seeleShot(ServerPlayer player, ServerLevel level) {
        ItemStack blade = player.getOffhandItem().split(1);
        BleachProjectile shot = Projectiles.shootStack(player, blade, arrowDamage(player, PathStats.SEELE_SCHNEIDER_ARROW_DAMAGE * drawPower),
                PathStats.HEILIG_SPEED * drawPower, null, player.getLookAngle());
        if (shot != null) {
            shot.setBasic(true);
        }
        level.playSound(null, player.blockPosition(), SoundEvents.TRIDENT_THROW.value(), player.getSoundSource(), 1f, 1.6f);
    }

    static void lichtRegen(ServerPlayer player, ServerLevel level) {
        int count = (vollstandig(player) ? PathStats.LICHT_REGEN_ARROWS_VOLLSTANDIG : PathStats.LICHT_REGEN_ARROWS)
                + Math.round(Skills.bonus(player, SkillStat.LICHT_REGEN_ARROWS));
        float damage = arrowDamage(player, PathStats.LICHT_REGEN_DAMAGE);
        float scale = count / (float) PathStats.LICHT_REGEN_ARROWS;
        // REISHI_CHARGE: blue-white lines converge on the hand.
        Delayed.charge(player, PathStats.LICHT_REGEN_CHARGE_TICKS, VfxKind.REISHI_CHARGE, scale, REISHI_COLOR, () -> {
            RandomSource random = player.getRandom();
            Vec3 look = player.getLookAngle();
            double spread = Math.toRadians(PathStats.LICHT_REGEN_HALF_ANGLE);
            for (int i = 0; i < count; i++) {
                float yaw = (float) ((random.nextDouble() * 2 - 1) * spread);
                float pitch = (float) ((random.nextDouble() * 2 - 1) * spread);
                arrow(player, damage, PathStats.HEILIG_SPEED, look.yRot(yaw).xRot(pitch));
            }
            Vfx.play(level, player.getEyePosition(), VfxKind.LICHT_REGEN, look, scale, REISHI_COLOR);
            level.playSound(null, player.blockPosition(), SoundEvents.ARROW_SHOOT, player.getSoundSource(), 1.2f, 1.8f);
            level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, player.getSoundSource(), 1f, 1.2f);
        });
    }

    /** Hirenkyaku rides a flat Reishi platform: the step is level, so it crosses gaps and water. */
    private static Vec3 platformDirection(ServerPlayer player) {
        Vec3 flat = player.getLookAngle().multiply(1, 0, 1);
        return flat.lengthSqr() < 1.0E-4 ? player.getLookAngle() : flat;
    }

    static boolean canHirenkyaku(ServerPlayer player, ServerLevel level) {
        return PathTechniques.canDash(player, platformDirection(player), PathStats.HIRENKYAKU_DISTANCE + Skills.bonus(player, SkillStat.FLASH_RANGE));
    }

    static void hirenkyaku(ServerPlayer player, ServerLevel level) {
        PathTechniques.dash(player, platformDirection(player), PathStats.HIRENKYAKU_DISTANCE + Skills.bonus(player, SkillStat.FLASH_RANGE),
                VfxKind.HIRENKYAKU, REISHI_COLOR);
    }

    static boolean canBlutVene(ServerPlayer player, ServerLevel level) {
        SoulData data = Progression.get(player);
        if (Unbound.free(player)) {
            return true; // Creative with no Reiatsu bar: no level gate, no Reiatsu floor
        }
        if (!Unbound.active(player) && data.level() < PathStats.BLUT_VENE_LEVEL) { // Creative: no level gate
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.vene_locked", PathStats.BLUT_VENE_LEVEL));
            return false;
        }
        if (data.reiatsu() < PathStats.BLUT_VENE_MIN_REIATSU) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.no_reiatsu"));
            return false;
        }
        return true;
    }

    static void bluteVeneOn(ServerPlayer player, ServerLevel level) {
        VENE.add(player.getUUID());
        Stances.onVeneOn(player); // canon: Blut Vene and Blut Arterie never flow together
        Vfx.play(level, player.position(), VfxKind.BLUT_VENE);
        level.playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_NETHERITE.value(), player.getSoundSource(), 1f, 0.6f);
    }

    static boolean veneActive(Player player) {
        return VENE.contains(player.getUUID());
    }

    /** Ends Blut Vene (Blut Arterie going up, {@link Stances}). Returns true if it was up. */
    static boolean endVene(Player player) {
        return VENE.remove(player.getUUID());
    }

    /** In Vollständig: a Quincy's own ({@code SoulData.release}), or one borrowed in Creative (Unbound). */
    static boolean vollstandig(Player player) {
        return Unbound.pathForm(player, SoulData.PATH_QUINCY) == VOLLSTANDIG_RELEASE;
    }

    private static void toggleVollstandig(ServerPlayer player) {
        if (vollstandig(player)) {
            Unbound.setPathForm(player, SoulData.PATH_QUINCY, 0);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.vollstandig_off"));
            return;
        }
        PathTechniques.use(player, PathTechnique.VOLLSTANDIG);
    }

    static void vollstandigOn(ServerPlayer player, ServerLevel level) {
        Unbound.setPathForm(player, SoulData.PATH_QUINCY, VOLLSTANDIG_RELEASE);
        HOPS.put(player.getUUID(), PathStats.VOLLSTANDIG_HOPS);
        level.playSound(null, player.blockPosition(), SoundEvents.BEACON_POWER_SELECT, player.getSoundSource(), 1f, 1.4f);
        // Letzt Stil (stage 4): the form opens with Sklaverei whenever it is rested and can be paid for; else without it.
        if (Unbound.stage(player) >= Stage.VISORED) {
            Delayed.after(1, () -> openWithSklaverei(player)); // a tick later: one technique at a time (PathTechniques.use)
        }
    }

    private static void openWithSklaverei(ServerPlayer player) {
        if (!player.isAlive() || !vollstandig(player) || sklavereiActive(player)) {
            return;
        }
        var ready = PathTechniques.readyTimes(player.getUUID());
        Long at = ready == null ? null : ready.get(PathTechnique.SKLAVEREI);
        boolean rested = at == null || player.level().getGameTime() >= at;
        boolean paid = Unbound.free(player) || Progression.get(player).reiatsu() >= PathStats.COST_SKLAVEREI;
        if (rested && paid) {
            PathTechniques.use(player, PathTechnique.SKLAVEREI);
        }
    }

    static void sklaverei(ServerPlayer player, ServerLevel level) {
        SKLAVEREI.put(player.getUUID(), level.getGameTime() + PathStats.SKLAVEREI_TICKS);
        level.playSound(null, player.blockPosition(), SoundEvents.BEACON_ACTIVATE, player.getSoundSource(), 1f, 0.6f);
        Vfx.play(level, player.position(), VfxKind.SKLAVEREI, Vec3.ZERO, 1f, REISHI_COLOR,
                p -> com.bleachmod.core.SpiritPressure.perceives.test(p, player));
    }

    static boolean sklavereiActive(Player player) {
        Long until = SKLAVEREI.get(player.getUUID());
        return until != null && player.level().getGameTime() < until;
    }

    // ------------------------------------------------------------------ the keyed arts (appended 2026-12-04)

    /** Pfeil Burst: three Heilig Pfeil in quick succession, no draw needed (the stage-1 Quincy's V). */
    static void pfeilBurst(ServerPlayer player, ServerLevel level) {
        int stage = Math.clamp(Unbound.stage(player), 1, PathStats.HEILIG_DAMAGE.length - 1);
        float damage = arrowDamage(player, PathStats.HEILIG_DAMAGE[stage] * PathStats.PFEIL_BURST_SHARE);
        Delayed.repeat(0, PathStats.PFEIL_BURST_INTERVAL, PathStats.PFEIL_BURST_ARROWS, i -> {
            if (!Arts.stillThere(player, level)) {
                return;
            }
            arrow(player, damage, PathStats.HEILIG_SPEED, player.getLookAngle());
            level.playSound(null, player.blockPosition(), SoundEvents.ARROW_SHOOT, player.getSoundSource(), 0.8f, 1.6f + 0.1f * i);
        });
    }

    /** Seele Schneider held as a blade: a close cut whose vibrating edge drinks back a little Reishi. */
    static void seeleSlash(ServerPlayer player, ServerLevel level) {
        boolean landed = false;
        for (var target : Techniques.inCone(player, PathStats.SEELE_SLASH_RANGE, PathStats.SEELE_SLASH_HALF_ANGLE)) {
            landed |= Techniques.hurt(player, target, PathStats.SEELE_SLASH_DAMAGE);
        }
        if (landed) {
            SoulData data = Progression.get(player);
            Progression.set(player, data.withReiatsu(Math.min(Progression.maxReiatsu(player, data),data.reiatsu() + PathStats.SEELE_SLASH_REIATSU_BACK)));
        }
        // SEELE_SLASH in Reishi blue.
        Vfx.play(level, Arts.chest(player), VfxKind.SEELE_SLASH, player.getLookAngle(), 1f, REISHI_COLOR);
        level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, player.getSoundSource(), 1f, 1.8f);
    }

    /** Ginto Heizen spoken from the hand, no tube spent: the blade of light along the look. */
    static void heizen(ServerPlayer player, ServerLevel level) {
        GintoSpell.heizen(player);
    }

    static boolean hasGritzTarget(ServerPlayer player, ServerLevel level) {
        return Arts.needTarget(player, PathStats.GRITZ_ART_RANGE);
    }

    /** Ginto Gritz spoken from the hand: the five-pointed cage closes on the foe in sight. */
    static void gritz(ServerPlayer player, ServerLevel level) {
        var target = Arts.lineTarget(player, PathStats.GRITZ_ART_RANGE);
        if (target == null) {
            PathTechniques.abort();
            return;
        }
        Techniques.hurt(player, target, PathStats.GRITZ_ART_DAMAGE);
        Techniques.applyFreeze(target, PathStats.GRITZ_ART_TICKS, player);
        // QUINCY_CAGE: pillars of Reishi close round the target.
        Vfx.play(level, new Vec3(target.getX(), target.getY(0.5), target.getZ()), VfxKind.QUINCY_CAGE, Vec3.ZERO, target.getBbHeight() / 2f,
                REISHI_COLOR);
        level.playSound(null, player.blockPosition(), SoundEvents.CHAIN_PLACE, player.getSoundSource(), 1f, 1.2f);
    }

    /** Sankt Zwinger: a pillar-walled prison of Reishi on a spot; foes inside are cut again and again and slowed. */
    static void sanktZwinger(ServerPlayer player, ServerLevel level) {
        Vec3 spot = Techniques.lookSpot(player, PathStats.SANKT_ZWINGER_RANGE);
        float scale = (float) (PathStats.SANKT_ZWINGER_RADIUS / 2.5);
        // ZWINGER_MARK: the prison's circle drawn on the ground at the press, in Reishi blue.
        Vfx.play(level, spot, VfxKind.ZWINGER_MARK, Vec3.ZERO, scale, REISHI_COLOR);
        Delayed.charge(player, PathStats.SANKT_ZWINGER_CHARGE_TICKS, VfxKind.REISHI_CHARGE, 1f, REISHI_COLOR, () -> {
            level.playSound(null, spot.x, spot.y, spot.z, SoundEvents.BEACON_ACTIVATE, player.getSoundSource(), 1.2f, 1.4f);
            Delayed.repeat(0, PathStats.SANKT_ZWINGER_INTERVAL, PathStats.SANKT_ZWINGER_PULSES, i -> {
                if (!player.isAlive() || player.level() != level) {
                    return;
                }
                for (var target : Techniques.around(player, spot.add(0, 1, 0), PathStats.SANKT_ZWINGER_RADIUS)) {
                    if (Techniques.hurt(player, target, PathStats.SANKT_ZWINGER_DAMAGE)) {
                        target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, PathStats.SANKT_ZWINGER_SLOW_TICKS, 2), player);
                    }
                }
                if (i % 3 == 0) {
                    // ZWINGER_PULSE pointing down into the prison, in Reishi blue.
                    Vfx.play(level, spot.add(0, 4, 0), VfxKind.ZWINGER_PULSE, new Vec3(0, -1, 0), scale, REISHI_COLOR);
                }
            });
        });
    }

    // ------------------------------------------------------------------ every tick

    /**
     * Every tick for a Quincy, and for a Creative player borrowing the Quincy keys ({@code own} false: their forms
     * run, but nothing about the ladder does).
     */
    static void tick(ServerPlayer player, SoulData data, boolean own) {
        ServerLevel level = player.level();
        long now = level.getGameTime();
        Long sklavereiEnd = SKLAVEREI.get(player.getUUID());
        if (sklavereiEnd != null && now >= sklavereiEnd) {
            SKLAVEREI.remove(player.getUUID());
            EXHAUSTED.put(player.getUUID(), now + PathStats.SKLAVEREI_EXHAUST_TICKS);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.sklaverei_end"));
        }
        Long exhaustedUntil = EXHAUSTED.get(player.getUUID());
        if (exhaustedUntil != null && now >= exhaustedUntil) {
            EXHAUSTED.remove(player.getUUID());
        }
        if (vollstandig(player)) {
            wings(player);
        }
        if (player.tickCount % SECOND != 0) {
            return;
        }
        float drain = (veneActive(player) ? PathStats.BLUT_VENE_DRAIN * Skills.bonus(player, SkillStat.BLUT_VENE_DRAIN) : 0f)
                + (vollstandig(player) ? Paths.extraDrain(player, data, PathStats.VOLLSTANDIG_DRAIN, false) : 0f);
        if (EXHAUSTED.containsKey(player.getUUID())) {
            // After Sklaverei: take back whatever regeneration Progression gives this second.
            drain += Math.max(0f, Progression.reiatsuPerSecond(player, data));
        }
        data = Paths.drain(player, data, drain);
        if (!own) {
            // Borrowed in Creative: the ladder is not this player's. An empty Reiatsu bar still ends Blut Vene
            // (Unbound.settle ends the borrowed Vollständig).
            if (veneActive(player) && !Unbound.free(player) && data.reiatsu() <= 0f) {
                VENE.remove(player.getUUID());
                player.sendOverlayMessage(Component.translatable("message.bleachmod.exhausted"));
            }
            return;
        }
        if (data.reiatsu() <= 0f && (veneActive(player) || data.release() != 0)) {
            VENE.remove(player.getUUID());
            Progression.set(player, data.withRelease(0));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.exhausted"));
        }
        PathData counters = CombatAttachments.get(player);
        SoulData now2 = Progression.get(player);
        Paths.advance(player, next -> switch (next) {
            case Stage.SHIKAI -> counters.arrowsLanded() >= PathStats.QUINCY_STAGE2_ARROWS;
            case Stage.BANKAI -> now2.hasFlag(SoulData.FLAG_VASTO_SLAIN);
            case Stage.VISORED -> now2.hasFlag(SoulData.FLAG_INNER_HOLLOW);
            default -> false;
        });
    }

    /** Vollständig: slow fall and flight hops (a fresh jump press in mid-air), refreshed on landing. */
    private static void wings(ServerPlayer player) {
        player.resetFallDistance();
        if (player.tickCount % PathStats.VOLLSTANDIG_WING_REFRESH == 0) {
            player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, PathStats.VOLLSTANDIG_WING_TICKS, 0, true, false, false), player);
        }
        UUID id = player.getUUID();
        if (player.onGround()) {
            HOPS.put(id, PathStats.VOLLSTANDIG_HOPS);
        }
        boolean jump = player.getLastClientInput().jump();
        boolean fresh = jump && !JUMP_HELD.contains(id);
        if (jump) {
            JUMP_HELD.add(id);
        } else {
            JUMP_HELD.remove(id);
        }
        int hops = HOPS.getOrDefault(id, 0);
        if (fresh && !player.onGround() && hops > 0) {
            HOPS.put(id, hops - 1);
            Vec3 v = player.getDeltaMovement();
            Techniques.launch(player, new Vec3(v.x, PathStats.VOLLSTANDIG_HOP_SPEED, v.z));
            player.level().playSound(null, player.blockPosition(), SoundEvents.PHANTOM_FLAP, player.getSoundSource(), 0.6f, 1.6f);
        }
    }

    /**
     * Out of Creative (from {@link Unbound#settle}): a Quincy's Vollständig, Blut Vene or Sklaverei that only Creative's
     * open gates allowed ends now. A no-op for anyone else and for what the Quincy has earned.
     */
    static void dropUnearned(ServerPlayer player) {
        SoulData data = Progression.get(player);
        if (!data.isQuincy()) {
            return;
        }
        if (data.release() == VOLLSTANDIG_RELEASE && data.stage() < PathTechnique.VOLLSTANDIG.stage()) {
            Progression.set(player, data.withRelease(0));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.vollstandig_off"));
        }
        if (veneActive(player) && data.level() < PathTechnique.BLUT_VENE.minLevel()) {
            VENE.remove(player.getUUID());
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.vene_off"));
        }
        if (SKLAVEREI.containsKey(player.getUUID()) && data.stage() < PathTechnique.SKLAVEREI.stage()) {
            SKLAVEREI.remove(player.getUUID());
        }
    }

    /** Blut Vene halves the damage a Quincy takes. */
    static float onHurt(Player victim, float amount) {
        return veneActive(victim) ? amount * PathStats.BLUT_VENE_DAMAGE_TAKEN : amount;
    }

    /** A Heilig Pfeil (or Seele Schneider) landed on a living target: counts toward Ginrei Kojaku. */
    static void onArrowLanded(ServerPlayer player) {
        PathData data = CombatAttachments.get(player);
        CombatAttachments.set(player, data.withArrowsLanded(data.arrowsLanded() + 1));
    }

    static void forget(Player player) {
        UUID id = player.getUUID();
        VENE.remove(id);
        SKLAVEREI.remove(id);
        EXHAUSTED.remove(id);
        HOPS.remove(id);
        JUMP_HELD.remove(id);
    }

    private Quincy() {
    }
}
