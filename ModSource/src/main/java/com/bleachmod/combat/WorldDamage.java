package com.bleachmod.combat;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.BiPredicate;
import java.util.function.BooleanSupplier;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.Balance;
import com.bleachmod.world.Travel;
import com.mojang.brigadier.arguments.BoolArgumentType;
import com.mojang.serialization.Codec;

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
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.flag.FeatureFlagSet;
import net.minecraft.world.level.block.BaseFireBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.IceBlock;
import net.minecraft.world.level.block.SnowLayerBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gamerules.GameRule;
import net.minecraft.world.level.gamerules.GameRuleCategory;
import net.minecraft.world.level.gamerules.GameRuleType;
import net.minecraft.world.level.gamerules.GameRuleTypeVisitor;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Everything that changes terrain in a fight, and the one place its rules live. Ceros carve craters ({@link #crater});
 * techniques leave marks ({@link #blast}, {@link #carve}, {@link #scorch}, {@link #freeze}, {@link #shred}, {@link #bore},
 * {@link #chip}), shaped per attack in {@link TerrainMarks}. Server side only; the sizes are in {@link CombatStats}
 * ("World damage"), recorded in Design/Balance.md section 10.
 *
 * <p><b>Switches.</b> Ceros: the mod config's {@code ceroCraters} and {@code craterSize} ({@link Balance}). Techniques:
 * the game rule {@code bleachmod:zanpakuto_terrain} ({@link #ZANPAKUTO_TERRAIN}, on by default), so a server can turn
 * Zanpakuto, Hollow-boss and Quincy marks off without turning off creepers. Both: a mob's (or an NPC boss's) mark only when
 * mob griefing allows it (vanilla {@code mob_griefing} through NeoForge's {@code canEntityGrief}, which also asks other
 * mods); a player's only if that player could build (never in Adventure or Spectator) and, per block, only where they could
 * (spawn protection, world border: {@code ServerLevel.mayInteract}, the check vanilla uses for player block actions). A
 * technique mark whose caster is gone (null source) is skipped. Upgrade Arsenal's switch and protected regions
 * ({@link #blockDamageAllowed}, {@link #canChange}) and its arc dimension apply to everything.
 *
 * <p><b>Never touched:</b> block entities (chests, spawners, anything with an inventory), blocks with hardness below zero
 * (bedrock, barriers, portals, end portal frames), {@code #bleachmod:cero_proof} (Sekkiseki, Senkaimon and Garganta parts,
 * forge and altar parts, structure keys, trophies: the protected tag for every mark, not only Ceros),
 * {@code #minecraft:wither_immune}, and anything inside a piece of one of this mod's generated structures (plus a margin):
 * Seireitei, the Royal Palace, Las Noches and the rest. Removed outright only: blocks no harder than
 * {@link CombatStats#CRATER_MAX_HARDNESS} and below {@link CombatStats#MARK_MAX_BLAST_RESISTANCE} (obsidian, ancient
 * debris and modded blast-proof blocks survive every attack, Bankai included); fluids are never removed.
 *
 * <p><b>Load.</b> Each mark plans at most {@link CombatStats#MARK_MAX_BLOCKS} changes (a Cero crater
 * {@link CombatStats#CRATER_MAX_BLOCKS}); all of them share one queue carried out at most
 * {@link CombatStats#CRATER_BLOCKS_PER_TICK} changes a tick, and a new mark is skipped while
 * {@link CombatStats#MARK_QUEUE_MAX} are waiting, so a spammed Bankai cannot stall a server. Nothing is planned or changed
 * in an unloaded chunk; every change is checked again when it is carried out. Technique marks drop nothing (no mining with
 * a sword, no item floods); a small Cero crater drops as before.
 *
 * <p><b>Created blocks.</b> Raised ice ({@link #raise}: spikes, pillars, ridges, crystals) is {@link SpiritIceBlock}: only
 * into air or a replaceable plant, never into a fluid or a cell a living thing occupies, and it shatters by itself after a
 * lifetime per technique (a scheduled block tick, saved with the chunk, so no spike outlives a restart or an unloaded
 * chunk; a player who mined or replaced one keeps their change). Hyorinmaru's walking frost is vanilla frosted ice on water
 * and {@link SpiritFrostBlock} on land, both melting by themselves. Ground conversion (ice on water, snow, frozen-over or
 * scorched ground, glass, magma, petals) lasts, like a creeper's hole.
 */
public final class WorldDamage {
    /** Blocks no attack ever changes: Sekkiseki, portals, gates, forge and altar parts, structure keys, trophies. */
    public static final TagKey<Block> CERO_PROOF = TagKey.create(Registries.BLOCK, BleachMod.id("cero_proof"));
    /** What Senbonzakura's petals shred: leaves, plants, flowers, saplings, wool and carpets, glass and panes, cobwebs. */
    public static final TagKey<Block> PETAL_SHREDDABLE = TagKey.create(Registries.BLOCK, BleachMod.id("petal_shreddable"));
    /** What Ryujin Jakka's fire burns away: leaves, plants, flowers, saplings, moss carpets, cobwebs. */
    public static final TagKey<Block> BURNS_AWAY = TagKey.create(Registries.BLOCK, BleachMod.id("burns_away"));

    public static final DeferredRegister<GameRule<?>> GAME_RULES = DeferredRegister.create(Registries.GAME_RULE, BleachMod.MODID);
    /**
     * {@code /gamerule bleachmod:zanpakuto_terrain false}: no technique (Zanpakuto, Quincy, the bosses' own) changes a
     * block. Ceros keep their own config switch. Per world, saved with it.
     */
    public static final DeferredHolder<GameRule<?>, GameRule<Boolean>> ZANPAKUTO_TERRAIN = GAME_RULES.register("zanpakuto_terrain",
            () -> new GameRule<Boolean>(GameRuleCategory.MOBS, GameRuleType.BOOL, BoolArgumentType.bool(),
                    GameRuleTypeVisitor::visitBoolean, Codec.BOOL, on -> on ? 1 : 0, true, FeatureFlagSet.of()));

    /**
     * Extra per-block rule from another mod (Upgrade Arsenal's {@code Protect.canChange}: boss regions, dungeon sites).
     * Set once by {@code compat.arsenal.DestructionBridge}; true everywhere by default.
     */
    public static volatile BiPredicate<ServerLevel, BlockPos> canChange = (level, pos) -> true;
    /** Whether another mod's server config allows terrain damage at all (Upgrade Arsenal's block-damage switch). */
    public static volatile BooleanSupplier blockDamageAllowed = () -> true;

    /** Which switch governs a change. */
    public enum Cause {
        /** A Cero's crater: the config's {@code ceroCraters}. */
        CERO,
        /** A technique's mark: the game rule {@code bleachmod:zanpakuto_terrain}. */
        TECHNIQUE
    }

    /**
     * Upgrade Arsenal's instanced arc dimension: no crater there. Same id as {@link Travel#ARCS_DIMENSION} (World lane).
     */
    private static final String ARCS_DIMENSION = Travel.ARCS_DIMENSION;
    /** Every this many removed blocks shows the vanilla break particles (all of them would flood the network). */
    private static final int PARTICLE_EVERY = 3;
    /** Neighbour-update depth passed to {@code destroyBlock} (the vanilla default). */
    private static final int UPDATE_LIMIT = 512;
    /** Ray step when boring through a wall. */
    private static final double BORE_STEP = 0.1;

    /**
     * One planned change: remove the block ({@code to} null) or, if it is still {@code expect}, set it to {@code to}.
     * {@code raised}: a solid block rising out of the ground (a spike, a pillar), never put where a living thing stands.
     * {@code lifetime}: ticks until the placed block shatters by itself (its scheduled tick), 0 for a lasting change.
     */
    private record Change(BlockPos pos, @Nullable Block expect, @Nullable BlockState to, boolean raised, int lifetime) {
    }

    private static final class Job {
        final ServerLevel level;
        final @Nullable Entity source;
        final boolean player;
        final boolean drops;
        final List<Change> changes;
        int index;

        Job(ServerLevel level, @Nullable Entity source, boolean player, boolean drops, List<Change> changes) {
            this.level = level;
            this.source = source;
            this.player = player;
            this.drops = drops;
            this.changes = changes;
        }
    }

    private static final Deque<Job> QUEUE = new ArrayDeque<>();
    private static int pending;
    private static boolean pumping;
    private static int lastPumpTick = Integer.MIN_VALUE;

    private WorldDamage() {
    }

    // ================================================================== the rules

    /**
     * Whether {@code source} may change terrain in {@code level} at all for this cause (the switches, the game mode, mob
     * griefing). The per-block rules are in {@link #mayAlter}.
     */
    public static boolean allowed(ServerLevel level, @Nullable Entity source, Cause cause) {
        boolean switchOn = cause == Cause.CERO ? Balance.ceroCraters() : level.getGameRules().get(ZANPAKUTO_TERRAIN.get());
        if (!switchOn || !blockDamageAllowed.getAsBoolean()) {
            return false;
        }
        if (ARCS_DIMENSION.equals(level.dimension().identifier().toString())) {
            return false;
        }
        if (source instanceof ServerPlayer player) {
            // Adventure, Spectator, or a player who may not build
            return !player.gameMode().isBlockPlacingRestricted() && player.mayBuild();
        }
        if (source == null && cause == Cause.TECHNIQUE) {
            return false; // a technique whose caster is gone: whose permission would it be?
        }
        return EventHooks.canEntityGrief(level, source); // the mob griefing game rule (or another mod) says no
    }

    /**
     * Whether one block may be changed: never a block entity, an unbreakable or protected block, or a block where the
     * player may not build. {@code breaking} adds the strength rule (no harder than the crater limit, below obsidian's blast
     * resistance, no fluid). Checked when a mark is planned and again when it is carried out.
     */
    static boolean mayAlter(ServerLevel level, BlockPos pos, BlockState state, @Nullable ServerPlayer player, boolean breaking) {
        if (state.hasBlockEntity() || state.is(CERO_PROOF) || state.is(BlockTags.WITHER_IMMUNE)) {
            return false;
        }
        float hardness = state.getDestroySpeed(level, pos);
        if (hardness < 0) {
            return false; // bedrock, barriers, portals
        }
        if (breaking && (state.isAir() || hardness > CombatStats.CRATER_MAX_HARDNESS
                || state.getBlock().getExplosionResistance() >= CombatStats.MARK_MAX_BLAST_RESISTANCE)) {
            return false;
        }
        if (player != null && !level.mayInteract(player, pos)) {
            return false; // spawn protection, world border
        }
        return canChange.test(level, pos);
    }

    // ================================================================== planning a mark

    /**
     * The changes one mark plans, checked block by block. Opened only when {@link #allowed}; this mod's structure pieces
     * near the mark are looked up on the first block that could change.
     */
    static final class Plan {
        final ServerLevel level;
        final @Nullable Entity source;
        final @Nullable ServerPlayer player;
        final BoundingBox area;
        final int cap;
        final boolean drops;
        final List<Change> changes = new ArrayList<>();
        private final Set<BlockPos> seen = new HashSet<>();
        private @Nullable List<BoundingBox> keep;

        private Plan(ServerLevel level, @Nullable Entity source, BoundingBox area, int cap, boolean drops) {
            this.level = level;
            this.source = source;
            this.player = source instanceof ServerPlayer p ? p : null;
            this.area = area;
            this.cap = cap;
            this.drops = drops;
        }

        boolean full() {
            return changes.size() >= cap;
        }

        private boolean open(BlockPos pos) {
            if (full() || !level.isLoaded(pos) || seen.contains(pos)) {
                return false;
            }
            if (keep == null) {
                keep = structurePieces(level, area);
            }
            for (BoundingBox box : keep) {
                if (box.isInside(pos)) {
                    return false;
                }
            }
            return true;
        }

        /** Plans to remove the block at {@code pos} (no drops for techniques). */
        boolean remove(BlockPos pos) {
            BlockState state = level.getBlockState(pos);
            if (state.isAir() || !open(pos) || !mayAlter(level, pos, state, player, true)) {
                return false;
            }
            BlockPos at = pos.immutable();
            seen.add(at);
            changes.add(new Change(at, null, null, false, 0));
            return true;
        }

        /** Plans to turn the block at {@code pos} into {@code to}, if it is still the same block when the change is made. */
        boolean set(BlockPos pos, BlockState to) {
            BlockState state = level.getBlockState(pos);
            if (!open(pos) || !mayAlter(level, pos, state, player, false)) {
                return false;
            }
            BlockPos at = pos.immutable();
            seen.add(at);
            changes.add(new Change(at, state.getBlock(), to, false, 0));
            return true;
        }

        /**
         * Plans a block raised out of the ground ({@code to}, usually spirit ice) that shatters after {@code lifetime}
         * ticks (0 = lasting). Only into air or a replaceable plant, never a fluid, never where a living thing stands.
         */
        boolean raise(BlockPos pos, BlockState to, int lifetime) {
            BlockState state = level.getBlockState(pos);
            if (!replaceableSpot(state) || !open(pos) || !mayAlter(level, pos, state, player, false)) {
                return false;
            }
            BlockPos at = pos.immutable();
            seen.add(at);
            changes.add(new Change(at, state.getBlock(), to, true, lifetime));
            return true;
        }

        /** Plans a lasting thin cover (snow, petals, frost) on an open spot, if it can stand there. */
        boolean cover(BlockPos pos, BlockState to, int lifetime) {
            BlockState state = level.getBlockState(pos);
            if (!replaceableSpot(state) || !to.canSurvive(level, pos) || !open(pos) || !mayAlter(level, pos, state, player, false)) {
                return false;
            }
            BlockPos at = pos.immutable();
            seen.add(at);
            changes.add(new Change(at, state.getBlock(), to, false, lifetime));
            return true;
        }

        /** Queues the plan, nearest {@code first} first. Returns the number of changes queued (0 if the queue is full). */
        int submit(@Nullable Vec3 first) {
            if (changes.isEmpty() || pending + changes.size() > CombatStats.MARK_QUEUE_MAX) {
                return 0;
            }
            if (first != null) {
                changes.sort((a, b) -> Double.compare(a.pos().distToCenterSqr(first), b.pos().distToCenterSqr(first)));
            }
            QUEUE.add(new Job(level, source, player != null, drops, changes));
            pending += changes.size();
            schedule(level);
            return changes.size();
        }
    }

    /** Air, or a plant that anything may replace (short grass, ferns, snow-free flowers' kin); never a fluid. */
    static boolean replaceableSpot(BlockState state) {
        return state.isAir() || (state.canBeReplaced() && state.getFluidState().isEmpty() && !state.is(BlockTags.FIRE));
    }

    /** Natural ground that the cold may turn over: soil, sand, gravel, stone. Never anything built. */
    static boolean naturalGround(BlockState state) {
        return state.is(BlockTags.DIRT) || state.is(BlockTags.GRASS_BLOCKS) || state.is(BlockTags.SAND) || state.is(Blocks.GRAVEL)
                || state.is(Blocks.MUD) || state.is(BlockTags.BASE_STONE_OVERWORLD);
    }

    /** Ground whose top a block can stand on. */
    private static boolean solidBelow(ServerLevel level, BlockPos pos) {
        BlockPos below = pos.below();
        return !level.getBlockState(below).getCollisionShape(level, below).isEmpty();
    }

    /** Opens a plan over {@code area}, or null when the rules say no. */
    static @Nullable Plan plan(ServerLevel level, @Nullable Entity source, Cause cause, BoundingBox area, int cap, boolean drops) {
        if (!allowed(level, source, cause)) {
            return null;
        }
        return new Plan(level, source, area, Math.min(cap, cause == Cause.CERO ? CombatStats.CRATER_MAX_BLOCKS : CombatStats.MARK_MAX_BLOCKS), drops);
    }

    // ================================================================== regions

    /** A shape in the world: its block bounds and, for any point, 0 at its centre or axis, 1 at its edge, above 1 outside. */
    interface Region {
        BoundingBox bounds();

        double depth(double x, double y, double z);

        default double depth(BlockPos pos) {
            return depth(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5);
        }
    }

    private static BoundingBox box(double minX, double minY, double minZ, double maxX, double maxY, double maxZ) {
        return new BoundingBox(Mth.floor(minX), Mth.floor(minY), Mth.floor(minZ), Mth.floor(maxX), Mth.floor(maxY), Mth.floor(maxZ));
    }

    /** A ball of radius {@code r}, its height squashed by {@code flatten} (1 = round). */
    static Region sphere(Vec3 c, double r, double flatten) {
        BoundingBox bounds = box(c.x - r, c.y - r * flatten, c.z - r, c.x + r, c.y + r * flatten, c.z + r);
        return new Region() {
            @Override
            public BoundingBox bounds() {
                return bounds;
            }

            @Override
            public double depth(double x, double y, double z) {
                double dx = x - c.x, dy = (y - c.y) / flatten, dz = z - c.z;
                return Math.sqrt(dx * dx + dy * dy + dz * dz) / r;
            }
        };
    }

    /** A flat disc of radius {@code r} around {@code c}, from {@code below} under it to {@code above} over it. */
    static Region disc(Vec3 c, double r, double below, double above) {
        BoundingBox bounds = box(c.x - r, c.y - below, c.z - r, c.x + r, c.y + above, c.z + r);
        return new Region() {
            @Override
            public BoundingBox bounds() {
                return bounds;
            }

            @Override
            public double depth(double x, double y, double z) {
                if (y < c.y - below || y > c.y + above) {
                    return 2;
                }
                double dx = x - c.x, dz = z - c.z;
                return Math.sqrt(dx * dx + dz * dz) / r;
            }
        };
    }

    /**
     * A box swept along {@code from} to {@code to}: {@code halfWidth} to each side, {@code below} under and {@code above}
     * over the line, in the line's own frame (side is level; "up" leans with the line). Depth is the share of the half
     * width, so the core is the middle of the cut.
     */
    static Region slab(Vec3 from, Vec3 to, double halfWidth, double below, double above) {
        Vec3 along = to.subtract(from);
        double length = along.length();
        Vec3 f = length < 1.0E-4 ? Vec3.X_AXIS : along.scale(1 / length);
        Vec3 side = f.cross(Vec3.Y_AXIS);
        side = side.lengthSqr() < 1.0E-4 ? Vec3.X_AXIS : side.normalize();
        Vec3 up = side.cross(f).normalize();
        double reach = Math.max(halfWidth, Math.max(below, above));
        BoundingBox bounds = box(Math.min(from.x, to.x) - reach, Math.min(from.y, to.y) - reach, Math.min(from.z, to.z) - reach,
                Math.max(from.x, to.x) + reach, Math.max(from.y, to.y) + reach, Math.max(from.z, to.z) + reach);
        Vec3 sideAxis = side;
        return new Region() {
            @Override
            public BoundingBox bounds() {
                return bounds;
            }

            @Override
            public double depth(double x, double y, double z) {
                double px = x - from.x, py = y - from.y, pz = z - from.z;
                double t = px * f.x + py * f.y + pz * f.z;
                double v = px * up.x + py * up.y + pz * up.z;
                if (t < 0 || t > length || v < -below || v > above) {
                    return 2;
                }
                return Math.abs(px * sideAxis.x + py * sideAxis.y + pz * sideAxis.z) / halfWidth;
            }
        };
    }

    /** A cone from {@code eye} along {@code look}, {@code range} long, {@code halfAngle} degrees wide. */
    static Region cone(Vec3 eye, Vec3 look, double range, double halfAngle) {
        Vec3 dir = look.normalize();
        double half = Math.toRadians(halfAngle);
        BoundingBox bounds = box(eye.x - range, eye.y - range, eye.z - range, eye.x + range, eye.y + range, eye.z + range);
        return new Region() {
            @Override
            public BoundingBox bounds() {
                return bounds;
            }

            @Override
            public double depth(double x, double y, double z) {
                double px = x - eye.x, py = y - eye.y, pz = z - eye.z;
                double d = Math.sqrt(px * px + py * py + pz * pz);
                if (d > range) {
                    return 2;
                }
                if (d < 1.0E-4) {
                    return 0;
                }
                double cos = Math.clamp((px * dir.x + py * dir.y + pz * dir.z) / d, -1.0, 1.0);
                return Math.acos(cos) / half;
            }
        };
    }

    // ================================================================== Cero craters

    /**
     * Crater radius for a Cero of this kind fired by {@code owner}, before the config factor: red, green or black by
     * kind, bigger for a towering shooter (a Gillian). 0 for anything that is not a Cero (Bala included).
     */
    public static float ceroRadius(ProjectileKind kind, @Nullable Entity owner) {
        float base = switch (kind) {
            case CERO -> CombatStats.CERO_CRATER_RED;
            case CERO_GREEN -> CombatStats.CERO_CRATER_GREEN;
            case CERO_BLACK -> CombatStats.CERO_CRATER_BLACK;
            case GRAN_REY_CERO -> PathStats.GRAN_REY_CERO_CRATER;
            default -> 0f;
        };
        if (base <= 0 || owner == null) {
            return base;
        }
        float extra = Math.max(0f, owner.getBbHeight() - CombatStats.CERO_CRATER_BODY_FROM) * CombatStats.CERO_CRATER_PER_BODY_BLOCK;
        return extra <= 0 ? base : Math.max(base, Math.min(CombatStats.CERO_CRATER_GIANT_MAX, base + extra));
    }

    /**
     * Carves a ragged, slightly flattened sphere of {@code radius} blocks (before the config's {@code craterSize}) at
     * {@code centre}. {@code source} is the Cero's owner (a player, a mob or null). Returns the number of blocks queued.
     */
    public static int crater(ServerLevel level, @Nullable Entity source, Vec3 centre, float radius) {
        float r = Math.min(CombatStats.CRATER_MAX_RADIUS, radius * Balance.craterSize());
        return bowl(level, source, Cause.CERO, centre, r, r <= CombatStats.CRATER_DROP_MAX_RADIUS);
    }

    /** A technique's crater (Hikotsu Taiho, Jakuho Raikoben): the Cero's shape, the technique switch, no drops. */
    static int blast(ServerLevel level, @Nullable Entity source, Vec3 centre, float radius) {
        return bowl(level, source, Cause.TECHNIQUE, centre, Math.min(CombatStats.CRATER_MAX_RADIUS, radius), false);
    }

    private static int bowl(ServerLevel level, @Nullable Entity source, Cause cause, Vec3 centre, float r, boolean drops) {
        if (r < CombatStats.CRATER_MIN_RADIUS) {
            return 0;
        }
        Region ball = sphere(centre, r, CombatStats.CRATER_FLATTEN);
        Plan plan = plan(level, source, cause, ball.bounds().inflatedBy(1), Integer.MAX_VALUE, drops);
        if (plan == null) {
            return 0;
        }
        for (BlockPos q : betweenClosed(ball.bounds())) {
            double d = ball.depth(q);
            // A ragged rim reads as a blast, not a perfect ball.
            if (d * d > 1.0 - CombatStats.CRATER_RAGGED + CombatStats.CRATER_RAGGED * level.getRandom().nextDouble()) {
                continue;
            }
            plan.remove(q);
            if (plan.full()) {
                break;
            }
        }
        return plan.submit(centre); // centre first, rim last: the crater opens outward
    }

    // ================================================================== technique marks

    /** Removes every breakable block in the region (a gouge, a slot, a slit). */
    static int carve(ServerLevel level, @Nullable Entity source, Region region, int cap, @Nullable Vec3 first) {
        Plan plan = plan(level, source, Cause.TECHNIQUE, region.bounds(), cap, false);
        if (plan == null) {
            return 0;
        }
        for (BlockPos q : betweenClosed(region.bounds())) {
            if (region.depth(q) <= 1) {
                plan.remove(q);
                if (plan.full()) {
                    break;
                }
            }
        }
        return plan.submit(first);
    }

    /** Petals: removes only {@link #PETAL_SHREDDABLE} blocks in the region. */
    static int shred(ServerLevel level, @Nullable Entity source, Region region, int cap) {
        Plan plan = plan(level, source, Cause.TECHNIQUE, region.bounds(), cap, false);
        if (plan == null) {
            return 0;
        }
        for (BlockPos q : betweenClosed(region.bounds())) {
            if (region.depth(q) <= 1 && plan.level.getBlockState(q).is(PETAL_SHREDDABLE)) {
                plan.remove(q);
                if (plan.full()) {
                    break;
                }
            }
        }
        return plan.submit(null);
    }

    /**
     * Fire: leaves and plants burn away, snow and ice melt, grass and mycelium turn to dirt (coarse in the core), sand turns
     * to glass in the core, and with {@code fire} some open spots in the core catch fire where fire can stand.
     */
    static int scorch(ServerLevel level, @Nullable Entity source, Region region, boolean fire, int cap) {
        return scorch(level, source, region, fire, 0f, cap);
    }

    /**
     * {@link #scorch} that also leaves glowing-hot stone: natural stone it reaches turns to magma at {@code magmaChance}
     * (Zanka no Tachi's cut, which burns without flame).
     */
    static int scorch(ServerLevel level, @Nullable Entity source, Region region, boolean fire, float magmaChance, int cap) {
        Plan plan = plan(level, source, Cause.TECHNIQUE, region.bounds(), cap, false);
        if (plan == null) {
            return 0;
        }
        for (BlockPos q : betweenClosed(region.bounds())) {
            double d = region.depth(q);
            if (d > 1) {
                continue;
            }
            boolean core = d <= CombatStats.SCORCH_CORE;
            BlockState state = level.getBlockState(q);
            if (state.is(BURNS_AWAY) || state.is(BlockTags.SNOW)) {
                plan.remove(q);
            } else if (state.is(Blocks.ICE)) {
                plan.set(q, IceBlock.meltsInto());
            } else if (magmaChance > 0 && state.is(BlockTags.BASE_STONE_OVERWORLD) && level.getRandom().nextFloat() < magmaChance) {
                plan.set(q, Blocks.MAGMA_BLOCK.defaultBlockState());
            } else if (state.is(BlockTags.GRASS_BLOCKS) || state.is(Blocks.DIRT_PATH) || state.is(Blocks.FARMLAND)) {
                plan.set(q, (core ? Blocks.COARSE_DIRT : Blocks.DIRT).defaultBlockState());
            } else if (core && (state.is(Blocks.SAND) || state.is(Blocks.RED_SAND))) {
                plan.set(q, Blocks.GLASS.defaultBlockState());
            } else if (fire && core && state.isAir() && level.getRandom().nextFloat() < CombatStats.SCORCH_FIRE_CHANCE) {
                BlockState flame = BaseFireBlock.getState(level, q);
                if (flame.canSurvive(level, q)) {
                    plan.set(q, flame);
                }
            }
            if (plan.full()) {
                break;
            }
        }
        return plan.submit(null);
    }

    /**
     * How a freeze treats the ground. {@code snowChance}: share of open ground that takes snow layers.
     * {@code crystalChance}: share that takes a small spirit-ice crystal instead (1 to
     * {@link CombatStats#FREEZE_CRYSTAL_MAX_HEIGHT} tall, shatters after {@code crystalLifetime}). {@code surface}: in the
     * core, the top of natural ground turns over (soil, sand and gravel to snow blocks, stone to packed ice).
     */
    record Frost(float snowChance, float crystalChance, int crystalLifetime, boolean surface) {
    }

    /**
     * Ice: still water turns to ice, fire goes out, snow settles on open ground (two layers in the core), crystals of
     * spirit ice stand here and there, and with {@link Frost#surface} the ground itself freezes over. Lasting, except the
     * crystals.
     */
    static int freeze(ServerLevel level, @Nullable Entity source, Region region, Frost frost, int cap) {
        Plan plan = plan(level, source, Cause.TECHNIQUE, region.bounds().inflatedBy(0, CombatStats.FREEZE_CRYSTAL_MAX_HEIGHT, 0), cap, false);
        if (plan == null) {
            return 0;
        }
        BlockState snow = Blocks.SNOW.defaultBlockState();
        BlockState ice = CombatBlocks.SPIRIT_ICE.get().defaultBlockState();
        for (BlockPos q : betweenClosed(region.bounds())) {
            double d = region.depth(q);
            if (d > 1) {
                continue;
            }
            boolean core = d <= CombatStats.SCORCH_CORE;
            BlockState state = level.getBlockState(q);
            if (state.is(Blocks.WATER) && state.getFluidState().isSource()) {
                plan.set(q, Blocks.ICE.defaultBlockState());
            } else if (state.is(BlockTags.FIRE)) {
                plan.set(q, Blocks.AIR.defaultBlockState());
            } else if (frost.surface() && core && naturalGround(state) && replaceableSpot(level.getBlockState(q.above()))) {
                plan.set(q, (state.is(BlockTags.BASE_STONE_OVERWORLD) ? Blocks.PACKED_ICE : Blocks.SNOW_BLOCK).defaultBlockState());
            } else if (replaceableSpot(state) && solidBelow(level, q)) {
                float roll = level.getRandom().nextFloat();
                if (roll < frost.crystalChance()) {
                    int height = 1 + level.getRandom().nextInt(CombatStats.FREEZE_CRYSTAL_MAX_HEIGHT);
                    for (int i = 0; i < height; i++) {
                        plan.raise(q.above(i), ice, frost.crystalLifetime());
                    }
                } else if (roll < frost.crystalChance() + frost.snowChance()) {
                    plan.cover(q, snow.setValue(SnowLayerBlock.LAYERS, core ? 2 : 1), 0);
                }
            }
            if (plan.full()) {
                break;
            }
        }
        return plan.submit(null);
    }

    /**
     * Raises spirit ice, one layer per {@link CombatStats#SPIKE_RISE_TICKS} (index 0 first): spikes, pillars, ridges.
     * Each layer is checked against the rules when it rises; each block shatters {@code lifetime} ticks after it rose.
     * Returns the blocks planned for the first layer (0 if the rules refuse).
     */
    static int raise(ServerLevel level, @Nullable Entity source, List<List<BlockPos>> layers, int lifetime) {
        if (layers.isEmpty() || !allowed(level, source, Cause.TECHNIQUE)) {
            return 0;
        }
        int total = 0;
        for (List<BlockPos> layer : layers) {
            total += layer.size();
        }
        if (total > CombatStats.MARK_MAX_BLOCKS) {
            return 0; // a shape this big is a bug in its maker, not a mark
        }
        int first = raiseLayer(level, source, layers.get(0), lifetime);
        for (int i = 1; i < layers.size(); i++) {
            List<BlockPos> layer = layers.get(i);
            Delayed.after(i * CombatStats.SPIKE_RISE_TICKS, () -> raiseLayer(level, source, layer, lifetime));
        }
        return first;
    }

    private static int raiseLayer(ServerLevel level, @Nullable Entity source, List<BlockPos> layer, int lifetime) {
        if (layer.isEmpty()) {
            return 0;
        }
        BoundingBox area = BoundingBox.encapsulatingPositions(layer).orElseThrow();
        Plan plan = plan(level, source, Cause.TECHNIQUE, area, layer.size(), false);
        if (plan == null) {
            return 0;
        }
        BlockState ice = CombatBlocks.SPIRIT_ICE.get().defaultBlockState();
        for (BlockPos pos : layer) {
            plan.raise(pos, ice, lifetime);
        }
        return plan.submit(null);
    }

    /** Lays a thin cover ({@code state}: petals, frost) on open ground in the region at {@code chance}. */
    static int strew(ServerLevel level, @Nullable Entity source, Region region, BlockState state, float chance, int lifetime, int cap) {
        Plan plan = plan(level, source, Cause.TECHNIQUE, region.bounds(), cap, false);
        if (plan == null) {
            return 0;
        }
        for (BlockPos q : betweenClosed(region.bounds())) {
            if (region.depth(q) <= 1 && level.getRandom().nextFloat() < chance && solidBelow(level, q)) {
                plan.cover(q, state, lifetime);
                if (plan.full()) {
                    break;
                }
            }
        }
        return plan.submit(null);
    }

    /**
     * Hyorinmaru's walking frost round {@code centre} (the wielder's feet): still water just under the feet level turns to
     * frosted ice (which melts back as frost walker's does), and open ground takes a film of spirit frost that melts after
     * {@code frostLifetime}.
     */
    static int frostStep(ServerLevel level, @Nullable Entity source, Vec3 centre, double radius, float frostChance, int frostLifetime) {
        Region ring = disc(centre, radius, 1.0, 0.5);
        Plan plan = plan(level, source, Cause.TECHNIQUE, ring.bounds(), CombatStats.MARK_MAX_BLOCKS, false);
        if (plan == null) {
            return 0;
        }
        BlockState frosted = Blocks.FROSTED_ICE.defaultBlockState();
        BlockState film = CombatBlocks.SPIRIT_FROST.get().defaultBlockState();
        for (BlockPos q : betweenClosed(ring.bounds())) {
            if (ring.depth(q) > 1) {
                continue;
            }
            BlockState state = level.getBlockState(q);
            if (state.is(Blocks.WATER) && state.getFluidState().isSource() && level.getBlockState(q.above()).isAir()) {
                plan.set(q, frosted);
            } else if (replaceableSpot(state) && !state.is(CombatBlocks.SPIRIT_FROST.get()) && solidBelow(level, q)
                    && level.getRandom().nextFloat() < frostChance) {
                plan.cover(q, film, frostLifetime);
            }
        }
        return plan.submit(null);
    }

    /**
     * Shinso: a clean 1-block hole along the ray through the first wall it meets, only if that wall is at most
     * {@code thickness} blocks thick and every block of the hole may go. Otherwise nothing.
     */
    static int bore(ServerLevel level, @Nullable Entity source, Vec3 from, Vec3 dir, double reach, int thickness) {
        Vec3 step = dir.normalize().scale(BORE_STEP);
        List<BlockPos> hole = new ArrayList<>();
        BlockPos last = null;
        boolean inWall = false;
        boolean through = false;
        Vec3 at = from;
        for (double t = 0; t <= reach; t += BORE_STEP, at = at.add(step)) {
            BlockPos pos = BlockPos.containing(at);
            if (pos.equals(last)) {
                continue;
            }
            last = pos;
            if (!level.isLoaded(pos)) {
                return 0;
            }
            boolean solid = !level.getBlockState(pos).getCollisionShape(level, pos).isEmpty();
            if (solid) {
                inWall = true;
                hole.add(pos);
                if (hole.size() > thickness) {
                    return 0; // too thick: the thrust only marks the face
                }
            } else if (inWall) {
                through = true;
                break;
            }
        }
        if (!through || hole.isEmpty()) {
            return 0;
        }
        BoundingBox area = BoundingBox.encapsulatingPositions(hole).orElseThrow();
        Plan plan = plan(level, source, Cause.TECHNIQUE, area, hole.size(), false);
        if (plan == null) {
            return 0;
        }
        for (BlockPos pos : hole) {
            if (!plan.remove(pos)) {
                return 0; // one block of the wall may not go: no half-made hole
            }
        }
        return plan.submit(from);
    }

    /**
     * Zabimaru's whip: chips a line of {@code length} blocks across the face it struck, lying along the whip's swing
     * (the look direction laid onto the face).
     */
    static int chip(ServerLevel level, @Nullable Entity source, BlockHitResult hit, Vec3 look, int length) {
        Vec3 n = hit.getDirection().getUnitVec3();
        Vec3 along = look.subtract(n.scale(look.dot(n)));
        if (along.lengthSqr() < 0.04) {
            along = n.cross(Vec3.Y_AXIS);
            if (along.lengthSqr() < 1.0E-4) {
                along = Vec3.X_AXIS;
            }
        }
        along = along.normalize();
        Vec3 centre = Vec3.atCenterOf(hit.getBlockPos());
        int half = length / 2;
        BoundingBox area = new BoundingBox(hit.getBlockPos()).inflatedBy(half + 1);
        Plan plan = plan(level, source, Cause.TECHNIQUE, area, length, false);
        if (plan == null) {
            return 0;
        }
        for (int k = -half; k < length - half; k++) {
            plan.remove(BlockPos.containing(centre.add(along.scale(k))));
        }
        return plan.submit(centre);
    }

    private static Iterable<BlockPos> betweenClosed(BoundingBox box) {
        return BlockPos.betweenClosed(box.minX(), box.minY(), box.minZ(), box.maxX(), box.maxY(), box.maxZ());
    }

    // ================================================================== protected structures

    /**
     * Piece boxes of this mod's generated structures that touch {@code area} (Urahara Shop, the dojo, Seireitei, the Royal
     * Palace, Las Noches and the rest), grown by {@link CombatStats#CRATER_STRUCTURE_MARGIN}, so no attack erases them.
     * Read from the chunks' structure references; no structure-lane class is used.
     */
    private static List<BoundingBox> structurePieces(ServerLevel level, BoundingBox area) {
        List<BoundingBox> boxes = new ArrayList<>();
        var structures = level.registryAccess().lookupOrThrow(Registries.STRUCTURE);
        int minX = SectionPos.blockToSectionCoord(area.minX()), maxX = SectionPos.blockToSectionCoord(area.maxX());
        int minZ = SectionPos.blockToSectionCoord(area.minZ()), maxZ = SectionPos.blockToSectionCoord(area.maxZ());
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

    /**
     * True if this block is one no attack of this mod may change: inside a piece of this mod's generated structures,
     * grown by {@link CombatStats#CRATER_STRUCTURE_MARGIN} (the same test craters use). For pack bridges that let
     * another mod's attacks honour it too. Server thread.
     */
    public static boolean protectedStructureAt(ServerLevel level, BlockPos pos) {
        for (BoundingBox box : structurePieces(level, new BoundingBox(pos))) {
            if (box.isInside(pos)) {
                return true;
            }
        }
        return false;
    }

    // ================================================================== carrying out, spread over ticks

    /** Changes still waiting in the queue (for tests and the cap). */
    static int pending() {
        return pending;
    }

    private static void schedule(ServerLevel level) {
        int now = level.getServer().getTickCount();
        if (pumping && (now < lastPumpTick || now - lastPumpTick > CombatStats.CRATER_STALE_TICKS)) {
            // The pump was dropped with an old world (Delayed is cleared on server stop): start over.
            pumping = false;
            QUEUE.removeIf(job -> job.level.getServer() != level.getServer());
            recount();
        }
        if (!pumping) {
            pumping = true;
            lastPumpTick = now;
            Delayed.after(1, WorldDamage::pump);
        }
    }

    private static void recount() {
        pending = 0;
        for (Job job : QUEUE) {
            pending += job.changes.size() - job.index;
        }
    }

    /** Carries out up to the per-tick budget of queued changes, then comes back next tick while any are left. */
    private static void pump() {
        int budget = CombatStats.CRATER_BLOCKS_PER_TICK;
        while (budget > 0 && !QUEUE.isEmpty()) {
            Job job = QUEUE.peek();
            ServerLevel level = job.level;
            ServerPlayer player = job.player && job.source instanceof ServerPlayer p && !p.isRemoved() ? p : null;
            if (job.player && player == null) {
                // The caster left: their permission cannot be checked any more, so the rest of the mark stays.
                pending -= job.changes.size() - job.index;
                QUEUE.poll();
                continue;
            }
            while (budget > 0 && job.index < job.changes.size()) {
                Change change = job.changes.get(job.index++);
                pending--;
                budget--;
                apply(level, job, player, change);
            }
            if (job.index >= job.changes.size()) {
                QUEUE.poll();
            }
        }
        if (QUEUE.isEmpty()) {
            pending = 0;
            pumping = false;
            return;
        }
        lastPumpTick = QUEUE.peek().level.getServer().getTickCount();
        Delayed.after(1, WorldDamage::pump);
    }

    private static void apply(ServerLevel level, Job job, @Nullable ServerPlayer player, Change change) {
        BlockPos pos = change.pos();
        if (!level.isLoaded(pos)) {
            return;
        }
        BlockState state = level.getBlockState(pos);
        if (change.to() == null) {
            if (!mayAlter(level, pos, state, player, true)) {
                return;
            }
            if (job.drops || job.index % PARTICLE_EVERY == 0) {
                level.destroyBlock(pos, job.drops, job.source, UPDATE_LIMIT);
            } else {
                level.setBlock(pos, level.getFluidState(pos).createLegacyBlock(), Block.UPDATE_ALL);
            }
            return;
        }
        // Raised ice takes any open spot (snow that settled meanwhile too); anything else only the block it was planned on.
        boolean still = change.raised() ? replaceableSpot(state) : change.expect() == null || state.is(change.expect());
        if (!still || !mayAlter(level, pos, state, player, false)
                || !change.to().canSurvive(level, pos)) {
            return;
        }
        if (change.raised() && !level.getEntitiesOfClass(LivingEntity.class, new AABB(pos), LivingEntity::isAlive).isEmpty()) {
            return; // a spike rises round a living thing, never inside it
        }
        level.setBlock(pos, change.to(), Block.UPDATE_ALL);
        if (change.lifetime() > 0) {
            // Saved with the chunk: the block goes even after a restart. A little spread so a cluster crumbles, not pops.
            int jitter = level.getRandom().nextInt(CombatStats.SPIRIT_ICE_JITTER_TICKS + 1);
            level.scheduleTick(pos, change.to().getBlock(), change.lifetime() + jitter);
        }
    }

    /** Drops every queued change (server stop). */
    static void clear() {
        QUEUE.clear();
        pending = 0;
        pumping = false;
    }
}
