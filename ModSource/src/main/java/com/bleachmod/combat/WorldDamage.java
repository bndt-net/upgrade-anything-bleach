package com.bleachmod.combat;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.function.BiPredicate;
import java.util.function.BooleanSupplier;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.Balance;
import com.bleachmod.world.Travel;

import it.unimi.dsi.fastutil.longs.LongSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.EventHooks;

/**
 * Craters carved by Ceros (the player's masked Cero, the Hollows' and the Espada's). One routine for all of them:
 * {@link #crater}. Server side only; the sizes are in {@link CombatStats} ("World damage"), the switches in
 * {@link Balance} ({@code ceroCraters}, {@code craterSize}).
 *
 * <p>Never breaks: air, blocks with a block entity, unbreakable blocks, anything harder than
 * {@link CombatStats#CRATER_MAX_HARDNESS} (fluids, obsidian and tougher survive), blocks tagged {@link #CERO_PROOF} or
 * {@code minecraft:wither_immune}, and anything inside a piece of one of this mod's generated structures.
 * A player's Cero breaks only where that player could (not in Adventure or Spectator; spawn protection and world border
 * via {@code mayInteract}); a mob's only when mob griefing is allowed (NeoForge's {@code canEntityGrief}, which also asks
 * other mods). Nothing inside Upgrade Arsenal's instanced arcs. With Upgrade Arsenal 1.5.0 present the compat bridge
 * fills {@link #canChange} and {@link #blockDamageAllowed} with the pack's own protection rules.
 *
 * <p>Big craters are queued and removed centre first, rim last, at most {@link CombatStats#CRATER_BLOCKS_PER_TICK} blocks
 * a tick across all craters, so a volley of Gillian Ceros never stalls the server.
 */
public final class WorldDamage {
    /** Blocks a Cero never breaks: Sekkiseki, portals, gates, forge and altar parts, structure keys, trophies. */
    public static final TagKey<Block> CERO_PROOF = TagKey.create(Registries.BLOCK, BleachMod.id("cero_proof"));

    /**
     * Extra per-block rule from another mod (Upgrade Arsenal's {@code Protect.canChange}: boss regions, dungeon sites).
     * Set once by {@code compat.arsenal.DestructionBridge}; true everywhere by default.
     */
    public static volatile BiPredicate<ServerLevel, BlockPos> canChange = (level, pos) -> true;
    /** Whether another mod's server config allows terrain damage at all (Upgrade Arsenal's block-damage switch). */
    public static volatile BooleanSupplier blockDamageAllowed = () -> true;

    /**
     * Upgrade Arsenal's instanced arc dimension: no crater there. Same id as {@link Travel#ARCS_DIMENSION} (World lane).
     */
    private static final String ARCS_DIMENSION = Travel.ARCS_DIMENSION;
    /** Every this many removed blocks shows the vanilla break particles (all of them would flood the network). */
    private static final int PARTICLE_EVERY = 3;
    /** Neighbour-update depth passed to {@code destroyBlock} (the vanilla default). */
    private static final int UPDATE_LIMIT = 512;

    private record Job(ServerLevel level, @Nullable Entity source, List<BlockPos> blocks, boolean drops, boolean player) {
    }

    private static final Deque<Job> QUEUE = new ArrayDeque<>();
    private static int jobIndex;
    private static boolean pumping;
    private static int lastPumpTick = Integer.MIN_VALUE;

    private WorldDamage() {
    }

    // ------------------------------------------------------------------ sizes

    /**
     * Crater radius for a Cero of this kind fired by {@code owner}, before the config factor: red, green or black by
     * kind, bigger for a towering shooter (a Gillian). 0 for anything that is not a Cero (Bala included).
     */
    public static float ceroRadius(ProjectileKind kind, @Nullable Entity owner) {
        float base = switch (kind) {
            case CERO -> CombatStats.CERO_CRATER_RED;
            case CERO_GREEN -> CombatStats.CERO_CRATER_GREEN;
            case CERO_BLACK -> CombatStats.CERO_CRATER_BLACK;
            default -> 0f;
        };
        if (base <= 0 || owner == null) {
            return base;
        }
        float extra = Math.max(0f, owner.getBbHeight() - CombatStats.CERO_CRATER_BODY_FROM) * CombatStats.CERO_CRATER_PER_BODY_BLOCK;
        return extra <= 0 ? base : Math.max(base, Math.min(CombatStats.CERO_CRATER_GIANT_MAX, base + extra));
    }

