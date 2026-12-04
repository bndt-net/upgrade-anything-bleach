package com.bleachmod.client.vfx;

import java.util.HashMap;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;

/**
 * The sound beats of an effect, layered by the effect graph on the tick they belong to (a charge hum at the wind-up,
 * nothing in the still beat, a boom and a crack on the release). An id is either the mod's own technique one-shot
 * ({@code bleachmod:technique.*}, see {@code entity/TechniqueSoundEvents}) or a vanilla sound event (no namespace).
 * Played locally at the effect's position, so they fall off with distance like any world sound and are never sent by the
 * server. The ids are checked by {@code tools/vfx/gen_vfx.py}: vanilla ones against the game's sound list, the mod's
 * against {@code assets/bleachmod/sounds.json}.
 */
final class VfxSound {
    private static final HashMap<String, SoundEvent> CACHE = new HashMap<>();
    /** No more than this many effect sounds start in one client tick (a crowd of effects must not become a wall of noise). */
    private static final int PER_TICK = 6;
    private static int stamp;
    private static int used;

    static void play(String id, double x, double y, double z, float volume, float pitch) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level == null || id == null || volume <= 0f) {
            return;
        }
        int now = VfxMesh.clock();
        if (now != stamp) {
            stamp = now;
            used = 0;
        }
        if (used >= PER_TICK) {
            return;
        }
        SoundEvent event = CACHE.get(id);
        if (event == null) {
            if (CACHE.containsKey(id)) {
                return;      // looked up before and not in this game version
            }
            // "bleachmod:technique.shikai" or a bare vanilla id ("block.glass.break" = minecraft:block.glass.break)
            Identifier key = Identifier.tryParse(id);
            event = key == null ? null : BuiltInRegistries.SOUND_EVENT.getValue(key);
            if (event == null && key != null && key.getNamespace().equals("bleachmod")) {
                // the lane's own sounds (technique.moment_*) live only in sounds.json: the client plays them by location
                event = SoundEvent.createVariableRangeEvent(key);
            }
            CACHE.put(id, event);
            if (event == null) {
                return;
            }
        }
        used++;
        level.playLocalSound(x, y, z, event, SoundSource.PLAYERS, volume, pitch, false);
    }

    private VfxSound() {
    }
}
