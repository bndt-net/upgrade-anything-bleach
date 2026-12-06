package com.bleachmod.structure;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * Structure lane: generated buildings and ruins whose chests hold the items that cannot be crafted. One structure type
 * ({@code bleachmod:site}) and one piece type serve every place; the data files in worldgen/structure pick the site.
 */
public final class StructureInit {
    static final DeferredRegister<StructureType<?>> TYPES = DeferredRegister.create(Registries.STRUCTURE_TYPE, BleachMod.MODID);
    static final DeferredRegister<StructurePieceType> PIECES = DeferredRegister.create(Registries.STRUCTURE_PIECE, BleachMod.MODID);

    public static final DeferredHolder<StructureType<?>, StructureType<SiteStructure>> SITE = TYPES.register("site",
            () -> new StructureType<SiteStructure>() {
                @Override
                public MapCodec<SiteStructure> codec() {
                    return SiteStructure.CODEC;
                }
            });

    public static final DeferredHolder<StructurePieceType, StructurePieceType> PIECE = PIECES.register("site",
            () -> (StructurePieceType.ContextlessType) SitePiece::new);

    static final DeferredRegister<AttachmentType<?>> ATTACHMENTS = DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, BleachMod.MODID);

    /** The Proving Pit gong tier each player last picked (1 = tier I). Saved with the player, kept through death. */
    public static final DeferredHolder<AttachmentType<?>, AttachmentType<Integer>> PIT_GONG_TIER = ATTACHMENTS.register("pit_gong_tier",
            () -> AttachmentType.builder(() -> 1)
                    .serialize(Codec.INT.fieldOf("tier"))
                    .copyOnDeath()
                    .build());

    public static void init(IEventBus modBus) {
        TYPES.register(modBus);
        ATTACHMENTS.register(modBus);
        PIECES.register(modBus);
        SiteApart.init(modBus);
        StructureBlocks.init(modBus);
        Talismans.init(modBus);
    }

    private StructureInit() {
    }
}
