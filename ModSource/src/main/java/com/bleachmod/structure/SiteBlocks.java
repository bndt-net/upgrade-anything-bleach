package com.bleachmod.structure;

import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.level.block.state.properties.SlabType;

/**
 * Blocks by id. Blocks of other lanes (and coloured vanilla blocks) are looked up in the registry when a structure is
 * built, with a vanilla fallback when the id is not registered, so this lane never imports another lane's classes.
 */
final class SiteBlocks {
    private SiteBlocks() {
    }

    /** The block registered under {@code id}, or {@code fallback} when there is none. */
    static BlockState of(String id, Block fallback) {
        Identifier key = Identifier.tryParse(id);
        // BLOCK is a defaulted registry: getValue on a missing id would return air, so ask first.
        if (key != null && BuiltInRegistries.BLOCK.containsKey(key)) {
            return BuiltInRegistries.BLOCK.getValue(key).defaultBlockState();
        }
        return fallback.defaultBlockState();
    }

    /** A vanilla block by its path ({@code "red_concrete"}); coloured and copper blocks have no field in Blocks. */
    static BlockState mc(String path) {
        return of("minecraft:" + path, Blocks.STONE);
    }

    /**
     * {@code s} with the property called {@code name} set to {@code value}, or {@code s} unchanged when the block has no
     * such property or value. Lets layouts set states of other lanes' blocks (and odd vanilla ones) without their classes.
     */
    static BlockState with(BlockState s, String name, String value) {
        Property<?> p = s.getBlock().getStateDefinition().getProperty(name);
        return p == null ? s : parsed(s, p, value);
    }

    private static <T extends Comparable<T>> BlockState parsed(BlockState s, Property<T> p, String value) {
        return p.getValue(value).map(v -> s.setValue(p, v)).orElse(s);
    }

    static BlockState stair(BlockState block, Direction facing, boolean upsideDown) {
        return stair(block.getBlock(), facing, upsideDown);
    }

    static BlockState slab(BlockState block, boolean top) {
        return slab(block.getBlock(), top);
    }

    /** Leaves that never decay, however far they are from a log. */
    static BlockState leaves(Block block) {
        return with(block.defaultBlockState(), "persistent", "true");
    }

    static BlockState of(Block block) {
        return block.defaultBlockState();
    }

    /** A stair whose high side faces {@code facing}. */
    static BlockState stair(Block block, Direction facing, boolean upsideDown) {
        BlockState s = block.defaultBlockState();
        if (!s.hasProperty(StairBlock.FACING)) return s;
        return s.setValue(StairBlock.FACING, facing).setValue(StairBlock.HALF, upsideDown ? Half.TOP : Half.BOTTOM);
    }

    static BlockState slab(Block block, boolean top) {
        BlockState s = block.defaultBlockState();
        if (!s.hasProperty(SlabBlock.TYPE)) return s;
        return s.setValue(SlabBlock.TYPE, top ? SlabType.TOP : SlabType.BOTTOM);
    }

    /** A ladder on the wall on the side opposite {@code facing}. */
    static BlockState ladder(Direction facing) {
        return Blocks.LADDER.defaultBlockState().setValue(LadderBlock.FACING, facing);
    }

    static BlockState lantern(Block block, boolean hanging) {
        return block.defaultBlockState().setValue(LanternBlock.HANGING, hanging);
    }

    /** A closed trapdoor lying in the upper half of its block, flush with a floor. */
    static BlockState floorHatch(Block block, Direction facing) {
        return block.defaultBlockState().setValue(TrapDoorBlock.FACING, facing).setValue(TrapDoorBlock.HALF, Half.TOP)
                .setValue(TrapDoorBlock.OPEN, false);
    }

    /** An open trapdoor standing against a wall: a shutter. */
    static BlockState shutter(Block block, Direction facing) {
        return block.defaultBlockState().setValue(TrapDoorBlock.FACING, facing).setValue(TrapDoorBlock.OPEN, true);
    }

    // Other lanes' blocks, by id, with the fallbacks used until (or unless) they are registered.
    static BlockState seireiteiWall() {
        return of("bleachmod:seireitei_wall", whiteConcrete().getBlock());
    }

