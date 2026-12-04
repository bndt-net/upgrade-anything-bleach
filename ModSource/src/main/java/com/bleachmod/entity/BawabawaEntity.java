package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.core.BlockPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec2;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import com.bleachmod.core.ModKeys;

/**
 * Bawabawa (Design/Expansion.md 21.2): a giant sand-eel Hollow dozing in the dunes of Hueco Mundo. Not hostile, ignored
 * by Hollows (it is not in the Hollow tag). Feed it {@link CompanionStats#BAWABAWA_BAIT} Hollow Bait to tame it; its
 * owner rides it without a saddle, at horse speed, over 1.5-block steps and through sand and soul sand without slowing.
 * Sneak-use makes it stay (and use again to follow); Hollow Fragments heal it. It never goes through a portal.
 */
public class BawabawaEntity extends PathfinderMob implements BleachAnimatable {
    public static final String ID = "bawabawa";
    private static final EntityDataAccessor<Boolean> TAMED = SynchedEntityData.defineId(BawabawaEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> SITTING = SynchedEntityData.defineId(BawabawaEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(BawabawaEntity.class, EntityDataSerializers.STRING);
    /** The owner, synced so the client knows whose ride it is and answers a use the same way the server will. */
    private static final EntityDataAccessor<java.util.Optional<net.minecraft.world.entity.EntityReference<net.minecraft.world.entity.LivingEntity>>> OWNER =
            SynchedEntityData.defineId(BawabawaEntity.class, EntityDataSerializers.OPTIONAL_LIVING_ENTITY_REFERENCE);
    public static final String SIT = "misc.sit";

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private int baitEaten;
    /** Set when it travels with the wandering exiles: follows that leader and leaves with the band. */
    @Nullable UUID bandLeader;
    private int lonelyTicks;
    private boolean showcaseMode;

    public BawabawaEntity(EntityType<? extends BawabawaEntity> type, Level level) {
        super(type, level);
        addTag(SpiritSense.SCALING_EXEMPT_TAG);
    }

    public static AttributeSupplier.Builder attributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, CompanionStats.BAWABAWA_HEALTH)
                .add(Attributes.MOVEMENT_SPEED, CompanionStats.BAWABAWA_SPEED)
                .add(Attributes.STEP_HEIGHT, CompanionStats.BAWABAWA_STEP)
                .add(Attributes.MOVEMENT_EFFICIENCY, 1.0) // no slowdown on sand or soul sand
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.5)
                .add(Attributes.FOLLOW_RANGE, 24.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(TAMED, false);
        builder.define(SITTING, false);
        builder.define(SHOWCASE, "");
        builder.define(OWNER, java.util.Optional.empty());
    }

    public boolean isTamed() {
        return this.entityData.get(TAMED);
    }

    public boolean isSitting() {
        return this.entityData.get(SITTING);
    }

    public @Nullable UUID owner() {
        return this.entityData.get(OWNER).map(net.minecraft.world.entity.EntityReference::getUUID).orElse(null);
    }

    private void setOwner(@Nullable UUID id) {
        this.entityData.set(OWNER, java.util.Optional.ofNullable(id == null ? null : net.minecraft.world.entity.EntityReference.of(id)));
    }