    // ------------------------------------------------------------------ crater

    /**
     * Carves a ragged, slightly flattened sphere of {@code radius} blocks (before the config's {@code craterSize}) at
     * {@code centre}. {@code source} is the Cero's owner (a player, a mob or null). Returns the number of blocks queued.
     */
    public static int crater(ServerLevel level, @Nullable Entity source, Vec3 centre, float radius) {
        if (!Balance.ceroCraters() || !blockDamageAllowed.getAsBoolean()) {
            return 0;
        }
        if (ARCS_DIMENSION.equals(level.dimension().identifier().toString())) {
            return 0;
        }
        float r = Math.min(CombatStats.CRATER_MAX_RADIUS, radius * Balance.craterSize());
        if (r < CombatStats.CRATER_MIN_RADIUS) {
            return 0;
        }
        ServerPlayer player = source instanceof ServerPlayer p ? p : null;
        if (player != null) {
            if (player.gameMode().isBlockPlacingRestricted() || !player.mayBuild()) {
                return 0; // Adventure, Spectator, or a player who may not build
            }
        } else if (!EventHooks.canEntityGrief(level, source)) {
            return 0; // the mob griefing game rule (or another mod) says no
        }

        BlockPos c = BlockPos.containing(centre);
        int span = Mth.ceil(r);
        double r2 = (double) r * r;
        double flatten = CombatStats.CRATER_FLATTEN;
        List<BoundingBox> keep = structurePieces(level, c, span);
        List<BlockPos> out = new ArrayList<>();
        for (BlockPos q : BlockPos.betweenClosed(c.offset(-span, -span, -span), c.offset(span, span, span))) {
            double dx = q.getX() - c.getX(), dy = (q.getY() - c.getY()) / flatten, dz = q.getZ() - c.getZ();
            double d2 = dx * dx + dy * dy + dz * dz;
            // A ragged rim reads as a blast, not a perfect ball.
            if (d2 > r2 * (1.0 - CombatStats.CRATER_RAGGED + CombatStats.CRATER_RAGGED * level.getRandom().nextDouble())) {
                continue;
            }
            if (!level.isLoaded(q) || insideAny(keep, q) || !breakable(level, q, level.getBlockState(q), player)) {
                continue;
            }
            out.add(q.immutable());
            if (out.size() >= CombatStats.CRATER_MAX_BLOCKS) {
                break;
            }
        }
        if (out.isEmpty()) {
            return 0;
        }
        // Centre first, rim last: the crater opens outward.
        out.sort((a, b) -> Double.compare(a.distSqr(c), b.distSqr(c)));
        QUEUE.add(new Job(level, source, out, r <= CombatStats.CRATER_DROP_MAX_RADIUS, player != null));
        schedule(level);
        return out.size();
    }

    /** Whether one block may go, checked when the crater is planned and again when it is carved. */
    private static boolean breakable(ServerLevel level, BlockPos pos, BlockState state, @Nullable ServerPlayer player) {
        if (state.isAir() || state.hasBlockEntity() || state.is(CERO_PROOF) || state.is(BlockTags.WITHER_IMMUNE)) {
            return false;
        }
        float hardness = state.getDestroySpeed(level, pos);
        if (hardness < 0 || hardness > CombatStats.CRATER_MAX_HARDNESS) {
            return false;
        }
        if (player != null && !level.mayInteract(player, pos)) {
            return false; // spawn protection, world border
        }
        return canChange.test(level, pos);
    }

