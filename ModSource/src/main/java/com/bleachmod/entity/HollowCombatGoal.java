package com.bleachmod.entity;

import java.util.EnumSet;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;

import com.bleachmod.entity.HollowKind.Move;

/**
 * The one fighting goal every Hollow uses: chase, attacks and the attack in progress. Which attacks a Hollow has comes
 * from its {@link HollowKind} (Design/MobAttacks.md); the attacks themselves are in {@link HollowMoves}.
 *
 * <p>Order of choice each tick: the move in progress (nothing else while it runs); a signature (a boss picks between
 * its two, never the same twice in a row while the other is ready); the Cero; then chase and the regular attack.
 */
final class HollowCombatGoal extends Goal {
    private final HollowEntity mob;
    private int repath;

    HollowCombatGoal(HollowEntity mob) {
        this.mob = mob;
        setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        LivingEntity t = this.mob.getTarget();
        return t != null && t.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() && this.mob.isWithinHome(this.mob.getTarget().blockPosition());
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void stop() {
        this.mob.getNavigation().stop();
        HollowMoves.cancel(this.mob);
    }

    @Override
    public void tick() {
        LivingEntity target = this.mob.getTarget();
        if (target == null || !(this.mob.level() instanceof ServerLevel level)) return;
        HollowKind k = this.mob.kind();

        // The attack in progress: no walking, no other attack until it ends.
        if (this.mob.move != null) {
            if (this.mob.move.move.timing != HollowKind.Timing.MOTION) this.mob.getLookControl().setLookAt(target, 30f, 30f);
            HollowMoves.tickMove(this.mob, level);
            return;
        }
        this.mob.getLookControl().setLookAt(target, 30f, 30f);
        // A roar holds the Hollow still (misc.roar).
        if (this.mob.anim() == HollowEntity.ANIM_ROAR) {
            this.mob.getNavigation().stop();
            return;
        }

        boolean sees = this.mob.getSensing().hasLineOfSight(target);
        // A new attack waits for the last animation to finish, so the same one played twice restarts on the client.
        boolean free = this.mob.anim() == HollowEntity.ANIM_NONE || this.mob.anim() == HollowEntity.ANIM_HURT;

        if (free && trySignature(k, target, sees, level)) return;
        if (free && k.shot == HollowKind.Shot.CERO && this.mob.shotCooldown <= 0) {
            if (HollowMoves.usable(this.mob, Move.CERO, target, sees)) {
                HollowMoves.start(this.mob, Move.CERO, target, level);
                this.mob.shotCooldown = k.shotCooldown; // set again when it fires
                return;
            }
            if (sees && SpiritSense.sealed(this.mob)) this.mob.shotCooldown = 20; // Sekkiseki: look again in a second
        }

        approach(target, this.mob.distanceTo(target));

        if (this.mob.meleeCooldown > 0 || !sees || !free || !this.mob.isWithinMeleeAttackRange(target)) return;
        Move regular = k.regular();
        if (regular != null) {
            // A Vasto Lorde's regular attack: a short wind-up, then the cut lands if the target is still there.
            this.mob.meleeCooldown = Math.max(k.meleeCooldown, regular.timing.anim + 4);
            HollowMoves.start(this.mob, regular, target, level);
        } else {
            this.mob.meleeCooldown = k.meleeCooldown;
            this.mob.playAnim(HollowEntity.ANIM_STRIKE, 10);
            this.mob.swingForAttack(InteractionHand.MAIN_HAND);
            this.mob.doHurtTarget(level, target);
        }
    }

    /** Starts a signature if one is ready and fits; true if one started. */
    private boolean trySignature(HollowKind k, LivingEntity target, boolean sees, ServerLevel level) {
        Move a = k.signature(), b = k.signature2();
        if (a == null) return false;
        boolean aReady = this.mob.specialCooldown <= 0;
        if (b == null) {
            if (!aReady || !HollowMoves.usable(this.mob, a, target, sees)) return false;
            HollowMoves.start(this.mob, a, target, level);
            this.mob.specialCooldown = a.cooldown + this.mob.getRandom().nextInt(HollowKind.COOLDOWN_JITTER);
            return true;
        }
        // A boss: each signature has its own cooldown; the one used last waits only while the other is ready, that is
        // off cooldown and usable right now (in range, in sight), so a boss is never left with neither.
        boolean aUsable = aReady && HollowMoves.usable(this.mob, a, target, sees);
        boolean bUsable = this.mob.special2Cooldown <= 0 && HollowMoves.usable(this.mob, b, target, sees);
        boolean aOk = aUsable && !(this.mob.lastSignature == a && bUsable);
        boolean bOk = bUsable && !(this.mob.lastSignature == b && aUsable);
        Move pick = aOk && bOk ? (this.mob.getRandom().nextBoolean() ? a : b) : aOk ? a : bOk ? b : null;
        if (pick == null) return false;
        HollowMoves.start(this.mob, pick, target, level);
        int cd = pick.cooldown + this.mob.getRandom().nextInt(HollowKind.COOLDOWN_JITTER);
        if (pick == a) {
            this.mob.specialCooldown = cd;
            this.mob.special2Cooldown = Math.max(this.mob.special2Cooldown, HollowKind.BOSS_SIGNATURE_GAP);
        } else {
            this.mob.special2Cooldown = cd;
            this.mob.specialCooldown = Math.max(this.mob.specialCooldown, HollowKind.BOSS_SIGNATURE_GAP);
        }
        this.mob.lastSignature = pick;
        return true;
    }

    private void approach(LivingEntity target, double dist) {
        HollowKind k = this.mob.kind();
        if (k.flies()) {
            // Hover above the target and dive in when the claws are ready.
            double lift = this.mob.meleeCooldown <= 0 || k.shot == HollowKind.Shot.NONE ? 0.5 : 3.5;
            this.mob.getMoveControl().setWantedPosition(target.getX(), target.getY() + lift, target.getZ(), 1.2);
            return;
        }
        if (k.colossal()) {
            // Too big to path: walk straight at the target.
            if (dist > 2.0) this.mob.getMoveControl().setWantedPosition(target.getX(), target.getY(), target.getZ(), 1.0);
            return;
        }
        if (--this.repath <= 0 || this.mob.getNavigation().isDone()) {
            this.repath = 4 + this.mob.getRandom().nextInt(6);
            this.mob.getNavigation().moveTo(target, dist > 10 ? 1.2 : 1.0);
        }
    }
}
