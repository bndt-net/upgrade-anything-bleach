package com.bleachmod.entity;

import java.util.EnumSet;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

/**
 * The fight loop of every NPC: poses, the move in progress ({@link NpcEntity.Move}: wind-up, hit, recovery), signature
 * moves, the odd ranged shot, approach (or keep away, or fly), and the regular blow. Design/MobAttacks.md section 1.
 */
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
        this.npc.cancelMove(); // lost the target: the move goes without its hit
    }

    @Override
    public void tick() {
        LivingEntity target = this.npc.getTarget();
        if (target == null || !(this.npc.level() instanceof ServerLevel level)) return;
        NpcKind k = this.npc.kind();

        if (this.npc.posing()) {
            this.npc.cancelMove();
            this.npc.getNavigation().stop();
            this.npc.getLookControl().setLookAt(target, 30f, 30f);
            return;
        }
        double dist = this.npc.distanceTo(target);
        NpcEntity.Move m = this.npc.move;
        if (m != null) {
            if (m.mobile) this.npc.getLookControl().setLookAt(target, 30f, 30f);
            else this.npc.getLookControl().setLookAt(m.aimPoint.x, m.aimPoint.y + target.getBbHeight() * 0.5, m.aimPoint.z, 30f, 30f);
            if (this.npc.tickMove(level)) {
                if (m.mobile) {
                    approach(target, dist);
                } else if (!m.motion) {
                    // Signatures: no walking during the wind-up; a flier hangs in the air.
                    this.npc.getNavigation().stop();
                    if (k.flies(this.npc.phase())) this.npc.setDeltaMovement(this.npc.getDeltaMovement().scale(0.5));
                }
                return;
            }
        }
        this.npc.getLookControl().setLookAt(target, 30f, 30f);
        boolean sees = this.npc.getSensing().hasLineOfSight(target);

        if (NpcMoves.trySignature(this.npc, target, dist, sees, level)) return;
        if (this.npc.shotCooldown <= 0 && sees && dist >= NpcKind.SHOT_MIN && dist <= NpcKind.SHOT_MAX
                && NpcMoves.tryShot(this.npc, target, level)) {
            this.npc.shotCooldown = NpcKind.SHOT_COOLDOWN;
            return;
        }

        approach(target, dist);

        if (this.npc.meleeCooldown <= 0 && this.npc.isWithinMeleeAttackRange(target) && sees) {
            this.npc.meleeCooldown = k.meleeCooldown;
            NpcMoves.startStrike(this.npc, target, level);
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
