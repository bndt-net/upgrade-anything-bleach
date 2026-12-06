package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;

/**
 * A member of the Royal Guard, Squad Zero (Design/Dimensions.md "The Royal Palace and the Kakaku Cannon"): the host of
 * one palace station. A host, not a boss (yet): never fights, never targets anyone, cannot be hurt, pushed, knocked
 * back or given effects, and stays at its post looking at nearby players. Used with an empty hand, it says one of its
 * {@link NpcKind#GUARD_LINES} lines in chat ({@code message.bleachmod.royal_guard.<id>.<n>}), each pointing at what
 * its station offers. Its pressure rating is 0 (veiled) and player pressure spares it ({@link EntityInit}), so
 * spiritual pressure never passes between a guard and a visitor.
 */
public class RoyalGuardEntity extends NpcEntity {
    private int talkCooldown;
    private int lastLine;

    public RoyalGuardEntity(EntityType<? extends NpcEntity> type, Level level) {
        super(type, level);
        setPermanentlyInvulnerable(true);
        setPersistenceRequired();
    }

    // ------------------------------------------------------------------ stays at the post, never fights

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, NpcKind.GUARD_LOOK_RANGE));
        this.goalSelector.addGoal(7, new RandomLookAroundGoal(this));
    }

    @Override
    public void setTarget(LivingEntity target) {
        super.setTarget(null);
    }

    @Override
    public boolean canAttack(LivingEntity target) {
        return false;
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.talkCooldown > 0) this.talkCooldown--;
    }

    // ------------------------------------------------------------------ untouchable

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        return source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && super.hurtServer(level, source, amount);
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    /** No shove of any kind moves a guard: collisions, blows, explosions, technique pushes. */
    @Override
    public void push(double xa, double ya, double za) {
    }

    @Override
    public boolean isPushedByFluid() {
        return false;
    }

    @Override
    public boolean ignoreExplosion(Explosion explosion) {
        return true;
    }

    @Override
    public boolean canBeAffected(MobEffectInstance effect) {
        return false;
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource damageSource) {
        return false;
    }

    // ------------------------------------------------------------------ talk

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (this.showcaseMode || hand != InteractionHand.MAIN_HAND || !player.getItemInHand(hand).isEmpty()) {
            return super.mobInteract(player, hand);
        }
        if (player instanceof ServerPlayer sp && this.talkCooldown <= 0) {
            this.talkCooldown = NpcKind.GUARD_TALK_COOLDOWN;
            getNavigation().stop();
            lookAt(player, 30f, 30f);
            setYHeadRot(getYRot());
            sp.sendSystemMessage(Component.translatable("message.bleachmod.royal_guard.say", getDisplayName(),
                    Component.translatable("message.bleachmod.royal_guard." + kind().id + "." + nextLine())));
        }
        return InteractionResult.SUCCESS;
    }

    /** A random line number (1-based), never the one said last. */
    private int nextLine() {
        int n = NpcKind.GUARD_LINES;
        int line = 1 + getRandom().nextInt(n);
        if (line == this.lastLine && n > 1) line = line % n + 1;
        this.lastLine = line;
        return line;
    }

    // ------------------------------------------------------------------ showcase

    @Override
    public List<String> showcaseAnimations() {
        return new ArrayList<>(List.of(Anim.IDLE, Anim.WALK));
    }
}
