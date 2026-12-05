package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * The four Ginto spells (Design/Expansion.md section 14). Each is its own item ({@link GintoItem}); the empty
 * {@code ginto} is the base tube. Heizen is cast from the hand, Gritz and Wolke are thrown and act where the tube
 * breaks, Sprenger is placed five times on the ground. A non-Quincy gets half of every effect. Nothing here breaks
 * blocks; the user, allies and pets are never hurt. Lang: {@code ginto.bleachmod.<id>}; quest trigger
 * {@code ABILITY ginto_<id>}.
 */
public enum GintoSpell {
    /** A flat blade of light ten blocks long that cuts through everything on it. */
    HEIZEN("heizen"),
    /** A five-point cage that holds the first foe near where it breaks. */
    GRITZ("gritz"),
    /** A cushion: no fall damage inside it for a while, and it eats one Cero. */
    WOLKE("wolke"),
    /** Five placed tubes close a pentagon; a blast inside it three seconds later. */
    SPRENGER("sprenger");

    private final String id;

    GintoSpell(String id) {
        this.id = id;
    }

    public String id() {
        return id;
    }

    public String nameKey() {
        return "ginto.bleachmod." + id;
    }

    /** The spell of a Ginto stack, or null for the empty base tube (or anything else). */
    public static @Nullable GintoSpell of(ItemStack stack) {
        return stack.getItem() instanceof GintoItem ginto ? ginto.spell() : null;
    }

    /** What a thrown tube does where it breaks. Only Gritz and Wolke are thrown. */
    void cast(ServerLevel level, Vec3 pos, @Nullable ServerPlayer thrower) {
        float power = power(thrower);
        switch (this) {
            case GRITZ -> gritz(level, pos, thrower, power);
            case WOLKE -> wolke(level, pos, power);
            default -> {
            }
        }
    }

    /** 1 for a Quincy (or no thrower, or anyone in Creative: {@link Unbound}), half for anyone else. */
    static float power(@Nullable ServerPlayer user) {
        return user == null || Progression.get(user).isQuincy() || Unbound.active(user) ? 1f : PathStats.GINTO_OUTSIDER_FRACTION;
    }

    // ------------------------------------------------------------------ shared

    /**
     * Living things a spell acts on. Players only with a known thrower whom PvP rules allow to hit them
     * ({@link SpiritPressure#pvpAllowed}): with no thrower the damage would be ownerless magic() and skip every opt-in,
     * and Gritz holds without dealing damage, so no hurt call could refuse it.
     */
    private static List<LivingEntity> foes(ServerLevel level, AABB box, @Nullable ServerPlayer thrower) {
        List<LivingEntity> found = new ArrayList<>();
        for (Entity entity : level.getEntities((Entity) null, box, e -> e instanceof LivingEntity && e.isAlive())) {
            if (entity instanceof ServerPlayer victim
                    && (thrower == null || !SpiritPressure.pvpAllowed.test(thrower, victim))) {
                continue;
            }
            if (thrower == null || Techniques.isFoe(thrower, entity)) {
                found.add((LivingEntity) entity);
            }
        }
        return found;
    }

    private static void hurt(ServerLevel level, @Nullable ServerPlayer thrower, LivingEntity target, float amount) {
        if (thrower != null) {
            Techniques.hurt(thrower, target, amount);
        } else {
            target.hurtServer(level, level.damageSources().magic(), amount);
        }
    }

    // ------------------------------------------------------------------ Heizen (from the hand)

