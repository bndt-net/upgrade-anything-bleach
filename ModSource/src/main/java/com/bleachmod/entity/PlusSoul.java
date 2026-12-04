package com.bleachmod.entity;

import java.util.List;

import com.bleachmod.combat.Imprint;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/**
 * A Plus: a wandering human soul with a broken Chain of Fate. Harmless; flees Hollows. A player who uses a
 * Zanpakuto on it performs Konso: the soul rises and fades away, and the player earns Imprint, spirit XP and quest
 * progress.
 */
public class PlusSoul extends PathfinderMob implements BleachAnimatable {
    private static final EntityDataAccessor<Boolean> KONSO = SynchedEntityData.defineId(PlusSoul.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(PlusSoul.class, EntityDataSerializers.STRING);

    /** A Plus flees Hollows (and Hollow players) seen within this range, at these speed factors. */
    private static final float FLEE_RANGE = 12.0f;
    private static final double FLEE_WALK = 1.0, FLEE_SPRINT = 1.4;

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private int konsoTicks;
    private boolean showcaseMode;

    public PlusSoul(EntityType<? extends PlusSoul> type, Level level) {
        super(type, level);
        addTag(SpiritSense.SCALING_EXEMPT_TAG);
    }

    public static AttributeSupplier.Builder attributes() {
        HollowKind k = HollowKind.PLUS;
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, k.health)
                .add(Attributes.ARMOR, k.armour)
                .add(Attributes.MOVEMENT_SPEED, k.speed)
                .add(Attributes.FOLLOW_RANGE, 16.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(KONSO, false);
        builder.define(SHOWCASE, "");
    }

    public boolean isPassingOn() {
        return this.entityData.get(KONSO);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(1, new AvoidEntityGoal<>(this, HollowEntity.class, FLEE_RANGE, FLEE_WALK, FLEE_SPRINT));
        // A player on the Hollow path (any stage) is a Hollow to a wandering soul (Design/Paths.md "Path rules").
        this.goalSelector.addGoal(1, new AvoidEntityGoal<>(this, Player.class,
                e -> e instanceof Player p && SpiritPressure.hollowPlayer(p) && SpiritSense.senses(this, p),
                FLEE_RANGE, FLEE_WALK, FLEE_SPRINT, EntitySelector.NO_CREATIVE_OR_SPECTATOR));
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.7));
        this.goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 8.0f));
        this.goalSelector.addGoal(7, new RandomLookAroundGoal(this));
    }

    // ------------------------------------------------------------------ Konso

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!stack.is(ModKeys.ZANPAKUTO) || isPassingOn() || !isAlive() || this.showcaseMode) return super.mobInteract(player, hand);
        if (player instanceof ServerPlayer serverPlayer && level() instanceof ServerLevel level && level.dimension() == ModKeys.SOUL_SOCIETY) {
            // A soul in Soul Society has already crossed over: it bows, and nothing is earned.
            getNavigation().stop();
            lookAt(player, 30f, 30f);
            setXRot(40f);
            SpiritSense.particles(this, net.minecraft.core.particles.ParticleTypes.HAPPY_VILLAGER, getX(), getY() + getBbHeight(), getZ(), 4, 0.3, 0.2, 0.3, 0.0);
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.konso.crossed"));
            return InteractionResult.SUCCESS;
        }
        if (player instanceof ServerPlayer serverPlayer) {
            konso(serverPlayer, HollowKind.KONSO_XP, HollowKind.KONSO_IMPRINT);
        }
        return InteractionResult.SUCCESS;
    }

    /**
     * Sends this soul on for {@code player}: it rises and fades, and the player earns the given spirit XP and Imprint
     * plus Konso quest progress. False (nothing happens) if the soul is already passing on, dead or a showcase copy.
     * The caller checks the dimension rule and what the player is holding.
     */
    public boolean konso(ServerPlayer player, int xp, int imprint) {
        if (isPassingOn() || !isAlive() || this.showcaseMode || !(level() instanceof ServerLevel level)) return false;
        this.entityData.set(KONSO, true);
        this.konsoTicks = 0;
        getNavigation().stop();
        setNoGravity(true);
        SpiritSense.sound(this, getX(), getY(), getZ(), SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 1.0f, 1.2f);
        SpiritSense.sound(this, getX(), getY(), getZ(), SoundEvents.SOUL_ESCAPE.value(), SoundSource.NEUTRAL, 1.0f, 1.0f);
        Vfx.play(level, position(), VfxKind.KONSO, Vec3.ZERO, 1f, Vfx.DEFAULT_COLOR, p -> SpiritSense.perceives(p, this));
        if (imprint > 0) Imprint.add(player, imprint);
        if (xp > 0) Progression.awardXp(player, xp);
        Quests.trigger(player, QuestEvent.KONSO, "", 1);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.konso"));
        return true;
    }

    @Override
    public void tick() {
        super.tick();
        if (!isPassingOn()) return;
        setDeltaMovement(0, 0.06, 0);
        if (level() instanceof ServerLevel level) {
            this.konsoTicks++;
            if (this.konsoTicks >= HollowKind.KONSO_TICKS) {
                SpiritSense.sound(this, getX(), getY(), getZ(), SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 0.6f, 1.8f);
                discard();
            }
        }
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        return !isPassingOn() && super.hurtServer(level, source, amount);
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource damageSource) {
        return false;
    }

    // ------------------------------------------------------------------ sounds: quiet

    @Override
    protected SoundEvent getAmbientSound() {
        return isPassingOn() ? null : CreatureSounds.PLUS_SOUL.ambientSound(); // a faint chain clink, a sigh
    }

    @Override
    public int getAmbientSoundInterval() {
        return CreatureSounds.PLUS_SOUL.interval();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CreatureSounds.PLUS_SOUL.hurtSound();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CreatureSounds.PLUS_SOUL.deathSound();
    }

    @Override
    public float getVoicePitch() {
        return CreatureSounds.PLUS_SOUL.pitch(this);
    }

    @Override
    protected float getSoundVolume() {
        return CreatureSounds.PLUS_SOUL.volume();
    }

    // ------------------------------------------------------------------ animation

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<PlusSoul>("main", 4, this::animate));
    }

    private PlayState animate(AnimationTest<PlusSoul> test) {
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, modelKey(), show, true);
        if (isPassingOn()) return Anim.play(test, modelKey(), Anim.KONSO, false);
        return Anim.play(test, modelKey(), test.isMoving() ? Anim.WALK : Anim.IDLE, true);
    }

    @Override
    public String modelKey() {
        return HollowKind.PLUS.id;
    }

    @Override
    public void showcase(String animation) {
        this.showcaseMode = true;
        setNoAi(true);
        getNavigation().stop();
        this.entityData.set(SHOWCASE, animation == null ? "" : animation);
        if (isAddedToLevel()) SpiritSense.refreshSight(level()); // an exhibit is shown to everyone, aware or not
    }

    // ------------------------------------------------------------------ spirit sense: ordinary people neither see nor touch it

    /** Never sent to a player who cannot perceive spirits (Design/Expansion.md section 2). */
    @Override
    public boolean broadcastToPlayer(ServerPlayer player) {
        return SpiritSense.shownTo(player, this, this.showcaseMode);
    }

    @Override
    public void playSound(SoundEvent sound, float volume, float pitch) {
        if (!SpiritSense.sound(this, sound, volume, pitch)) super.playSound(sound, volume, pitch);
    }

    @Override
    public void push(net.minecraft.world.entity.Entity other) {
        if (!SpiritSense.passesThrough(this, other)) super.push(other);
    }

    @Override
    protected void doPush(net.minecraft.world.entity.Entity other) {
        if (!SpiritSense.passesThrough(this, other)) super.doPush(other);
    }

    @Override
    public List<String> showcaseAnimations() {
        return List.of(Anim.IDLE, Anim.WALK, Anim.KONSO);
    }

    @Override
    public boolean removeWhenFarAway(double distSqr) {
        return !this.showcaseMode && super.removeWhenFarAway(distSqr);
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

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
