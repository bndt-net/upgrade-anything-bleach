package com.bleachmod.combat;

import java.util.HashSet;
import java.util.Set;

import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.throwableitemprojectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * The one projectile entity of the mod: Getsuga Tensho, Cero, acid spit, leech bombs. Spawn it through {@link Projectiles}.
 * Ceros carve a crater where they burst ({@link WorldDamage}); some techniques mark the ground they fly over and what
 * they strike ({@link TerrainMarks}). Hollows' projectiles do not hurt other Hollows.
 */
public class BleachProjectile extends ThrowableItemProjectile {
    /** Upward part of a knockback push, so targets leave the ground. */
    private static final double KNOCKBACK_LIFT = 0.25;
    /**
     * This shot's size, synced to clients: 1 = the kind's normal look and numbers. Scales the drawn shot
     * ({@code CombatClient}), its trail ({@code VfxTrails}), its reach while flying, and the kind's own burst radius and
     * crater (an explicit {@link #setBlast} or {@link #setCrater} is used as given). The Hollow player's Cero grows with
     * the stage through it.
     */
    private static final EntityDataAccessor<Float> DATA_SIZE = SynchedEntityData.defineId(BleachProjectile.class, EntityDataSerializers.FLOAT);
    /**
     * This shot's tint, synced to clients: 0xRRGGBB, or -1 (or 0) for the kind's own colour. A mob's Cero is the player's
     * Cero in the mob's colour ({@link Projectiles#shootCero}): the drawn orb, the trail, the impact and the crater dust
     * all take it.
     */
    private static final EntityDataAccessor<Integer> DATA_TINT = SynchedEntityData.defineId(BleachProjectile.class, EntityDataSerializers.INT);
    private static final float MIN_SIZE = 0.25f;
    private static final float MAX_SIZE = 4f;
    private float damage;
    private float dealt;
    /** Burst radius for this shot; negative = the kind's own. */
    private double blast = -1;
    private final Set<Integer> struck = new HashSet<>();
    /** Pierces even if its kind does not (Vollständig arrows, Completed Fullbring's blade wave). */
    private boolean piercing;
    /** Horizontal push given to each living thing it damages (Bringer Blast); 0 = none. */
    private double knockback;
    /** Crater radius for this shot; negative = the kind's own (Cero only, see {@link WorldDamage#ceroRadius}). */
    private float crater = -1;
    /** Ticks this shot flies before it bursts; negative = the kind's own (the Hollow player's Bala, 24 blocks). */
    private int lifetime = -1;
    /** Terrain trail ({@link TerrainMarks#trail}): where the shot started, where it was last tick, changes planned so far. */
    private Vec3 trailStart;
    private Vec3 trailLast;
    private int trailUsed;

    public BleachProjectile(EntityType<? extends BleachProjectile> type, Level level) {
        super(type, level);
    }

    BleachProjectile(LivingEntity owner, ProjectileKind kind, float damage) {
        this(owner, new ItemStack(kind.displayItem()), damage);
    }

    /** A projectile carrying a real stack (a Ginto with its spell, a Seele Schneider, a pulled block). */
    BleachProjectile(LivingEntity owner, ItemStack carried, float damage) {
        super(CombatEntities.PROJECTILE.get(), owner, owner.level(), carried);
        this.damage = forged(owner, damage);
    }

    /** A projectile that starts at {@code from} instead of the owner's eyes (Soul Pull). */
    BleachProjectile(LivingEntity owner, Vec3 from, ItemStack carried, float damage) {
        super(CombatEntities.PROJECTILE.get(), from.x, from.y, from.z, owner.level(), carried);
        setOwner(owner);
        this.damage = forged(owner, damage);
    }