    /** The blade of light along the look, stopped by the first solid block (Sekkiseki included). */
    static void heizen(ServerPlayer player) {
        ServerLevel level = player.level();
        Vec3 from = player.getEyePosition();
        Vec3 to = from.add(player.getLookAngle().scale(PathStats.HEIZEN_LENGTH));
        HitResult wall = level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        if (wall.getType() != HitResult.Type.MISS) {
            to = wall.getLocation();
        }
        float damage = PathStats.HEIZEN_DAMAGE * power(player);
        for (LivingEntity target : Techniques.onLine(player, from, to, PathStats.HEIZEN_WIDTH)) {
            Techniques.hurt(player, target, damage);
        }
        Vec3 step = to.subtract(from);
        int points = (int) Math.ceil(step.length() * 3);
        for (int i = 1; i <= points; i++) {
            Vec3 at = from.add(step.scale((double) i / points));
            level.sendParticles(ParticleTypes.END_ROD, at.x, at.y - 0.2, at.z, 1, 0.05, 0.02, 0.05, 0.0);
        }
        level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.BEACON_DEACTIVATE, SoundSource.PLAYERS, 0.8f, 1.8f);
    }

    // ------------------------------------------------------------------ Gritz and Wolke (thrown)

    private static void gritz(ServerLevel level, Vec3 pos, @Nullable ServerPlayer thrower, float power) {
        List<LivingEntity> near = foes(level, new AABB(pos, pos).inflate(PathStats.GRITZ_RADIUS), thrower);
        near.sort(Comparator.comparingDouble(e -> e.position().distanceToSqr(pos)));
        if (!near.isEmpty()) {
            LivingEntity target = near.getFirst();
            int ticks = SpiritPressure.isBoss(target) ? PathStats.GRITZ_BOSS_TICKS : PathStats.GRITZ_TICKS;
            Techniques.applyFreeze(target, Math.max(1, Math.round(ticks * power)), thrower);
            // The five points of the cage around the target.
            double r = Math.max(0.6, target.getBbWidth());
            for (int i = 0; i < 5; i++) {
                double a = Math.PI * 2 * i / 5;
                level.sendParticles(ParticleTypes.END_ROD, target.getX() + Math.cos(a) * r, target.getY(0.5), target.getZ() + Math.sin(a) * r,
                        8, 0.02, target.getBbHeight() / 2, 0.02, 0.0);
            }
        }
        level.playSound(null, pos.x, pos.y, pos.z, SoundEvents.CHAIN_PLACE, SoundSource.PLAYERS, 1f, 1.2f);
    }

    /** A Wolke cushion that can still eat one Cero. */
    private static final class Ward {
        final ResourceKey<Level> dimension;
        final Vec3 centre;
        final double radius;
        final long until;
        boolean spent;

        Ward(ResourceKey<Level> dimension, Vec3 centre, double radius, long until) {
            this.dimension = dimension;
            this.centre = centre;
            this.radius = radius;
            this.until = until;
        }
    }

    private static final List<Ward> WARDS = new ArrayList<>();

    private static void wolke(ServerLevel level, Vec3 pos, float power) {
        long until = level.getGameTime() + Math.max(1, Math.round(PathStats.WOLKE_TICKS * power));
        PathEvents.addCushion(level, pos, PathStats.WOLKE_RADIUS, until);
        WARDS.add(new Ward(level.dimension(), pos, PathStats.WOLKE_RADIUS, until));
        level.sendParticles(ParticleTypes.CLOUD, pos.x, pos.y + 0.5, pos.z, 40, PathStats.WOLKE_RADIUS / 2, 0.4, PathStats.WOLKE_RADIUS / 2, 0.01);
        level.playSound(null, pos.x, pos.y, pos.z, SoundEvents.WOOL_PLACE, SoundSource.PLAYERS, 1f, 0.8f);
    }

    /** True (and the cushion is spent) if a live Wolke cushion holds {@code pos}: a Cero there breaks harmlessly. */
    static boolean absorbCero(ServerLevel level, Vec3 pos) {
        long now = level.getGameTime();
        for (Iterator<Ward> it = WARDS.iterator(); it.hasNext();) {
            Ward ward = it.next();
            if (ward.spent || now > ward.until) {
                it.remove();
                continue;
            }
            if (ward.dimension == level.dimension() && ward.centre.distanceTo(pos) <= ward.radius) {
                ward.spent = true;
                level.sendParticles(ParticleTypes.CLOUD, pos.x, pos.y, pos.z, 30, 0.6, 0.6, 0.6, 0.05);
                level.playSound(null, pos.x, pos.y, pos.z, SoundEvents.WOOL_BREAK, SoundSource.PLAYERS, 1f, 0.6f);
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ Sprenger (placed)

    private record Point(ResourceKey<Level> dimension, Vec3 pos, long at) {
    }

    /** Each player's placed Sprenger points, oldest first. In memory only; expire after a minute. */
    private static final Map<UUID, List<Point>> PLACED = new HashMap<>();

    /** Places one Sprenger point at {@code pos}. Returns true if it was placed (the tube is used up). */
    static boolean placeSprenger(ServerPlayer player, Vec3 pos) {
        ServerLevel level = player.level();
        long now = level.getGameTime();
        List<Point> points = PLACED.computeIfAbsent(player.getUUID(), id -> new ArrayList<>());
        points.removeIf(p -> now - p.at() > PathStats.SPRENGER_EXPIRE_TICKS || p.dimension() != level.dimension());
        if (!points.isEmpty() && points.getFirst().pos().distanceTo(pos) > PathStats.SPRENGER_SPREAD) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.sprenger_far"));
            return false;
        }
        for (Point p : points) {
            if (p.pos().distanceToSqr(pos) < 1) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.sprenger_same"));
                return false;
            }
        }
        points.add(new Point(level.dimension(), pos, now));
        level.sendParticles(ParticleTypes.END_ROD, pos.x, pos.y + 0.5, pos.z, 12, 0.05, 0.5, 0.05, 0.01);
        level.playSound(null, pos.x, pos.y, pos.z, SoundEvents.CHAIN_PLACE, SoundSource.PLAYERS, 0.7f, 1.6f);
        if (points.size() < PathStats.SPRENGER_POINTS) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.sprenger_placed", points.size(), PathStats.SPRENGER_POINTS));
            return true;
        }
        List<Vec3> pentagon = new ArrayList<>();
        for (Point p : points) {
            pentagon.add(p.pos());
        }
        PLACED.remove(player.getUUID());
        player.sendOverlayMessage(Component.translatable("message.bleachmod.quincy.sprenger_closed"));
        float damage = PathStats.SPRENGER_DAMAGE * power(player);
        UUID user = player.getUUID();
        Delayed.repeat(0, 10, PathStats.SPRENGER_FUSE_TICKS / 10, i -> {
            for (Vec3 corner : pentagon) {
                level.sendParticles(ParticleTypes.END_ROD, corner.x, corner.y + 0.2, corner.z, 6, 0.05, 1.0, 0.05, 0.02);
            }
        });
        Delayed.after(PathStats.SPRENGER_FUSE_TICKS, () -> {
            ServerPlayer owner = level.getServer().getPlayerList().getPlayer(user);
            sprengerBlast(level, pentagon, owner != null && owner.level() == level ? owner : null, damage);
        });
        return true;
    }

    private static void sprengerBlast(ServerLevel level, List<Vec3> corners, @Nullable ServerPlayer owner, float damage) {
        Vec3 centre = Vec3.ZERO;
        double minY = Double.MAX_VALUE;
        double maxY = -Double.MAX_VALUE;
        for (Vec3 c : corners) {
            centre = centre.add(c);
            minY = Math.min(minY, c.y);
            maxY = Math.max(maxY, c.y);
        }
        Vec3 mid = centre.scale(1.0 / corners.size());
        // The pentagon's corners in order around their centre, so the polygon does not cross itself.
        List<Vec3> ring = new ArrayList<>(corners);
        ring.sort(Comparator.comparingDouble(c -> Math.atan2(c.z - mid.z, c.x - mid.x)));
        AABB box = new AABB(mid, mid).inflate(PathStats.SPRENGER_SPREAD + 1, 0, PathStats.SPRENGER_SPREAD + 1)
                .setMinY(minY - PathStats.SPRENGER_HEIGHT).setMaxY(maxY + PathStats.SPRENGER_HEIGHT);
        for (LivingEntity target : foes(level, box, owner)) {
            if (inside(ring, target.getX(), target.getZ())) {
                hurt(level, owner, target, damage);
            }
        }
        for (int i = 0; i < ring.size(); i++) {
            Vec3 a = ring.get(i);
            Vec3 b = ring.get((i + 1) % ring.size());
            for (int s = 0; s <= 6; s++) {
                Vec3 at = a.lerp(b, s / 6.0);
                level.sendParticles(ParticleTypes.END_ROD, at.x, at.y + 0.3, at.z, 2, 0.05, 0.2, 0.05, 0.02);
            }
        }
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, mid.x, mid.y + 1, mid.z, 1, 0, 0, 0, 0);
        TerrainMarks.sprenger(level, owner, mid);
        level.playSound(null, mid.x, mid.y, mid.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 4f, 0.8f);
    }

    /** Even-odd test on the horizontal plane. */
    private static boolean inside(List<Vec3> ring, double x, double z) {
        boolean in = false;
        for (int i = 0, j = ring.size() - 1; i < ring.size(); j = i++) {
            Vec3 a = ring.get(i);
            Vec3 b = ring.get(j);
            if ((a.z > z) != (b.z > z) && x < (b.x - a.x) * (z - a.z) / (b.z - a.z) + a.x) {
                in = !in;
            }
        }
        return in;
    }

    static void forget(UUID player) {
        PLACED.remove(player);
    }
}
