package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;

import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.animal.fish.AbstractFish;
import net.minecraft.world.entity.animal.fish.AbstractSchoolingFish;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/**
 * Rukongai Sweetfish (Design/HollowRoster.md, "Fish"): a slim silver-olive ayu, the common food fish of Rukongai.
 * Swims in schools of 3 to 6 (vanilla schooling), scatters from a sprinting player (the school breaks up and each fish
 * darts away, then they regroup), bucketable.
 */
public class RukonAyuEntity extends AbstractSchoolingFish implements BleachAnimatable {
    public static final String ID = "rukon_ayu";
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(RukonAyuEntity.class, EntityDataSerializers.STRING);

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private boolean showcaseMode;

    public RukonAyuEntity(EntityType<? extends RukonAyuEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder attributes() {
        return AbstractFish.createAttributes()
                .add(Attributes.MAX_HEALTH, WildlifeStats.AYU_HEALTH)
                .add(Attributes.MOVEMENT_SPEED, WildlifeStats.AYU_SPEED);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(SHOWCASE, "");
    }

    @Override
    public int getMaxSchoolSize() {
        return WildlifeStats.AYU_SCHOOL_MAX;
    }

    @Override
    protected void registerGoals() {
        super.registerGoals();
        // Scatter: a sprinting player breaks the school; each fish darts away on its own.
        this.goalSelector.addGoal(1, new AvoidEntityGoal<>(this, Player.class, RukonAyuEntity::sprinting, WildlifeStats.AYU_SCATTER_RANGE,
                WildlifeStats.AYU_SCATTER_WALK, WildlifeStats.AYU_SCATTER_SPRINT, EntitySelector.NO_SPECTATORS::test) {
            @Override
            public void start() {
                if (isFollower()) stopFollowing();
                super.start();
            }
        });
    }

    private static boolean sprinting(LivingEntity e) {
        return e.isSprinting();
    }

    @Override
    public ItemStack getBucketItemStack() {
        return new ItemStack(Wildlife.RUKON_AYU_BUCKET.get());
    }

    /** Placement rule shared by both fish: see {@link Wildlife#fishSpawnOk}. */
    static boolean canSpawn(EntityType<RukonAyuEntity> type, ServerLevelAccessor level, EntitySpawnReason reason, BlockPos pos,
                            RandomSource random) {
        return Wildlife.fishSpawnOk(level, reason, pos, RukonAyuEntity.class, WildlifeStats.AYU_CAP);
    }

    // ------------------------------------------------------------------ sounds (vanilla cod)

    @Override
    protected SoundEvent getFlopSound() {
        return SoundEvents.COD_FLOP;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return SoundEvents.COD_AMBIENT;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.COD_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.COD_DEATH;
    }

    // ------------------------------------------------------------------ animation, showcase

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<RukonAyuEntity>("main", 3, this::animate));
    }

    private PlayState animate(AnimationTest<RukonAyuEntity> test) {
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, modelKey(), show, true);
        if (isDeadOrDying()) return Anim.play(test, modelKey(), Anim.DIE, false);
        if (!isInWater()) return Anim.play(test, modelKey(), SpiritKoiEntity.FLOP, true);
        return Anim.play(test, modelKey(), test.isMoving() ? SpiritKoiEntity.SWIM : Anim.IDLE, true);
    }

    @Override
    public String modelKey() {
        return ID;
    }

    /** Showcase: frozen in place, never drying out or flopping, looping the named animation. */
    @Override
    public void showcase(String animation) {
        this.showcaseMode = true;
        setNoAi(true);
        setNoGravity(true);
        setPermanentlyInvulnerable(true);
        setPersistenceRequired();
        setDeltaMovement(Vec3.ZERO);
        this.entityData.set(SHOWCASE, animation == null ? "" : animation);
    }

    @Override
    public List<String> showcaseAnimations() {
        return new ArrayList<>(List.of(Anim.IDLE, SpiritKoiEntity.SWIM, SpiritKoiEntity.FLOP, Anim.DIE));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putBoolean("bleachmod_showcase_mode", this.showcaseMode);
        output.putString("bleachmod_showcase", this.entityData.get(SHOWCASE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        if (input.getBooleanOr("bleachmod_showcase_mode", false)) showcase(input.getStringOr("bleachmod_showcase", ""));
    }
}