    /**
     * A player's shot takes the technique bonus of the forged sword in hand (Temper, Cross tsuba) when it is fired, as
     * {@link Techniques#hurt} gives it to every other technique. 1 for any other item and for mobs.
     */
    private static float forged(LivingEntity owner, float damage) {
        return owner instanceof Player player ? damage * com.bleachmod.forge.ForgeHooks.techniqueMultiplier(player.getMainHandItem()) : damage;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder entityData) {
        super.defineSynchedData(entityData);
        entityData.define(DATA_SIZE, 1f);
        entityData.define(DATA_TINT, -1);
    }

    /** This shot's size (1 = normal); readable on the client. */
    public float size() {
        return getEntityData().get(DATA_SIZE);
    }

    /** Sets this shot's size (clamped to 0.25..4). Set it before the shot is spawned ({@link Projectiles}). */
    public void setSize(float size) {
        getEntityData().set(DATA_SIZE, Math.clamp(size, MIN_SIZE, MAX_SIZE));
    }

    /** This shot's tint (0xRRGGBB), or -1 for the kind's own colour; readable on the client. */
    public int tint() {
        int t = getEntityData().get(DATA_TINT);
        return t == 0 ? -1 : t;
    }

    /** Tints this shot (0xRRGGBB; -1 or 0 = the kind's own colour). Set it before the shot is spawned ({@link Projectiles}). */
    public void setTint(int rgb) {
        getEntityData().set(DATA_TINT, rgb == 0 || rgb == -1 ? -1 : rgb & 0xFFFFFF);
    }

    /**
     * A tinted Cero hides the kind's red sprite: its ball is drawn by the client trail (CERO_TRAIL / GRAN_REY_CERO_TRAIL in
     * the tint), so a mob's Cero is the player's orb in another colour, not a red sprite inside a coloured glow. Only while
     * that trail is actually attached ({@link #trailShown}, set by the client's VFX lane): a shot beyond the trail's cull
     * distance, or past its cap, keeps its sprite so it is never invisible.
     */
    @Override
    public boolean shouldRender(double camX, double camY, double camZ) {
        return (tint() == -1 || !Projectiles.isCero(kind()) || !trailShown) && super.shouldRender(camX, camY, camZ);
    }

    /** Client only: a VFX trail is drawing this shot this tick (client/vfx/VfxTrails sets and clears it). Never saved or synced. */
    public transient boolean trailShown;

    /** The colour its effects are drawn in: the tint if set, else the kind's. */
    private int vfxColor(ProjectileKind kind) {
        int t = tint();
        return t != -1 ? t : kind.vfxColor();
    }

    public void setPiercing(boolean piercing) {
        this.piercing = piercing;
    }

    /** A basic attack (the Quincy's drawn Heilig Pfeil or thrown Seele Schneider): not grown by technique power. Not saved. */
    private boolean basic;

    public void setBasic(boolean basic) {
        this.basic = basic;
    }

    public boolean basic() {
        return basic;
    }

    public void setKnockback(double knockback) {
        this.knockback = knockback;
    }

    private boolean pierces() {
        return piercing || kind().pierce;
    }

    /** Overrides the kind's burst radius for this shot (Nake in Bankai, Hikotsu Taiho). */
    public void setBlast(double radius) {
        this.blast = radius;
    }

    /** Overrides the crater this shot carves (Cero Metralleta's pock-marks); 0 = none. */
    public void setCrater(float radius) {
        this.crater = radius;
    }

    /** Overrides how many ticks this shot flies before it bursts (a shorter range than the kind's). */
    public void setLifetime(int ticks) {
        this.lifetime = ticks;
    }

    private double blastRadius() {
        return blast >= 0 ? blast : kind().blast * size();
    }

    public ProjectileKind kind() {
        return ProjectileKind.byItem(getItem().getItem());
    }

    @Override
    protected Item getDefaultItem() {
        return CombatItems.GETSUGA_TENSHO.get();
    }

    @Override
    protected double getDefaultGravity() {
        return kind().gravity;
    }

    @Override
    protected float getAirDrag() {
        return kind().gravity == 0 ? 1f : super.getAirDrag();
    }

