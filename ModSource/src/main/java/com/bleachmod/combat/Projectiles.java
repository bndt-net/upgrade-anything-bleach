package com.bleachmod.combat;

import java.util.function.Predicate;

import org.jspecify.annotations.Nullable;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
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

    // ------------------------------------------------------------------ one Cero for everyone (Design/MobAttacks.md section 2)

    /**
     * The charge-up of the player's Cero ({@link VfxKind#CERO_CHARGE}) at {@code at}, for {@code ticks}, in {@code rgb}:
     * the same orb, spiral and release flash, its flash landing {@code ticks} from now. Call once when the charge starts.
     * Sent only to players who pass {@code seenBy} (null = all). {@code size} 1 = the player's stage-1 Cero.
     */
    public static void ceroCharge(ServerLevel level, LivingEntity shooter, Vec3 at, Vec3 direction, int ticks, int rgb,
                                  float size, @Nullable Predicate<ServerPlayer> seenBy) {
        if (level == null || at == null || CombatHooks.sealed(shooter)) {
            return;
        }
        Vfx.charge(level, at, direction, VfxKind.CERO_CHARGE, ticks, size, rgb, seenBy);
    }

    /** {@link #ceroCharge} with the player's Gran Rey Cero charge-up ({@link VfxKind#GRAN_REY_CERO_CHARGE}). */
    public static void granReyCeroCharge(ServerLevel level, LivingEntity shooter, Vec3 at, Vec3 direction, int ticks, int rgb,
                                         float size, @Nullable Predicate<ServerPlayer> seenBy) {
        if (level == null || at == null || CombatHooks.sealed(shooter)) {
            return;
        }
        Vfx.charge(level, at, direction, VfxKind.GRAN_REY_CERO_CHARGE, ticks, size, rgb, seenBy);
    }

    /**
     * Fires a Cero that looks like the player's in {@code rgb} (its orb, beam trail, impact and crater dust all tinted)
     * from {@code from} along {@code direction}. {@code size} 1 = the player's stage-1 Cero; it scales the drawn shot, the
     * reach, the burst and the crater as the player's stages do. Null on the client, or when the shooter is Sealed.
     */
    public static @Nullable BleachProjectile shootCero(LivingEntity shooter, @Nullable Vec3 from, Vec3 direction, float damage,
                                                        int rgb, float size) {
        return shootFrom(shooter, ProjectileKind.CERO, from, direction, damage, CombatStats.CERO_SPEED, rgb, size);
    }

    /**
     * The same for a Gran Rey Cero ({@link ProjectileKind#GRAN_REY_CERO}): its banded beam, dome and rings in {@code rgb}.
     * {@code size} 1 = the player's Gran Rey Cero (drawn at {@link PathStats#GRAN_REY_CERO_SIZE}, blast
     * {@link PathStats#GRAN_REY_CERO_BLAST}); both scale with it.
     */
    public static @Nullable BleachProjectile shootGranReyCero(LivingEntity shooter, @Nullable Vec3 from, Vec3 direction,
                                                               float damage, int rgb, float size) {
        float s = Float.isFinite(size) && size > 0 ? size : 1f;
        BleachProjectile shot = shootFrom(shooter, ProjectileKind.GRAN_REY_CERO, from, direction, damage,
                PathStats.GRAN_REY_CERO_SPEED, rgb, PathStats.GRAN_REY_CERO_SIZE * s);
        if (shot != null) {
            shot.setBlast(PathStats.GRAN_REY_CERO_BLAST * s);
            // as the player's: the burst and crater are Gran Rey Cero's own, not grown by the drawn size
            shot.setCrater(WorldDamage.ceroRadius(ProjectileKind.GRAN_REY_CERO, shooter) * s);
        }
        return shot;
    }

    private static @Nullable BleachProjectile shootFrom(LivingEntity shooter, ProjectileKind kind, @Nullable Vec3 from, Vec3 direction,
                                                        float damage, float speed, int rgb, float size) {
        if (!(shooter.level() instanceof ServerLevel level) || direction == null || direction.lengthSqr() < 1.0E-6) {
            return null;
        }
        if (CombatHooks.sealed(shooter)) {
            return null;
        }
        BleachProjectile projectile = from == null ? new BleachProjectile(shooter, kind, damage)
                : new BleachProjectile(shooter, from, new ItemStack(kind.displayItem()), damage);
        projectile.setSize(Float.isFinite(size) && size > 0 ? size : 1f);
        // the player's own colour is no tint at all: the very same red sprite, trail and impact
        projectile.setTint(rgb == (kind == ProjectileKind.GRAN_REY_CERO ? GRAN_REY_RED : PLAYER_CERO_RED) ? -1 : rgb);
        projectile.shoot(direction.x, direction.y, direction.z, speed, 0f);
        level.addFreshEntity(projectile);
        return projectile;
    }

    /** The Hollow player's Cero and Gran Rey Cero colours ({@code Hollow.CERO_RED}, {@code Hollow.GRAN_REY_RED}). */
    private static final int PLAYER_CERO_RED = Hollow.CERO_RED;
    private static final int GRAN_REY_RED = Hollow.GRAN_REY_RED;

    /** The Cero family: what Sealed and Bound shut off. */
    public static boolean isCero(ProjectileKind kind) {
        return kind == ProjectileKind.CERO || kind == ProjectileKind.CERO_GREEN || kind == ProjectileKind.CERO_BLACK
                || kind == ProjectileKind.BALA || kind == ProjectileKind.GRAN_REY_CERO;
    }

    private Projectiles() {
    }
}
