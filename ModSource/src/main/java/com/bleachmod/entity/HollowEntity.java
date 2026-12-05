package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.FlyingMoveControl;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomFlyingGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.FlyingPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.npc.villager.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Every Hollow. Behaviour is switched by its {@link HollowKind} (looked up from the entity type id), so one class
 * serves all twenty; Vasto Lordes add a boss bar in {@link VastoLordeEntity}.
 *
 * <p>Animation: the server sets one synced action byte ({@link Anim}); the client's GeckoLib controller picks the
 * animation from it and from movement, falling back through {@link Anim#resolve} when a name is missing.
 */
public class HollowEntity extends Monster implements BleachAnimatable {
    public static final byte ANIM_NONE = Anim.NONE, ANIM_STRIKE = Anim.A_STRIKE, ANIM_CAST = Anim.A_CAST, ANIM_SPECIAL = Anim.A_SPECIAL,
            ANIM_HURT = Anim.A_HURT, ANIM_ROAR = Anim.A_ROAR;
    /** Ticks a roar holds the Hollow still; ticks before it may roar at a new target again; hurt flinch length. */
    static final int ROAR_TICKS = 30, ROAR_COOLDOWN = 600, HURT_TICKS = 6;

    private static final EntityDataAccessor<Byte> ANIM = SynchedEntityData.defineId(HollowEntity.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(HollowEntity.class, EntityDataSerializers.STRING);
    /** UUID of the player whose needless killing raised this Hollow ({@link Grudges}), or "". Synced for the client's faint view. */
    private static final EntityDataAccessor<String> GRUDGE = SynchedEntityData.defineId(HollowEntity.class, EntityDataSerializers.STRING);

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    /** Resolved lazily: Mob's constructor calls registerGoals and createNavigation before our fields exist. */
    private HollowKind kind;

    // server-side combat state, driven by HollowCombatGoal and HollowMoves
    int animTicks;
    int meleeCooldown;
    int shotCooldown = 40;
    /** Cooldown of the unique attack (a boss's first signature) and of a boss's second signature. */
    int specialCooldown = HollowKind.FIRST_SIGNATURE_DELAY;
    int special2Cooldown = HollowKind.FIRST_SIGNATURE2_DELAY;
    /** The boss signature used last (never the same twice in a row while the other is ready). */
    HollowKind.Move lastSignature;
    int summonCooldown = HollowKind.SUMMON_INTERVAL / 2;
    /** The attack in progress (wind-up, hit, follow-through), or null: one at a time, see {@link Pending}. */
    Pending move;
    /** What outlasts a hit: acid pools, bleeding cuts ({@link HollowMoves#tickLingers}). */
    final List<HollowMoves.Linger> lingers = new ArrayList<>();
    /** Summoned by a Hooleer: no drops, no rewards. */
    boolean summoned;
    /** Roar bookkeeping: had a target last tick, cooldown, boss half-health roar done. */
    private boolean hadTarget;
    private int roarCooldown;
    boolean halfRoared;
    /** Died to a Zanpakuto: the VFX lane's purify effect replaces the vanilla death particles. */
    private boolean purified;
    /** Frozen by the /test showcase. */
    private boolean showcaseMode;
    /** Fights in a Proving Pit run: no loot, no Kan (the pit pays at the gong). */
    private boolean pit;

    /**
     * A move in progress (Design/MobAttacks.md section 1). Started by {@link HollowMoves#start}, ticked by
     * {@link HollowCombatGoal} through {@link HollowMoves#tickMove}: the Hollow neither walks (unless the move carries it)
     * nor starts another attack until it ends, and it is dropped without its hit if the Hollow dies, loses its target,
     * roars or becomes a /test exhibit.
     */
    static final class Pending {
        final HollowKind.Move move;
        final LivingEntity target;
        /** Where the move was aimed when it started: the target's feet then, and the flat direction to them. */
        final Vec3 aimPos;
        Vec3 aimDir;
        /** Tick of the hit and of the end, counted from the start. */
        final int hit, end;
        int age;
        /** Per-move state: phase, a tick mark, a counter, a point and a direction (blade, wave, hold), distance gone. */
        int step, mark, count;
        Vec3 point, dir;
        double travelled;
        /** Damage the Hollow took while it holds (Sung-Sun lets go when hit hard). */
        float taken;
        /** Entities this move already struck (a run, a wave and a blade hit each once). */
        final java.util.Set<Integer> struck = new java.util.HashSet<>();

        Pending(HollowKind.Move move, LivingEntity target, Vec3 aimPos, Vec3 aimDir, int hit, int end) {
            this.move = move;
            this.target = target;
            this.aimPos = aimPos;
            this.aimDir = aimDir;
            this.hit = hit;
            this.end = end;
        }
    }

    /** True while an attack is in progress. */
    boolean busy() {
        return this.move != null;
    }

    public HollowEntity(EntityType<? extends HollowEntity> type, Level level) {
        super(type, level);
        HollowKind k = kind();
        this.xpReward = k.orbXp();
        addTag(SpiritSense.SCALING_EXEMPT_TAG);
        if (k.flies()) {
            this.moveControl = new FlyingMoveControl<>(this, 20, true);
            this.setNoGravity(true);
        }
    }

    /** Frozen by the /test showcase: never an encounter, never a first kill. */
    public boolean isShowcase() {
        return this.showcaseMode;
    }

    /** Marks this Hollow as part of a Proving Pit run (no loot, no Kan). */
    public void markPit() {
        this.pit = true;
        addTag(ProvingPit.PIT_TAG);
    }

    public boolean isPit() {
        return this.pit;
    }

    /** Called by a Hooleer: no drops, no rewards, no encounter. */
    public boolean isSummoned() {
        return this.summoned;
    }

    public HollowKind kind() {
        if (this.kind == null) {
            this.kind = HollowKind.byId(BuiltInRegistries.ENTITY_TYPE.getKey(getType()).getPath());
            if (this.kind == null) this.kind = HollowKind.FISHBONE_D;
        }
        return this.kind;
    }

    public static AttributeSupplier.Builder attributes(HollowKind k) {
        AttributeSupplier.Builder b = Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, k.health)
                .add(Attributes.ATTACK_DAMAGE, k.attack)
                .add(Attributes.ARMOR, k.armour)
                .add(Attributes.MOVEMENT_SPEED, k.speed)
                .add(Attributes.KNOCKBACK_RESISTANCE, k.knockbackResistance())
                .add(Attributes.STEP_HEIGHT, k.stepHeight())
                .add(Attributes.FOLLOW_RANGE, k.tier >= 2 ? 48.0 : 32.0);
        if (k.flies()) b.add(Attributes.FLYING_SPEED, k.speed * 1.6);
        return b;
    }

    // ------------------------------------------------------------------ synced animation state

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ANIM, ANIM_NONE);
        builder.define(SHOWCASE, "");
        builder.define(GRUDGE, "");
    }

    /** Marks this Hollow as risen from the given player's grudge: it always notices them, and they can always hurt it. */
    public void setGrudgeMaker(java.util.UUID maker) {
        this.entityData.set(GRUDGE, maker == null ? "" : maker.toString());
    }

    /** True if this Hollow rose from this player's grudge. Works on both sides. */
    public boolean isGrudgeOf(Player player) {
        String maker = this.entityData.get(GRUDGE);
        return !maker.isEmpty() && maker.equals(player.getUUID().toString());
    }

    public byte anim() {
        return this.entityData.get(ANIM);
    }

    /** Plays an action animation ({@link Anim} A_ constants) for the given ticks (server side). */
    public void playAnim(byte anim, int ticks) {
        this.entityData.set(ANIM, anim);
        this.animTicks = ticks;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<HollowEntity>("main", 4, this::animate));
    }

    private PlayState animate(AnimationTest<HollowEntity> test) {
        String key = modelKey();
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, key, show, true);
        if (isDeadOrDying()) return Anim.play(test, key, Anim.DIE, false);
        byte a = anim();
        if (a != ANIM_NONE) return Anim.play(test, key, Anim.nameOf(a), false);
        if (kind().flies() && !onGround()) return Anim.play(test, key, Anim.FLY, true);
        return Anim.play(test, key, test.isMoving() ? Anim.WALK : Anim.IDLE, true);
    }

    @Override
    public String modelKey() {
        return kind().id;
    }

    @Override
    public void showcase(String animation) {
        this.showcaseMode = true;
        setNoAi(true);
        setTarget(null);
        HollowMoves.cancel(this);
        this.lingers.clear();
        this.animTicks = 0;
        this.entityData.set(ANIM, ANIM_NONE);
        this.entityData.set(SHOWCASE, animation == null ? "" : animation);
        if (isAddedToLevel()) SpiritSense.refreshSight(level()); // an exhibit is shown to everyone, aware or not
    }

    @Override
    public List<String> showcaseAnimations() {
        HollowKind k = kind();
        List<String> list = new ArrayList<>(List.of(Anim.IDLE, Anim.WALK));
        if (k.flies()) list.add(Anim.FLY);
        list.add(Anim.STRIKE);
        if (k.shot != HollowKind.Shot.NONE) list.add(Anim.CAST);
        if (k.hasSignature()) list.add(Anim.SPECIAL);
        if (k.signature2() != null) list.add(Anim.SPECIAL2);
        list.add(Anim.HURT);
        if (k.tier >= 2) list.add(Anim.ROAR);
        list.add(Anim.DIE);
        return list;
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    // ------------------------------------------------------------------ AI

    @Override
    protected PathNavigation createNavigation(Level level) {
        if (kind().flies()) {
            FlyingPathNavigation nav = new FlyingPathNavigation(this, level);
            nav.setCanOpenDoors(false);
            nav.setCanFloat(true);
            return nav;
        }
        return super.createNavigation(level);
    }

    @Override
    protected void registerGoals() {
        HollowKind k = kind();
        if (!k.flies()) this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new HollowCombatGoal(this));
        this.goalSelector.addGoal(6, k.flies() ? new WaterAvoidingRandomFlyingGoal(this, 1.0) : new WaterAvoidingRandomStrollGoal(this, 0.8));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 16.0f));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));

        // Hollows never retaliate against each other (a stray Cero is forgiven).
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this, HollowEntity.class));
        // Spirit sense: only players who can notice Hollows are prey (a Bone Charm wearer only from half the range).
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true,
                (target, level) -> target instanceof Player p && SpiritSense.senses(this, p) && SpiritSense.withinNotice(this, p)
                        && !SpiritSense.crownSpares(this, p)));
        this.targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, AbstractVillager.class, false));
        if (k.has(HollowKind.Special.FEED)) {
            // The Evolving Gillian eats lesser Hollows when it is hurt.
            this.targetSelector.addGoal(4, new NearestAttackableTargetGoal<>(this, HollowEntity.class, true,
                    (target, level) -> isPrey(target)));
        }
        // Hollows devour wandering souls.
        this.targetSelector.addGoal(5, new NearestAttackableTargetGoal<>(this, PlusSoul.class, true));
    }

    /** True if the other entity is a Hollow this one may not hurt (everyone but the Evolving Gillian's prey). */
    public boolean spares(Entity other) {
        if (other instanceof HollowEntity) return !isPrey(other);
        // Arrancar and Espada are Hollows too (entity tag); a stray Cero is forgiven.
        return other.is(ModKeys.HOLLOWS);
    }

    /** Only the Evolving Gillian feeds: on lesser Hollows, while it is hurt or already hunting that one. */
    public boolean isPrey(Entity other) {
        if (!kind().has(HollowKind.Special.FEED) || !(other instanceof HollowEntity h) || h == this) return false;
        HollowKind k = h.kind();
        if (k.tier > 2 || k == HollowKind.EVOLVING_GILLIAN || k.colossal()) return false;
        return getTarget() == h || getHealth() < getMaxHealth() * HollowKind.FEED_HUNGER;
    }

    @Override
    public boolean canAttack(LivingEntity target) {
        if (spares(target)) return false;
        if (target instanceof Player p && !SpiritSense.senses(this, p)) return false;
        return super.canAttack(target);
    }

    // ------------------------------------------------------------------ spirit sense: unseen, unheard, untouchable

    /** Never sent to a player who cannot perceive it: nothing to draw, pick, outline or show in a HUD there. */
    @Override
    public boolean broadcastToPlayer(ServerPlayer player) {
        return SpiritSense.shownTo(player, this, this.showcaseMode);
    }

    /** Ambient, hurt, death, step and roar sounds reach only players who perceive it. */
    @Override
    public void playSound(SoundEvent sound, float volume, float pitch) {
        if (!SpiritSense.sound(this, sound, volume, pitch)) super.playSound(sound, volume, pitch);
    }

    /** It and a player who cannot sense it walk through each other. */
    @Override
    public void push(Entity other) {
        if (!SpiritSense.passesThrough(this, other)) super.push(other);
    }

    @Override
    protected void doPush(Entity other) {
        if (!SpiritSense.passesThrough(this, other)) super.doPush(other);
    }

    /** An unseen Hollow nearby does not keep an unaware player from sleeping. */
    @Override
    public boolean isPreventingPlayerRest(ServerLevel level, Player player) {
        return SpiritSense.senses(this, player);
    }

    @Override
    protected AABB getAttackBoundingBox(double horizontalExpansion) {
        return super.getAttackBoundingBox(horizontalExpansion + kind().reach);
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.meleeCooldown > 0) this.meleeCooldown--;
        if (this.shotCooldown > 0) this.shotCooldown--;
        if (this.specialCooldown > 0) this.specialCooldown--;
        if (this.special2Cooldown > 0) this.special2Cooldown--;
        if (this.summonCooldown > 0) this.summonCooldown--;
        if (this.roarCooldown > 0) this.roarCooldown--;
        if (this.animTicks > 0 && --this.animTicks == 0) this.entityData.set(ANIM, ANIM_NONE);
        HollowMoves.tickPassive(this, level);
        if (!this.lingers.isEmpty()) HollowMoves.tickLingers(this, level);
        // Spirit sense: a player who is no longer noticeable slips out of sight.
        if (getTarget() instanceof Player p && (!SpiritSense.senses(this, p) || SpiritSense.crownSpares(this, p))) setTarget(null);
        // Kenpachi's Bells and Grand Fisher's lure: noticed from farther than the follow range.
        if (getTarget() == null && this.tickCount % 20 == 0 && !this.showcaseMode) SpiritSense.noticeFar(this);
        // A mod soul nearby draws Hollows away from its owner (Design/Expansion.md section 18).
        if (this.tickCount % 20 == 5 && !this.showcaseMode) {
            ModSoulEntity decoy = ModSouls.decoy(this);
            if (decoy != null) setTarget(decoy);
        }
        LivingEntity target = getTarget();
        boolean hasTarget = target != null && target.isAlive();
        // Gillian class and above roar when they first see a target; bosses also at half health.
        if (hasTarget && !this.hadTarget && kind().tier >= 2 && this.roarCooldown <= 0 && !busy()
                && (anim() == ANIM_NONE || anim() == ANIM_HURT)) {
            roar(level, false);
        }
        if (kind().isBoss() && !this.halfRoared && getHealth() <= getMaxHealth() * 0.5f && isAlive()) {
            this.halfRoared = true;
            roar(level, true);
        }
        this.hadTarget = hasTarget;
    }

    /** misc.roar, a loud roar, and (Vasto Lordes) the boss roar shock ring. */
    void roar(ServerLevel level, boolean halfHealth) {
        this.roarCooldown = ROAR_COOLDOWN;
        HollowMoves.cancel(this);
        getNavigation().stop();
        playAnim(Anim.A_ROAR, ROAR_TICKS);
        CreatureSounds.playVoiced(this, CreatureSounds.roar(kind()));
        if (kind().isBoss()) {
            Vfx.play(level, position().add(0, getBbHeight() * 0.5, 0), VfxKind.BOSS_ROAR, Vec3.ZERO, getBbHeight() / 3f, bossColor(),
                    p -> SpiritSense.shownTo(p, this, this.showcaseMode));
        }
        // Gillian class and above: the roar slows the players who hear it (Takuan halves it, Goods lane).
        if (kind().tier >= 2 && !this.showcaseMode) {
            double r = HollowKind.ROAR_SLOW_RADIUS;
            for (Player p : level.getEntitiesOfClass(Player.class, getBoundingBox().inflate(r), p -> !p.isCreative() && !p.isSpectator()
                    && SpiritSense.senses(this, p))) {
                int ticks = Math.round(HollowKind.ROAR_SLOW_TICKS * com.bleachmod.goods.GoodsHooks.roarSlowMultiplier(p));
                if (ticks > 0) p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOWNESS,
                        ticks, HollowKind.ROAR_SLOW_AMPLIFIER), this);
            }
        }
    }

    /** Boss roar tint per Vasto Lorde (Design/VFX.md: in the boss's colour; their attacks use {@link HollowKind#color}). */
    int bossColor() {
        return switch (kind()) {
            case VASTO_HARRIBEL -> 0xE8C547;
            case VASTO_BARAGGAN -> 0x7A3FA0;
            case VASTO_ULQUIORRA -> 0x3CFF6A;
            case VASTO_WHITE -> 0xF0F0F0;
            default -> 0xE0162B;
        };
    }

    @Override
    public boolean doHurtTarget(ServerLevel level, Entity target) {
        boolean hit = super.doHurtTarget(level, target);
        if (hit && target instanceof LivingEntity living) HollowMoves.onMeleeHit(this, living, level);
        return hit;
    }

    // ------------------------------------------------------------------ damage, death, rewards

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (kind().has(HollowKind.Special.WEAK_TO_WATER) && isInWaterOrRain()) amount *= HollowKind.WATER_DAMAGE_FACTOR;
        float before = getHealth();
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && this.move != null) this.move.taken += Math.max(0f, before - getHealth());
        if (hurt && isAlive() && anim() == ANIM_NONE && !busy() && !this.showcaseMode) playAnim(ANIM_HURT, HURT_TICKS);
        return hurt;
    }

    @Override
    public boolean isSensitiveToWater() {
        return kind().has(HollowKind.Special.WEAK_TO_WATER);
    }

    @Override
    public boolean killedEntity(ServerLevel level, LivingEntity entity, DamageSource source) {
        if (entity instanceof HollowEntity && kind().has(HollowKind.Special.FEED)) {
            heal(getMaxHealth() * HollowKind.FEED_HEAL);
            SpiritSense.particles(this, ParticleTypes.HEART, getX(), getY() + getBbHeight() * 0.8, getZ(), 8, 1.0, 1.0, 1.0, 0.1);
            CreatureSounds.playVoiced(this, CreatureSounds.Cue.FEED);
        }
        return super.killedEntity(level, entity, source);
    }

    @Override
    public void die(DamageSource source) {
        boolean wasDead = this.dead;
        HollowMoves.cancel(this);
        this.lingers.clear();
        super.die(source);
        if (wasDead || !this.dead || !(level() instanceof ServerLevel level)) return;
        ItemStack weapon = source.getWeaponItem();
        if (weapon != null && weapon.is(ModKeys.ZANPAKUTO)) {
            this.purified = true;
            Vfx.play(level, position(), VfxKind.HOLLOW_PURIFY, Vec3.ZERO, getBbHeight() / 2f, Vfx.DEFAULT_COLOR,
                    p -> SpiritSense.shownTo(p, this, this.showcaseMode));
        }
        ServerPlayer player = source.getEntity() instanceof ServerPlayer p ? p
                : getLastHurtByPlayer() instanceof ServerPlayer p ? p : null;
        if (player != null && !this.summoned) reward(player);
        if (player != null && !this.summoned && !this.showcaseMode && !this.pit) dropKan(level, player);
        // First encounters: first-kill rewards for the killer and every first-timer who fought it (Encounters).
        if (!this.summoned && !this.showcaseMode) Encounters.onHollowDeath(this, player);
    }

    /** Kan by tier (Design/Expansion.md section 20), x3 on the killer's first kill of the kind, x {@link EntityHooks#kanMultiplier}. */
    private void dropKan(ServerLevel level, ServerPlayer player) {
        HollowKind k = kind();
        if (k.tier < 1 || k.tier >= KanStats.DROP_MIN.length) return;
        int amount = KanStats.DROP_MIN[k.tier] + this.random.nextInt(KanStats.DROP_MAX[k.tier] - KanStats.DROP_MIN[k.tier] + 1);
        if (!Bestiary.get(player).hasKilled(k)) amount *= KanStats.FIRST_KILL_MULTIPLIER;
        amount = (int) Math.round(amount * EntityHooks.kanMultiplier.applyAsDouble(player, this));
        if (amount > 0) Kan.drop(level, position().add(0, 0.5, 0), amount);
    }

    /** Spirit XP, quest progress and the Vasto Lorde flags for the player who slew this Hollow. */
    protected void reward(ServerPlayer player) {
        HollowKind k = kind();
        Progression.awardXp(player, (int) Math.round(Progression.xpForTier(k.tier) * k.xpScale()
                * EntityHooks.xpMultiplier.applyAsDouble(player, this)));
        Quests.trigger(player, QuestEvent.KILL_HOLLOW, k.id, 1);
        Quests.trigger(player, QuestEvent.KILL_TIER, Integer.toString(k.tier), 1);
        if (k.isBoss()) Progression.grantFlag(player, SoulData.FLAG_VASTO_SLAIN);
        if (k == HollowKind.VASTO_HORNED) Progression.grantFlag(player, SoulData.FLAG_INNER_HOLLOW);
    }

    @Override
    protected boolean shouldDropLoot(ServerLevel level) {
        return !this.summoned && !this.pit && super.shouldDropLoot(level);
    }

    @Override
    public boolean shouldDropExperience() {
        return !this.summoned && super.shouldDropExperience();
    }

    /** The body stays for the misc.die animation, then dissolves. */
    @Override
    protected void tickDeath() {
        this.deathTime++;
        if (level() instanceof ServerLevel level && !isRemoved()) {
            if (this.deathTime % 4 == 0 && !this.purified) {
                SpiritSense.particles(this, ParticleTypes.SOUL, getX(), getY() + getBbHeight() * 0.5, getZ(),
                        2 + (int) getBbWidth(), getBbWidth() * 0.4, getBbHeight() * 0.3, getBbWidth() * 0.4, 0.02);
            }
            if (this.deathTime >= kind().deathTicks()) {
                if (!this.purified) SpiritSense.particles(this, ParticleTypes.POOF, getX(), getY() + getBbHeight() * 0.4, getZ(),
                        20 + (int) (getBbWidth() * 8), getBbWidth() * 0.5, getBbHeight() * 0.3, getBbWidth() * 0.5, 0.05);
                remove(RemovalReason.KILLED);
            }
        }
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putBoolean("bleachmod_summoned", this.summoned);
        output.putBoolean("bleachmod_pit", this.pit);
        output.putBoolean("bleachmod_half_roared", this.halfRoared);
        output.putString("bleachmod_showcase", this.showcaseMode ? this.entityData.get(SHOWCASE) : "");
        output.putBoolean("bleachmod_showcase_mode", this.showcaseMode);
        output.putString("bleachmod_grudge", this.entityData.get(GRUDGE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.summoned = input.getBooleanOr("bleachmod_summoned", false);
        this.pit = input.getBooleanOr("bleachmod_pit", false);
        this.halfRoared = input.getBooleanOr("bleachmod_half_roared", false);
        this.entityData.set(GRUDGE, input.getStringOr("bleachmod_grudge", ""));
        if (input.getBooleanOr("bleachmod_showcase_mode", false)) showcase(input.getStringOr("bleachmod_showcase", ""));
    }

    // ------------------------------------------------------------------ body

    @Override
    public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource damageSource) {
        if (kind().flies() || kind().tier >= 2) return false;
        return super.causeFallDamage(fallDistance, damageModifier, damageSource);
    }

    @Override
    protected void checkFallDamage(double ya, boolean onGround, BlockState onState, BlockPos pos) {
        if (!kind().flies()) super.checkFallDamage(ya, onGround, onState, pos);
    }

    @Override
    public boolean removeWhenFarAway(double distSqr) {
        return !kind().isBoss() && !this.showcaseMode && super.removeWhenFarAway(distSqr);
    }

    // ------------------------------------------------------------------ sounds: the voice table in CreatureSounds

    @Override
    protected SoundEvent getAmbientSound() {
        return CreatureSounds.hollow(kind()).ambientSound();
    }

    @Override
    public int getAmbientSoundInterval() {
        return CreatureSounds.hollow(kind()).interval();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CreatureSounds.hollow(kind()).hurtSound();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CreatureSounds.hollow(kind()).deathSound();
    }

    /** The block's own step, plus a heavy thud for a Menos (through playSound, so the spirit-sense gate applies). */
    @Override
    protected void playStepSound(BlockPos pos, BlockState blockState) {
        super.playStepSound(pos, blockState);
        CreatureSounds.Voice voice = CreatureSounds.hollow(kind());
        if (voice.step() != null) playSound(voice.step().get(), voice.volume() * CreatureSounds.STEP_SHARE, voice.pitch(this));
    }

    @Override
    public float getVoicePitch() {
        return CreatureSounds.hollow(kind()).pitch(this);
    }

    @Override
    protected float getSoundVolume() {
        return CreatureSounds.hollow(kind()).volume();
    }
}