    @Override
    public void tick() {
        super.tick();
        if (!(level() instanceof ServerLevel server) || isRemoved()) {
            return;
        }
        if (level().getBlockState(blockPosition()).is(CombatHooks.SEKKISEKI)) {
            // Through the gaps of Sekkiseki bars: stopped all the same.
            fizzle(server);
            return;
        }
        ProjectileKind kind = kind();
        if (Projectiles.isCero(kind) && GintoSpell.absorbCero(server, position())) {
            // A Wolke cushion eats one Cero (Design/Expansion.md section 14).
            discard();
            return;
        }
        if (!kind.clientTrail()) {
            particles(server, kind.trail, 3, 0.15, 0.0);
        }
        if (TerrainMarks.hasTrail(kind)) {
            markTrail(server, kind);
        }
        if (kind.sweep > 0) {
            for (Entity entity : server.getEntities(this, getBoundingBox().inflate(kind.sweep * size()), this::canHitEntity)) {
                strike(server, entity);
                if (isRemoved()) {
                    return;
                }
            }
        }
        if (tickCount > (lifetime >= 0 ? lifetime : kind.lifetime)) {
            burst(server);
            discard();
        }
    }

    /** The ground this tick's flight passed over takes the technique's mark (gouge, scorch, frost). */
    private void markTrail(ServerLevel server, ProjectileKind kind) {
        Vec3 now = position();
        if (trailStart == null) {
            trailStart = now;
            trailLast = now;
            return;
        }
        trailUsed += TerrainMarks.trail(server, getOwner(), kind, trailLast, now, now.distanceTo(trailStart), trailUsed);
        trailLast = now;
    }

    @Override
    protected boolean canHitEntity(Entity entity) {
        if (!(entity instanceof LivingEntity) || struck.contains(entity.getId()) || !super.canHitEntity(entity)) {
            return false;
        }
        Entity owner = getOwner();
        if (owner == null) {
            return true;
        }
        if (entity == owner || entity.isAlliedTo(owner)) {
            return false;
        }
        if (entity instanceof OwnableEntity pet && pet.getOwner() == owner) {
            return false;
        }
        // A player's shot and its splash pass friends of players (pets, summons, the pack's allies and residents).
        if (owner instanceof Player && SpiritPressure.friendly.test((LivingEntity) entity)) {
            return false;
        }
        if (ModKeys.tierOf(owner) > 0 && ModKeys.tierOf(entity) > 0) {
            return false;
        }
        // A Hollow's shot passes through a player who cannot sense it, and such a player's shot through a Hollow.
        return SpiritPressure.contact.test(owner, entity);
    }

    /** The shot of a Hollow (or Plus soul) is not even sent to a player who cannot perceive its owner. */
    @Override
    public boolean broadcastToPlayer(ServerPlayer player) {
        return seenBy(player);
    }

    /** True if this player perceives the shot: no owner or a player owner always; else whoever perceives the owner. */
    private boolean seenBy(ServerPlayer player) {
        Entity owner = getOwner();
        return owner == null || owner instanceof Player || SpiritPressure.perceives.test(player, owner);
    }

    /** Server particles of this shot, sent only to players who perceive it ({@link #seenBy}). */
    private void particles(ServerLevel server, ParticleOptions particle, int count, double spread, double speed) {
        for (ServerPlayer player : server.players()) {
            if (seenBy(player)) {
                server.sendParticles(player, particle, false, false, getX(), getY(), getZ(), count, spread, spread, spread, speed);
            }
        }
    }

    /** A sound of this shot at its position, sent only to players in range who perceive it ({@link #seenBy}). */
    private void sound(ServerLevel server, Holder<SoundEvent> sound, float volume, float pitch) {
        double range = sound.value().getRange(volume);
        ClientboundSoundPacket packet = new ClientboundSoundPacket(sound, SoundSource.PLAYERS, getX(), getY(), getZ(), volume, pitch, server.getRandom().nextLong());
        for (ServerPlayer player : server.players()) {
            if (player.distanceToSqr(getX(), getY(), getZ()) < range * range && seenBy(player)) {
                player.connection.send(packet);
            }
        }
    }

