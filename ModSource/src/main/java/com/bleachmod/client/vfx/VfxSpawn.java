package com.bleachmod.client.vfx;

import java.util.function.Supplier;

import net.minecraft.client.Minecraft;
import net.minecraft.client.particle.Particle;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.server.level.ParticleStatus;
import net.minecraft.util.RandomSource;

/** Creates VFX particles under the instance budget; the global cap is the engine's
 * {@link net.minecraft.core.particles.ParticleLimit} on {@link BleachParticle}. */
final class VfxSpawn {
    static final RandomSource RAND = RandomSource.create();

    /**
     * A new particle at (x, y, z), counted against {@code e}'s budget (if {@code e} is not null), or null when the
     * budget is used up (past the global cap the engine silently drops it). Configure it right away; it first ticks next client tick.
     */
    static BleachParticle at(VfxInstance e, Supplier<SimpleParticleType> type, double x, double y, double z) {
        if (e != null && e.spawned >= e.budget) {
            return null;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return null;
        }
        Particle p = mc.particleEngine.createParticle(type.get(), x, y, z, 0, 0, 0);
        if (!(p instanceof BleachParticle bp)) {
            return null;
        }
        if (e != null) {
            e.spawned++;
        }
        return bp;
    }

    /** Count multiplier for the game's particle setting. */
    static float density() {
        ParticleStatus status = Minecraft.getInstance().options.particles().get();
        return switch (status) {
            case DECREASED -> VfxTune.DENSITY_DECREASED;
            case MINIMAL -> VfxTune.DENSITY_MINIMAL;
            default -> VfxTune.DENSITY_ALL;
        };
    }

    static boolean minimal() {
        return Minecraft.getInstance().options.particles().get() == ParticleStatus.MINIMAL;
    }

    static float range(float lo, float hi) {
        return lo + RAND.nextFloat() * (hi - lo);
    }

    static int range(int lo, int hi) {
        return lo + RAND.nextInt(hi - lo + 1);
    }

    /** -1..1 */
    static float signed() {
        return RAND.nextFloat() * 2f - 1f;
    }

    private VfxSpawn() {
    }
}
