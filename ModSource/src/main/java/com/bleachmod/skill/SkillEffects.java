package com.bleachmod.skill;

import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.Hollow;
import com.bleachmod.combat.CombatHooks;
import com.bleachmod.combat.Unbound;
import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * What the tree does by itself, server side: the attribute nodes (re-applied on login, respawn, dimension change,
 * after every buy or reset, and twice a second for the conditional ones) and the nodes that act on blows, damage,
 * deaths and ticks. Numbers come from {@link SkillTree}. Everything other lanes own is read through
 * {@link Skills#bonus} at their call sites instead. COMMON class (server logic only runs on the server).
 */
public final class SkillEffects {
    private static final int REFRESH_TICKS = 10;
    private static final int SECOND = 20;
    private static final int STRUCK_MEMORY = 64;
    private static final Identifier SEELE_SCHNEIDER = BleachMod.id("seele_schneider");

    /** An attribute node: the stat's flat amount goes on {@code attribute} as one modifier with {@code id}. */
    private record Attr(SkillStat stat, Holder<Attribute> attribute, Operation op, Identifier id) {
    }

    private static final List<Attr> ATTRIBUTES = List.of(
            attr(SkillStat.SPEED, Attributes.MOVEMENT_SPEED, Operation.ADD_MULTIPLIED_BASE),
            attr(SkillStat.SAFE_FALL, Attributes.SAFE_FALL_DISTANCE, Operation.ADD_VALUE),
            attr(SkillStat.STEP, Attributes.STEP_HEIGHT, Operation.ADD_VALUE),
            attr(SkillStat.SWEEP, Attributes.SWEEPING_DAMAGE_RATIO, Operation.ADD_VALUE),
            attr(SkillStat.REACH, Attributes.ENTITY_INTERACTION_RANGE, Operation.ADD_VALUE),
            attr(SkillStat.HEALTH, Attributes.MAX_HEALTH, Operation.ADD_VALUE),
            attr(SkillStat.TOUGHNESS, Attributes.ARMOR_TOUGHNESS, Operation.ADD_VALUE),
            attr(SkillStat.KNOCKBACK_RESIST, Attributes.KNOCKBACK_RESISTANCE, Operation.ADD_VALUE),
            attr(SkillStat.MELEE_KNOCKBACK, Attributes.ATTACK_KNOCKBACK, Operation.ADD_VALUE),
            attr(SkillStat.MINING, Attributes.BLOCK_BREAK_SPEED, Operation.ADD_MULTIPLIED_BASE),
            attr(SkillStat.MASKED_SPEED, Attributes.MOVEMENT_SPEED, Operation.ADD_MULTIPLIED_BASE),
            attr(SkillStat.CLAD_ARMOR, Attributes.ARMOR, Operation.ADD_VALUE));
    private static final Identifier RANSOTENGAI_ID = BleachMod.id("skill/ransotengai");

    private static Attr attr(SkillStat stat, Holder<Attribute> attribute, Operation op) {
        return new Attr(stat, attribute, op, BleachMod.id("skill/" + stat.name().toLowerCase(java.util.Locale.ROOT)));
    }

    // ------------------------------------------------------------------ per-player state (server thread, not saved)

    /** The melee swing being resolved this tick: target entity id, game time, attack charge. */
    private record Swing(int target, long time, float charge) {
    }

    private static final Map<UUID, Swing> SWING = new HashMap<>();
    private static final Map<UUID, Map<Integer, Long>> STRUCK = new HashMap<>();
    private static final Map<UUID, int[]> RYOTE = new HashMap<>();
    private static final Map<UUID, Long> UTSUSEMI_UNTIL = new HashMap<>();
    private static final Map<UUID, Long> UTSUSEMI_READY = new HashMap<>();
    private static final Map<UUID, Long> SENKA_UNTIL = new HashMap<>();
    private static final Map<UUID, Long> SECOND_WIND_READY = new HashMap<>();
    private static final Map<UUID, Long> BOSO_READY = new HashMap<>();
    /** Sōkotsu: target id of a charged bare-handed blow waiting for its echo. */
    private static final Map<UUID, Integer> SOKOTSU = new HashMap<>();
    /** Dirty Boots: (game time, health lost) of recent hits. */
    private static final Map<UUID, ArrayDeque<float[]>> HURT = new HashMap<>();
    private static final Map<UUID, Vec3> LAST_POS = new HashMap<>();
    private static final Map<UUID, Boolean> STILL = new HashMap<>();
    /** High-Speed Regeneration: game time the player last lost health. */
    private static final Map<UUID, Long> LAST_HURT = new HashMap<>();
    /** Set while Sōkotsu's echo deals its damage, so it is not taken for a new blow. */
    private static boolean echo;

    static void register(IEventBus bus) {
        bus.addListener(SkillEffects::onLogin);
        bus.addListener(SkillEffects::onRespawn);
        bus.addListener(SkillEffects::onDimension);
        bus.addListener(SkillEffects::onLogout);
        bus.addListener(SkillEffects::onTick);
        bus.addListener(SkillEffects::onAttack);
        bus.addListener(EventPriority.LOW, SkillEffects::onIncoming);
        bus.addListener(SkillEffects::onDamaged);
        bus.addListener(EventPriority.HIGH, SkillEffects::onDeathSave);
        bus.addListener(SkillEffects::onKill);
    }

    // ------------------------------------------------------------------ attributes

    /** Re-applies every attribute node (and removes those with no ranks). */
    public static void refresh(ServerPlayer player) {
        SoulData soul = Progression.get(player);
        for (Attr a : ATTRIBUTES) {
            double amount = Skills.bonus(player, a.stat());
            if (a.stat() == SkillStat.MASKED_SPEED && !soul.masked()) {
                amount = 0;
            } else if (a.stat() == SkillStat.CLAD_ARMOR && Unbound.fullbringForm(player) <= 0) { // own or borrowed in Creative
                amount = 0;
            }
            setModifier(player.getAttribute(a.attribute()), a.id(), amount, a.op());
        }
        boolean rooted = Skills.has(player, "qc_ransotengai") && player.getHealth() < player.getMaxHealth() * SkillTree.RANSOTENGAI_HEALTH;
        setModifier(player.getAttribute(Attributes.KNOCKBACK_RESISTANCE), RANSOTENGAI_ID, rooted ? 1.0 : 0.0, Operation.ADD_VALUE);
        if (player.getHealth() > player.getMaxHealth()) {
            player.setHealth(player.getMaxHealth());
        }
    }

    private static void setModifier(AttributeInstance attribute, Identifier id, double amount, Operation op) {
        if (attribute == null) {
            return;
        }
        if (amount == 0) {
            attribute.removeModifier(id);
        } else {
            AttributeModifier now = attribute.getModifier(id);
            if (now == null || now.amount() != amount || now.operation() != op) {
                attribute.addOrUpdateTransientModifier(new AttributeModifier(id, amount, op));
            }
        }
    }

    private static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            refresh(player);
        }
    }

    private static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            refresh(player);
        }
    }

    private static void onDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            refresh(player);
        }
    }

    private static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        UUID id = event.getEntity().getUUID();
        SWING.remove(id);
        STRUCK.remove(id);
        RYOTE.remove(id);
        UTSUSEMI_UNTIL.remove(id);
        UTSUSEMI_READY.remove(id);
        SENKA_UNTIL.remove(id);
        SECOND_WIND_READY.remove(id);
        BOSO_READY.remove(id);
        SOKOTSU.remove(id);
        HURT.remove(id);
        LAST_POS.remove(id);
        STILL.remove(id);
        LAST_HURT.remove(id);
    }

    // ------------------------------------------------------------------ flash step (called by the combat lane)

    static void flashStepped(ServerPlayer player) {
        long now = player.level().getGameTime();
        UUID id = player.getUUID();
        if (Skills.has(player, "hh_utsusemi")) {
            UTSUSEMI_UNTIL.put(id, now + SkillTree.UTSUSEMI_WINDOW);
        }
        if (Skills.has(player, "x_senka")) {
            SENKA_UNTIL.put(id, now + SkillTree.SENKA_WINDOW);
        }
    }

    // ------------------------------------------------------------------ ticks

    private static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !player.isAlive()) {
            return;
        }
        if (player.tickCount % REFRESH_TICKS == 0) {
            refresh(player);
            // Ransōtengai: Reishi threads move the body, whatever weighs it down (spiritual pressure included).
            if (player.hasEffect(MobEffects.SLOWNESS) && Skills.has(player, "qc_ransotengai")) {
                player.removeEffect(MobEffects.SLOWNESS);
            }
        }
        if (player.tickCount % SECOND != 0 || Skills.get(player).isEmpty()) {
            return;
        }
        UUID id = player.getUUID();
        Vec3 pos = player.position();
        Vec3 last = LAST_POS.put(id, pos);
        boolean still = last != null && Math.hypot(pos.x - last.x, pos.z - last.z) < SkillTree.KAIDO_STILL && Math.abs(pos.y - last.y) < 0.5;
        STILL.put(id, still);
        SoulData soul = Progression.get(player);
        ServerLevel level = player.level();
        if (soul.masked() && player.getHealth() < player.getMaxHealth()) {
            float regen = Skills.bonus(player, SkillStat.HOLLOW_REGEN);
            if (regen > 0) {
                player.heal(regen);
            }
        }
        // High-Speed Regeneration (Hollow path): heals once the player has gone a while unhurt.
        float arRegen = Skills.bonus(player, SkillStat.ARRANCAR_REGEN);
        if (arRegen > 0 && player.getHealth() < player.getMaxHealth()
                && level.getGameTime() - LAST_HURT.getOrDefault(id, 0L) >= SkillTree.AR_REGEN_DELAY) {
            player.heal(arRegen);
        }
        // Kaidō: sneak and stand still to turn Reiatsu into health.
        if (still && player.isShiftKeyDown() && player.getHealth() < player.getMaxHealth() && Skills.has(player, "kd_kaido")
                && (Unbound.free(player) || soul.reiatsu() >= SkillTree.KAIDO_COST && Progression.spend(player, SkillTree.KAIDO_COST))) {
            player.heal(SkillTree.KAIDO_HEAL);
            level.sendParticles(ParticleTypes.HAPPY_VILLAGER, player.getX(), player.getY() + 1.0, player.getZ(), 3, 0.35, 0.4, 0.35, 0.0);
        }
        // Reiraku: the spirit ribbons of nearby Hollows show.
        if (player.tickCount % SkillTree.REIRAKU_PERIOD == 0 && Skills.has(player, "kd_sense")) {
            AABB box = player.getBoundingBox().inflate(SkillTree.REIRAKU_RADIUS);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, box,
                    e -> e.isAlive() && e.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS))) {
                e.addEffect(new MobEffectInstance(MobEffects.GLOWING, SkillTree.REIRAKU_GLOW_TICKS, 0, true, false, false));
            }
        }
    }

    // ------------------------------------------------------------------ blows

    /** A real melee swing starts here (before the damage events), so techniques and sweeps are not taken for one. */
    private static void onAttack(AttackEntityEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            SWING.put(player.getUUID(), new Swing(event.getTarget().getId(), player.level().getGameTime(),
                    player.getAttackStrengthScale(0.5f)));
        }
    }

    private static void onIncoming(LivingIncomingDamageEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim.level().isClientSide() || echo) {
            return;
        }
        DamageSource src = event.getSource();
        if (victim instanceof ServerPlayer target && defend(event, target, src)) {
            return;
        }
        if (src.getEntity() instanceof ServerPlayer player && src.getDirectEntity() == player && victim != player) {
            strike(event, player, victim);
        }
    }

    /** Utsusemi and Dankū. Returns true if the blow was cancelled. */
    private static boolean defend(LivingIncomingDamageEvent event, ServerPlayer player, DamageSource src) {
        UUID id = player.getUUID();
        long now = player.level().getGameTime();
        Long until = UTSUSEMI_UNTIL.get(id);
        if (until != null && now <= until && src.getEntity() != null && src.getEntity() != player
                && now >= UTSUSEMI_READY.getOrDefault(id, 0L) && Skills.has(player, "hh_utsusemi")) {
            event.setCanceled(true);
            UTSUSEMI_UNTIL.remove(id);
            UTSUSEMI_READY.put(id, now + SkillTree.UTSUSEMI_COOLDOWN);
            ServerLevel level = player.level();
            level.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1.0, player.getZ(), 12, 0.3, 0.5, 0.3, 0.02);
            level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_NODAMAGE, player.getSoundSource(), 0.8f, 1.6f);
            player.sendOverlayMessage(Component.translatable("skill.bleachmod.msg.utsusemi"));
            return true;
        }
        if (src.getDirectEntity() instanceof Projectile || src.is(DamageTypeTags.IS_PROJECTILE)) {
            float m = Skills.bonus(player, SkillStat.DANKU);
            if (m != 1f) {
                event.setAmount(event.getAmount() * m);
            }
        }
        return false;
    }

    /** The melee nodes, on a blow that started as a real swing this tick. */
    private static void strike(LivingIncomingDamageEvent event, ServerPlayer player, LivingEntity victim) {
        UUID id = player.getUUID();
        long now = player.level().getGameTime();
        Swing swing = SWING.get(id);
        if (swing == null || swing.target() != victim.getId() || swing.time() != now || Skills.get(player).isEmpty()) {
            return;
        }
        ItemStack main = player.getMainHandItem();
        // A Hollow's claws and Sealed Blade count as sword blows, not bare-handed ones (Design/Paths.md, "Path rules").
        boolean hollowBlow = Hollow.meleeIsSword(player);
        boolean sword = main.is(ItemTags.SWORDS) || main.is(ModKeys.ZANPAKUTO) || hollowBlow;
        boolean bare = main.isEmpty() && !hollowBlow;
        float mult = 1f;
        float flat = 0f;
        if (sword) {
            mult *= Skills.bonus(player, SkillStat.SWORD_DAMAGE);
            Map<Integer, Long> struck = STRUCK.computeIfAbsent(id, k -> new LinkedHashMap<>(16, 0.75f, true) {
                @Override
                protected boolean removeEldestEntry(Map.Entry<Integer, Long> eldest) {
                    return size() > STRUCK_MEMORY;
                }
            });
            Long last = struck.put(victim.getId(), now);
            if (last == null || now - last > SkillTree.IAIDO_FRESH_TICKS) {
                mult *= Skills.bonus(player, SkillStat.IAIDO);
            }
            if (player.getOffhandItem().isEmpty() && Skills.has(player, "zj_ryote")) {
                int[] r = RYOTE.computeIfAbsent(id, k -> new int[] {-1, 0});
                if (r[0] != victim.getId()) {
                    r[0] = victim.getId();
                    r[1] = 0;
                }
                if (++r[1] >= SkillTree.RYOTE_EVERY) {
                    r[1] = 0;
                    mult *= 1f + SkillTree.RYOTE_BONUS;
                    float yaw = player.getYRot() * Mth.DEG_TO_RAD;
                    victim.knockback(SkillTree.RYOTE_KNOCKBACK, Mth.sin(yaw), -Mth.cos(yaw), event.getSource(), event.getAmount());
                    player.level().sendParticles(ParticleTypes.SWEEP_ATTACK, victim.getX(), victim.getY(0.5), victim.getZ(), 1, 0, 0, 0, 0);
                }
            }
        }
        if (bare) {
            flat += Skills.bonus(player, SkillStat.UNARMED_DAMAGE);
            if (swing.charge() >= SkillTree.SOKOTSU_CHARGE && Skills.has(player, "hk_sokotsu")) {
                SOKOTSU.put(id, victim.getId());
            }
        }
        Long senka = SENKA_UNTIL.get(id);
        if (senka != null && now <= senka && Skills.has(player, "x_senka")) {
            SENKA_UNTIL.remove(id);
            mult *= 1f + SkillTree.SENKA_BONUS;
            player.level().sendParticles(ParticleTypes.CHERRY_LEAVES, victim.getX(), victim.getY(0.6), victim.getZ(), 8, 0.3, 0.3, 0.3, 0.05);
        }
        if (player.getHealth() < player.getMaxHealth() * SkillTree.INSTINCT_HEALTH) {
            mult *= Skills.bonus(player, SkillStat.INSTINCT);
        }
        if (SEELE_SCHNEIDER.equals(BuiltInRegistries.ITEM.getKey(main.getItem()))) {
            mult *= Skills.bonus(player, SkillStat.SEELE_DAMAGE);
        }
        if (Unbound.released(player)) { // own form, or a sword or path form borrowed in Creative
            mult *= Skills.bonus(player, SkillStat.FORM_MELEE);
        }
        if (Skills.has(player, "fb_boots")) {
            mult *= 1f + bootsBonus(id, now);
        }
        if (mult != 1f || flat != 0f) {
            event.setAmount((event.getAmount() + flat) * mult);
        }
    }

    /** Dirty Boots: a share for every health point lost in the window, capped. */
    private static float bootsBonus(UUID id, long now) {
        ArrayDeque<float[]> log = HURT.get(id);
        if (log == null) {
            return 0f;
        }
        while (!log.isEmpty() && now - (long) log.peekFirst()[0] > SkillTree.BOOTS_WINDOW) {
            log.pollFirst();
        }
        float lost = 0f;
        for (float[] e : log) {
            lost += e[1];
        }
        return Math.min(SkillTree.BOOTS_MAX, lost * SkillTree.BOOTS_PER_HEALTH);
    }

    /** After a blow lands: Sōkotsu's echo, Second Wind, and the Dirty Boots log. */
    private static void onDamaged(LivingDamageEvent.Post event) {
        LivingEntity victim = event.getEntity();
        if (!(victim.level() instanceof ServerLevel level)) {
            return;
        }
        if (victim instanceof ServerPlayer hurt && event.getInflictedDamage() > 0) {
            UUID id = hurt.getUUID();
            long now = level.getGameTime();
            LAST_HURT.put(id, now);
            if (Skills.has(hurt, "fb_boots")) {
                ArrayDeque<float[]> log = HURT.computeIfAbsent(id, k -> new ArrayDeque<>());
                log.addLast(new float[] {now, event.getInflictedDamage()});
                while (log.size() > 32) {
                    log.pollFirst();
                }
            }
            if (hurt.isAlive() && hurt.getHealth() < hurt.getMaxHealth() * SkillTree.SECOND_WIND_HEALTH
                    && now >= SECOND_WIND_READY.getOrDefault(id, 0L) && Skills.has(hurt, "hk_secondwind")) {
                SECOND_WIND_READY.put(id, now + SkillTree.SECOND_WIND_COOLDOWN);
                hurt.addEffect(new MobEffectInstance(MobEffects.REGENERATION, SkillTree.SECOND_WIND_TICKS, SkillTree.SECOND_WIND_AMPLIFIER));
                hurt.sendOverlayMessage(Component.translatable("skill.bleachmod.msg.second_wind"));
            }
        }
        if (echo || !(event.getSource().getEntity() instanceof ServerPlayer player) || event.getSource().getDirectEntity() != player) {
            return;
        }
        Integer target = SOKOTSU.remove(player.getUUID());
        if (target == null || target != victim.getId()) {
            return;
        }
        float amount = event.getInflictedDamage() * SkillTree.SOKOTSU_ECHO;
        if (amount < 0.5f) {
            return;
        }
        echo = true;
        try {
            AABB box = victim.getBoundingBox().inflate(SkillTree.SOKOTSU_RADIUS);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, box, e -> e == victim || foe(player, e))) {
                CombatHooks.hurtIgnoringCooldown(level, e, player.damageSources().playerAttack(player), amount);
            }
        } finally {
            echo = false;
        }
        level.sendParticles(ParticleTypes.EXPLOSION, victim.getX(), victim.getY(0.5), victim.getZ(), 1, 0, 0, 0, 0);
        level.playSound(null, victim.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, player.getSoundSource(), 1f, 0.7f);
    }

    /** Hostile, alive and not the player's ally or pet. */
    private static boolean foe(ServerPlayer player, LivingEntity e) {
        return e != player && e.isAlive() && e instanceof Enemy && !player.isAlliedTo(e)
                && !(e instanceof OwnableEntity pet && pet.getOwner() == player);
    }

    // ------------------------------------------------------------------ deaths

    /** Bōsō: a masked Visored's inner Hollow refuses to die (every 5 minutes). */
    private static void onDeathSave(LivingDeathEvent event) {
        if (event.isCanceled() || !(event.getEntity() instanceof ServerPlayer player) || !player.level().getServer().isSameThread()) {
            return;
        }
        if (event.getSource().is(DamageTypes.FELL_OUT_OF_WORLD) || !Progression.get(player).masked() || !Skills.has(player, "hl_boso")) {
            return;
        }
        long now = player.level().getGameTime();
        if (now < BOSO_READY.getOrDefault(player.getUUID(), 0L)) {
            return;
        }
        BOSO_READY.put(player.getUUID(), now + SkillTree.BOSO_COOLDOWN);
        event.setCanceled(true);
        player.setHealth(SkillTree.BOSO_HEALTH);
        player.addEffect(new MobEffectInstance(MobEffects.STRENGTH, SkillTree.BOSO_TICKS, 0));
        player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, SkillTree.BOSO_TICKS, 1));
        ServerLevel level = player.level();
        level.playSound(null, player.blockPosition(), SoundEvents.RAVAGER_ROAR, player.getSoundSource(), 1f, 0.6f);
        level.sendParticles(ParticleTypes.LARGE_SMOKE, player.getX(), player.getY() + 1.0, player.getZ(), 30, 0.4, 0.6, 0.4, 0.02);
        player.sendOverlayMessage(Component.translatable("skill.bleachmod.msg.boso"));
    }

    /** Devour: a masked player's Hollow kill heals. */
    private static void onKill(LivingDeathEvent event) {
        if (event.isCanceled() || !(event.getSource().getEntity() instanceof ServerPlayer player)) {
            return;
        }
        if (!Progression.get(player).masked() || !event.getEntity().getType().builtInRegistryHolder().is(ModKeys.HOLLOWS)) {
            return;
        }
        float heal = Skills.bonus(player, SkillStat.DEVOUR);
        if (heal > 0) {
            player.heal(heal);
        }
    }

    /** True if the player stood still at the last one-second check (Kaidō). */
    static boolean still(Player player) {
        return STILL.getOrDefault(player.getUUID(), false);
    }

    private SkillEffects() {
    }
}
