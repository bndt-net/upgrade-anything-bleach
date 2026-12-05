package com.bleachmod.combat;

import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;

import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/** Player data owned by the Combat lane: the Quincy and Fullbringer counters ({@link PathData}), the Hollow's Devoured points. */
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

    /**
     * Fullbring Focus stacks held back from a death's drops until the player respawns. On the dead player, saved with
     * them, so a logout or a server stop on the death screen does not lose the Focus. Not copied on death:
     * {@code PathEvents.onClone} reads it from the old body.
     */
    public static final Supplier<AttachmentType<List<ItemStack>>> KEPT_FOCUS = REGISTER.register("kept_focus",
            () -> AttachmentType.<List<ItemStack>>builder(() -> List.of())
                    .serialize(ItemStack.OPTIONAL_CODEC.orElse(ItemStack.EMPTY).listOf().optionalFieldOf("items", List.of()),
                            kept -> !kept.isEmpty())
                    .build());

    /**
     * The shared power keys' toggles ({@link Stances}): a bit set of empowered strikes, guard and spirit sense. Synced
     * to the owning player only (the HUD tags). Not saved and not copied on death, so a relog or a respawn starts with
     * everything off.
     */
    public static final Supplier<AttachmentType<Integer>> STANCES = REGISTER.register("stances",
            () -> AttachmentType.builder(() -> 0)
                    .sync((holder, to) -> holder == to, ByteBufCodecs.VAR_INT)
                    .build());

    /**
     * The Hollow path's Devoured points (Design/Paths.md, "Devouring"): what feeds the Adjuchas stage. Saved, kept
     * through death, synced to the owning player only (the HUD may show it). Back to 0 when the path is left
     * ({@code Progression.onForsake}, wired in {@link CombatInit}).
     */
    public static final Supplier<AttachmentType<Integer>> DEVOURED = REGISTER.register("devoured",
            () -> AttachmentType.builder(() -> 0)
                    .serialize(Codec.INT.fieldOf("points"))
                    .copyOnDeath()
                    .sync((holder, to) -> holder == to, ByteBufCodecs.VAR_INT)
                    .build());

    /**
     * Which Fullbring a Fullbringer's Focus holds ({@link FullbringKind}): 0 not chosen yet (the kind then follows the
     * player's id), else the kind's number. Saved, kept through death, synced to everyone who sees the player (the HUD
     * reads the owner's; a look per kind may read the others').
     */
    public static final Supplier<AttachmentType<Integer>> FULLBRING_KIND = REGISTER.register("fullbring_kind",
            () -> AttachmentType.builder(() -> 0)
                    .serialize(Codec.INT.fieldOf("kind"))
                    .copyOnDeath()
                    .sync(ByteBufCodecs.VAR_INT)
                    .build());

    /** A Hollow player's Devoured points (0 for anyone else). Safe on either side: synced to the owner. */
    public static int devoured(Player player) {
        return player.getData(DEVOURED);
    }

    static void setDevoured(Player player, int points) {
        int want = Math.max(0, points);
        if (want != devoured(player)) {
            player.setData(DEVOURED, want);
        }
    }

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
