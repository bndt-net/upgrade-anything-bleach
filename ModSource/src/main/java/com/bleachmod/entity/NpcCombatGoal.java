package com.bleachmod.entity;

import java.util.EnumSet;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

/** The fight loop of every NPC: poses, charge-ups, signature moves, ranged shots, approach (or keep away, or fly), melee. */
final class NpcCombatGoal extends Goal {
    private final NpcEntity npc;
    private int repath;

    NpcCombatGoal(NpcEntity npc) {
        this.npc = npc;
        setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        LivingEntity t = this.npc.getTarget();
        return t != null && t.isAlive() && this.npc.kind().role != NpcKind.Role.KOTOTSU;
    }

    @Override
    public boolean canContinueToUse() {
        return canUse();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void stop() {
        this.npc.getNavigation().stop();
        this.npc.charging = 0;
        this.npc.burstShots = 0;
        this.npc.leaping = 0;
        if (this.npc.shotCooldown > 1000) this.npc.shotCooldown = 40;
    }

    @Override
    public void tick() {
        LivingEntity target = this.npc.getTarget();
        if (target == null || !(this.npc.level() instanceof ServerLevel level)) return;
        NpcKind k = this.npc.kind();
        this.npc.getLookControl().setLookAt(target, 30f, 30f);

        if (this.npc.posing()) {
            this.npc.getNavigation().stop();
            return;
        }
        if (this.npc.charging > 0) {
            this.npc.getNavigation().stop();
            if (--this.npc.charging == 0) {
                NpcMoves.fireCharged(this.npc, target, level);
                this.npc.shotCooldown = NpcMoves.shotCooldown(this.npc);
            }
            return;
        }
        if (this.npc.burstShots > 0) {
            if (this.npc.tickCount % 3 == 0) NpcMoves.burst(this.npc, target, level);
            if (this.npc.burstShots == 0) this.npc.shotCooldown = NpcMoves.shotCooldown(this.npc);
        }
        if (this.npc.leaping > 0) {
            this.npc.leaping--;
            if (this.npc.isWithinMeleeAttackRange(target)) {
                this.npc.doHurtTarget(level, target);
                this.npc.meleeCooldown = k.meleeCooldown;
                this.npc.leaping = 0;
            } else if (this.npc.leaping < 16 && this.npc.onGround()) {
                this.npc.leaping = 0;
            }
            return;
        }

        double dist = this.npc.distanceTo(target);
        boolean sees = this.npc.getSensing().hasLineOfSight(target);

        if (this.npc.specialCooldown <= 0 && NpcMoves.trySpecial(this.npc, target, dist, sees, level)) {
            this.npc.specialCooldown = NpcKind.SPECIAL_COOLDOWN + this.npc.getRandom().nextInt(40);
            return;
        }
        if (this.npc.shotCooldown <= 0 && sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.SHOT_MAX
                && this.npc.burstShots == 0 && SpiritSense.sealed(this.npc)) {
            this.npc.shotCooldown = 20; // Sekkiseki: no spirit shots from inside its range; look again in a second
        } else if (this.npc.shotCooldown <= 0 && sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.SHOT_MAX
                && this.npc.burstShots == 0 && NpcMoves.tryShot(this.npc, target, dist, level)) {
            if (this.npc.charging <= 0 && this.npc.burstShots == 0) this.npc.shotCooldown = NpcMoves.shotCooldown(this.npc);
            else this.npc.shotCooldown = Integer.MAX_VALUE / 2; // set when the charge or burst ends
            return;
        }

        approach(target, dist);

        if (this.npc.meleeCooldown <= 0 && this.npc.isWithinMeleeAttackRange(target) && sees) {
            this.npc.meleeCooldown = k.meleeCooldown;
            this.npc.playAnim(Anim.A_STRIKE, 10);
            this.npc.swingForAttack(InteractionHand.MAIN_HAND);
            this.npc.doHurtTarget(level, target);
        }
    }

    private void approach(LivingEntity target, double dist) {
        NpcKind k = this.npc.kind();
        if (k.flies(this.npc.phase())) {
            // Hover above the target; dive in when the blade is ready.
            double lift = this.npc.meleeCooldown <= 0 ? 0.5 : NpcKind.HOVER_HEIGHT;
            Vec3 want = target.position().add(0, lift, 0);
            if (!this.npc.isWithinHome(want)) want = Vec3.atBottomCenterOf(this.npc.getHomePosition()).add(0, NpcKind.HOVER_HEIGHT, 0);
            Vec3 to = want.subtract(this.npc.position());
            double speed = this.npc.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED) * 1.5;
            Vec3 v = to.lengthSqr() > speed * speed ? to.normalize().scale(speed) : to;
            this.npc.setDeltaMovement(this.npc.getDeltaMovement().scale(0.5).add(v.scale(0.5)));
            return;
        }
        if (k == NpcKind.CAPTAIN_BYAKUYA && this.npc.phase() < 2 && dist < NpcKind.BYAKUYA_KEEP_AWAY) {
            // Keeps his distance.
            Vec3 away = this.npc.position().subtract(target.position()).multiply(1, 0, 1).normalize().scale(4);
            Vec3 dest = this.npc.position().add(away);
            if (this.npc.isWithinHome(dest)) this.npc.getNavigation().moveTo(dest.x, dest.y, dest.z, 1.2);
            return;
        }
        if (!this.npc.isWithinHome(target.blockPosition())) {
            // Never leave the post / hall: wait at the edge.
            if (!this.npc.isWithinHome()) {
                Vec3 home = Vec3.atBottomCenterOf(this.npc.getHomePosition());
                this.npc.getNavigation().moveTo(home.x, home.y, home.z, 1.0);
            } else {
                this.npc.getNavigation().stop();
            }
            return;
        }
        if (--this.repath <= 0 || this.npc.getNavigation().isDone()) {
            this.repath = 4 + this.npc.getRandom().nextInt(6);
            this.npc.getNavigation().moveTo(target, dist > 10 ? 1.2 : 1.0);
        }
    }
}
