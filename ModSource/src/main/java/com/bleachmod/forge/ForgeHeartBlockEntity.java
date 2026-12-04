package com.bleachmod.forge;

import java.util.List;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Checks the Great Forge every second and keeps the Heart's {@code kindled} state in step (any broken part unkindles it).
 * While a ghost outline is asked for, it draws the faulty positions for one player with particles sent from the server.
 */
public class ForgeHeartBlockEntity extends BlockEntity {
    private static final int COLOR_MISSING = 0x55D8FF;
    private static final int COLOR_WRONG = 0xFF3030;
    private static final double[] CORNERS = {0.02, 0.98};

    private @Nullable UUID ghostFor;
    private long ghostUntil;
    private List<GreatForge.Fault> ghost = List.of();

    public ForgeHeartBlockEntity(BlockPos pos, BlockState state) {
        super(ForgeBlocks.FORGE_HEART_ENTITY.get(), pos, state);
    }

    /** Shows the faults to {@code player} for {@link ForgeStats#GHOST_TICKS}. */
    public void showGhost(ServerPlayer player, List<GreatForge.Fault> faults) {
        this.ghostFor = player.getUUID();
        this.ghostUntil = player.level().getGameTime() + ForgeStats.GHOST_TICKS;
        this.ghost = faults.subList(0, Math.min(faults.size(), ForgeStats.GHOST_MAX_BLOCKS));
    }

    static void serverTick(Level level, BlockPos pos, BlockState state, ForgeHeartBlockEntity heart) {
        if (!(level instanceof ServerLevel server)) {
            return;
        }
        long now = level.getGameTime();
        if ((now + pos.asLong()) % ForgeStats.STRUCTURE_CHECK_TICKS == 0) {
            boolean complete = GreatForge.complete(level, pos);
            if (complete != state.getValue(ForgeHeartBlock.KINDLED)) {
                level.setBlock(pos, state.setValue(ForgeHeartBlock.KINDLED, complete), Block.UPDATE_ALL);
                if (complete) {
                    Vec3 at = Vec3.atCenterOf(pos).add(0, 1.5, 0);
                    Vfx.play(server, at, VfxKind.RELEASE_SHIKAI, Vec3.ZERO, 1.5f, 0x7FD8FF);
                    level.playSound(null, pos, SoundEvents.BEACON_ACTIVATE, SoundSource.BLOCKS, 1f, 0.8f);
                    heart.ghost = List.of();
                    heart.ghostFor = null;
                } else {
                    level.playSound(null, pos, SoundEvents.BEACON_DEACTIVATE, SoundSource.BLOCKS, 1f, 0.8f);
                }
            }
        }
        if (heart.ghostFor == null || now % ForgeStats.GHOST_REDRAW_TICKS != 0) {
            return;
        }
        if (now >= heart.ghostUntil || !(server.getPlayerByUUID(heart.ghostFor) instanceof ServerPlayer player)) {
            heart.ghostFor = null;
            heart.ghost = List.of();
            return;
        }
        for (GreatForge.Fault fault : heart.ghost) {
            DustParticleOptions dust = new DustParticleOptions(fault.empty() ? COLOR_MISSING : COLOR_WRONG, 1.0f);
            BlockPos p = fault.pos();
            for (double cx : CORNERS) {
                for (double cy : CORNERS) {
                    for (double cz : CORNERS) {
                        server.sendParticles(player, dust, true, true, p.getX() + cx, p.getY() + cy, p.getZ() + cz, 1, 0, 0, 0, 0);
                    }
                }
            }
            server.sendParticles(player, dust, true, true, p.getX() + 0.5, p.getY() + 0.5, p.getZ() + 0.5, 1, 0, 0, 0, 0);
        }
    }
}
