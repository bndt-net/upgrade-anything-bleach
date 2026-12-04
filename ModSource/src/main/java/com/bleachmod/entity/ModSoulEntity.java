package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.ChatFormatting;
import net.minecraft.core.UUIDUtil;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The mod soul (Design/Expansion.md section 18): the artificial soul left standing in a player's body by the
 * {@code mod_soul_pill}. It has its owner's max health (+50% as Kon), follows loosely, can be told to stay (owner
 * sneak-use), dodges a share of blows and kicks back for 3 damage. Hollows prefer it as a target ({@link ModSouls#decoy}).
 * After 60 s, or when the pill is used again, it returns to the pill; if it dies the pill rests longer.
 */
public class ModSoulEntity extends PathfinderMob implements BleachAnimatable {
    public static final String ID = "mod_soul";
    public static final float WIDTH = 0.6f, HEIGHT = 1.8f;
    private static final EntityDataAccessor<Boolean> KON = SynchedEntityData.defineId(ModSoulEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(ModSoulEntity.class, EntityDataSerializers.STRING);

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    @Nullable UUID owner;
    private int life;
    private boolean staying;
    private boolean ended;
    private boolean showcaseMode;

    public ModSoulEntity(EntityType<? extends ModSoulEntity> type, Level level) {
        super(type, level);
        this.xpReward = 0;
        addTag(SpiritSense.SCALING_EXEMPT_TAG);
    }

    public static AttributeSupplier.Builder attributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 20.0)
                .add(Attributes.ATTACK_DAMAGE, CompanionStats.MOD_SOUL_DAMAGE)
                .add(Attributes.MOVEMENT_SPEED, CompanionStats.MOD_SOUL_SPEED)
                .add(Attributes.FOLLOW_RANGE, 16.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(KON, false);
        builder.define(SHOWCASE, "");
    }

    public boolean isKon() {
        return this.entityData.get(KON);
    }

    /** Sets the owner, the Kon variant and the health (called once, before it is added to the world). */
    void setup(ServerPlayer owner, boolean kon) {
        this.owner = owner.getUUID();
        this.entityData.set(KON, kon);
        double hp = owner.getMaxHealth() * (kon ? CompanionStats.KON_HEALTH : 1f);
        var attr = getAttribute(Attributes.MAX_HEALTH);
        if (attr != null) attr.setBaseValue(hp);
        setHealth((float) hp);
        setCustomName(kon ? Component.translatable("entity.bleachmod.mod_soul.kon")
                : Component.translatable("entity.bleachmod.mod_soul.named", owner.getDisplayName()));
        setPersistenceRequired();
    }

    // ------------------------------------------------------------------ AI

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.2, false));
        this.goalSelector.addGoal(4, new FollowOwnerGoal());
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 8.0f));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
    }

    @Nullable ServerPlayer ownerPlayer() {
        return this.owner == null || !(level() instanceof ServerLevel level) ? null
                : level.getServer().getPlayerList().getPlayer(this.owner);
    }

    @Override
    public boolean canAttack(LivingEntity target) {
        return !(target instanceof Player p && p.getUUID().equals(this.owner)) && super.canAttack(target);
    }

    private final class FollowOwnerGoal extends Goal {
        @Override
        public boolean canUse() {
            ServerPlayer o = ownerPlayer();
            return !ModSoulEntity.this.staying && getTarget() == null && o != null && o.level() == level()
                    && distanceToSqr(o) > CompanionStats.MOD_SOUL_FOLLOW * CompanionStats.MOD_SOUL_FOLLOW;
        }

        @Override
        public void tick() {
            ServerPlayer o = ownerPlayer();
            if (o == null) return;
            if (distanceToSqr(o) > CompanionStats.MOD_SOUL_TELEPORT * CompanionStats.MOD_SOUL_TELEPORT && o.onGround()) {
                teleportTo(o.getX(), o.getY(), o.getZ());
                getNavigation().stop();
            } else if (getNavigation().isDone()) {
                getNavigation().moveTo(o, 1.1);
            }
        }
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.showcaseMode) return;
        ServerPlayer o = ownerPlayer();
        if (o == null || o.level() != level || !o.isAlive() || ++this.life >= CompanionStats.MOD_SOUL_TICKS) {
            returnToPill(false);
            return;
        }
        if (isKon() && this.tickCount % CompanionStats.TAUNT_TICKS == 0 && (getTarget() != null || getRandom().nextInt(3) == 0)) taunt(level);
    }

    /** Kon talks (our own lines, lang message.bleachmod.kon.taunt.N) to everyone close by. */
    private void taunt(ServerLevel level) {
        int n = getRandom().nextInt(CompanionStats.TAUNT_LINES);
        Component line = Component.translatable("message.bleachmod.kon.say", getDisplayName(),
                Component.translatable("message.bleachmod.kon.taunt." + n)).withStyle(ChatFormatting.YELLOW);
        double r = CompanionStats.TAUNT_RANGE;
        for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(this) <= r * r) p.sendSystemMessage(line);
        }
    }

    // ------------------------------------------------------------------ dodging, dying, returning

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (this.showcaseMode && !source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        if (!source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && source.getEntity() != null
                && getRandom().nextFloat() < CompanionStats.MOD_SOUL_DODGE && dodge(level, source.getEntity().position())) {
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    /** A quick sidestep away from the blow. */
    private boolean dodge(ServerLevel level, Vec3 from) {
        Vec3 away = new Vec3(getX() - from.x, 0, getZ() - from.z);
        if (away.lengthSqr() < 1.0e-4) return false;
        Vec3 side = away.normalize().yRot((float) Math.toRadians(getRandom().nextBoolean() ? 70 : -70)).scale(2.5);
        if (!level.noCollision(this, getBoundingBox().move(side))) return false;
        Vfx.play(level, position().add(0, 1, 0), VfxKind.SHUNPO, side, 0.7f, Vfx.DEFAULT_COLOR);
        teleportTo(getX() + side.x, getY(), getZ() + side.z);
        return true;
    }

    @Override
    public void die(DamageSource source) {
        boolean wasDead = this.dead;
        super.die(source);
        if (!wasDead && this.dead && !this.ended && !this.showcaseMode) {
            this.ended = true;
            ModSouls.ended(this, true);
        }
    }

    /** Back into the pill: a puff, then gone. */
    void returnToPill(boolean quiet) {
        if (this.ended) return;
        this.ended = true;
        if (level() instanceof ServerLevel level && !quiet) {
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.POOF, getX(), getY() + 1, getZ(), 12, 0.3, 0.6, 0.3, 0.02);
        }
        ModSouls.ended(this, false);
        discard();
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand == InteractionHand.MAIN_HAND && player.getUUID().equals(this.owner) && player.isSecondaryUseActive()) {
            if (player instanceof ServerPlayer sp) {
                this.staying = !this.staying;
                getNavigation().stop();
                sp.sendOverlayMessage(Component.translatable(this.staying ? "message.bleachmod.mod_soul.stay" : "message.bleachmod.mod_soul.follow"));
            }
            return InteractionResult.SUCCESS;
        }
        return super.mobInteract(player, hand);
    }

    @Override
    protected boolean shouldDropLoot(ServerLevel level) {
        return false;
    }

    @Override
    public boolean shouldDropExperience() {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distSqr) {
        return false;
    }

    @Override
    public boolean canUsePortal(boolean ignorePassenger) {
        return false;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CreatureSounds.MOD_SOUL.hurtSound();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CreatureSounds.MOD_SOUL.deathSound();
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return CreatureSounds.MOD_SOUL.ambientSound();
    }

    @Override
    public int getAmbientSoundInterval() {
        return CreatureSounds.MOD_SOUL.interval();
    }

    @Override
    public float getVoicePitch() {
        return CreatureSounds.MOD_SOUL.pitch(this);
    }

    @Override
    protected float getSoundVolume() {
        return CreatureSounds.MOD_SOUL.volume();
    }

    // ------------------------------------------------------------------ animation, showcase

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<ModSoulEntity>("main", 4, this::animate));
    }

    private PlayState animate(AnimationTest<ModSoulEntity> test) {
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, modelKey(), show, true);
        if (isDeadOrDying()) return Anim.play(test, modelKey(), Anim.DIE, false);
        return Anim.play(test, modelKey(), test.isMoving() ? Anim.WALK : Anim.IDLE, true);
    }

    /** {@code mod_soul}, or {@code mod_soul_kon} for Kon. */
    @Override
    public String modelKey() {
        return isKon() ? ID + "_kon" : ID;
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
        return new ArrayList<>(List.of(Anim.IDLE, Anim.WALK, Anim.STRIKE, Anim.HURT, Anim.DIE));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    // ------------------------------------------------------------------ save (a mod soul never outlives a reload)

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        if (this.owner != null) output.store("bleachmod_owner", UUIDUtil.CODEC, this.owner);
        output.putBoolean("bleachmod_kon", isKon());
        output.putBoolean("bleachmod_showcase_mode", this.showcaseMode);
        output.putString("bleachmod_showcase", this.entityData.get(SHOWCASE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.owner = input.read("bleachmod_owner", UUIDUtil.CODEC).orElse(null);
        this.entityData.set(KON, input.getBooleanOr("bleachmod_kon", false));
        if (input.getBooleanOr("bleachmod_showcase_mode", false)) {
            showcase(input.getStringOr("bleachmod_showcase", ""));
        } else {
            this.owner = null; // a saved mod soul has lost its link: it returns at once (customServerAiStep)
        }
    }
}
