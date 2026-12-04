package com.bleachmod.combat;

import java.util.Map;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;

import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/** Player data owned by the Combat lane: the Quincy and Fullbringer counters ({@link PathData}). */
public final class CombatAttachments {
    static final DeferredRegister<AttachmentType<?>> REGISTER =
            DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);

    /** Saved and kept through death; server only. */
    public static final Supplier<AttachmentType<PathData>> PATH = REGISTER.register("path_counters",
            () -> AttachmentType.builder(() -> PathData.DEFAULT)
                    .serialize(PathData.CODEC)
                    .copyOnDeath()
                    .build());

    /** Soul Forge Hammer: wall-clock time (ms) of the player's last use; one use per real hour. Saved, kept through death. */
    public static final Supplier<AttachmentType<Long>> HAMMER_USED = REGISTER.register("soul_forge_hammer_used",
            () -> AttachmentType.builder(() -> 0L)
                    .serialize(Codec.LONG.fieldOf("time"))
                    .copyOnDeath()
                    .build());

    /** Mask mastery: Hollow kills made with the Hollow Mask on in Hueco Mundo (Design/Expansion.md 21.2). Saved, kept through death. */
    public static final Supplier<AttachmentType<Integer>> MASK_KILLS = REGISTER.register("mask_mastery_kills",
            () -> AttachmentType.builder(() -> 0)
                    .serialize(Codec.INT.fieldOf("kills"))
                    .copyOnDeath()
                    .build());

    /**
     * Summoning brazier cooldowns, on the brazier's chunk: block position ({@code BlockPos.asLong} as text) to the game
     * time it may be used again. Expired entries are dropped when the next one is written.
     */
    public static final Supplier<AttachmentType<Map<String, Long>>> BRAZIER_READY = REGISTER.register("brazier_ready",
            () -> AttachmentType.<Map<String, Long>>builder(() -> Map.of())
                    .serialize(Codec.unboundedMap(Codec.STRING, Codec.LONG).fieldOf("ready"))
                    .build());

    public static PathData get(Player player) {
        return player.getData(PATH);
    }

    public static void set(Player player, PathData data) {
        if (!data.equals(get(player))) {
            player.setData(PATH, data);
        }
    }

    private CombatAttachments() {
    }
}