    /**
     * Piece boxes of this mod's generated structures near the crater (Urahara Shop, the dojo, Las Noches and the rest),
     * so a stray Cero never erases them. Read from the chunks' structure references; no structure-lane class is used.
     */
    private static List<BoundingBox> structurePieces(ServerLevel level, BlockPos c, int span) {
        List<BoundingBox> boxes = new ArrayList<>();
        var structures = level.registryAccess().lookupOrThrow(Registries.STRUCTURE);
        int minX = SectionPos.blockToSectionCoord(c.getX() - span), maxX = SectionPos.blockToSectionCoord(c.getX() + span);
        int minZ = SectionPos.blockToSectionCoord(c.getZ() - span), maxZ = SectionPos.blockToSectionCoord(c.getZ() + span);
        BoundingBox area = new BoundingBox(c.getX() - span, c.getY() - span, c.getZ() - span, c.getX() + span, c.getY() + span,
                c.getZ() + span);
        for (int cx = minX; cx <= maxX; cx++) {
            for (int cz = minZ; cz <= maxZ; cz++) {
                if (!level.hasChunk(cx, cz)) {
                    continue;
                }
                Map<Structure, LongSet> refs = level.getChunk(cx, cz).getAllReferences();
                for (Map.Entry<Structure, LongSet> entry : refs.entrySet()) {
                    Identifier id = structures.getKey(entry.getKey());
                    if (id == null || !BleachMod.MODID.equals(id.getNamespace())) {
                        continue;
                    }
                    level.structureManager().fillStartsForStructure(entry.getKey(), entry.getValue(), start -> {
                        for (StructurePiece piece : start.getPieces()) {
                            BoundingBox box = piece.getBoundingBox().inflatedBy(CombatStats.CRATER_STRUCTURE_MARGIN);
                            if (box.intersects(area)) {
                                boxes.add(box);
                            }
                        }
                    });
                }
            }
        }
        return boxes;
    }

    private static boolean insideAny(List<BoundingBox> boxes, BlockPos pos) {
        for (BoundingBox box : boxes) {
            if (box.isInside(pos)) {
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ carving, spread over ticks

    private static void schedule(ServerLevel level) {
        int now = level.getServer().getTickCount();
        if (pumping && (now < lastPumpTick || now - lastPumpTick > CombatStats.CRATER_STALE_TICKS)) {
            // The pump was dropped with an old world (Delayed is cleared on server stop): start over.
            pumping = false;
            QUEUE.removeIf(job -> job.level().getServer() != level.getServer());
            jobIndex = 0;
        }
        if (!pumping) {
            pumping = true;
            lastPumpTick = now;
            Delayed.after(1, WorldDamage::pump);
        }
    }

    /** Removes up to the per-tick budget of queued blocks, then comes back next tick while any are left. */
    private static void pump() {
        int budget = CombatStats.CRATER_BLOCKS_PER_TICK;
        while (budget > 0 && !QUEUE.isEmpty()) {
            Job job = QUEUE.peek();
            ServerLevel level = job.level();
            ServerPlayer player = job.player() && job.source() instanceof ServerPlayer p && !p.isRemoved() ? p : null;
            if (job.player() && player == null) {
                // The shooter left: their permission cannot be checked any more, so the rest of the crater stays.
                QUEUE.poll();
                jobIndex = 0;
                continue;
            }
            while (budget > 0 && jobIndex < job.blocks().size()) {
                BlockPos pos = job.blocks().get(jobIndex++);
                budget--;
                if (!level.isLoaded(pos)) {
                    continue;
                }
                BlockState state = level.getBlockState(pos);
                if (!breakable(level, pos, state, player)) {
                    continue;
                }
                if (job.drops() || jobIndex % PARTICLE_EVERY == 0) {
                    level.destroyBlock(pos, job.drops(), job.source(), UPDATE_LIMIT);
                } else {
                    level.setBlock(pos, level.getFluidState(pos).createLegacyBlock(), Block.UPDATE_ALL);
                }
            }
            if (jobIndex >= job.blocks().size()) {
                QUEUE.poll();
                jobIndex = 0;
            }
        }
        if (QUEUE.isEmpty()) {
            pumping = false;
            return;
        }
        lastPumpTick = QUEUE.peek().level().getServer().getTickCount();
        Delayed.after(1, WorldDamage::pump);
    }
}
