package com.bleachmod.entity;

import com.bleachmod.combat.BleachProjectile;
import com.bleachmod.combat.CombatStats;
import com.bleachmod.combat.ProjectileKind;
import com.bleachmod.combat.Projectiles;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * The ONLY place the entity lane touches the Combat lane's projectiles (Cero red / green / black, acid spit, leech
 * bomb). Everything else calls {@link #fire}. The projectile itself (flight, hit, poison, burst, leech heal, never
 * hurting other Hollows) is Combat's {@link BleachProjectile}; this class only chooses the kind, speed and sound.
 */
public final class HollowProjectiles {
    private HollowProjectiles() {
    }

    /** Fires one ranged shot from {@code from} at the target. Server side. */
    public static void fire(HollowEntity shooter, LivingEntity target, HollowKind.Shot shot, float damage, Vec3 from) {
        if (!(shooter.level() instanceof ServerLevel level)) return;
        ProjectileKind kind = kindOf(shot);
        if (kind == null) return;
        boolean cero = kind == ProjectileKind.CERO || kind == ProjectileKind.CERO_GREEN || kind == ProjectileKind.CERO_BLACK;
        float speed = cero ? CombatStats.CERO_SPEED : HollowKind.LOB_SPEED;
        BleachProjectile projectile = Projectiles.shootAt(shooter, kind, damage, speed, target);
        if (projectile == null) return;
        projectile.setPos(from.x, from.y, from.z);
        CreatureSounds.Cue cue = cero ? CreatureSounds.Cue.CERO_FIRE_CUE
                : kind == ProjectileKind.LEECH_BOMB ? CreatureSounds.Cue.LEECH_BOMB : CreatureSounds.Cue.ACID_SPIT;
        // A Cero carries as far as the shooter's voice (a Gillian's is heard from far away).
        CreatureSounds.play(shooter, shooter.getX(), shooter.getY(), shooter.getZ(), cue,
                cero ? Math.max(1.25f, CreatureSounds.hollow(shooter.kind()).volume()) : 1f, 1f);
    }

    private static ProjectileKind kindOf(HollowKind.Shot shot) {
        return switch (shot) {
            case CERO -> ProjectileKind.CERO;
            case CERO_GREEN -> ProjectileKind.CERO_GREEN;
            case CERO_BLACK -> ProjectileKind.CERO_BLACK;
            case ACID_SPIT -> ProjectileKind.ACID_SPIT;
            case LEECH_BOMB -> ProjectileKind.LEECH_BOMB;
            case NONE, WATER_SLASH -> null;
        };
    }
}