    @Override
    protected void onHitEntity(EntityHitResult hitResult) {
        if (level() instanceof ServerLevel server && !isRemoved()) {
            strike(server, hitResult.getEntity());
        }
    }

    @Override
    protected void onHitBlock(BlockHitResult hitResult) {
        super.onHitBlock(hitResult);
        if (level() instanceof ServerLevel server && !isRemoved()) {
            if (level().getBlockState(hitResult.getBlockPos()).is(CombatHooks.SEKKISEKI)) {
                fizzle(server);
                return;
            }
            burst(server);
            discard();
        }
    }

    /**
     * Sekkiseki (stone, bricks, bars) drinks the shot: it stops without effect (Design/Expansion.md 9.1). A real Seele
     * Schneider still falls to the ground.
     */
    private void fizzle(ServerLevel server) {
        particles(server, ParticleTypes.WHITE_ASH, 12, 0.2, 0.01);
        sound(server, BuiltInRegistries.SOUND_EVENT.wrapAsHolder(SoundEvents.FIRE_EXTINGUISH), 0.4f, 1.6f);
        if (kind().dropsItem()) {
            ItemEntity blade = new ItemEntity(server, getX(), getY(), getZ(), getItem().copyWithCount(1), 0, 0, 0);
            blade.setDefaultPickUpDelay();
            server.addFreshEntity(blade);
        }
        discard();
    }

    private DamageSource source() {
        Entity owner = getOwner();
        return owner instanceof LivingEntity living ? damageSources().mobProjectile(this, living) : damageSources().thrown(this, owner);
    }

    private void strike(ServerLevel server, Entity entity) {
        if (!struck.add(entity.getId())) {
            return;
        }
        hurt(server, entity, damage);
        if (!pierces()) {
            burst(server);
            discard();
        }
    }

    private void hurt(ServerLevel server, Entity entity, float amount) {
        ProjectileKind kind = kind();
        // A player's shot follows the multi-hit rule (Balance.md): every arrow of a volley and every shot fired between
        // sword blows lands in full. A mob's shot keeps the vanilla hurt cooldown.
        boolean landed = getOwner() instanceof Player && entity instanceof LivingEntity target
                ? Techniques.hurtFull(server, target, source(), amount)
                : entity.hurtServer(server, source(), amount);
        if (landed) {
            dealt += amount;
            if (kind.effect != null && entity instanceof LivingEntity living) {
                living.addEffect(new MobEffectInstance(kind.effect, kind.effectTicks), this);
            }
            if (kind.onHit != null && entity instanceof LivingEntity living && living.isAlive()) {
                kind.onHit.accept(living);
            }
            if (knockback > 0 && entity instanceof LivingEntity living && living.isAlive()) {
                Vec3 push = getDeltaMovement().multiply(1, 0, 1);
                if (push.lengthSqr() > 1.0E-6) {
                    Techniques.push(living, living.getDeltaMovement().add(push.normalize().scale(knockback)).add(0, KNOCKBACK_LIFT, 0));
                }
            }
            if (getOwner() instanceof ServerPlayer shooter && entity instanceof LivingEntity living) {
                PathEvents.onProjectileHit(shooter, kind, living);
            }
        }
    }

