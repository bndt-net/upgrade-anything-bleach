package com.bleachmod.forge;

import java.util.List;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.geckolib.animatable.GeoBlockEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.util.GeckoLibUtil;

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
 * <p>
 * It is also the animated model of the built forge (geckolib/models/block/great_forge, drawn by
 * {@code forge.client.ForgeHeartRenderer} while kindled): "idle" always runs, "assemble" is triggered when the forge
 * is completed and "strike" on every judged hammer blow on its anvil.
 */
public class ForgeHeartBlockEntity extends BlockEntity implements GeoBlockEntity {
    private static final int COLOR_MISSING = 0x55D8FF;
    private static final int COLOR_WRONG = 0xFF3030;
    private static final double[] CORNERS = {0.02, 0.98};

    public static final String BUILD = "build";
    public static final String ASSEMBLE = "assemble";
    public static final String HAMMER = "hammer";
    public static final String STRIKE = "strike";
    private static final RawAnimation IDLE_ANIM = RawAnimation.begin().thenLoop("idle");
    private static final RawAnimation ASSEMBLE_ANIM = RawAnimation.begin().thenPlay(ASSEMBLE);
    private static final RawAnimation STRIKE_ANIM = RawAnimation.begin().thenPlay(STRIKE);

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private @Nullable UUID ghostFor;
    private long ghostUntil;
    private List<GreatForge.Fault> ghost = List.of();
    /** Client: the rotation the built forge stands in (see {@link GreatForge#rotation}), looked up at most once a second. */
    private int rotation = -1;
    private long rotationCheckedAt = Long.MIN_VALUE;

    public ForgeHeartBlockEntity(BlockPos pos, BlockState state) {
        super(ForgeBlocks.FORGE_HEART_ENTITY.get(), pos, state);
    }

    /** Shows the faults to {@code player} for {@link ForgeStats#GHOST_TICKS}. */
    public void showGhost(ServerPlayer player, List<GreatForge.Fault> faults) {
        this.ghostFor = player.getUUID();
        this.ghostUntil = player.level().getGameTime() + ForgeStats.GHOST_TICKS;
        this.ghost = faults.subList(0, Math.min(faults.size(), ForgeStats.GHOST_MAX_BLOCKS));
    }

    /** Client: the rotation of the complete forge around this Heart, 0..3, or -1 while it is incomplete. */
    public int builtRotation() {
        if (this.level == null) {
            return -1;
        }
        long now = this.level.getGameTime();
        if (now < this.rotationCheckedAt || now - this.rotationCheckedAt >= ForgeStats.STRUCTURE_CHECK_TICKS) {
            this.rotationCheckedAt = now;
            this.rotation = GreatForge.rotation(this.level, this.worldPosition);
        }
        return this.rotation;
    }

    /** Server: plays the hammer's fall on the built forge's model, seen by everyone nearby. */
    public void strikeAnimation() {
        triggerAnim(HAMMER, STRIKE);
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
                    level.playSound(null, pos, SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.6f, 0.7f);
                    heart.triggerAnim(BUILD, ASSEMBLE);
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

    // ------------------------------------------------------------------ GeckoLib

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<ForgeHeartBlockEntity>("idle", 0, test -> test.setAndContinue(IDLE_ANIM)));
        controllers.add(new AnimationController<ForgeHeartBlockEntity>(BUILD, 0, test -> PlayState.STOP)
                .triggerableAnim(ASSEMBLE, ASSEMBLE_ANIM));
        controllers.add(new AnimationController<ForgeHeartBlockEntity>(HAMMER, 0, test -> PlayState.STOP)
                .triggerableAnim(STRIKE, STRIKE_ANIM));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
