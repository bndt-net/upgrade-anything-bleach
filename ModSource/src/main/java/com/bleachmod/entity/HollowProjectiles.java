package com.bleachmod.entity;

import com.bleachmod.combat.BleachProjectile;
import com.bleachmod.combat.ProjectileKind;
import com.bleachmod.combat.Projectiles;
import com.bleachmod.combat.WorldDamage;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

/**
 * The ONLY place the entity lane touches the Combat lane's projectiles: the Hollows' Cero (the player's Cero in the
 * Hollow's colour, Design/MobAttacks.md section 2), the acid glob, the leeches and Ulquiorra's javelin. The projectile
 * itself (flight, hit, poison, burst, crater, leech heal, never hurting other Hollows, Sekkiseki) is Combat's
 * {@link BleachProjectile}; this class only chooses the kind, aim, colour, size and sound.
 */
public final class HollowProjectiles {
    private HollowProjectiles() {
    }

    /** The charge-up of this Hollow's Cero at {@code at}, landing its release flash {@code ticks} from now. Server side. */
    public static void ceroCharge(HollowEntity shooter, Vec3 at, Vec3 direction, int ticks) {
        if (!(shooter.level() instanceof ServerLevel level)) return;
        HollowKind k = shooter.kind();
        Projectiles.ceroCharge(level, shooter, at, direction, ticks, k.ceroColor(), HollowMoves.ceroSize(shooter),
                p -> SpiritSense.perceives(p, shooter));
        CreatureSounds.play(shooter, shooter.getX(), shooter.getY(), shooter.getZ(), CreatureSounds.Cue.CERO_CHARGE_CUE,
                Math.max(1.5f, CreatureSounds.hollow(k).volume()), 1f);
    }

    /** Fires this Hollow's Cero from {@code from} along {@code direction}. Server side; nothing if it is Sealed. */
    public static void cero(HollowEntity shooter, Vec3 from, Vec3 direction, float damage) {
        HollowKind k = shooter.kind();
        BleachProjectile shot = Projectiles.shootCero(shooter, from, direction, damage, k.ceroColor(), HollowMoves.ceroSize(shooter));
        if (shot == null) return;
        // Size changes only the look: the burst is the red Cero's and the crater the body's (ceroRadius already grows
        // with a Gillian's height), as Projectiles.shootGranReyCero does.
        shot.setBlast(HollowKind.CERO_BLAST);
        shot.setCrater(WorldDamage.ceroRadius(ProjectileKind.CERO, shooter));
        // A Cero carries as far as the shooter's voice (a Gillian's is heard from far away).
        CreatureSounds.play(shooter, shooter.getX(), shooter.getY(), shooter.getZ(), CreatureSounds.Cue.CERO_FIRE_CUE,
                Math.max(1.25f, CreatureSounds.hollow(k).volume()), 1f);
    }

    /**
     * Lobs a {@code kind} (acid glob, leech) from {@code from} so that it comes down at {@code to} after about
     * {@code flightTicks} ticks (the projectile's own gravity and air drag are allowed for). Server side.
     */
    public static BleachProjectile lob(HollowEntity shooter, ProjectileKind kind, float damage, Vec3 from, Vec3 to, int flightTicks) {
        BleachProjectile p = Projectiles.shoot(shooter, kind, damage, 1f, to.subtract(from));
        if (p == null) return null;
        double g = p.getGravity();
        int t = Math.max(1, flightTicks);
        // Per tick the shot loses g, is slowed by DRAG, then moves: sum the steps for a unit start speed and for gravity alone.
        double unit = 0, fall = 0, v = 0, f = 1;
        for (int i = 0; i < t; i++) {
            f *= DRAG;
            unit += f;
            v = (v - g) * DRAG;
            fall += v;
        }
        Vec3 d = to.subtract(from);
        Vec3 velocity = new Vec3(d.x / unit, (d.y - fall) / unit, d.z / unit);
        p.setPos(from.x, from.y, from.z);
        p.setDeltaMovement(velocity);
        return p;
    }

    /** Ulquiorra's Luz de la Luna: a green javelin from {@code from} along {@code direction}. Server side. */
    public static void javelin(HollowEntity shooter, Vec3 from, Vec3 direction, float damage) {
        BleachProjectile p = Projectiles.shoot(shooter, ProjectileKind.LUZ_DE_LA_LUNA, damage, HollowKind.LUZ_SPEED, direction);
        if (p == null) return;
        p.setPos(from.x, from.y, from.z);
        CreatureSounds.play(shooter, CreatureSounds.Cue.JAVELIN);
    }

    /** Air drag of a thrown projectile in flight (vanilla ThrowableProjectile). */
    private static final double DRAG = 0.99;
}
