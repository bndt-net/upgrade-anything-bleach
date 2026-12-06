package com.bleachmod.combat;

import java.util.Set;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/**
 * The soul a Hollow player's kill leaves behind (owner request 2026-12-05, Design/Paths.md "Devouring"): a small drifting
 * wisp of soul-fire particles where the victim died. It is the Hollow's devour meal, no longer instant: a Hollow player
 * who walks into it eats it for the meal's Reiatsu, health and Devoured points (PathStats.DEVOUR_*, by the Hollow's class
 * or the creature's max health), a little food, spirit XP, and the "devour" quest count. Only the killer may eat it for
 * the first {@link #KILLER_ONLY_TICKS}; it fades after {@link #LIFETIME_TICKS}. Server decides everything; nothing is
 * saved (a soul does not outlive a reload).
 */
public class HollowSoul extends Entity {
    // ------------------------------------------------------------------ the one table of the soul (Design/Paths.md)

    /** How long the soul stays (45 s). */
    public static final int LIFETIME_TICKS = 45 * 20;
    /** Only the killer may eat it this long (5 s). */
    public static final int KILLER_ONLY_TICKS = 5 * 20;
    /**
     * Max health brackets (from, inclusive) for a creature that is not a Hollow: TIER1 to BOSS are meal tiers 1 to 4 and
     * the PackKillXp ladder of spirit XP; under TIER1 a small meal, under SMALL a tiny one.
     */
    public static final double SMALL_HEALTH = 10, TIER1_HEALTH = 40, TIER2_HEALTH = 120, TIER3_HEALTH = 300, BOSS_HEALTH = 800;
    public static final int XP_TINY = 3, XP_SMALL = 10;
    /** A tier 4 soul: this share of a Vasto Lorde's XP (1500). */
    public static final float BOSS_SHARE = 0.5f;
    /** The soul pays this share of the bracket: on top of the normal kill XP, a Hollow gets about 1.75 x from kills. */
    public static final float XP_SHARE = 0.75f;
    /** A small meal (under TIER1): this share of a tier 1 meal's Reiatsu and health, and no Devoured points. */
    public static final float SMALL_MEAL_SHARE = 0.5f;
    /** Hunger and saturation every meal gives (the Devourer node multiplies only health and Reiatsu). */
    public static final int FOOD = 2;
    public static final float SATURATION = 0.4f;
    /** How close (blocks) a Hollow must come to eat it. */
    public static final double EAT_REACH = 0.8;
    /** Victims with one of these tags leave no soul: Domain mobs and guardians, Proving Pit fighters, /test exhibits. */
    public static final Set<String> NO_SOUL_TAGS = Set.of("upgradearsenal.domain_mob", "upgradearsenal.domain_guardian",
            "bleachmod.pit", "bleachmod.gallery");

    private @Nullable UUID killer;
    private int xp;
    private float reiatsu;
    private float health;
    private int points;
    private int age;

    public HollowSoul(EntityType<? extends HollowSoul> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        setNoGravity(true);
    }

    /** Meal tier 1..4 of a victim: a Hollow's own class, otherwise by max health; 0 for a small meal. */
    public static int mealTier(int hollowTier, double maxHealth) {
        if (hollowTier > 0) {
            return Math.min(hollowTier, 4);
        }
        return maxHealth >= BOSS_HEALTH ? 4 : maxHealth >= TIER3_HEALTH ? 3 : maxHealth >= TIER2_HEALTH ? 2 : maxHealth >= TIER1_HEALTH ? 1 : 0;
    }

    /** Spirit XP a soul pays: a Hollow by its class, anything else by max health. */
    public static int xpFor(int hollowTier, double maxHealth) {
        int t = mealTier(hollowTier, maxHealth);
        int full = t == 4 ? Math.round(Progression.xpForTier(4) * BOSS_SHARE)
                : t > 0 ? Progression.xpForTier(t)
                : maxHealth >= SMALL_HEALTH ? XP_SMALL : XP_TINY;
        return Math.max(1, Math.round(full * XP_SHARE));
    }

