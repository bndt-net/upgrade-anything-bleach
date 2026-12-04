package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Ice raised by a technique (Hyorinmaru's spikes, Ryusenka's and Tsukishiro's pillars, Hakuren's ridges): looks like
 * packed ice, drops nothing, and shatters by itself. Whoever places it ({@link WorldDamage}) schedules the shatter; the
 * scheduled tick is saved with the chunk, so a restart or an unloaded chunk never leaves a spike standing. A block that
 * somehow has no scheduled tick still shatters on a random tick ({@link CombatStats#SPIRIT_ICE_RANDOM_SHATTER}).
 * Only a block that is still spirit ice shatters: one a player mined or replaced keeps the player's change.
 *
 * <p>A whole spike goes in the same tick, so the ICE_SHATTER effect is rate-limited: at most
 * {@link CombatStats#ICE_SHATTER_PER_TICK} a tick, none closer than {@link CombatStats#ICE_SHATTER_SPACING} to one
 * already played this tick. A block that gets the effect is removed quietly (the effect has its own sound and shards);
 * every other block breaks the vanilla way, with its glass sound and break particles.
 */
public class SpiritIceBlock extends Block {
    private static long shatterTick = Long.MIN_VALUE;
    private static final List<BlockPos> SHATTERED = new ArrayList<>();

    public SpiritIceBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        shatter(level, pos);
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (random.nextInt(CombatStats.SPIRIT_ICE_RANDOM_SHATTER) == 0) {
            shatter(level, pos);
        }
    }

    private static void shatter(ServerLevel level, BlockPos pos) {
        if (claimEffect(level, pos)) {
            level.removeBlock(pos, false);
            Vfx.play(level, Vec3.atCenterOf(pos), VfxKind.ICE_SHATTER, Vec3.ZERO, 1f, ZanpakutoSpirit.HYORINMARU.color());
        } else {
            level.destroyBlock(pos, false); // break particles and the glass sound, no drops
        }
    }

    /** True if this block may play the shatter effect this tick (and counts it). */
    private static boolean claimEffect(ServerLevel level, BlockPos pos) {
        long now = level.getGameTime();
        if (now != shatterTick) {
            shatterTick = now;
            SHATTERED.clear();
        }
        if (SHATTERED.size() >= CombatStats.ICE_SHATTER_PER_TICK) {
            return false;
        }
        double spacing = CombatStats.ICE_SHATTER_SPACING * CombatStats.ICE_SHATTER_SPACING;
        for (BlockPos other : SHATTERED) {
            if (other.distSqr(pos) < spacing) {
                return false;
            }
        }
        SHATTERED.add(pos.immutable());
        return true;
    }
}
