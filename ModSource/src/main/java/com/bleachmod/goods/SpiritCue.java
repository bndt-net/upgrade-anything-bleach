package com.bleachmod.goods;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.SpiritPressure;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/**
 * Sights and sounds that belong to a spirit (a Hollow a bait called, a Plus soul sent on), sent only to the players
 * who perceive that spirit ({@link SpiritPressure#perceives}). A player who cannot sense Hollows sees and hears
 * nothing of them (Design/Progression.md).
 */
final class SpiritCue {
    private SpiritCue() {
    }

    /** One effect and one sound at {@code at}, for the players who perceive {@code spirit}. Nothing if it is null. */
    static void play(ServerLevel level, Vec3 at, @Nullable Entity spirit, VfxKind kind, SoundEvent sound, SoundSource source,
                     float volume, float pitch) {
        if (spirit == null) {
            return;
        }
        Vfx.play(level, at, kind, Vec3.ZERO, 1f, Vfx.DEFAULT_COLOR, p -> SpiritPressure.perceives.test(p, spirit));
        double range = sound.getRange(volume);
        ClientboundSoundPacket packet = new ClientboundSoundPacket(BuiltInRegistries.SOUND_EVENT.wrapAsHolder(sound), source,
                at.x, at.y, at.z, volume, pitch, level.getRandom().nextLong());
        for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(at) < range * range && SpiritPressure.perceives.test(p, spirit)) {
                p.connection.send(packet);
            }
        }
    }
}
