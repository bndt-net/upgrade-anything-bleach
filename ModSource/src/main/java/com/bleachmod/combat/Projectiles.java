package com.bleachmod.combat;

import org.jspecify.annotations.Nullable;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * Public factory for the mod's projectiles. Other lanes (e.g. Hollows firing Cero, acid or leech bombs) call these;
 * they do nothing and return null on the client.
 */
public final class Projectiles {
    /** Fires {@code kind} from the shooter's eyes the way it is looking. */
    public static @Nullable BleachProjectile shoot(LivingEntity shooter, ProjectileKind kind, float damage, float speed) {
        return shoot(shooter, kind, damage, speed, shooter.getLookAngle());
    }

    /** Fires {@code kind} from the shooter's eyes towards the middle of {@code target}, arcing lobbed kinds so they land on it. */
    public static @Nullable BleachProjectile shootAt(LivingEntity shooter, ProjectileKind kind, float damage, float speed, Entity target) {
        Vec3 from = new Vec3(shooter.getX(), shooter.getEyeY() - 0.1, shooter.getZ());
        Vec3 to = new Vec3(target.getX(), target.getY(0.5), target.getZ());
        Vec3 aim = to.subtract(from);
        if (kind.gravity > 0 && speed > 0) {
            // Lobbed kinds: aim above the target by the distance the shot will fall on the way.
            double ticks = aim.length() / speed;
            aim = aim.add(0, 0.5 * kind.gravity * ticks * ticks, 0);
        }
        return shoot(shooter, kind, damage, speed, aim);
    }

    /**
     * Fires {@code kind} from the shooter's eyes the way it is looking, at {@code size} times its normal size (drawn shot,
     * trail, burst and crater; see {@link BleachProjectile#setSize}). Set before the spawn, so clients get it with the shot.
     */
    public static @Nullable BleachProjectile shoot(LivingEntity shooter, ProjectileKind kind, float damage, float speed, float size) {
        return shoot(shooter, kind, damage, speed, shooter.getLookAngle(), size);
    }

    /** Fires {@code kind} from the shooter's eyes along {@code direction} (any length). */
    public static @Nullable BleachProjectile shoot(LivingEntity shooter, ProjectileKind kind, float damage, float speed, Vec3 direction) {
        return shoot(shooter, kind, damage, speed, direction, 1f);
    }

    private static @Nullable BleachProjectile shoot(LivingEntity shooter, ProjectileKind kind, float damage, float speed, Vec3 direction,
                                                    float size) {
        if (!(shooter.level() instanceof ServerLevel level) || direction.lengthSqr() < 1.0E-6) {
            return null;
        }
        if (isCero(kind) && CombatHooks.sealed(shooter)) {
            // Sealed (Sekkiseki Dagger) or Bound (Sekkiseki Cuffs): no Cero, whoever fires it (Design/Expansion.md 9.1).
            return null;
        }
        BleachProjectile projectile = new BleachProjectile(shooter, kind, damage);
        projectile.setSize(size);
        projectile.shoot(direction.x, direction.y, direction.z, speed, 0f);
        level.addFreshEntity(projectile);
        return projectile;
    }

    /**
     * Fires a projectile that carries a real stack (its kind comes from the stack's item: a Ginto, a Seele Schneider,
     * a block for Soul Pull) from {@code from} along {@code direction}. Pass null as {@code from} for the shooter's eyes.
     */
    public static @Nullable BleachProjectile shootStack(LivingEntity shooter, ItemStack carried, float damage, float speed,
                                                        @Nullable Vec3 from, Vec3 direction) {
        if (!(shooter.level() instanceof ServerLevel level) || direction.lengthSqr() < 1.0E-6 || carried.isEmpty()) {
            return null;
        }
        BleachProjectile projectile = from == null ? new BleachProjectile(shooter, carried, damage)
                : new BleachProjectile(shooter, from, carried, damage);
        projectile.shoot(direction.x, direction.y, direction.z, speed, 0f);
        level.addFreshEntity(projectile);
        return projectile;
    }

    /** The Cero family: what Sealed and Bound shut off. */
    public static boolean isCero(ProjectileKind kind) {
        return kind == ProjectileKind.CERO || kind == ProjectileKind.CERO_GREEN || kind == ProjectileKind.CERO_BLACK
                || kind == ProjectileKind.BALA || kind == ProjectileKind.GRAN_REY_CERO;
    }

    private Projectiles() {
    }
}
