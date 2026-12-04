package com.bleachmod.core;

import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.CharmData;
import com.bleachmod.progression.SoulData;

import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

public final class ModAttachments {
    public static final DeferredRegister<AttachmentType<?>> REGISTER =
            DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);

    /** Per-player progression. Saved, kept through death, and synced to every client that can see the player. */
    public static final Supplier<AttachmentType<SoulData>> SOUL = REGISTER.register("soul",
            () -> AttachmentType.builder(() -> SoulData.DEFAULT)
                    .serialize(SoulData.CODEC)
                    .sync(SoulData.STREAM_CODEC)
                    .copyOnDeath()
                    .build());

    /**
     * Spiritual pressure felt by a player (HUD icon) and latent Reiatsu (spirit sense). Synced only to that player.
     * The live fields are not saved; latent Reiatsu is saved and kept through death. Read it through SpiritPressure.
     */
    public static final Supplier<AttachmentType<PressureState>> PRESSURE = REGISTER.register("pressure",
            () -> AttachmentType.builder(() -> PressureState.NONE)
                    .serialize(PressureState.CODEC)
                    .sync((holder, to) -> holder == to, PressureState.STREAM_CODEC)
                    .copyOnDeath()
                    .build());

    /**
     * The three charm slots. Saved, and synced to every client that can see the player (the charms are drawn on the
     * body by {@code client.charm.CharmLayer}; the data is only the three visible stacks, nothing private). Copied on
     * respawn; when keepInventory is off the slots are emptied (dropped) at death first, so only keepInventory carries
     * them over. Read it through {@code Charms}.
     */
    public static final Supplier<AttachmentType<CharmData>> CHARMS = REGISTER.register("charms",
            () -> AttachmentType.builder(() -> CharmData.EMPTY)
                    .serialize(CharmData.CODEC)
                    .sync(CharmData.STREAM_CODEC)
                    .copyOnDeath()
                    .build());

    private ModAttachments() {
    }
}