    static BlockState seireiteiRoof() {
        return of("bleachmod:seireitei_roof", of("minecraft:orange_terracotta", Blocks.TERRACOTTA).getBlock());
    }

    static BlockState seireiteiFloor() {
        return of("bleachmod:seireitei_floor", Blocks.SMOOTH_STONE);
    }

    static BlockState sekkiseki() {
        return of("bleachmod:sekkiseki", Blocks.POLISHED_ANDESITE);
    }

    static BlockState rukonPlanks() {
        return of("bleachmod:rukon_planks", Blocks.OAK_PLANKS);
    }

    static BlockState senkaimonFrame() {
        return of("bleachmod:senkaimon_frame", Blocks.DARK_OAK_PLANKS);
    }

    static BlockState huecoSand() {
        return of("bleachmod:hueco_sand", Blocks.SAND);
    }

    static BlockState huecoSandstone() {
        return of("bleachmod:hueco_sandstone", Blocks.SMOOTH_SANDSTONE);
    }

    static BlockState huecoRock() {
        return of("bleachmod:hueco_rock", Blocks.CALCITE);
    }

    static BlockState lasNochesStone() {
        return of("bleachmod:las_noches_stone", Blocks.SMOOTH_QUARTZ);
    }

    static BlockState quartzLog() {
        return of("bleachmod:quartz_tree_log", Blocks.QUARTZ_PILLAR);
    }

    static BlockState quartzBranch() {
        return of("bleachmod:quartz_tree_branch", Blocks.QUARTZ_PILLAR);
    }

    static BlockState whiteConcrete() {
        return of("minecraft:white_concrete", Blocks.QUARTZ_BLOCK);
    }

    static BlockState whiteWool() {
        return of("minecraft:white_wool", Blocks.BIRCH_PLANKS);
    }

    static BlockState blackConcrete() {
        return of("minecraft:black_concrete", Blocks.OBSIDIAN);
    }

    static BlockState whitePane() {
        return of("minecraft:white_stained_glass_pane", Blocks.GLASS_PANE);
    }

    static BlockState spiritLantern() {
        return of("bleachmod:spirit_lantern", Blocks.SOUL_LANTERN);
    }

    /** A closed Shoji Door whose panel runs along {@code axis} (local frame). */
    static BlockState shojiDoor(Direction.Axis axis) {
        return with(of("bleachmod:shoji_door", Blocks.BIRCH_PLANKS), "axis", axis.getSerializedName());
    }

    static BlockState senkaimonThreshold() {
        return of("bleachmod:senkaimon_threshold", Blocks.POLISHED_BLACKSTONE);
    }

    static BlockState senkaimonLintel(Direction facing) {
        return with(of("bleachmod:senkaimon_lintel", Blocks.DARK_OAK_PLANKS), "facing", facing.getSerializedName());
    }

    static BlockState soulGrass() {
        return of("bleachmod:soul_grass", Blocks.GRASS_BLOCK);
    }

    static BlockState soulDirt() {
        return of("bleachmod:soul_dirt", Blocks.DIRT);
    }

    static BlockState kakakuCannon() {
        return of("bleachmod:kakaku_cannon", Blocks.LODESTONE);
    }

    static BlockState healingSpring() {
        return of("bleachmod:healing_spring", Blocks.WATER);
    }

    static BlockState reforgingPool() {
        return of("bleachmod:reforging_pool", Blocks.CAULDRON);
    }

    /** The block registered under {@code id}, or null while it is not registered (for blocks with no stand-in). */
    static BlockState ofOrNull(String id) {
        Identifier key = Identifier.tryParse(id);
        return key != null && BuiltInRegistries.BLOCK.containsKey(key) ? BuiltInRegistries.BLOCK.getValue(key).defaultBlockState() : null;
    }

    private static BlockState axis(BlockState s, Direction.Axis a) {
        return with(s, "axis", a.getSerializedName());
    }

    private static BlockState facing(BlockState s, Direction f) {
        return with(s, "facing", f.getSerializedName());
    }

    // ---- the 2026-12 building set (World lane's blocks, by id; vanilla look-alikes until they are registered)