    /** The killer of {@code victim}, if a Hollow player killed it in a way that leaves a soul; else null. */
    static @Nullable ServerPlayer soulKiller(LivingEntity victim, DamageSource source) {
        if (victim.level().isClientSide() || victim instanceof ArmorStand || !(source.getEntity() instanceof ServerPlayer killer)
                || killer == victim || !Progression.get(killer).isHollow()) {
            return null;
        }
        for (String tag : victim.entityTags()) {
            if (NO_SOUL_TAGS.contains(tag)) {
                return null;
            }
        }
        return killer;
    }

    /** LivingDeathEvent, lowest priority: a Hollow player's kill leaves its soul. */
    static void onDeath(LivingDeathEvent event) {
        if (event.isCanceled()) {
            return;
        }
        LivingEntity victim = event.getEntity();
        ServerPlayer killer = soulKiller(victim, event.getSource());
        if (killer != null) {
            int hollowTier = ModKeys.tierOf(victim);
            spawn((ServerLevel) victim.level(), victim.position().add(0, victim.getBbHeight() * 0.5, 0), killer.getUUID(),
                    xpFor(hollowTier, victim.getMaxHealth()), mealTier(hollowTier, victim.getMaxHealth()));
        }
    }

    /** A soul of meal tier {@code tier} (0 = a small meal) paying {@code xp}. */
    public static @Nullable HollowSoul spawn(ServerLevel level, Vec3 at, UUID killer, int xp, int tier) {
        HollowSoul soul = new HollowSoul(CombatEntities.HOLLOW_SOUL.get(), level);
        soul.setPos(at);
        soul.killer = killer;
        soul.xp = xp;
        if (tier <= 0) {
            soul.reiatsu = PathStats.DEVOUR_REIATSU[1] * SMALL_MEAL_SHARE;
            soul.health = PathStats.DEVOUR_HEALTH[1] * SMALL_MEAL_SHARE;
            soul.points = 0;
        } else {
            int t = Math.min(tier, PathStats.DEVOUR_POINTS.length - 1);
            soul.reiatsu = PathStats.DEVOUR_REIATSU[t];
            soul.health = PathStats.DEVOUR_HEALTH[t];
            soul.points = PathStats.DEVOUR_POINTS[t];
        }
        return level.addFreshEntity(soul) ? soul : null;
    }

    /** Tests only: how long the soul has lain. */
    void setAge(int ticks) {
        this.age = ticks;
    }

    public int xp() {
        return xp;
    }

    public int points() {
        return points;
    }

    /** Whether {@code player} may eat it now: a living Hollow player, the killer alone for the first seconds. */
    public boolean canEat(Player player) {
        return isAlive() && player.isAlive() && !player.isSpectator() && Progression.get(player).isHollow()
                && (age >= KILLER_ONLY_TICKS || player.getUUID().equals(killer));
    }

    /** Eats the soul for {@code player} if allowed. Returns true if it was eaten. Server only. */
    public boolean eat(ServerPlayer player) {
        if (!canEat(player)) {
            return false;
        }
        discard();
        Hollow.feed(player, position(), reiatsu, health, points); // the devour meal: Reiatsu, health, points, "devour" quest
        player.getFoodData().eat(FOOD, SATURATION);
        Progression.awardXp(player, xp);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.hollow.soul_eaten", points,
                CombatAttachments.devoured(player), xp));
        return true;
    }

    @Override
    public void tick() {
        super.tick();
        if (!(level() instanceof ServerLevel level)) {
            return;
        }
        age++;
        if (age > LIFETIME_TICKS) {
            level.sendParticles(ParticleTypes.SOUL, getX(), getY(), getZ(), 4, 0.15, 0.15, 0.15, 0.03);
            discard();
            return;
        }
        if (age % 3 == 0) {
            level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, getX(), getY(), getZ(), 2, 0.08, 0.12, 0.08, 0.005);
        }
        if (age % 10 == 0) {
            level.sendParticles(ParticleTypes.SOUL, getX(), getY() + 0.1, getZ(), 1, 0.1, 0.1, 0.1, 0.01);
        }
        for (Player p : level.getEntitiesOfClass(Player.class, getBoundingBox().inflate(EAT_REACH))) {
            if (p instanceof ServerPlayer sp && eat(sp)) {
                return;
            }
        }
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
        return false;
    }

    @Override
    protected void defineSynchedData(net.minecraft.network.syncher.SynchedEntityData.Builder entityData) {
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
    }
}
