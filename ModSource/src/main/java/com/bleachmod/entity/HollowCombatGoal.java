package com.bleachmod.entity;

import java.util.EnumSet;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;

/**
 * The one fighting goal every Hollow uses: chase, melee, signature moves and ranged shots (Cero charge-up then fire).
 * Which of them a Hollow has comes from its {@link HollowKind}; the moves themselves are in {@link HollowMoves}.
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
        if (this.mob.charging > 0) {
            this.mob.charging = 0;
            this.mob.playAnim(HollowEntity.ANIM_NONE, 0);
        }
        this.mob.dashing = 0;
        this.mob.leaping = 0;
    }

    @Override
    public void tick() {
        LivingEntity target = this.mob.getTarget();
        if (target == null || !(this.mob.level() instanceof ServerLevel level)) return;
        HollowKind k = this.mob.kind();
        this.mob.getLookControl().setLookAt(target, 30f, 30f);

        // A roar holds the Hollow still (misc.roar).
        if (this.mob.anim() == HollowEntity.ANIM_ROAR) {
            this.mob.getNavigation().stop();
            return;
        }
        // A charge-up in progress roots the Hollow until it fires.
        if (this.mob.charging > 0) {
            this.mob.getNavigation().stop();
            HollowMoves.chargeEffects(this.mob, level);
            if (--this.mob.charging == 0) {
                HollowMoves.fireShot(this.mob, target, level);
                this.mob.shotCooldown = k.shotCooldown;
                if (k.shot != HollowKind.Shot.WATER_SLASH) this.mob.playAnim(HollowEntity.ANIM_CAST, 8);
            }
            return;
        }
        // Charges, rushes and leaps steer themselves.
        if (this.mob.dashing > 0) {
            HollowMoves.tickDash(this.mob, target, level);
            return;
        }
        if (this.mob.leaping > 0) {
            HollowMoves.tickLeap(this.mob, target, level);
            return;
        }

        double dist = this.mob.distanceTo(target);
        boolean sees = this.mob.getSensing().hasLineOfSight(target);

        if (this.mob.specialCooldown <= 0 && HollowMoves.trySpecial(this.mob, target, dist, sees, level)) {
            this.mob.specialCooldown = HollowKind.SPECIAL_COOLDOWN + this.mob.getRandom().nextInt(40);
            return;
        }
        if (k.shot != HollowKind.Shot.NONE && this.mob.shotCooldown <= 0 && sees
                && dist >= HollowKind.SHOT_MIN && dist <= HollowKind.SHOT_MAX && !sealedShot(k)) {
            this.mob.charging = Math.max(1, k.chargeTicks);
            this.mob.playAnim(k.shot == HollowKind.Shot.WATER_SLASH ? HollowEntity.ANIM_SPECIAL : HollowEntity.ANIM_CAST, k.chargeTicks + 8);
            this.mob.getNavigation().stop();
            return;
        }

        approach(target, dist);

        if (this.mob.meleeCooldown <= 0 && this.mob.isWithinMeleeAttackRange(target) && sees) {
            this.mob.meleeCooldown = k.meleeCooldown;
            this.mob.playAnim(k.has(HollowKind.Special.CONSTRICT) ? HollowEntity.ANIM_SPECIAL : HollowEntity.ANIM_STRIKE, 10);
            this.mob.swingForAttack(InteractionHand.MAIN_HAND);
            this.mob.doHurtTarget(level, target);
        }
    }

    /** Spirit shots (Cero, Harribel's water) cannot be fired from inside Sekkiseki range; spit and leech bombs can. */
    private boolean sealedShot(HollowKind k) {
        if (k.shot == HollowKind.Shot.ACID_SPIT || k.shot == HollowKind.Shot.LEECH_BOMB) return false;
        if (!SpiritSense.sealed(this.mob)) return false;
        this.mob.shotCooldown = 20; // look again in a second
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
