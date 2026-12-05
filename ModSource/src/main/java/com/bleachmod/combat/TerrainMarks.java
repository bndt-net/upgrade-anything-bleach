package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FlowerBedBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Which attack changes the world and how, and the shapes it makes. The rules (switches, protected blocks, caps, the queue)
 * are all in {@link WorldDamage}; the numbers in {@link CombatStats} ("Technique marks"). Server side only.
 *
 * <ul>
 * <li>Hyorinmaru: the ice dragon throws up a cluster of leaning ice spikes where it lands and freezes the ground over
 * round them; while the sword is released the ground freezes round the wielder as he walks. Daiguren's Ryusenka: a wide
 * field of ice, big spikes, and a tall pillar round the struck spot that shatters first.</li>
 * <li>Sode no Shirayuki: Tsukishiro raises a round column of ice from its circle, which shatters; Hakuren leaves a frozen
 * wave with ice ridges; Hakka no Togame frosts everything round the wielder white.</li>
 * <li>Raised ice is spirit ice ({@link SpiritIceBlock}): it shatters by itself after a time per technique; frozen water,
 * snow and frozen-over ground last.</li>
 * <li>Getsuga Tensho: a narrow gouge where the crescent meets ground, a slot where it strikes a wall. Tensa Zangetsu's
 * black Getsuga: wider, deeper, longer.</li>
 * <li>Hikotsu Taiho and Jakuho Raikoben: craters (the Raikoben's the largest in the mod).</li>
 * <li>Ryujin Jakka's flame wave: scorches its path and where it lands, with some fire. Kyokujitsujin: a clean deep slit,
 * its walls scorched and glowing (magma), no flames.</li>
 * <li>Senbonzakura (Scatter, Kageyoshi, Senkei): shreds soft blocks only and leaves pink petals on the ground.</li>
 * <li>Zabimaru's whip: chips a line where it lands. Shinso: a clean bore through a thin wall.</li>
 * <li>Kido: Shakkaho and Nake leave small craters (Nake's Bankai blast a larger one); Byakurai scorches where it
 * strikes; Sokatsui's blue fire scorches its cone without flames.</li>
 * <li>Second sword techniques: Getsuga Jujisho cuts an X into the ground; Sennen Hyoro raises a ring of leaning ice
 * pillars; Higa Zekko pits the spot; Jokaku Enjo scorches a ring and may light it; Tenchi Kaijin slits its whole line;
 * Shunko scorches round the wielder; Gokei shreds like Kageyoshi.</li>
 * <li>Fullbring: the Bringer Blade wave cuts a shallow slot; El Directo and La Muerte crater where they land; Dirty
 * Boots cracks a ring round the feet. Quincy: the Sprenger pentagon craters its middle.</li>
 * <li>No mark: Benihime's shield and heal, Flash Sting, Nigeki, Heilig Pfeil and the other Quincy arrows, the first
 * Bringer Blast, Bala, binding Kido, every dash and quick swing. Ceros keep their own craters ({@link WorldDamage#crater}).</li>
 * </ul>
 * NPC bosses that fire the same projectiles (Yamamoto's flame wave, Hitsugaya's dragons) leave the same marks, under the
 * same switches plus mob griefing. The Hollows' and bosses' own moves (entity lane) call the public shapes at the end of
 * this class; their sizes are in {@link CombatStats} with the rest.
 */
public final class TerrainMarks {
    private TerrainMarks() {
    }

    // ================================================================== flying techniques (BleachProjectile)

    /**
     * One tick of a flying technique's trail, from {@code from} to {@code to}. {@code travelled} is how far the shot has
     * flown from where it started, {@code used} how many changes its trail has planned so far. Returns the changes
     * planned this tick.
     */
    static int trail(ServerLevel level, @Nullable Entity owner, ProjectileKind kind, Vec3 from, Vec3 to, double travelled, int used) {
        if (travelled < CombatStats.TRAIL_START) {
            return 0;
        }
        int planned = switch (kind) {
            case GETSUGA -> travelled > CombatStats.GETSUGA_GOUGE_LENGTH || used >= CombatStats.GETSUGA_GOUGE_MAX_BLOCKS ? 0
                    : WorldDamage.carve(level, owner, WorldDamage.slab(from, to, CombatStats.GETSUGA_GOUGE_HALF_WIDTH,
                            CombatStats.GETSUGA_GOUGE_BELOW, CombatStats.GETSUGA_GOUGE_ABOVE),
                    CombatStats.GETSUGA_GOUGE_MAX_BLOCKS - used, from);
            case GETSUGA_BLACK -> travelled > CombatStats.GETSUGA_BLACK_GOUGE_LENGTH || used >= CombatStats.GETSUGA_BLACK_GOUGE_MAX_BLOCKS ? 0
                    : WorldDamage.carve(level, owner, WorldDamage.slab(from, to, CombatStats.GETSUGA_BLACK_GOUGE_HALF_WIDTH,
                            CombatStats.GETSUGA_BLACK_GOUGE_BELOW, CombatStats.GETSUGA_BLACK_GOUGE_ABOVE),
                    CombatStats.GETSUGA_BLACK_GOUGE_MAX_BLOCKS - used, from);
            case FLAME_WAVE -> travelled > CombatStats.FLAME_TRAIL_LENGTH || used >= CombatStats.FLAME_TRAIL_MAX_BLOCKS ? 0
                    : WorldDamage.scorch(level, owner, WorldDamage.slab(from, to, CombatStats.FLAME_TRAIL_HALF_WIDTH,
                            CombatStats.FLAME_TRAIL_BELOW, 0.5), true, CombatStats.FLAME_TRAIL_MAX_BLOCKS - used);
            case ICE_DRAGON -> travelled > CombatStats.ICE_DRAGON_TRAIL_LENGTH || used >= CombatStats.ICE_DRAGON_TRAIL_MAX_BLOCKS ? 0
                    : WorldDamage.freeze(level, owner, WorldDamage.slab(from, to, CombatStats.ICE_DRAGON_TRAIL_HALF_WIDTH,
                            CombatStats.ICE_DRAGON_TRAIL_BELOW, 0.5), dragonFrost(false), CombatStats.ICE_DRAGON_TRAIL_MAX_BLOCKS - used);
            case RYUSENKA -> travelled > CombatStats.RYUSENKA_TRAIL_LENGTH || used >= CombatStats.RYUSENKA_TRAIL_MAX_BLOCKS ? 0
                    : WorldDamage.freeze(level, owner, WorldDamage.slab(from, to, CombatStats.RYUSENKA_TRAIL_HALF_WIDTH,
                            CombatStats.ICE_DRAGON_TRAIL_BELOW, 0.5), dragonFrost(true), CombatStats.RYUSENKA_TRAIL_MAX_BLOCKS - used);
            default -> 0;
        };
        if (used == 0 && planned > 0) {
            trailEffect(level, kind, from, to, travelled);
        }
        return planned;
    }

    /**
     * One effect for a whole trail, when it first marks the ground (never per tick): the cut, scorch or frost along the
     * ground ahead, at the middle of what is left of the trail.
     */
    private static void trailEffect(ServerLevel level, ProjectileKind kind, Vec3 from, Vec3 to, double travelled) {
        double length = switch (kind) {
            case GETSUGA -> CombatStats.GETSUGA_GOUGE_LENGTH;
            case GETSUGA_BLACK -> CombatStats.GETSUGA_BLACK_GOUGE_LENGTH;
            case FLAME_WAVE -> CombatStats.FLAME_TRAIL_LENGTH;
            case ICE_DRAGON -> CombatStats.ICE_DRAGON_TRAIL_LENGTH;
            case RYUSENKA -> CombatStats.RYUSENKA_TRAIL_LENGTH;
            default -> 0;
        };
        Vec3 dir = to.subtract(from);
        if (dir.lengthSqr() < 1.0E-6 || length <= travelled) {
            return;
        }
        dir = dir.normalize();
        double half = (length - travelled) / 2;
        Vec3 mid = from.add(dir.scale(half));
        BlockPos foot = ground(level, mid.x, mid.y - 2, mid.z);
        Vec3 at = foot == null ? mid : Vec3.atBottomCenterOf(foot);
        int color = color(kind);
        switch (kind) {
            case GETSUGA, GETSUGA_BLACK -> Vfx.play(level, at, VfxKind.TERRAIN_CUT, dir, (float) half, color);
            case FLAME_WAVE -> {
                Vfx.play(level, at, VfxKind.TERRAIN_SCORCH, Vec3.ZERO, (float) (half / 2), color);
                Vfx.play(level, at, VfxKind.SCORCH_EMBERS, Vec3.ZERO, (float) (half / 2), color);
            }
            default -> Vfx.play(level, at, VfxKind.TERRAIN_FROST, Vec3.ZERO, (float) (half / 2), color);
        }
    }

    /** The spirit colour of a flying technique's marks. */
    private static int color(ProjectileKind kind) {
        return switch (kind) {
            case GETSUGA, GETSUGA_BLACK -> ZanpakutoSpirit.ZANGETSU.color();
            case ICE_DRAGON, RYUSENKA -> ZanpakutoSpirit.HYORINMARU.color();
            case FLAME_WAVE -> ZanpakutoSpirit.RYUJIN_JAKKA.color();
            case HIKOTSU_TAIHO -> ZanpakutoSpirit.ZABIMARU.color();
            case RAIKOBEN_MISSILE -> ZanpakutoSpirit.SUZUMEBACHI.color();
            default -> Vfx.DEFAULT_COLOR;
        };
    }

    /** Broken ground: debris (with a boom from scale 2) and dust, scale = radius / 2. */
    static void debris(ServerLevel level, Vec3 at, double radius, int color) {
        Vfx.play(level, at, VfxKind.TERRAIN_DEBRIS, Vec3.ZERO, (float) (radius / 2), color);
        Vfx.play(level, at, VfxKind.TERRAIN_DUST, Vec3.ZERO, (float) (radius / 2), color);
    }

    /** True if this kind leaves a trail (so the projectile tracks where it has been). */
    static boolean hasTrail(ProjectileKind kind) {
        return switch (kind) {
            case GETSUGA, GETSUGA_BLACK, FLAME_WAVE, ICE_DRAGON, RYUSENKA -> true;
            default -> false;
        };
    }

    private static WorldDamage.Frost dragonFrost(boolean bankai) {
        return bankai
                ? new WorldDamage.Frost(CombatStats.FREEZE_SNOW_CHANCE, CombatStats.RYUSENKA_CRYSTAL_CHANCE, CombatStats.RYUSENKA_ICE_TICKS, true)
                : new WorldDamage.Frost(CombatStats.FREEZE_SNOW_CHANCE, CombatStats.ICE_DRAGON_CRYSTAL_CHANCE, CombatStats.ICE_DRAGON_ICE_TICKS, true);
    }

    /**
     * Where a flying technique bursts. {@code centre} is half a block into what it struck, {@code motion} its last
     * velocity. Ceros are not handled here (their craters stay in {@link BleachProjectile}).
     */
    static void impact(ServerLevel level, @Nullable Entity owner, ProjectileKind kind, Vec3 centre, Vec3 motion, double blast) {
        Vec3 dir = motion.lengthSqr() > 1.0E-6 ? motion.normalize() : Vec3.ZERO;
        int color = color(kind);
        switch (kind) {
            case SHAKKAHO -> crater(level, owner, centre, CombatStats.SHAKKAHO_CRATER, Arts.SHAKKAHO_RED);
            // Nake's Bankai shot carries the Bankai blast (Techniques.nakeBankai), so its crater is the larger one.
            case NAKE -> crater(level, owner, centre, blast >= CombatStats.NAKE_BANKAI_BLAST ? CombatStats.NAKE_BANKAI_CRATER
                    : CombatStats.NAKE_CRATER, ZanpakutoSpirit.BENIHIME.color());
            case LUZ_DE_LA_LUNA -> slot(level, owner, centre, dir, CombatStats.LUZ_IMPACT_DEPTH, CombatStats.LUZ_IMPACT_HALF_WIDTH,
                    CombatStats.LUZ_IMPACT_HALF_WIDTH, color);
            case BRINGER_BLADE -> slot(level, owner, centre, dir, CombatStats.BRINGER_BLADE_IMPACT_DEPTH,
                    CombatStats.BRINGER_BLADE_IMPACT_HALF_WIDTH, CombatStats.BRINGER_BLADE_IMPACT_HALF_HEIGHT, CombatStats.STANCE_BRINGER_COLOR);
            case GETSUGA -> slot(level, owner, centre, dir, CombatStats.GETSUGA_IMPACT_DEPTH, CombatStats.GETSUGA_GOUGE_HALF_WIDTH,
                    CombatStats.GETSUGA_IMPACT_HALF_HEIGHT, color);
            case GETSUGA_BLACK -> slot(level, owner, centre, dir, CombatStats.GETSUGA_BLACK_IMPACT_DEPTH,
                    CombatStats.GETSUGA_BLACK_GOUGE_HALF_WIDTH, CombatStats.GETSUGA_BLACK_IMPACT_HALF_HEIGHT, color);
            case HIKOTSU_TAIHO -> {
                if (WorldDamage.blast(level, owner, centre, CombatStats.HIKOTSU_CRATER) > 0) {
                    debris(level, centre, CombatStats.HIKOTSU_CRATER, color);
                }
            }
            case RAIKOBEN_MISSILE -> {
                if (WorldDamage.blast(level, owner, centre, CombatStats.RAIKOBEN_CRATER) > 0) {
                    debris(level, centre, CombatStats.RAIKOBEN_CRATER, color);
                }
            }
            case FLAME_WAVE -> {
                if (WorldDamage.scorch(level, owner, WorldDamage.sphere(centre, CombatStats.FLAME_IMPACT_RADIUS, 1.0), true,
                        CombatStats.MARK_MAX_BLOCKS) > 0) {
                    float scale = (float) (CombatStats.FLAME_IMPACT_RADIUS / 2);
                    Vfx.play(level, centre, VfxKind.TERRAIN_SCORCH, Vec3.ZERO, scale, color);
                    Vfx.play(level, centre, VfxKind.SCORCH_EMBERS, Vec3.ZERO, scale, color);
                }
            }
            case GRAN_REY_CERO -> {
                // The crater itself is the Cero's (BleachProjectile.burst); its rim is scorched like a black Cero's (VFX.md, "Hollow path").
                double rim = PathStats.GRAN_REY_CERO_CRATER + 1;
                if (WorldDamage.scorch(level, owner, WorldDamage.sphere(centre, rim, 1.0), true, CombatStats.MARK_MAX_BLOCKS) > 0) {
                    float scale = (float) (rim / 2);
                    Vfx.play(level, centre, VfxKind.TERRAIN_SCORCH, Vec3.ZERO, scale, color);
                    Vfx.play(level, centre, VfxKind.SCORCH_EMBERS, Vec3.ZERO, scale, color);
                }
            }
            case ICE_DRAGON -> {
                // Spikes first, so the frost that settles meanwhile never takes a spike's footing.
                spikes(level, owner, centre, CombatStats.ICE_DRAGON_SPIKES, CombatStats.ICE_DRAGON_SPIKE_HEIGHT,
                        CombatStats.ICE_DRAGON_SPIKE_SPREAD, CombatStats.ICE_DRAGON_SPIKE_BASE, CombatStats.ICE_DRAGON_ICE_TICKS);
                if (WorldDamage.freeze(level, owner, WorldDamage.sphere(centre, CombatStats.ICE_DRAGON_FREEZE_RADIUS, 0.75), dragonFrost(false),
                        CombatStats.MARK_MAX_BLOCKS) > 0) {
                    Vfx.play(level, centre, VfxKind.FROST_SPREAD, Vec3.ZERO, (float) (CombatStats.ICE_DRAGON_FREEZE_RADIUS / 4), color);
                }
            }
            case RYUSENKA -> {
                pillar(level, owner, centre, CombatStats.RYUSENKA_PILLAR_RADIUS, CombatStats.RYUSENKA_PILLAR_HEIGHT,
                        CombatStats.RYUSENKA_PILLAR_TICKS);
                spikes(level, owner, centre, CombatStats.RYUSENKA_SPIKES, CombatStats.RYUSENKA_SPIKE_HEIGHT,
                        CombatStats.RYUSENKA_SPIKE_SPREAD, CombatStats.RYUSENKA_SPIKE_BASE, CombatStats.RYUSENKA_ICE_TICKS);
                if (WorldDamage.freeze(level, owner, WorldDamage.disc(centre, CombatStats.RYUSENKA_FIELD_RADIUS, 4, 3), dragonFrost(true),
                        CombatStats.MARK_MAX_BLOCKS) > 0) {
                    Vfx.play(level, centre, VfxKind.FROST_SPREAD, Vec3.ZERO, (float) (CombatStats.RYUSENKA_FIELD_RADIUS / 4), color);
                }
            }
            default -> {
            }
        }
    }

    /** A crescent's slot cut into what it struck: {@code depth} deep along its flight, its width, {@code halfHeight} up and down. */
    private static void slot(ServerLevel level, @Nullable Entity owner, Vec3 centre, Vec3 dir, double depth, double halfWidth,
                             double halfHeight, int color) {
        if (dir == Vec3.ZERO) {
            return; // expired in the air: nothing struck
        }
        Vec3 from = centre.subtract(dir.scale(0.5));
        if (WorldDamage.carve(level, owner, WorldDamage.slab(from, centre.add(dir.scale(depth)), halfWidth, halfHeight, halfHeight),
                CombatStats.MARK_MAX_BLOCKS, from) > 0) {
            Vfx.play(level, centre, VfxKind.TERRAIN_CUT, dir, (float) ((depth + 0.5) / 2), color);
        }
    }

    // ================================================================== ice shapes

    /**
     * The first open spot above solid ground in the column at {@code x, z}, searching from a little above {@code y} down a
     * few blocks; null if there is none (over a chasm, inside a wall).
     */
    private static @Nullable BlockPos ground(ServerLevel level, double x, double y, double z) {
        BlockPos.MutableBlockPos pos = BlockPos.containing(x, y + 2, z).mutable();
        for (int i = 0; i < 9; i++, pos.move(0, -1, 0)) {
            BlockPos below = pos.below();
            if (WorldDamage.replaceableSpot(level.getBlockState(pos))
                    && !level.getBlockState(below).getCollisionShape(level, below).isEmpty()) {
                return pos.immutable();
            }
        }
        return null;
    }

    /**
     * A cluster of {@code count} spikes round {@code centre}: the first in the middle and {@code tallest} high, the rest
     * shorter, up to {@code spread} out, each tapering from {@code base} blocks of radius to a point and leaning outward.
     * They rise one layer a tick and shatter after {@code lifetime}.
     */
    static void spikes(ServerLevel level, @Nullable Entity owner, Vec3 centre, int count, int tallest, double spread, double base,
                       int lifetime) {
        RandomSource random = level.getRandom();
        List<List<BlockPos>> layers = new ArrayList<>();
        BlockPos middle = null;
        double turn = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < count; i++) {
            double angle = turn + Math.PI * 2 * i / Math.max(1, count - 1) + random.nextDouble() * 0.5;
            double out = i == 0 ? 0 : spread * (0.45 + 0.55 * random.nextDouble());
            double bx = centre.x + Math.cos(angle) * out, bz = centre.z + Math.sin(angle) * out;
            BlockPos foot = ground(level, bx, centre.y, bz);
            if (foot == null) {
                continue;
            }
            if (middle == null) {
                middle = foot;
            }
            int height = i == 0 ? tallest : Math.max(2, Mth.floor(tallest * (0.4 + 0.4 * random.nextDouble())));
            double radius = i == 0 ? base : base * 0.7;
            double lean = i == 0 ? CombatStats.SPIKE_LEAN * 0.3 : CombatStats.SPIKE_LEAN;
            double lx = Math.cos(angle) * lean, lz = Math.sin(angle) * lean;
            for (int y = 0; y < height; y++) {
                double r = radius * (1.0 - (double) y / height) + 0.45;
                double cx = foot.getX() + 0.5 + lx * y, cz = foot.getZ() + 0.5 + lz * y;
                addDisc(layers, y, cx, foot.getY() + y, cz, r);
            }
        }
        if (WorldDamage.raise(level, owner, layers, lifetime) > 0 && middle != null) {
            // One eruption for the whole cluster, at its base.
            Vfx.play(level, Vec3.atBottomCenterOf(middle), VfxKind.ICE_ERUPTION, Vec3.ZERO, tallest / 3f, ZanpakutoSpirit.HYORINMARU.color());
        }
    }

    /** A round column of ice {@code radius} wide and {@code height} tall rising from the ground at {@code centre}. */
    static void pillar(ServerLevel level, @Nullable Entity owner, Vec3 centre, double radius, int height, int lifetime) {
        BlockPos foot = ground(level, centre.x, centre.y, centre.z);
        if (foot == null) {
            return;
        }
        List<List<BlockPos>> layers = new ArrayList<>();
        for (int y = 0; y < height; y++) {
            addDisc(layers, y, foot.getX() + 0.5, foot.getY() + y, foot.getZ() + 0.5, radius);
        }
        if (WorldDamage.raise(level, owner, layers, lifetime) > 0) {
            Vfx.play(level, Vec3.atBottomCenterOf(foot), VfxKind.ICE_ERUPTION, Vec3.ZERO, height / 3f, ZanpakutoSpirit.HYORINMARU.color());
        }
    }

    private static void addDisc(List<List<BlockPos>> layers, int layer, double cx, int y, double cz, double r) {
        while (layers.size() <= layer) {
            layers.add(new ArrayList<>());
        }
        List<BlockPos> out = layers.get(layer);
        int span = Mth.ceil(r);
        for (int dx = -span; dx <= span; dx++) {
            for (int dz = -span; dz <= span; dz++) {
                int x = Mth.floor(cx) + dx, z = Mth.floor(cz) + dz;
                double ex = x + 0.5 - cx, ez = z + 0.5 - cz;
                if (ex * ex + ez * ez <= r * r) {
                    BlockPos pos = new BlockPos(x, y, z);
                    if (!out.contains(pos)) {
                        out.add(pos);
                    }
                }
            }
        }
    }

    // ================================================================== Hyorinmaru and Sode no Shirayuki

    /** Hyorinmaru released: the ground round the wielder freezes as he walks. Called every tick from {@link FormEffects}. */
    static void frostStep(ServerPlayer player, int form) {
        if (player.tickCount % CombatStats.FROST_STEP_INTERVAL != 0 || !player.onGround()
                || ZanpakutoItem.spiritOf(player.getMainHandItem()) != ZanpakutoSpirit.HYORINMARU) {
            return;
        }
        double radius = form >= ZanpakutoItem.BANKAI ? CombatStats.FROST_STEP_RADIUS_BANKAI : CombatStats.FROST_STEP_RADIUS_SHIKAI;
        WorldDamage.frostStep(player.level(), player, player.position(), radius, CombatStats.FROST_FILM_CHANCE, CombatStats.FROST_FILM_TICKS);
    }

    /** Tsukishiro: the circle freezes, then a round column of ice rises from it and shatters. */
    static void tsukishiro(ServerPlayer player, ServerLevel level, Vec3 spot) {
        if (WorldDamage.freeze(level, player, WorldDamage.disc(spot, CombatStats.TSUKISHIRO_FREEZE_RADIUS, 2, 3),
                new WorldDamage.Frost(CombatStats.FREEZE_SNOW_CHANCE, 0f, 0, true), CombatStats.MARK_MAX_BLOCKS) > 0) {
            Vfx.play(level, spot, VfxKind.TERRAIN_FROST, Vec3.ZERO, (float) (CombatStats.TSUKISHIRO_FREEZE_RADIUS / 2),
                    ZanpakutoSpirit.SODE_NO_SHIRAYUKI.color());
        }
        pillar(level, player, spot, CombatStats.TSUKISHIRO_RADIUS, CombatStats.TSUKISHIRO_PILLAR_HEIGHT, CombatStats.TSUKISHIRO_PILLAR_TICKS);
    }

    /** Hakuren: the wave of cold freezes its cone and leaves ridges of ice along its path, taller further out. */
    static void hakuren(ServerPlayer player, ServerLevel level) {
        int color = ZanpakutoSpirit.SODE_NO_SHIRAYUKI.color();
        int frozen = WorldDamage.freeze(level, player, WorldDamage.cone(player.getEyePosition(), player.getLookAngle(),
                        CombatStats.HAKUREN_RANGE, CombatStats.HAKUREN_HALF_ANGLE),
                new WorldDamage.Frost(CombatStats.FREEZE_SNOW_CHANCE, CombatStats.HAKUREN_CRYSTAL_CHANCE, CombatStats.SHIRAYUKI_CRYSTAL_TICKS, true),
                CombatStats.MARK_MAX_BLOCKS);
        Vec3 h = player.getLookAngle().multiply(1, 0, 1);
        if (h.lengthSqr() < 1.0E-4) {
            return;
        }
        h = h.normalize();
        Vec3 middle = player.position().add(h.scale(CombatStats.HAKUREN_RANGE / 2));
        if (frozen > 0) {
            Vfx.play(level, middle, VfxKind.TERRAIN_FROST, Vec3.ZERO, (float) (CombatStats.HAKUREN_RANGE / 4), color);
        }
        Vec3 side = new Vec3(-h.z, 0, h.x);
        double half = Math.tan(Math.toRadians(CombatStats.HAKUREN_HALF_ANGLE));
        List<List<BlockPos>> layers = new ArrayList<>();
        for (double d = 3; d <= CombatStats.HAKUREN_RANGE; d += CombatStats.HAKUREN_RIDGE_STEP) {
            int height = Math.max(1, (int) Math.round(CombatStats.HAKUREN_RIDGE_HEIGHT * d / CombatStats.HAKUREN_RANGE));
            double width = d * half * 0.6;
            for (double s = -width; s <= width; s += 1) {
                Vec3 at = player.position().add(h.scale(d)).add(side.scale(s));
                BlockPos foot = ground(level, at.x, player.getY(), at.z);
                if (foot == null) {
                    continue;
                }
                int tall = Math.max(1, height - (int) Math.round(Math.abs(s) / Math.max(1, width) * height * 0.6));
                for (int y = 0; y < tall; y++) {
                    // Each ridge leans with the wave and rises after the ridges nearer the wielder.
                    int layer = (int) d / 2 + y;
                    addDisc(layers, layer, foot.getX() + 0.5 + h.x * CombatStats.SPIKE_LEAN * y, foot.getY() + y,
                            foot.getZ() + 0.5 + h.z * CombatStats.SPIKE_LEAN * y, 0.45);
                }
            }
        }
        if (WorldDamage.raise(level, player, layers, CombatStats.HAKUREN_ICE_TICKS) > 0) {
            Vfx.play(level, middle, VfxKind.ICE_ERUPTION, Vec3.ZERO, CombatStats.HAKUREN_RIDGE_HEIGHT / 3f, color);
        }
    }

    /** Hakka no Togame: everything round the wielder frosts white: snow on all open ground, water iced, fire out. */
    static void hakka(ServerPlayer player, ServerLevel level) {
        if (WorldDamage.freeze(level, player, WorldDamage.disc(player.position(), CombatStats.HAKKA_FREEZE_RADIUS,
                        CombatStats.HAKKA_FREEZE_BELOW, CombatStats.HAKKA_FREEZE_ABOVE),
                new WorldDamage.Frost(CombatStats.HAKKA_SNOW_CHANCE, CombatStats.HAKKA_CRYSTAL_CHANCE, CombatStats.SHIRAYUKI_CRYSTAL_TICKS, false),
                CombatStats.MARK_MAX_BLOCKS) > 0) {
            Vfx.play(level, player.position(), VfxKind.FROST_SPREAD, Vec3.ZERO, (float) (CombatStats.HAKKA_FREEZE_RADIUS / 4),
                    ZanpakutoSpirit.SODE_NO_SHIRAYUKI.color());
        }
    }

    // ================================================================== Ryujin Jakka

    /** Kyokujitsujin: a clean slit along the ground ahead, its walls and floor scorched and glowing; no fire. */
    static void kyokujitsujin(ServerPlayer player, ServerLevel level) {
        Vec3 h = player.getLookAngle().multiply(1, 0, 1);
        if (h.lengthSqr() < 1.0E-4) {
            return; // looking straight up or down: the edge goes nowhere along the ground
        }
        h = h.normalize();
        Vec3 from = player.position().add(h.scale(CombatStats.KYOKUJITSUJIN_CUT_START));
        Vec3 to = from.add(h.scale(CombatStats.KYOKUJITSUJIN_CUT_LENGTH));
        int color = ZanpakutoSpirit.RYUJIN_JAKKA.color();
        Vec3 middle = from.add(h.scale(CombatStats.KYOKUJITSUJIN_CUT_LENGTH / 2));
        if (WorldDamage.carve(level, player, WorldDamage.slab(from, to, CombatStats.KYOKUJITSUJIN_CUT_HALF_WIDTH,
                CombatStats.KYOKUJITSUJIN_CUT_BELOW, CombatStats.KYOKUJITSUJIN_CUT_ABOVE), CombatStats.MARK_MAX_BLOCKS, from) > 0) {
            Vfx.play(level, middle, VfxKind.TERRAIN_CUT, h, (float) (CombatStats.KYOKUJITSUJIN_CUT_LENGTH / 2), color);
        }
        // Queued after the cut: what the cut removes is no longer there to scorch, so only the walls and floor change.
        if (WorldDamage.scorch(level, player, WorldDamage.slab(from, to, CombatStats.KYOKUJITSUJIN_CUT_HALF_WIDTH + 1,
                        CombatStats.KYOKUJITSUJIN_CUT_BELOW + 1, CombatStats.KYOKUJITSUJIN_CUT_ABOVE), false,
                CombatStats.KYOKUJITSUJIN_MAGMA_CHANCE, CombatStats.MARK_MAX_BLOCKS) > 0) {
            float scale = (float) ((CombatStats.KYOKUJITSUJIN_CUT_HALF_WIDTH + 1) / 2);
            Vfx.play(level, middle, VfxKind.TERRAIN_SCORCH, Vec3.ZERO, scale, color);
            Vfx.play(level, middle, VfxKind.SCORCH_EMBERS, Vec3.ZERO, scale, color);
        }
    }

    // ================================================================== Senbonzakura

    /** Scatter: the petal stream shreds soft blocks in its cone. */
    static void scatter(ServerPlayer player, ServerLevel level) {
        WorldDamage.Region cone = WorldDamage.cone(player.getEyePosition(), player.getLookAngle(), CombatStats.SCATTER_SHRED_RANGE,
                CombatStats.SCATTER_HALF_ANGLE);
        int shredded = WorldDamage.shred(level, player, cone, CombatStats.MARK_MAX_BLOCKS);
        Vec3 ahead = player.position().add(Techniques.flatLook(player).scale(CombatStats.SCATTER_SHRED_RANGE / 2));
        petals(player, level, cone, ahead, CombatStats.SCATTER_SHRED_RANGE / 2, shredded);
    }

    /** Kageyoshi: the storm of blades shreds soft blocks all round the spot. */
    static void kageyoshi(ServerPlayer player, ServerLevel level, Vec3 spot) {
        WorldDamage.Region ball = WorldDamage.sphere(spot, CombatStats.KAGEYOSHI_SHRED_RADIUS, 1.0);
        int shredded = WorldDamage.shred(level, player, ball, CombatStats.MARK_MAX_BLOCKS);
        petals(player, level, ball, spot, CombatStats.KAGEYOSHI_SHRED_RADIUS, shredded);
    }

    /** Senkei: the ring of a thousand swords clears the soft blocks round the wielder. */
    static void senkei(ServerPlayer player, ServerLevel level) {
        WorldDamage.Region ball = WorldDamage.sphere(player.position(), CombatStats.SENKEI_SHRED_RADIUS, 1.0);
        int shredded = WorldDamage.shred(level, player, ball, CombatStats.MARK_MAX_BLOCKS);
        petals(player, level, ball, player.position(), CombatStats.SENKEI_SHRED_RADIUS, shredded);
    }

    /** Pink petals settle on open ground where the blades passed, once the shredding is done. */
    private static void petals(ServerPlayer player, ServerLevel level, WorldDamage.Region region, Vec3 centre, double radius,
                               int shredded) {
        int amount = 1 + level.getRandom().nextInt(4);
        BlockState petals = Blocks.PINK_PETALS.defaultBlockState().setValue(FlowerBedBlock.AMOUNT, amount);
        Delayed.after(CombatStats.PETAL_DELAY_TICKS, () -> {
            int strewn = WorldDamage.strew(level, player, region, petals, CombatStats.PETAL_CHANCE, 0, CombatStats.MARK_MAX_BLOCKS);
            if (shredded + strewn > 0) {
                // One settle for the shredding and the petals together.
                Vfx.play(level, centre, VfxKind.PETAL_SETTLE, Vec3.ZERO, (float) (radius / 3), ZanpakutoSpirit.SENBONZAKURA.color());
            }
        });
    }

    // ================================================================== Zabimaru and Shinso

    /** Zabimaru's whip: if the extended blade reaches a block, it chips a line across that face. */
    static void howl(ServerPlayer player, ServerLevel level) {
        Vec3 from = player.getEyePosition();
        Vec3 to = from.add(player.getLookAngle().scale(CombatStats.HOWL_RANGE));
        BlockHitResult hit = level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        if (hit.getType() == HitResult.Type.BLOCK) {
            if (WorldDamage.chip(level, player, hit, player.getLookAngle(), CombatStats.HOWL_CHIP_LENGTH) > 0) {
                debris(level, hit.getLocation(), CombatStats.HOWL_CHIP_LENGTH / 2.0, ZanpakutoSpirit.ZABIMARU.color());
            }
        }
    }

    /** Shinso's thrust: a clean 1-block bore through the first thin wall on the line. */
    static void thrust(ServerPlayer player, ServerLevel level, double range, boolean bankai) {
        Vec3 from = player.getEyePosition();
        // The wall face, found before the bore takes it away.
        BlockHitResult wall = level.clip(new ClipContext(from, from.add(player.getLookAngle().scale(range)), ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, player));
        if (WorldDamage.bore(level, player, from, player.getLookAngle(), range,
                bankai ? CombatStats.KAMISHINI_BORE_THICKNESS : CombatStats.SHOOT_TO_KILL_BORE_THICKNESS) > 0) {
            debris(level, wall.getLocation(), 1.0, ZanpakutoSpirit.SHINSO.color());
        }
    }

    // ================================================================== shared shapes of the marks added 2026-12-04

    /** A crater dug half a block below {@code at} (a spot on the ground or what a shot struck), with debris when it broke. */
    private static void pit(ServerLevel level, @Nullable Entity owner, Vec3 at, float radius, int color) {
        crater(level, owner, at.subtract(0, 0.5, 0), radius, color);
    }

    /** A crater centred on {@code centre} (a shot's burst, already half a block into what it struck), with debris. */
    private static void crater(ServerLevel level, @Nullable Entity owner, Vec3 centre, float radius, int color) {
        if (WorldDamage.blast(level, owner, centre, radius) > 0) {
            debris(level, centre, radius, color);
        }
    }

    /**
     * A trench under the feet along the ground: from {@code feet} plus {@code start} along the level {@code dir}, for
     * {@code length} blocks, {@code halfWidth} to each side, {@code depth} blocks deep. Nothing at or above the feet goes.
     */
    private static void groundCut(ServerLevel level, @Nullable Entity owner, Vec3 feet, Vec3 dir, double start, double length,
                                  double halfWidth, double depth, int color) {
        Vec3 h = dir.multiply(1, 0, 1);
        if (h.lengthSqr() < 1.0E-4) {
            return;
        }
        h = h.normalize();
        Vec3 from = feet.add(h.scale(start));
        Vec3 to = from.add(h.scale(length));
        if (WorldDamage.carve(level, owner, WorldDamage.slab(from, to, halfWidth, depth, 0.4), CombatStats.MARK_MAX_BLOCKS, from) > 0) {
            Vfx.play(level, from.add(h.scale(length / 2)), VfxKind.TERRAIN_CUT, h, (float) (length / 2), color);
        }
    }

    /** A flat ring round {@code c}: the ring line at {@code radius}, {@code halfWidth} to each side, from {@code below} to {@code above}. */
    private static WorldDamage.Region ring(Vec3 c, double radius, double halfWidth, double below, double above) {
        double r = radius + halfWidth;
        BoundingBox bounds = new BoundingBox(Mth.floor(c.x - r), Mth.floor(c.y - below), Mth.floor(c.z - r),
                Mth.floor(c.x + r), Mth.floor(c.y + above), Mth.floor(c.z + r));
        return new WorldDamage.Region() {
            @Override
            public BoundingBox bounds() {
                return bounds;
            }

            @Override
            public double depth(double x, double y, double z) {
                if (y < c.y - below || y > c.y + above) {
                    return 2;
                }
                return Math.abs(Math.hypot(x - c.x, z - c.z) - radius) / halfWidth;
            }
        };
    }

    /** A ring of cracked ground round {@code feet}: a trench {@code depth} deep, nothing at or above the feet. */
    private static void crackRing(ServerLevel level, @Nullable Entity owner, Vec3 feet, double radius, double halfWidth, double depth,
                                  int color) {
        if (WorldDamage.carve(level, owner, ring(feet, radius, halfWidth, depth, 0.4), CombatStats.MARK_MAX_BLOCKS, null) > 0) {
            debris(level, feet, radius, color);
        }
    }

    /** Scorch (and maybe fire) in a region, with the scorch effect at {@code at} when anything changed. */
    private static void scorchAt(ServerLevel level, @Nullable Entity owner, WorldDamage.Region region, boolean fire, Vec3 at, double size,
                                 int color) {
        if (WorldDamage.scorch(level, owner, region, fire, CombatStats.MARK_MAX_BLOCKS) > 0) {
            float scale = (float) (size / 2);
            Vfx.play(level, at, VfxKind.TERRAIN_SCORCH, Vec3.ZERO, scale, color);
            Vfx.play(level, at, VfxKind.SCORCH_EMBERS, Vec3.ZERO, scale, color);
        }
    }

    /** Where the line from {@code from} along {@code dir} meets a block within {@code length}, or null. */
    private static @Nullable BlockHitResult struck(ServerLevel level, Entity owner, Vec3 from, Vec3 dir, double length) {
        BlockHitResult hit = level.clip(new ClipContext(from, from.add(dir.normalize().scale(length)), ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, owner));
        return hit.getType() == HitResult.Type.BLOCK ? hit : null;
    }

    // ================================================================== Kido and the second sword techniques

    /** Hado 33 Sokatsui: the blue fire scorches the ground in its cone; no flames are left. */
    static void sokatsui(ServerPlayer player, ServerLevel level) {
        Vec3 ahead = player.position().add(Techniques.flatLook(player).scale(CombatStats.SOKATSUI_SCORCH_RANGE / 2));
        scorchAt(level, player, WorldDamage.cone(player.getEyePosition(), player.getLookAngle(), CombatStats.SOKATSUI_SCORCH_RANGE,
                CombatStats.SOKATSUI_HALF_ANGLE), false, ahead, CombatStats.SOKATSUI_SCORCH_RANGE / 3, Arts.SOKATSUI_BLUE);
    }

    /** Getsuga Jujisho: cut {@code i} (0 or 1) leaves one arm of an X in the ground ahead. */
    static void jujisho(ServerPlayer player, ServerLevel level, int i) {
        Vec3 look = Techniques.flatLook(player);
        if (look.lengthSqr() < 1.0E-4) {
            return;
        }
        Vec3 arm = look.yRot((float) Math.toRadians(i == 0 ? 45 : -45));
        Vec3 middle = player.position().add(look.scale(CombatStats.JUJISHO_CUT_CENTRE));
        groundCut(level, player, middle.subtract(arm.scale(CombatStats.JUJISHO_CUT_LENGTH / 2)), arm, 0, CombatStats.JUJISHO_CUT_LENGTH,
                CombatStats.JUJISHO_CUT_HALF_WIDTH, CombatStats.JUJISHO_CUT_DEPTH, Arts.TENSA_RED);
    }

    /** Higa Zekko: one strike of the segments pits the ground near the spot. */
    static void higaZekko(ServerPlayer player, ServerLevel level, Vec3 spot) {
        RandomSource random = level.getRandom();
        double angle = random.nextDouble() * Math.PI * 2, out = random.nextDouble() * CombatStats.HIGA_ZEKKO_PIT_SPREAD;
        pit(level, player, spot.add(Math.cos(angle) * out, 0, Math.sin(angle) * out), CombatStats.HIGA_ZEKKO_PIT,
                ZanpakutoSpirit.ZABIMARU.color());
    }

    /** Jokaku Enjo: the ring of fire scorches a band round the wielder and may catch where fire can stand. */
    static void jokakuEnjo(ServerPlayer player, ServerLevel level, Vec3 centre) {
        scorchAt(level, player, ring(centre, CombatStats.JOKAKU_ENJO_RADIUS, CombatStats.JOKAKU_ENJO_RING_HALF_WIDTH, 2, 1), true,
                centre, CombatStats.JOKAKU_ENJO_RADIUS, ZanpakutoSpirit.RYUJIN_JAKKA.color());
    }

    /** Tenchi Kaijin: a clean slit along the whole line from {@code from} to {@code to}, its walls scorched and glowing. */
    static void tenchiKaijin(ServerPlayer player, ServerLevel level, Vec3 from, Vec3 to) {
        Vec3 dir = to.subtract(from);
        if (dir.lengthSqr() < 1.0E-4) {
            return;
        }
        dir = dir.normalize();
        Vec3 start = from.add(dir.scale(CombatStats.TENCHI_KAIJIN_CUT_START));
        int color = ZanpakutoSpirit.RYUJIN_JAKKA.color();
        double half = CombatStats.TENCHI_KAIJIN_CUT_HALF_HEIGHT;
        if (WorldDamage.carve(level, player, WorldDamage.slab(start, to, CombatStats.TENCHI_KAIJIN_CUT_HALF_WIDTH, half, half),
                CombatStats.MARK_MAX_BLOCKS, start) > 0) {
            Vfx.play(level, start.add(to).scale(0.5), VfxKind.TERRAIN_CUT, dir, (float) (start.distanceTo(to) / 2), color);
        }
        // Queued after the cut, as Kyokujitsujin's: only the walls and floor are left to glow.
        WorldDamage.scorch(level, player, WorldDamage.slab(start, to, CombatStats.TENCHI_KAIJIN_CUT_HALF_WIDTH + 1, half + 1, half + 1),
                false, CombatStats.KYOKUJITSUJIN_MAGMA_CHANCE, CombatStats.MARK_MAX_BLOCKS);
    }

    /** Shunko: the burst scorches the ground round the wielder; no flames. */
    static void shunko(ServerPlayer player, ServerLevel level) {
        scorchAt(level, player, WorldDamage.disc(player.position(), CombatStats.SHUNKO_SCORCH_RADIUS, 2, 1), false, player.position(),
                CombatStats.SHUNKO_SCORCH_RADIUS, ZanpakutoSpirit.SUZUMEBACHI.color());
    }

    /** Gokei: the closing sphere of petals shreds soft blocks round the spot and leaves petals. */
    static void gokei(ServerPlayer player, ServerLevel level, Vec3 spot) {
        WorldDamage.Region ball = WorldDamage.sphere(spot, CombatStats.GOKEI_SHRED_RADIUS, 1.0);
        int shredded = WorldDamage.shred(level, player, ball, CombatStats.MARK_MAX_BLOCKS);
        petals(player, level, ball, spot, CombatStats.GOKEI_SHRED_RADIUS, shredded);
    }

    // ================================================================== Fullbring and Quincy

    /** El Directo: a small crater where the punch meets a block (nothing if it ends in the air). */
    static void elDirecto(ServerPlayer player, ServerLevel level, double range) {
        BlockHitResult hit = struck(level, player, player.getEyePosition(), player.getLookAngle(), range);
        if (hit != null) {
            pit(level, player, hit.getLocation().add(player.getLookAngle().normalize().scale(0.5)).add(0, 0.5, 0), CombatStats.EL_DIRECTO_CRATER,
                    CombatStats.STANCE_BRINGER_COLOR);
        }
    }

    /** Dirty Boots: the stomp cracks a ring of ground round the Fullbringer. */
    static void dirtyBoots(ServerPlayer player, ServerLevel level) {
        crackRing(level, player, player.position(), CombatStats.DIRTY_BOOTS_RING_RADIUS, CombatStats.DIRTY_BOOTS_RING_HALF_WIDTH,
                CombatStats.DIRTY_BOOTS_RING_DEPTH, CombatStats.STANCE_BRINGER_COLOR);
    }

    /** Ginto Sprenger: the pentagon's blast craters its middle. {@code owner} null (gone) leaves no mark, as every technique. */
    static void sprenger(ServerLevel level, @Nullable ServerPlayer owner, Vec3 middle) {
        pit(level, owner, middle, CombatStats.SPRENGER_CRATER, CombatStats.STANCE_QUINCY_COLOR);
    }

    // ================================================================== shared with the bosses (player and NPC)

    /** Hado 4 Byakurai: a scorch where the bolt from {@code from} along {@code dir} meets a block within {@code length}. */
    public static void byakurai(ServerLevel level, Entity owner, Vec3 from, Vec3 dir, double length) {
        BlockHitResult hit = struck(level, owner, from, dir, length);
        if (hit != null) {
            Vec3 at = hit.getLocation();
            scorchAt(level, owner, WorldDamage.sphere(at, CombatStats.BYAKURAI_SCORCH_RADIUS, 1.0), false, at,
                    CombatStats.BYAKURAI_SCORCH_RADIUS, Arts.KIDO_WHITE);
        }
    }

    /**
     * Sennen Hyoro: a ring of {@link CombatStats#SENNEN_HYORO_PILLARS} pillars of spirit ice rises {@code radius} round
     * {@code spot}, each leaning in to close on it, and the ground inside freezes over. Shatters after 8 s.
     */
    public static void sennenHyoro(ServerLevel level, Entity owner, Vec3 spot, double radius) {
        List<List<BlockPos>> layers = new ArrayList<>();
        int height = CombatStats.SENNEN_HYORO_PILLAR_HEIGHT;
        double turn = level.getRandom().nextDouble() * Math.PI * 2;
        for (int i = 0; i < CombatStats.SENNEN_HYORO_PILLARS; i++) {
            double angle = turn + Math.PI * 2 * i / CombatStats.SENNEN_HYORO_PILLARS;
            double cos = Math.cos(angle), sin = Math.sin(angle);
            BlockPos foot = ground(level, spot.x + cos * radius, spot.y, spot.z + sin * radius);
            if (foot == null) {
                continue;
            }
            for (int y = 0; y < height; y++) {
                double r = CombatStats.SENNEN_HYORO_PILLAR_BASE * (1.0 - (double) y / height) + 0.45;
                double in = CombatStats.SENNEN_HYORO_LEAN * y; // toward the centre
                addDisc(layers, y, foot.getX() + 0.5 - cos * in, foot.getY() + y, foot.getZ() + 0.5 - sin * in, r);
            }
        }
        int color = ZanpakutoSpirit.HYORINMARU.color();
        if (WorldDamage.raise(level, owner, layers, CombatStats.SENNEN_HYORO_ICE_TICKS) > 0) {
            Vfx.play(level, spot, VfxKind.ICE_ERUPTION, Vec3.ZERO, height / 3f, color);
        }
        WorldDamage.freeze(level, owner, WorldDamage.disc(spot, radius, 2, 2),
                new WorldDamage.Frost(CombatStats.FREEZE_SNOW_CHANCE, 0f, 0, true), CombatStats.MARK_MAX_BLOCKS);
    }

    // ================================================================== Hollows and bosses (called from the entity lane)
    // Every one of these goes through WorldDamage: a mob's mark needs mob griefing as well as the technique switch.

    /** Fishbone D's Skull Cleaver: the shock cracks the ground along its lane from {@code from} along {@code dir}. */
    public static void skullCleaver(ServerLevel level, Entity mob, Vec3 from, Vec3 dir, double length) {
        groundCut(level, mob, from, dir, 0, length, CombatStats.CLEAVER_CRACK_HALF_WIDTH, CombatStats.CLEAVER_CRACK_DEPTH, Vfx.DEFAULT_COLOR);
    }

    /** A Gillian's Quake Stomp: a ring of cracks {@code radius} round its feet. */
    public static void quakeStomp(ServerLevel level, Entity mob, double radius) {
        crackRing(level, mob, mob.position(), radius, CombatStats.QUAKE_CRACK_HALF_WIDTH, CombatStats.QUAKE_CRACK_DEPTH, Vfx.DEFAULT_COLOR);
    }

    /** Harribel's Ola Azul: one tick of the crescent's run, from {@code from} to {@code to} (just above the ground). */
    public static void olaAzul(ServerLevel level, Entity mob, Vec3 from, Vec3 to) {
        WorldDamage.carve(level, mob, WorldDamage.slab(from, to, CombatStats.OLA_GOUGE_HALF_WIDTH, CombatStats.OLA_GOUGE_DEPTH, 0),
                CombatStats.MARK_MAX_BLOCKS, from);
    }

    /** Harribel's Cascada: the torrent's crater where it falls. */
    public static void cascada(ServerLevel level, Entity mob, Vec3 at) {
        pit(level, mob, at, CombatStats.CASCADA_CRATER, Vfx.DEFAULT_COLOR);
    }

    /** Ulquiorra's Black Wing Dive meeting the ground. */
    public static void wingDive(ServerLevel level, Entity mob, Vec3 at) {
        pit(level, mob, at, CombatStats.WING_DIVE_CRATER, Vfx.DEFAULT_COLOR);
    }

    /** Kenpachi's two-handed strike: the ground splits from his feet along {@code dir} for {@code length} blocks. */
    public static void kendoCleave(ServerLevel level, Entity npc, Vec3 dir, double start, double length) {
        groundCut(level, npc, npc.position(), dir, start, length, CombatStats.KENDO_SPLIT_HALF_WIDTH, CombatStats.KENDO_SPLIT_DEPTH,
                Vfx.DEFAULT_COLOR);
    }

    /** Yamamoto's Ennetsu Jigoku: one pillar of fire scorches its circle and lights it. */
    public static void ennetsuPillar(ServerLevel level, Entity npc, Vec3 at) {
        scorchAt(level, npc, WorldDamage.disc(at, CombatStats.ENNETSU_SCORCH_RADIUS, 2, 2), true, at, CombatStats.ENNETSU_SCORCH_RADIUS,
                ZanpakutoSpirit.RYUJIN_JAKKA.color());
    }

    /** Ulquiorra's Lanza del Relampago landing. */
    public static void lanza(ServerLevel level, Entity npc, Vec3 at) {
        pit(level, npc, at, CombatStats.LANZA_CRATER, Vfx.DEFAULT_COLOR);
    }

    /** One of Starrk's wolves bursting. */
    public static void wolfBurst(ServerLevel level, Entity npc, Vec3 at) {
        pit(level, npc, at, CombatStats.WOLF_CRATER, Vfx.DEFAULT_COLOR);
    }

    /** Grimmjow's Desgarron: {@code blades} claw marks fanned {@code spread} degrees apart along {@code aim}, from his feet. */
    public static void desgarron(ServerLevel level, Entity npc, Vec3 aim, double start, double length, int blades, double spread) {
        int half = blades / 2;
        for (int i = -half; i <= half; i++) {
            groundCut(level, npc, npc.position(), aim.yRot((float) Math.toRadians(spread * i)), start, length,
                    CombatStats.DESGARRON_GOUGE_HALF_WIDTH, CombatStats.DESGARRON_GOUGE_DEPTH, Vfx.DEFAULT_COLOR);
        }
    }

    /** Gantenbainne's Rugir del Dragon: a hole where the beam meets a block (half size while sealed). */
    public static void dragonFist(ServerLevel level, Entity npc, Vec3 from, Vec3 dir, double length, boolean released) {
        BlockHitResult hit = struck(level, npc, from, dir, length);
        if (hit == null) {
            return;
        }
        double share = released ? 1 : CombatStats.DRAGON_FIST_SEALED_SHARE;
        Vec3 d = dir.normalize();
        double half = Math.max(0.5, CombatStats.DRAGON_FIST_HOLE_HALF_WIDTH * share);
        slot(level, npc, hit.getLocation().add(d.scale(0.5)), d, CombatStats.DRAGON_FIST_HOLE_DEPTH * share, half, half, Vfx.DEFAULT_COLOR);
    }

    /** Jidanbo's Banzai Jidanda Matsuri: both axes crater the ground at {@code at}. */
    public static void jidanboSlam(ServerLevel level, Entity npc, Vec3 at) {
        pit(level, npc, at, CombatStats.JIDANBO_SLAM_CRATER, Vfx.DEFAULT_COLOR);
    }
}