    /** Grey flagstone paving (ishidatami): paths, courtyards, temple yards. */
    static BlockState ishidatami() {
        return of("bleachmod:ishidatami", Blocks.POLISHED_ANDESITE);
    }

    static Block ishidatamiSlab() {
        return of("bleachmod:ishidatami_slab", Blocks.POLISHED_ANDESITE_SLAB).getBlock();
    }

    static Block ishidatamiStairs() {
        return of("bleachmod:ishidatami_stairs", Blocks.POLISHED_ANDESITE_STAIRS).getBlock();
    }

    /** Rounded river cobbles: footings, foundations, well kerbs, terrace walls. */
    static BlockState riverStone() {
        return of("bleachmod:river_stone", Blocks.COBBLESTONE);
    }

    static BlockState riverStoneWall() {
        return of("bleachmod:river_stone_wall", Blocks.COBBLESTONE_WALL);
    }

    /** Cracked old white plaster: Rukongai walls and ruins. */
    static BlockState weatheredPlaster() {
        return of("bleachmod:weathered_plaster", mc("white_terracotta").getBlock());
    }

    /** Vermilion lacquered boards and posts (torii, shrines, gates). */
    static BlockState vermilionPlanks() {
        return of("bleachmod:vermilion_planks", Blocks.MANGROVE_PLANKS);
    }

    static BlockState vermilionPillar(Direction.Axis a) {
        return axis(of("bleachmod:vermilion_pillar", Blocks.STRIPPED_MANGROVE_LOG), a);
    }

    /** Black lacquered boards: noble rooms, the First Division, the palace's inner halls. */
    static BlockState blackLacquer() {
        return of("bleachmod:black_lacquer_planks", mc("black_concrete").getBlock());
    }

    /** The Royal Palace's white marble. */
    static BlockState soulKingMarble() {
        return of("bleachmod:soul_king_marble", Blocks.QUARTZ_BLOCK);
    }

    /** Gold leaf trim: beams, eaves and ridge ends of the palace. */
    static BlockState goldLeafTrim() {
        return of("bleachmod:gold_leaf_trim", Blocks.GOLD_BLOCK);
    }

    static BlockState cedarLog(Direction.Axis a) {
        return axis(of("bleachmod:cedar_log", Blocks.SPRUCE_LOG), a);
    }

    static BlockState cedarLeaves() {
        return leaves(of("bleachmod:cedar_leaves", Blocks.SPRUCE_LEAVES).getBlock());
    }

    /** Maple wood: the momiji's trunk, and the ginkgo's. */
    static BlockState mapleLog(Direction.Axis a) {
        return axis(of("bleachmod:maple_log", Blocks.DARK_OAK_LOG), a);
    }

    static BlockState mapleLeaves() {
        return leaves(of("bleachmod:maple_leaves", Blocks.CHERRY_LEAVES).getBlock());
    }

    static BlockState ginkgoLeaves() {
        return leaves(of("bleachmod:ginkgo_leaves", Blocks.BIRCH_LEAVES).getBlock());
    }

    // ---- the 2026-12 decorations

    static BlockState taikoDrum(Direction f) {
        return facing(of("bleachmod:taiko_drum", Blocks.BARREL), f);
    }

    static BlockState incenseBurner(Direction f) {
        return facing(of("bleachmod:incense_burner", Blocks.DECORATED_POT), f);
    }

    /** A rack of practice swords on the floor (the Zanpakuto stand is one blade; this is the dojo's rack). */
    static BlockState swordRack(Direction f) {
        return facing(of("bleachmod:sword_rack", Blocks.SPRUCE_FENCE), f);
    }

    /** The bamboo deer-scarer by a pond, its spout towards {@code f}. */
    static BlockState shishiOdoshi(Direction f) {
        return facing(of("bleachmod:shishi_odoshi", Blocks.BAMBOO_FENCE), f);
    }

    /** A folding screen standing on the floor, its painted face towards {@code f}. */
    static BlockState byobu(Direction f) {
        return facing(of("bleachmod:byobu_screen", mc("white_stained_glass_pane").getBlock()), f);
    }
}
