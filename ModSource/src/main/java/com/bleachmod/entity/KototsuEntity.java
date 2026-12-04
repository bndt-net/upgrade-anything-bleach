package com.bleachmod.entity;

import java.util.List;

import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * The Kototsu, the Cleaner of the Dangai. Cannot be hurt, has no AI, passes through blocks, rolls along +X at a fixed
 * speed and hurts whatever it touches ({@link NpcKind#KOTOTSU_DAMAGE} per second). It never despawns by itself, but
 * discards itself anywhere outside the Dangai. The World lane spawns it by id.
 */
public class KototsuEntity extends Entity implements BleachAnimatable {
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(KototsuEntity.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Boolean> FROZEN = SynchedEntityData.defineId(KototsuEntity.class, EntityDataSerializers.BOOLEAN);

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    public KototsuEntity(EntityType<? extends KototsuEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        setNoGravity(true);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(SHOWCASE, "");
        builder.define(FROZEN, false);
    }

    @Override
    public void tick() {
        super.tick();
        this.noPhysics = true;
        if (this.entityData.get(FROZEN)) {
            setDeltaMovement(0, 0, 0);
            return;
        }
        // Moves straight through anything; the client moves it the same way between position syncs.
        setPos(getX() + NpcKind.KOTOTSU.speed, getY(), getZ());
        if (level() instanceof ServerLevel level) {
            if (level.dimension() != NpcKind.DANGAI) {
                discard();
                return;
            }
            if (this.tickCount % 20 == 0) {
                List<LivingEntity> touched = level.getEntitiesOfClass(LivingEntity.class, getBoundingBox(),
                        e -> e.isAlive() && EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(e));
                for (LivingEntity e : touched) e.hurtServer(level, damageSources().generic(), NpcKind.KOTOTSU_DAMAGE);
            }
            // A rushing, train-like rumble that grows as it nears (range 64 blocks), and now and then a roar.
            if (this.tickCount % CreatureSounds.KOTOTSU_RUMBLE_TICKS == 0) CreatureSounds.play(this, CreatureSounds.Cue.KOTOTSU_RUMBLE_CUE);
            if (this.tickCount % CreatureSounds.KOTOTSU_ROAR_TICKS == 20) CreatureSounds.play(this, CreatureSounds.Cue.KOTOTSU_ROAR_CUE);
        }
    }

    // ------------------------------------------------------------------ untouchable

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean isAttackable() {
        return false;
    }

    @Override
    public boolean isIgnoringBlockTriggers() {
        return true;
    }

    // ------------------------------------------------------------------ animation and showcase

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<KototsuEntity>("main", 4, this::animate));
    }

    private PlayState animate(AnimationTest<KototsuEntity> test) {
        String show = this.entityData.get(SHOWCASE);
        return Anim.play(test, modelKey(), show.isEmpty() ? Anim.WALK : show, true);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    public String modelKey() {
        return NpcKind.KOTOTSU.id;
    }

    @Override
    public void showcase(String animation) {
        this.entityData.set(FROZEN, true);
        this.entityData.set(SHOWCASE, animation == null || animation.isEmpty() ? Anim.WALK : animation);
    }

    @Override
    public List<String> showcaseAnimations() {
        return List.of(Anim.WALK);
    }

    // ------------------------------------------------------------------ save

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        this.entityData.set(FROZEN, input.getBooleanOr("bleachmod_frozen", false));
        this.entityData.set(SHOWCASE, input.getStringOr("bleachmod_showcase", ""));
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        output.putBoolean("bleachmod_frozen", this.entityData.get(FROZEN));
        output.putString("bleachmod_showcase", this.entityData.get(SHOWCASE));
    }
}
