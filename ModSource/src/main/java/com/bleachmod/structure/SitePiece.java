package com.bleachmod.structure;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;

/**
 * A site, or one district of a large site, as one piece. Each chunk the box touches runs the site's layout once with a {@link Builder} clipped to
 * that chunk, so the building is written slice by slice and guards are spawned by the one chunk they stand in.
 */
public final class SitePiece extends StructurePiece {
    final Site site;
    final long seed;
    final BlockPos centre;
    final Rotation turn;
    /** Which of the site's {@link Site#parts} this piece builds. */
    final int part;

    SitePiece(Site site, long seed, BlockPos centre, Rotation turn, int part) {
        super(StructureInit.PIECE.get(), 0, box(site.parts().get(part), centre, turn));
        setOrientation(null);
        this.site = site;
        this.seed = seed;
        this.centre = centre;
        this.turn = turn;
        this.part = part;
    }

    public SitePiece(CompoundTag tag) {
        super(StructureInit.PIECE.get(), tag);
        setOrientation(null);
        Site s = Site.byId(tag.getStringOr("Site", ""));
        this.site = s == null ? Site.HOLLOW_DEN : s;
        this.seed = tag.getLongOr("Seed", 0L);
        this.centre = new BlockPos(tag.getIntOr("X", 0), tag.getIntOr("Y", 64), tag.getIntOr("Z", 0));
        this.turn = Rotation.values()[Math.floorMod(tag.getIntOr("Turn", 0), 4)];
        this.part = tag.getIntOr("Part", 0);
    }

    @Override
    protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
        tag.putString("Site", site.id);
        tag.putLong("Seed", seed);
        tag.putInt("X", centre.getX());
        tag.putInt("Y", centre.getY());
        tag.putInt("Z", centre.getZ());
        tag.putInt("Turn", turn.ordinal());
        tag.putInt("Part", part);
    }

    /** The part's local box, turned with the site and set on its centre. */
    private static BoundingBox box(Site.Part p, BlockPos c, Rotation turn) {
        BlockPos a = new BlockPos(p.x1(), p.y1(), p.z1()).rotate(turn);
        BlockPos b = new BlockPos(p.x2(), p.y2(), p.z2()).rotate(turn);
        return new BoundingBox(c.getX() + Math.min(a.getX(), b.getX()), c.getY() + Math.min(a.getY(), b.getY()),
                c.getZ() + Math.min(a.getZ(), b.getZ()), c.getX() + Math.max(a.getX(), b.getX()), c.getY() + Math.max(a.getY(), b.getY()),
                c.getZ() + Math.max(a.getZ(), b.getZ()));
    }

    @Override
    public void postProcess(WorldGenLevel level, StructureManager manager, ChunkGenerator generator, RandomSource random,
            BoundingBox chunkBB, ChunkPos chunkPos, BlockPos referencePos) {
        layout(new Builder(level, chunkBB, boundingBox, centre, turn, seed), site, part);
    }

    /** Runs the layout of {@code part} of {@code site} into {@code b} (the game's chunks, or the offline preview). */
    static void layout(Builder b, Site site, int part) {
        switch (site) {
            case URAHARA_SHOP -> Layouts.uraharaShop(b);
            case HOLLOW_DEN -> Layouts.hollowDen(b);
            case ACADEMY_DOJO -> SoulSocietyLayouts.academyDojo(b);
            case SENKAIMON_SHRINE -> SoulSocietyLayouts.senkaimonShrine(b);
            case LAS_NOCHES_OUTPOST -> HuecoLayouts.lasNochesOutpost(b);
            case MENOS_PIT -> HuecoLayouts.menosPit(b);
            case ROADSIDE_SHRINE -> OverworldLayouts.roadsideShrine(b);
            case TORII_SHRINE -> OverworldLayouts.toriiShrine(b);
            case SOUL_BURIAL_GROUND -> OverworldLayouts.soulBurialGround(b);
            case ABANDONED_CLINIC -> OverworldLayouts.abandonedClinic(b);
            case VISORED_WAREHOUSE -> OverworldLayouts.visoredWarehouse(b);
            case QUINCY_RUINS -> OverworldLayouts.quincyRuins(b);
            case XCUTION_HIDEOUT -> OverworldLayouts.xcutionHideout(b);
            case RUKONGAI_VILLAGE -> SoulSocietyLayouts.rukongaiVillage(b);
            case SEIREITEI -> SeireiteiLayouts.seireitei(b, part);
            case SHIBA_HOUSE -> SoulSocietyLayouts.shibaHouse(b);
            case ROYAL_PALACE -> PalaceLayouts.build(b, part);
            case LAS_NOCHES -> LasNochesLayouts.build(b, part);
            case PROVING_PIT -> HuecoLayouts.provingPit(b);
            case PRIVARON_TOWER_DORDONI -> HuecoLayouts.dordoniTower(b);
            case PRIVARON_TOWER_CIRUCCI -> HuecoLayouts.cirucciTower(b);
            case PRIVARON_TOWER_GANTENBAINNE -> HuecoLayouts.gantenbainneTower(b);
            case LOST_EXPEDITION_CAMP -> HuecoLayouts.lostExpeditionCamp(b);
            case MENOS_RIFT -> MenosRiftLayout.build(b);
        }
    }
}
