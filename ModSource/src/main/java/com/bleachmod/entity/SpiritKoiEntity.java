package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.fish.AbstractFish;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Spirit Koi (Design/HollowRoster.md, "Fish"): a fat pond koi of Rukongai. Three patterns on one model:
 * 0 red-and-white, 1 gold, 2 the rare all-white "Kuchiki" (1 in 20). The pattern is synced (the client draws
 * textures/entity/spirit_koi[_gold|_kuchiki].png), saved, and kept in the bucket. Swims slowly alone or in pairs; does
 * not flee people like other fish, and rises to the surface near a player who stands still on the bank.
 */
public class SpiritKoiEntity extends AbstractFish implements BleachAnimatable {
    public static final String ID = "spirit_koi";
    private static final EntityDataAccessor<Integer> PATTERN = SynchedEntityData.defineId(SpiritKoiEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(SpiritKoiEntity.class, EntityDataSerializers.STRING);
    /** Bucket and save key of the pattern. */
    static final String PATTERN_KEY = "bleachmod_pattern";
    static final String FLOP = "misc.flop", SWIM = "move.swim";

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private boolean showcaseMode;

    public SpiritKoiEntity(EntityType<? extends SpiritKoiEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder attributes() {
        return AbstractFish.createAttributes()
                .add(Attributes.MAX_HEALTH, WildlifeStats.KOI_HEALTH)
                .add(Attributes.MOVEMENT_SPEED, WildlifeStats.KOI_SPEED);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(PATTERN, WildlifeStats.KOI_RED_WHITE);
        builder.define(SHOWCASE, "");
    }

    public int pattern() {
        return this.entityData.get(PATTERN);
    }

    public void setPattern(int pattern) {
        this.entityData.set(PATTERN, Math.floorMod(pattern, WildlifeStats.KOI_PATTERNS));
    }

    static int randomPattern(RandomSource random) {
        if (random.nextInt(WildlifeStats.KOI_KUCHIKI_ONE_IN) == 0) return WildlifeStats.KOI_KUCHIKI;
        return random.nextBoolean() ? WildlifeStats.KOI_RED_WHITE : WildlifeStats.KOI_GOLD;
    }

    @Override
    public @Nullable SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, EntitySpawnReason reason,
                                                  @Nullable SpawnGroupData groupData) {
        if (reason != EntitySpawnReason.BUCKET) setPattern(randomPattern(level.getRandom()));
        return super.finalizeSpawn(level, difficulty, reason, groupData);
    }

    @Override
    public int getMaxSpawnClusterSize() {
        return WildlifeStats.KOI_GROUP_MAX;
    }

    // ------------------------------------------------------------------ AI

    @Override
    protected void registerGoals() {
        super.registerGoals();
        // Pond koi are used to people: no fleeing from players (the panic goal on being hit stays).
        this.goalSelector.removeAllGoals(g -> g instanceof AvoidEntityGoal<?>);
        this.goalSelector.addGoal(2, new SurfaceGoal());
        this.goalSelector.addGoal(5, new PairGoal());
    }

    /** A player standing still on the bank nearby: swim to the surface in front of them and hover there. */
    private final class SurfaceGoal extends Goal {
        private @Nullable Player watched;
        private @Nullable Vec3 lastPos;
        private long stillSince, nextCheck;
        private @Nullable Vec3 spot;

        SurfaceGoal() {
            setFlags(EnumSet.of(Goal.Flag.MOVE));
        }

        /** Every 10 ticks: who is near, and since when have they not moved. */
        private void watch() {
            long now = level().getGameTime();
            if (now < this.nextCheck) return;
            this.nextCheck = now + 10;
            Player p = level().getNearestPlayer(SpiritKoiEntity.this, WildlifeStats.KOI_SURFACE_RANGE);
            if (p == null || p.isSpectator() || p.isInWater() || !p.onGround()) {
                this.watched = null;
                return;
            }
            if (p != this.watched || this.lastPos == null || p.position().distanceToSqr(this.lastPos)
                    > WildlifeStats.KOI_STILL_EPSILON * WildlifeStats.KOI_STILL_EPSILON) {
                this.stillSince = now;
            }
            this.watched = p;
            this.lastPos = p.position();
        }

        private boolean stillLongEnough() {
            return this.watched != null && level().getGameTime() - this.stillSince >= WildlifeStats.KOI_STILL_TICKS;
        }

        @Override
        public boolean canUse() {
            watch();
            if (!stillLongEnough()) return false;
            this.spot = surfaceSpot(this.watched);
            return this.spot != null;
        }

        @Override
        public boolean canContinueToUse() {
            watch();
            return stillLongEnough() && this.spot != null;
        }

        @Override
        public void start() {
            if (this.spot != null) getNavigation().moveTo(this.spot.x, this.spot.y, this.spot.z, 0.8);
        }

        @Override
        public void tick() {
            if (this.watched == null || this.spot == null) return;
            getLookControl().setLookAt(this.watched);
            if (getNavigation().isDone() && position().distanceToSqr(this.spot) > 1.0) {
                getNavigation().moveTo(this.spot.x, this.spot.y, this.spot.z, 0.8);
            }
        }

        @Override
        public void stop() {
            this.spot = null;
            getNavigation().stop();
        }

        /** The top water block nearest the player, between the player and this koi, just under the surface. */
        private @Nullable Vec3 surfaceSpot(Player p) {
            Vec3 toFish = position().subtract(p.position()).multiply(1, 0, 1);
            double len = toFish.length();
            if (len < 1.0E-3) return null;
            Vec3 dir = toFish.scale(1 / len);
            for (double step = 1.0; step <= Math.min(len, WildlifeStats.KOI_SURFACE_RANGE); step += 0.5) {
                int x = Mth.floor(p.getX() + dir.x * step), z = Mth.floor(p.getZ() + dir.z * step);
                for (int y = Mth.floor(p.getY()) + 1; y >= Mth.floor(p.getY()) - 3; y--) {
                    BlockPos at = new BlockPos(x, y, z);
                    if (level().getFluidState(at).is(FluidTags.WATER) && !level().getFluidState(at.above()).is(FluidTags.WATER)) {
                        return new Vec3(x + 0.5, y + 0.45, z + 0.5);
                    }
                }
            }
            return null;
        }
    }

    /** Pairs keep together: drift back toward the nearest other koi when they get apart. */
    private final class PairGoal extends Goal {
        private @Nullable SpiritKoiEntity mate;

        PairGoal() {
            setFlags(EnumSet.of(Goal.Flag.MOVE));
        }

        @Override
        public boolean canUse() {
            if (getRandom().nextInt(80) != 0) return false;
            List<SpiritKoiEntity> near = level().getEntitiesOfClass(SpiritKoiEntity.class,
                    getBoundingBox().inflate(WildlifeStats.KOI_PAIR_RANGE), k -> k != SpiritKoiEntity.this && k.isAlive());
            this.mate = null;
            double best = Double.MAX_VALUE;
            for (SpiritKoiEntity k : near) {
                double d = k.distanceToSqr(SpiritKoiEntity.this);
                if (d < best) {
                    best = d;
                    this.mate = k;
                }
            }
            return this.mate != null && best > WildlifeStats.KOI_PAIR_CLOSE * WildlifeStats.KOI_PAIR_CLOSE;
        }

        @Override
        public boolean canContinueToUse() {
            return this.mate != null && this.mate.isAlive() && !getNavigation().isDone()
                    && distanceToSqr(this.mate) > WildlifeStats.KOI_PAIR_CLOSE * WildlifeStats.KOI_PAIR_CLOSE;
        }

        @Override
        public void start() {
            if (this.mate != null) getNavigation().moveTo(this.mate, 0.7);
        }

        @Override
        public void stop() {
            this.mate = null;
        }
    }

    // ------------------------------------------------------------------ bucket and save

    @Override
    public void saveToBucketTag(ItemStack bucket) {
        super.saveToBucketTag(bucket);
        int p = pattern();
        CustomData.update(DataComponents.BUCKET_ENTITY_DATA, bucket, tag -> tag.putInt(PATTERN_KEY, p));
    }

    @Override
    public void loadFromBucketTag(CompoundTag tag) {
        super.loadFromBucketTag(tag);
        // A bucket with no saved fish (creative tab, commands) gets a random pattern like a wild koi.
        setPattern(tag.getInt(PATTERN_KEY).orElseGet(() -> randomPattern(getRandom())));
    }

    @Override
    public ItemStack getBucketItemStack() {
        return new ItemStack(Wildlife.SPIRIT_KOI_BUCKET.get());
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putInt(PATTERN_KEY, pattern());
        output.putBoolean("bleachmod_showcase_mode", this.showcaseMode);
        output.putString("bleachmod_showcase", this.entityData.get(SHOWCASE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        setPattern(input.getIntOr(PATTERN_KEY, WildlifeStats.KOI_RED_WHITE));
        if (input.getBooleanOr("bleachmod_showcase_mode", false)) showcase(input.getStringOr("bleachmod_showcase", ""));
    }

    // ------------------------------------------------------------------ spawning

    /** Placement rule shared by both fish: see {@link Wildlife#fishSpawnOk}. */
    static boolean canSpawn(EntityType<SpiritKoiEntity> type, ServerLevelAccessor level, EntitySpawnReason reason, BlockPos pos,
                            RandomSource random) {
        return Wildlife.fishSpawnOk(level, reason, pos, SpiritKoiEntity.class, WildlifeStats.KOI_CAP);
    }

    // ------------------------------------------------------------------ sounds (vanilla salmon, a little deeper for a fat fish)

    @Override
    protected SoundEvent getFlopSound() {
        return SoundEvents.SALMON_FLOP;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return SoundEvents.SALMON_AMBIENT;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.SALMON_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.SALMON_DEATH;
    }

    @Override
    public float getVoicePitch() {
        return 0.8f + getRandom().nextFloat() * 0.1f;
    }

    // ------------------------------------------------------------------ animation, showcase

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<SpiritKoiEntity>("main", 4, this::animate));
    }

    private PlayState animate(AnimationTest<SpiritKoiEntity> test) {
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, modelKey(), show, true);
        if (isDeadOrDying()) return Anim.play(test, modelKey(), Anim.DIE, false);
        if (!isInWater()) return Anim.play(test, modelKey(), FLOP, true);
        return Anim.play(test, modelKey(), test.isMoving() ? SWIM : Anim.IDLE, true);
    }

    @Override
    public String modelKey() {
        return ID;
    }

    @Override
    public String textureKey() {
        return switch (pattern()) {
            case WildlifeStats.KOI_GOLD -> ID + "_gold";
            case WildlifeStats.KOI_KUCHIKI -> ID + "_kuchiki";
            default -> ID;
        };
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
        return new ArrayList<>(List.of(Anim.IDLE, SWIM, FLOP, Anim.DIE));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

}
