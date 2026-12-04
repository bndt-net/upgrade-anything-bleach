package com.bleachmod.world;

import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/** Per-player data of the World lane. Saved with the player, so it survives logout. Server only (not synced). */
public final class WorldAttachments {
    static final DeferredRegister<AttachmentType<?>> REGISTER = DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);

    /**
     * A Dangai crossing in progress: which crossing, where the gate was taking the player, and how long they have been
     * inside (counted only while they are in the Dangai, for the leaving message). {@code crossing < 0} means none.
     * Not copied on death: dying ends the crossing.
     */
    public static final class DangaiTrip {
        static final DangaiTrip NONE = new DangaiTrip(-1, Level.OVERWORLD, BlockPos.ZERO, 0);
        static final MapCodec<DangaiTrip> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
                com.mojang.serialization.Codec.INT.fieldOf("crossing").forGetter(t -> t.crossing),
                Level.RESOURCE_KEY_CODEC.fieldOf("destination").forGetter(t -> t.destination),
                BlockPos.CODEC.fieldOf("destination_pos").forGetter(t -> t.destinationPos),
                com.mojang.serialization.Codec.INT.fieldOf("ticks_inside").forGetter(t -> t.ticksInside))
                .apply(i, DangaiTrip::new));

        final int crossing;
        final ResourceKey<Level> destination;
        final BlockPos destinationPos;
        int ticksInside;

        DangaiTrip(int crossing, ResourceKey<Level> destination, BlockPos destinationPos, int ticksInside) {
            this.crossing = crossing;
            this.destination = destination;
            this.destinationPos = destinationPos;
            this.ticksInside = ticksInside;
        }

        boolean active() {
            return this.crossing >= 0;
        }
    }

    /**
     * A player fired up to the Royal Palace: the cannon they came from, and whether they are falling back down from
     * the palace right now. {@code active = false} means none. Kept through death so the fall rule still knows the cannon.
     */
    public record PalaceTrip(boolean active, BlockPos cannon, boolean falling) {
        static final PalaceTrip NONE = new PalaceTrip(false, BlockPos.ZERO, false);
        static final MapCodec<PalaceTrip> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
                com.mojang.serialization.Codec.BOOL.fieldOf("active").forGetter(PalaceTrip::active),
                BlockPos.CODEC.fieldOf("cannon").forGetter(PalaceTrip::cannon),
                com.mojang.serialization.Codec.BOOL.fieldOf("falling").forGetter(PalaceTrip::falling))
                .apply(i, PalaceTrip::new));
    }

    public static final Supplier<AttachmentType<DangaiTrip>> DANGAI_TRIP = REGISTER.register("dangai_trip",
            () -> AttachmentType.builder(() -> DangaiTrip.NONE).serialize(DangaiTrip.CODEC, DangaiTrip::active).build());

    public static final Supplier<AttachmentType<PalaceTrip>> PALACE_TRIP = REGISTER.register("palace_trip",
            () -> AttachmentType.builder(() -> PalaceTrip.NONE).serialize(PalaceTrip.CODEC, PalaceTrip::active).copyOnDeath().build());

    static void register(IEventBus modBus) {
        REGISTER.register(modBus);
    }

    private WorldAttachments() {
    }
}