    // ------------------------------------------------------------------ AI

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(3, new FollowGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6) {
            @Override
            public boolean canUse() {
                return !isTamed() && BawabawaEntity.this.bandLeader == null && super.canUse();
            }
        });
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 8.0f));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
    }

    /** Stays put while told to stay (and nobody rides it). */
    @Override
    protected boolean isImmobile() {
        return super.isImmobile() || (isSitting() && !isVehicle());
    }

    private @Nullable Entity leaderToFollow() {
        if (!(level() instanceof ServerLevel level)) return null;
        if (isTamed()) return owner() == null || isSitting() ? null : level.getPlayerByUUID(owner());
        return this.bandLeader == null ? null : level.getEntity(this.bandLeader);
    }

    private final class FollowGoal extends Goal {
        @Override
        public boolean canUse() {
            Entity l = leaderToFollow();
            return l != null && !isVehicle() && l.level() == level()
                    && distanceToSqr(l) > CompanionStats.BAWABAWA_FOLLOW * CompanionStats.BAWABAWA_FOLLOW;
        }

        @Override
        public void tick() {
            Entity l = leaderToFollow();
            if (l == null) return;
            if (distanceToSqr(l) > CompanionStats.BAWABAWA_TELEPORT * CompanionStats.BAWABAWA_TELEPORT && l.onGround()) {
                teleportTo(l.getX(), l.getY(), l.getZ());
                getNavigation().stop();
            } else if (getNavigation().isDone()) {
                getNavigation().moveTo(l, 1.2);
            }
        }
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (isSitting()) getNavigation().stop();
        // A band's mount leaves with the band.
        if (this.bandLeader != null && !isTamed() && this.tickCount % 20 == 0) {
            Player near = level.getNearestPlayer(this, CompanionStats.EXILE_DESPAWN_RANGE);
            if (near != null && !near.isSpectator()) this.lonelyTicks = 0;
            else if ((this.lonelyTicks += 20) >= CompanionStats.EXILE_DESPAWN_TICKS) discard();
        }
    }

    // ------------------------------------------------------------------ taming, riding, staying, healing

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (this.showcaseMode) return InteractionResult.PASS;
        ItemStack held = player.getItemInHand(hand);
        boolean server = !level().isClientSide();
        if (!isTamed()) {
            if (held.is(item("hollow_bait"))) {
                if (server) {
                    held.consume(1, player);
                    this.baitEaten++;
                    playSound(SoundEvents.GENERIC_EAT.value(), 1f, 0.6f);
                    if (this.baitEaten >= CompanionStats.BAWABAWA_BAIT) tame(player);
                    else particles(false);
                }
                return InteractionResult.SUCCESS;
            }
            return InteractionResult.PASS;
        }
        boolean mine = player.getUUID().equals(owner());
        if (!mine) return InteractionResult.PASS;
        if (held.is(item("hollow_fragment")) && getHealth() < getMaxHealth()) {
            if (server) {
                held.consume(1, player);
                heal(CompanionStats.BAWABAWA_HEAL);
                particles(true);
            }
            return InteractionResult.SUCCESS;
        }
        if (player.isSecondaryUseActive()) {
            if (server) {
                boolean sit = !isSitting();
                this.entityData.set(SITTING, sit);
                getNavigation().stop();
                player.sendOverlayMessage(Component.translatable(sit ? "message.bleachmod.bawabawa.stay" : "message.bleachmod.bawabawa.follow"));
            }
            return InteractionResult.SUCCESS;
        }
        if (!isVehicle()) {
            if (server) {
                this.entityData.set(SITTING, false);
                player.setYRot(getYRot());
                player.setXRot(getXRot());
                player.startRiding(this);
            }
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.PASS;
    }

    private static net.minecraft.world.item.Item item(String id) {
        net.minecraft.world.item.Item i = TraderEntity.item(id);
        return i == null ? net.minecraft.world.item.Items.BARRIER : i;
    }

    private void tame(Player player) {
        setOwner(player.getUUID());
        this.bandLeader = null;
        this.entityData.set(TAMED, true);
        setPersistenceRequired();
        particles(true);
        playSound(SoundEvents.CAMEL_SADDLE.value(), 1f, 0.7f);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.bawabawa.tamed"));
    }

    private void particles(boolean success) {
        if (level() instanceof ServerLevel level) {
            level.sendParticles(success ? ParticleTypes.HEART : ParticleTypes.SMOKE, getX(), getY() + getBbHeight(), getZ(), 7, 0.6, 0.4, 0.6, 0.02);
        }
    }

    @Override
    public @Nullable LivingEntity getControllingPassenger() {
        return isTamed() && getFirstPassenger() instanceof Player p ? p : super.getControllingPassenger();
    }

    @Override
    protected void tickRidden(Player controller, Vec3 riddenInput) {
        super.tickRidden(controller, riddenInput);
        Vec2 rot = new Vec2(controller.getXRot() * 0.5f, controller.getYRot());
        setRot(rot.y, rot.x);
        this.yRotO = this.yBodyRot = this.yHeadRot = getYRot();
    }

    @Override
    protected Vec3 getRiddenInput(Player controller, Vec3 selfInput) {
        float sideways = controller.xxa * 0.5f;
        float forward = controller.zza;
        if (forward <= 0f) forward *= 0.25f;
        return new Vec3(sideways, 0.0, forward);
    }

    @Override
    protected float getRiddenSpeed(Player controller) {
        return (float) getAttributeValue(Attributes.MOVEMENT_SPEED);
    }

    /** Will not leave Hueco Mundo (nor any world it is in). */
    @Override
    public boolean canUsePortal(boolean ignorePassenger) {
        return false;
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource damageSource) {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distSqr) {
        return false;
    }

    // ------------------------------------------------------------------ natural spawning (Hueco Mundo sand, open sky, rare)

    static boolean canSpawn(EntityType<BawabawaEntity> type, ServerLevelAccessor level, EntitySpawnReason reason, BlockPos pos,
                            RandomSource random) {
        if (reason != EntitySpawnReason.NATURAL && reason != EntitySpawnReason.CHUNK_GENERATION) {
            return Mob.checkMobSpawnRules(type, level, reason, pos, random);
        }
        if (level.getLevel().dimension() != ModKeys.HUECO_MUNDO || random.nextInt(CompanionStats.BAWABAWA_RARITY) != 0) return false;
        BlockPos below = pos.below();
        boolean sand = level.getBlockState(below).is(BlockTags.SAND)
                || net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(level.getBlockState(below).getBlock()).getPath().contains("sand");
        return sand && level.canSeeSky(pos) && Mob.checkMobSpawnRules(type, level, reason, pos, random)
                && level.getEntitiesOfClass(BawabawaEntity.class, new AABB(pos).inflate(CompanionStats.BAWABAWA_SPACING)).isEmpty();
    }

    // ------------------------------------------------------------------ animation, showcase

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<BawabawaEntity>("main", 4, this::animate));
    }

    private PlayState animate(AnimationTest<BawabawaEntity> test) {
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, modelKey(), show, true);
        if (isDeadOrDying()) return Anim.play(test, modelKey(), Anim.DIE, false);
        if (isSitting() && !isVehicle()) return Anim.play(test, modelKey(), SIT, true);
        return Anim.play(test, modelKey(), test.isMoving() ? Anim.WALK : Anim.IDLE, true);
    }

    @Override
    public String modelKey() {
        return ID;
    }

    @Override
    public void showcase(String animation) {
        this.showcaseMode = true;
        setNoAi(true);
        getNavigation().stop();
        this.entityData.set(SHOWCASE, animation == null ? "" : animation);
    }

    @Override
    public List<String> showcaseAnimations() {
        return new ArrayList<>(List.of(Anim.IDLE, Anim.WALK, SIT, Anim.HURT, Anim.DIE));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return CreatureSounds.BAWABAWA.ambientSound();
    }

    @Override
    public int getAmbientSoundInterval() {
        return CreatureSounds.BAWABAWA.interval();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CreatureSounds.BAWABAWA.hurtSound();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CreatureSounds.BAWABAWA.deathSound();
    }

    @Override
    public float getVoicePitch() {
        return CreatureSounds.BAWABAWA.pitch(this);
    }

    @Override
    protected float getSoundVolume() {
        return CreatureSounds.BAWABAWA.volume();
    }

    // ------------------------------------------------------------------ save

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putBoolean("bleachmod_tamed", isTamed());
        output.putBoolean("bleachmod_sitting", isSitting());
        output.putInt("bleachmod_bait", this.baitEaten);
        if (owner() != null) output.store("bleachmod_owner", UUIDUtil.CODEC, owner());
        if (this.bandLeader != null) output.store("bleachmod_band", UUIDUtil.CODEC, this.bandLeader);
        output.putBoolean("bleachmod_showcase_mode", this.showcaseMode);
        output.putString("bleachmod_showcase", this.entityData.get(SHOWCASE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.entityData.set(TAMED, input.getBooleanOr("bleachmod_tamed", false));
        this.entityData.set(SITTING, input.getBooleanOr("bleachmod_sitting", false));
        this.baitEaten = input.getIntOr("bleachmod_bait", 0);
        setOwner(input.read("bleachmod_owner", UUIDUtil.CODEC).orElse(null));
        this.bandLeader = input.read("bleachmod_band", UUIDUtil.CODEC).orElse(null);
        if (input.getBooleanOr("bleachmod_showcase_mode", false)) showcase(input.getStringOr("bleachmod_showcase", ""));
    }
}
