package com.bleachmod.devtest;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

/**
 * What each player's showcase gallery built (saved with the world, in the overworld's data), so {@code /test clear}
 * still works after a restart, plus who has already confirmed a gallery in this world.
 */
public final class GalleryData extends SavedData {
    /** One VFX pad: the effect name, its tint and where it plays. */
    public record Pad(String kind, int color, BlockPos pos) {
        static final Codec<Pad> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("kind").forGetter(Pad::kind),
                Codec.INT.fieldOf("color").forGetter(Pad::color),
                BlockPos.CODEC.fieldOf("pos").forGetter(Pad::pos)).apply(i, Pad::new));
    }

    /** One built section: its own run id (entity tag), the boxes it replaced, where /test tp lands, and its VFX pads. */
    public record Section(String name, long run, List<BoundingBox> boxes, BlockPos anchor, float yaw, List<Pad> pads) {
        static final Codec<Section> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("name").forGetter(Section::name),
                Codec.LONG.fieldOf("run").forGetter(Section::run),
                BoundingBox.CODEC.listOf().fieldOf("boxes").forGetter(Section::boxes),
                BlockPos.CODEC.fieldOf("anchor").forGetter(Section::anchor),
                Codec.FLOAT.fieldOf("yaw").forGetter(Section::yaw),
                Pad.CODEC.listOf().fieldOf("pads").forGetter(Section::pads)).apply(i, Section::new));

        public Section {
            boxes = new ArrayList<>(boxes);
            pads = new ArrayList<>(pads);
        }
    }

    /** A player's gallery: its dimension, layout frame and the sections built so far. */
    public record Gallery(ResourceKey<Level> dimension, BlockPos origin, Direction forward, Map<String, Section> sections) {
        static final Codec<Gallery> CODEC = RecordCodecBuilder.create(i -> i.group(
                Level.RESOURCE_KEY_CODEC.fieldOf("dimension").forGetter(Gallery::dimension),
                BlockPos.CODEC.fieldOf("origin").forGetter(Gallery::origin),
                Direction.CODEC.fieldOf("forward").forGetter(Gallery::forward),
                Codec.unboundedMap(Codec.STRING, Section.CODEC).fieldOf("sections").forGetter(Gallery::sections))
                .apply(i, Gallery::new));

        public Gallery {
            sections = new HashMap<>(sections);
        }
    }

    private static final Codec<GalleryData> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.unboundedMap(Codec.STRING, Gallery.CODEC).fieldOf("galleries").forGetter(d -> d.galleries),
            Codec.STRING.listOf().fieldOf("confirmed").forGetter(d -> List.copyOf(d.confirmed)))
            .apply(i, GalleryData::new));

    private static final SavedDataType<GalleryData> TYPE = new SavedDataType<>(BleachMod.id("devtest_gallery"), GalleryData::new, CODEC);

    private final Map<String, Gallery> galleries;
    private final Set<String> confirmed;
    private @Nullable Set<Long> activeRuns;

    private GalleryData() {
        this(Map.of(), List.of());
    }

    private GalleryData(Map<String, Gallery> galleries, List<String> confirmed) {
        this.galleries = new HashMap<>(galleries);
        this.confirmed = new HashSet<>(confirmed);
    }

    public static GalleryData get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(TYPE);
    }

    public @Nullable Gallery gallery(UUID player) {
        return this.galleries.get(player.toString());
    }

    public void putGallery(UUID player, Gallery gallery) {
        this.galleries.put(player.toString(), gallery);
        changed();
    }

    public void removeGallery(UUID player) {
        this.galleries.remove(player.toString());
        changed();
    }

    /** Call after changing a gallery's sections or boxes in place. */
    public void changed() {
        this.activeRuns = null;
        setDirty();
    }

    public boolean hasConfirmed(UUID player) {
        return this.confirmed.contains(player.toString());
    }

    public void confirm(UUID player) {
        if (this.confirmed.add(player.toString())) {
            setDirty();
        }
    }

    /** Is a gallery entity's run still built? Entities of cleared runs are dropped when their chunk loads. */
    public boolean isActive(long run) {
        Set<Long> runs = this.activeRuns;
        if (runs == null) {
            runs = new HashSet<>();
            for (Gallery g : this.galleries.values()) {
                for (Section s : g.sections().values()) {
                    runs.add(s.run());
                }
            }
            this.activeRuns = runs;
        }
        return runs.contains(run);
    }
}
