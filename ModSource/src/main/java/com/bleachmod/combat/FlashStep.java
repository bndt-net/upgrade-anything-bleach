package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.pathfinder.NodeEvaluator;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Where a flash step lands, for every path (Shunpo, Hirenkyaku, Bringer Light, Lunge, Sonido, and the dashes and leaps
 * built on them). Owner request 2026-12-05: "Flash stepping should be usable no matter the distance; it just lowers you
 * or moves you up a block or several blocks."
 *
 * <p>The rule. Spots are tried along the look line from the feet, from the full range back toward the player, every
 * {@link CombatStats#FLASH_COLUMN_STEP}. In each spot's column the standing heights from
 * {@link CombatStats#FLASH_SEARCH_DOWN} below to {@link CombatStats#FLASH_SEARCH_UP} above the line are found (the top
 * of a block's collision shape, or the surface of water), nearest the line first. A height counts when the player's
 * box fits there, touches no lava, fire, magma, campfire, cactus, berry bush, powder snow or wither rose, and the box
 * can get there through open space: straight, or up first and then across and down, or across and then down, at most
 * {@link CombatStats#FLASH_HOP} blocks above the higher end. So a step climbs onto a ledge, drops off one, stops in
 * front of a wall, never goes through one or into the void. The first spot that counts wins, so the step goes as far as
 * it can. A step taken in the air may also end in open air (the old air step), if the column below it has ground
 * somewhere. When no spot counts, there is nowhere to stand and the step is refused. Server only.
 */
final class FlashStep {
    /** Box tests left for the step being worked out (CombatStats.FLASH_BOX_BUDGET). Server thread only. */
    private static int budget;

    /**
     * The offset from the player's feet to where a step along {@code direction} of at most {@code max} blocks lands, or
     * null when there is nowhere to stand within the range.
     */
    static @Nullable Vec3 landing(ServerPlayer player, Vec3 direction, double max) {
        if (direction.lengthSqr() < 1.0E-8 || max < CombatStats.SHUNPO_MIN_DISTANCE) {
            return null;
        }
        ServerLevel level = player.level();
        Vec3 start = player.position();
        Vec3 dir = direction.normalize();
        AABB body = player.getBoundingBox().move(start.scale(-1)); // the box around the feet at 0, 0, 0
        boolean inAir = !player.onGround();
        budget = CombatStats.FLASH_BOX_BUDGET;
        for (double t = max; t >= CombatStats.SHUNPO_MIN_DISTANCE - 1.0E-6 && budget > 0; t -= CombatStats.FLASH_COLUMN_STEP) {
            Vec3 aim = start.add(dir.scale(t));
            for (double y : floors(level, player, body, aim)) {
                Vec3 spot = new Vec3(aim.x, y, aim.z);
                if (spot.distanceTo(start) >= CombatStats.SHUNPO_MIN_DISTANCE && safe(level, body.move(spot)) && reachable(player, body, start, spot)) {
                    return spot.subtract(start);
                }
            }
            // An air step may stay in the air, over ground (never over the void).
            if (inAir && fits(player, body.move(aim)) && safe(level, body.move(aim)) && !overVoid(level, aim) && sweep(player, body, start, aim)) {
                return aim.subtract(start);
            }
        }
        return null;
    }

    /** {@link #landing}, or no move at all: for the dashes that strike on the way and never refuse. */
    static Vec3 offsetOrStay(ServerPlayer player, Vec3 direction, double max) {
        Vec3 offset = landing(player, direction, max);
        return offset == null ? Vec3.ZERO : offset;
    }

    // ------------------------------------------------------------------ standing heights

    /** The heights the feet could stand at in {@code aim}'s column, nearest the look line first, at most FLASH_FLOORS_PER_COLUMN. */
    private static List<Double> floors(ServerLevel level, ServerPlayer player, AABB body, Vec3 aim) {
        double low = Math.max(aim.y - CombatStats.FLASH_SEARCH_DOWN, level.getMinY());
        double high = aim.y + CombatStats.FLASH_SEARCH_UP;
        int x = Mth.floor(aim.x);
        int z = Mth.floor(aim.z);
        List<Double> found = new ArrayList<>();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int y = Mth.floor(high); y >= Mth.floor(low) - 1; y--) {
            pos.set(x, y, z);
            BlockState state = level.getBlockState(pos);
            VoxelShape shape = state.getCollisionShape(level, pos);
            double top;
            if (!shape.isEmpty()) {
                top = y + shape.max(Direction.Axis.Y);
            } else if (level.getFluidState(pos).is(FluidTags.WATER) && !level.getFluidState(pos.above()).is(FluidTags.WATER)) {
                top = y + 1; // the surface of water: the player lands there and swims
            } else {
                continue;
            }
            if (top < low || top > high) {
                continue;
            }
            Vec3 spot = new Vec3(aim.x, top, aim.z);
            if (fits(player, body.move(spot))) {
                found.add(top);
            }
        }
        found.sort(Comparator.comparingDouble(top -> Math.abs(top - aim.y)));
        return found.size() > CombatStats.FLASH_FLOORS_PER_COLUMN ? found.subList(0, CombatStats.FLASH_FLOORS_PER_COLUMN) : found;
    }

    /** Nothing to stand on anywhere below: no block at all in the column (the End's void, a hole to the bottom). */
    private static boolean overVoid(ServerLevel level, Vec3 at) {
        return level.getHeight(Heightmap.Types.MOTION_BLOCKING, Mth.floor(at.x), Mth.floor(at.z)) <= level.getMinY();
    }

    /** No lava or harmful block where the body would be, nor under its feet. */
    private static boolean safe(ServerLevel level, AABB box) {
        BlockPos from = BlockPos.containing(box.minX, box.minY - 0.5, box.minZ);
        BlockPos to = BlockPos.containing(box.maxX, box.maxY, box.maxZ);
        for (BlockPos pos : BlockPos.betweenClosed(from, to)) {
            BlockState state = level.getBlockState(pos);
            if (level.getFluidState(pos).is(FluidTags.LAVA) || NodeEvaluator.isBurningBlock(state) || state.is(Blocks.CACTUS)
                    || state.is(Blocks.SWEET_BERRY_BUSH) || state.is(Blocks.POWDER_SNOW) || state.is(Blocks.WITHER_ROSE)) {
                return false;
            }
        }
        return true;
    }

    // ------------------------------------------------------------------ the way there

    /** The box gets from {@code from} to {@code to} through open space: straight, or by a path over what is between. */
    private static boolean reachable(ServerPlayer player, AABB body, Vec3 from, Vec3 to) {
        if (sweep(player, body, from, to)) {
            return true;
        }
        double top = Math.max(from.y, to.y);
        for (int hop = 0; hop <= CombatStats.FLASH_HOP && budget > 0; hop++) {
            Vec3 up = new Vec3(from.x, top + hop, from.z);
            Vec3 over = new Vec3(to.x, top + hop, to.z);
            if (sweep(player, body, from, up) && sweep(player, body, up, over) && sweep(player, body, over, to)) {
                return true;
            }
        }
        return false;
    }

    /** The box moves along the segment in SHUNPO_STEP steps without touching a block (the start is where it already is). */
    private static boolean sweep(ServerPlayer player, AABB body, Vec3 from, Vec3 to) {
        double length = from.distanceTo(to);
        int steps = (int) Math.ceil(length / CombatStats.SHUNPO_STEP);
        for (int i = 1; i <= steps; i++) {
            if (!fits(player, body.move(from.lerp(to, i / (double) steps)))) {
                return false;
            }
        }
        return true;
    }

    private static boolean fits(ServerPlayer player, AABB box) {
        if (budget-- <= 0) {
            return false;
        }
        return player.level().noCollision(player, box);
    }

    private FlashStep() {
    }
}