    /** Splash damage around the projectile, then the leech heal. Called once, right before the projectile goes. */
    private void burst(ServerLevel server) {
        ProjectileKind kind = kind();
        double radius = blastRadius();
        VfxKind impact = kind.impactVfx();
        // The drawn size of a Cero's impact: its blast's, or the shot's own drawn size if that is larger (a giant
        // Gillian's Cero keeps a small damage blast but still lands big). For the player's Cero the two are equal.
        float blastScale = kind.vfxScale(Math.max(radius, 0));
        float drawnScale = impact == VfxKind.CERO_IMPACT ? Math.max(blastScale, size()) : blastScale;
        if (impact != null) {
            Vfx.play(server, position(), impact, getDeltaMovement(), drawnScale, vfxColor(kind), this::seenBy);
        }
        if (radius > 0) {
            if (impact == null) {
                particles(server, kind.trail, 40, radius / 2, 0.05);
            }
            if (kind.loud && impact == null) { // an impact effect brings its own boom and sound
                particles(server, ParticleTypes.EXPLOSION, (int) Math.ceil(radius), radius / 3, 0.0);
                sound(server, SoundEvents.GENERIC_EXPLODE, (float) Math.min(4, radius / 2), 1.1f);
            }
            for (Entity entity : server.getEntities(this, getBoundingBox().inflate(radius), this::canHitEntity)) {
                struck.add(entity.getId());
                hurt(server, entity, damage * kind.blastFraction);
            }
        } else if (impact == null) {
            particles(server, kind.trail, 12, 0.3, 0.02);
        }
        // Marks are centred half a block into what it struck, so a wall or the ground takes the bite.
        Vec3 motion = getDeltaMovement();
        Vec3 centre = motion.lengthSqr() > 1.0E-6 ? position().add(motion.normalize().scale(0.5)) : position();
        // Config (craterSize) and caps (CRATER_MAX_RADIUS, block limits) are applied by WorldDamage.crater after this.
        float craterRadius = crater >= 0 ? crater : WorldDamage.ceroRadius(kind, getOwner()) * size();
        if (craterRadius > 0 && WorldDamage.crater(server, getOwner(), centre, craterRadius) > 0) {
            // One effect for the whole crater, never per block, and only when the ground actually broke.
            // drawn as large as the impact over the blast (1 for every shot whose impact follows its blast)
            float dust = craterRadius / 2 * (blastScale > 0.01f ? drawnScale / blastScale : 1f);
            Vfx.play(server, centre, VfxKind.TERRAIN_DEBRIS, Vec3.ZERO, dust, vfxColor(kind), this::seenBy);
            Vfx.play(server, centre, VfxKind.TERRAIN_DUST, Vec3.ZERO, dust, vfxColor(kind), this::seenBy);
        }
        TerrainMarks.impact(server, getOwner(), kind, centre, motion, radius);
        if (kind.dropsItem()) {
            // The blade or spear is real: it falls where the shot ends, ready to be picked up.
            ItemEntity blade = new ItemEntity(server, getX(), getY(), getZ(), getItem().copyWithCount(1), 0, 0, 0);
            blade.setDefaultPickUpDelay();
            server.addFreshEntity(blade);
        } else if (kind == ProjectileKind.GINTO) {
            GintoSpell spell = GintoSpell.of(getItem());
            if (spell != null) {
                spell.cast(server, position(), getOwner() instanceof ServerPlayer thrower ? thrower : null);
            }
        }
        if (kind == ProjectileKind.LEECH_BOMB && dealt > 0 && getOwner() instanceof LivingEntity owner && owner.isAlive()) {
            owner.heal(dealt * ProjectileKind.LEECH_HEAL_FRACTION);
        }
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putFloat("Damage", damage);
        output.putDouble("Blast", blast);
        output.putBoolean("Piercing", piercing);
        output.putDouble("Knockback", knockback);
        output.putFloat("Crater", crater);
        output.putInt("Lifetime", lifetime);
        output.putFloat("Size", size());
        output.putInt("Tint", tint());
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        damage = input.getFloatOr("Damage", 0f);
        blast = input.getDoubleOr("Blast", -1);
        piercing = input.getBooleanOr("Piercing", false);
        knockback = input.getDoubleOr("Knockback", 0);
        crater = input.getFloatOr("Crater", -1f);
        lifetime = input.getIntOr("Lifetime", -1);
        setSize(input.getFloatOr("Size", 1f));
        setTint(input.getIntOr("Tint", -1));
    }
}
