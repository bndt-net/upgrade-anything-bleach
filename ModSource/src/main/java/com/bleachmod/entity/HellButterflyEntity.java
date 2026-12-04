package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import it.unimi.dsi.fastutil.longs.LongSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ambient.AmbientCreature;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Hell Butterfly (Design/HollowRoster.md, "Passive creatures"): a small black swallowtail of Soul Society. Flutters 1 to
 * 3 blocks above the ground, perches on Spirit Lanterns, flowers and fence tops, follows and circles a player within 8
 * blocks who holds the Hell Butterfly item, leaves at night. Never flees, never attacks, drops nothing, cannot be caught
 * (no bucket, no lead, no loot). Shares its name with the item {@code bleachmod:hell_butterfly} but is never a source of it.
 *
 * <p>Two special kinds, both decided on the server:
 * <ul>
 * <li><b>Signpost</b>: a wild one that spawned naturally looks for a {@code senkaimon_shrine} within
 * {@link WildlifeStats#SIGNPOST_RANGE} blocks once, on its first AI tick, and drifts toward it.</li>
 * <li><b>Gate escort</b>: created by {@link Wildlife#onPlayerTick} around a lit Senkaimon; circles the lintel, is never
 * saved, never counts toward any spawn cap, and leaves when the gate closes or no player is near.</li>
 * </ul>
 * Movement is direct steering like the vanilla bat (no pathfinding): cheap and never stuck on a path.
 */
public class HellButterflyEntity extends AmbientCreature implements BleachAnimatable {
    public static final String ID = "hell_butterfly";
    private static final EntityDataAccessor<Boolean> PERCHED = SynchedEntityData.defineId(HellButterflyEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(HellButterflyEntity.class, EntityDataSerializers.STRING);
    private static final ResourceKey<Structure> SHRINE = ResourceKey.create(Registries.STRUCTURE, BleachMod.id("senkaimon_shrine"));

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    // escort (saved only as a flag, so a reloaded escort leaves at once)
    private @Nullable BlockPos gate;
    private boolean staleEscort;
    private int escortIndex;
    private long escortSeen;
    // signpost
    private @Nullable BlockPos shrine;
    private boolean signpostPending;
    // movement
    private @Nullable Vec3 target;
    private @Nullable BlockPos perch;
    private int perchTicks;
    private int perchApproach;
    private int leaveTicks;
    private float circleAngle;
    private @Nullable Player followed;
    private boolean showcaseMode;

    public HellButterflyEntity(EntityType<? extends HellButterflyEntity> type, Level level) {
        super(type, level);
        setNoGravity(true);
        this.circleAngle = level.getRandom().nextFloat() * Mth.TWO_PI;
    }

    public static AttributeSupplier.Builder attributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, WildlifeStats.BUTTERFLY_HEALTH)
                .add(Attributes.FLYING_SPEED, WildlifeStats.BUTTERFLY_FLY_SPEED)
                .add(Attributes.MOVEMENT_SPEED, WildlifeStats.BUTTERFLY_FLY_SPEED);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(PERCHED, false);
        builder.define(SHOWCASE, "");
    }

    public boolean isPerched() {
        return this.entityData.get(PERCHED);
    }

    private void setPerched(boolean perched) {
        this.entityData.set(PERCHED, perched);
    }

    /** True for a gate escort (spawned around a lit Senkaimon; discarded if it is ever loaded from disk). */
    public boolean isEscort() {
        return this.gate != null;
    }

    // ------------------------------------------------------------------ spawning

    @Override
    public @Nullable SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, EntitySpawnReason reason,
                                                  @Nullable SpawnGroupData groupData) {
        // The signpost lookup happens on the first AI tick (a real ServerLevel, never a world-gen region).
        if (reason == EntitySpawnReason.NATURAL || reason == EntitySpawnReason.CHUNK_GENERATION) this.signpostPending = true;
        return super.finalizeSpawn(level, difficulty, reason, groupData);
    }

    /** Placement rule: Soul Society, by day, under open sky, and fewer than the cap of wild butterflies about. */
    static boolean canSpawn(EntityType<HellButterflyEntity> type, ServerLevelAccessor level, EntitySpawnReason reason, BlockPos pos,
                            RandomSource random) {
        if (reason != EntitySpawnReason.NATURAL && reason != EntitySpawnReason.CHUNK_GENERATION) return true;
        ServerLevel server = level.getLevel();
        if (server.dimension() != ModKeys.SOUL_SOCIETY || server.isDarkOutside() || !level.canSeeSky(pos)) return false;
        return wildNear(level, pos, WildlifeStats.BUTTERFLY_CAP_RANGE) < WildlifeStats.BUTTERFLY_CAP
                && wildNear(level, pos, WildlifeStats.BUTTERFLY_WIDE_CAP_RANGE) < WildlifeStats.BUTTERFLY_WIDE_CAP;
    }

    private static int wildNear(ServerLevelAccessor level, BlockPos pos, int range) {
        return level.getEntitiesOfClass(HellButterflyEntity.class, new AABB(pos).inflate(range),
                b -> b.isAlive() && !b.isEscort()).size();
    }

    /**
     * Butterflies take no slot of the vanilla AMBIENT mob cap (15 per player, shared with the Plus souls): they count as
     * MISC for the spawn count only. Their own caps ({@link WildlifeStats#BUTTERFLY_CAP}, {@link WildlifeStats#BUTTERFLY_WIDE_CAP})
     * keep their numbers down; their spawn list entry is still AMBIENT, so they still spawn naturally.
     */
    @Override
    public MobCategory getClassification(boolean forSpawnCount) {
        return forSpawnCount ? MobCategory.MISC : super.getClassification(false);
    }

    /** A gate escort at the given index (0..ESCORT_COUNT-1) around the top-centre portal block {@code gate}. */
    static @Nullable HellButterflyEntity spawnEscort(ServerLevel level, BlockPos gate, int index, long now) {
        HellButterflyEntity b = Wildlife.HELL_BUTTERFLY.get().create(level, EntitySpawnReason.EVENT);
        if (b == null) return null;
        b.gate = gate.immutable();
        b.escortIndex = index;
        b.escortSeen = now;
        Vec3 at = b.escortPoint(now);
        b.snapTo(at.x, at.y, at.z, level.getRandom().nextFloat() * 360f, 0f);
        if (!level.noCollision(b)) {
            // Something sits on the orbit (a roof, a converter): start in the open portal cell instead, or not at all.
            b.snapTo(gate.getX() + 0.5, gate.getY() + 0.3, gate.getZ() + 0.5, b.getYRot(), 0f);
            if (!level.noCollision(b)) return null;
        }
        return level.addFreshEntity(b) ? b : null;
    }

    /** Called by a nearby player's gate check: the gate is still lit and someone is near. */
    void confirmEscort(long now) {
        this.escortSeen = now;
    }

    @Nullable BlockPos gate() {
        return this.gate;
    }

    int escortIndex() {
        return this.escortIndex;
    }

    /** Escorts are not part of the natural spawn count and never despawn by distance (they leave on their own). */
    @Override
    public boolean requiresCustomPersistence() {
        return isEscort() || super.requiresCustomPersistence();
    }

    // ------------------------------------------------------------------ behaviour (server)

    @Override
    public void tick() {
        if (this.staleEscort && !level().isClientSide()) {
            discard(); // an escort saved with its chunk: the gate check makes fresh ones
            return;
        }
        super.tick();
        if (isPerched()) {
            setDeltaMovement(Vec3.ZERO);
        }
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.showcaseMode) return;
        long now = level.getGameTime();

        if (isEscort()) {
            BlockPos g = this.gate;
            if (now - this.escortSeen > WildlifeStats.ESCORT_TIMEOUT_TICKS || (level.isLoaded(g) && !level.getBlockState(g).is(senkaimonPortal()))) {
                discard();
                return;
            }
            setPerched(false);
            steer(escortPoint(now), WildlifeStats.BUTTERFLY_CRUISE * WildlifeStats.ESCORT_SPEED_FACTOR);
            return;
        }

        if (this.signpostPending) {
            this.signpostPending = false;
            this.shrine = findShrine(level, blockPosition(), WildlifeStats.SIGNPOST_RANGE);
        }

        // Wild ones leave at night: rise and fade out.
        if (this.leaveTicks > 0) {
            if (++this.leaveTicks > WildlifeStats.LEAVE_TICKS) {
                discard();
                return;
            }
            setPerched(false);
            steer(position().add(Math.sin(this.leaveTicks * 0.2) * 2, 3, Math.cos(this.leaveTicks * 0.2) * 2), WildlifeStats.BUTTERFLY_CRUISE);
            return;
        }
        if (level.isDarkOutside() && !hasCustomName() && !isPersistenceRequired() && this.random.nextInt(WildlifeStats.NIGHT_LEAVE_CHANCE) == 0) {
            this.leaveTicks = 1;
            return;
        }

        // A player holding the Hell Butterfly item: follow and circle.
        if (this.tickCount % 10 == 0 || (this.followed != null && !this.followed.isAlive())) this.followed = holderNear(level);
        if (this.followed != null) {
            setPerched(false);
            this.perch = null;
            this.circleAngle += 0.09f;
            Vec3 p = this.followed.position();
            Vec3 point = new Vec3(p.x + Mth.cos(this.circleAngle) * WildlifeStats.BUTTERFLY_CIRCLE_RADIUS,
                    p.y + 1.6 + Mth.sin(this.circleAngle * 2.3f) * 0.3,
                    p.z + Mth.sin(this.circleAngle) * WildlifeStats.BUTTERFLY_CIRCLE_RADIUS);
            steer(point, WildlifeStats.BUTTERFLY_CRUISE * 1.6);
            return;
        }

        if (isPerched()) {
            tickPerched(level);
            return;
        }

        // Look for a perch now and then.
        if (this.random.nextInt(WildlifeStats.PERCH_CHANCE) == 0 && this.perch == null) {
            this.perch = findPerch(level);
            this.perchApproach = 0;
        }
        if (this.perch != null) {
            BlockState state = level.getBlockState(this.perch);
            if (!isPerchBlock(state) || ++this.perchApproach > WildlifeStats.PERCH_APPROACH_TICKS) {
                this.perch = null; // gone, or unreachable: give up and wander
            } else {
                Vec3 seat = perchSeat(level, this.perch, state);
                if (seat.distanceToSqr(position()) < 0.15) {
                    setPos(seat.x, seat.y, seat.z);
                    setDeltaMovement(Vec3.ZERO);
                    setPerched(true);
                    this.perchTicks = WildlifeStats.PERCH_MIN_TICKS
                            + this.random.nextInt(WildlifeStats.PERCH_MAX_TICKS - WildlifeStats.PERCH_MIN_TICKS);
                } else {
                    steer(seat, WildlifeStats.BUTTERFLY_CRUISE * 0.8);
                }
                return;
            }
        }

        // Wander 1 to 3 blocks above the ground (drifting toward a shrine if it is a signpost).
        if (this.target == null || this.horizontalCollision || this.random.nextInt(60) == 0 || this.target.distanceToSqr(position()) < 1.0) {
            this.target = wanderTarget(level);
        }
        steer(this.target, WildlifeStats.BUTTERFLY_CRUISE);
    }

    private void tickPerched(ServerLevel level) {
        BlockPos p = this.perch;
        Player near = this.tickCount % 5 == 0 ? level.getNearestPlayer(this, WildlifeStats.PERCH_STARTLE_RANGE) : null;
        boolean startled = near != null && !near.isSpectator() && !near.isShiftKeyDown();
        if (p == null || !isPerchBlock(level.getBlockState(p)) || --this.perchTicks <= 0 || startled) {
            setPerched(false);
            this.perch = null;
            this.target = null;
            setDeltaMovement(0, 0.08, 0);
        }
    }

    private @Nullable Player holderNear(ServerLevel level) {
        Item item = hellButterflyItem();
        if (item == Items.AIR) return null;
        Player best = null;
        double bestD = WildlifeStats.BUTTERFLY_FOLLOW_RANGE * WildlifeStats.BUTTERFLY_FOLLOW_RANGE;
        for (Player p : level.players()) {
            if (p.isSpectator() || !p.isAlive() || !p.isHolding(item)) continue;
            double d = p.distanceToSqr(this);
            if (d <= bestD) {
                bestD = d;
                best = p;
            }
        }
        return best;
    }

    private Vec3 wanderTarget(ServerLevel level) {
        double dx = (this.random.nextDouble() * 2 - 1) * 6, dz = (this.random.nextDouble() * 2 - 1) * 6;
        if (this.shrine != null) {
            double sx = this.shrine.getX() + 0.5 - getX(), sz = this.shrine.getZ() + 0.5 - getZ();
            double dist = Math.sqrt(sx * sx + sz * sz);
            if (dist > WildlifeStats.SIGNPOST_ARRIVED) {
                // Drift: most of each hop leads toward the shrine, with a little wobble.
                dx = sx / dist * 5 + (this.random.nextDouble() * 2 - 1) * 2;
                dz = sz / dist * 5 + (this.random.nextDouble() * 2 - 1) * 2;
            }
        }
        int x = Mth.floor(getX() + dx), z = Mth.floor(getZ() + dz);
        double ground = level.isLoaded(new BlockPos(x, (int) getY(), z))
                ? level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) : getY() - 2;
        double alt = WildlifeStats.BUTTERFLY_MIN_ALT + this.random.nextDouble() * (WildlifeStats.BUTTERFLY_MAX_ALT - WildlifeStats.BUTTERFLY_MIN_ALT);
        return new Vec3(x + 0.5, ground + alt, z + 0.5);
    }

    /** Steers toward a point with an uneven flutter (small random bobs), like the vanilla bat but slower. */
    private void steer(Vec3 to, double speed) {
        Vec3 d = to.subtract(position());
        double len = d.length();
        Vec3 want = len < 1.0E-4 ? Vec3.ZERO : d.scale(Math.min(speed, len) / len);
        double bob = (this.random.nextDouble() - 0.4) * 0.06;
        Vec3 now = getDeltaMovement();
        Vec3 next = now.add((want.x - now.x) * 0.2, (want.y + bob - now.y) * 0.2, (want.z - now.z) * 0.2);
        setDeltaMovement(next);
        if (next.horizontalDistanceSqr() > 1.0E-5) {
            float yaw = (float) (Mth.atan2(next.z, next.x) * Mth.RAD_TO_DEG) - 90f;
            setYRot(getYRot() + Mth.wrapDegrees(yaw - getYRot()) * 0.3f);
            this.yBodyRot = this.yHeadRot = getYRot();
        }
        this.zza = 0f;
    }

    private Vec3 escortPoint(long now) {
        BlockPos g = this.gate == null ? blockPosition() : this.gate;
        double a = now * WildlifeStats.ESCORT_ANGULAR_SPEED + this.escortIndex * (Mth.TWO_PI / WildlifeStats.ESCORT_COUNT);
        return new Vec3(g.getX() + 0.5 + Math.cos(a) * WildlifeStats.ESCORT_RADIUS,
                g.getY() + WildlifeStats.ESCORT_HEIGHT + Math.sin(a * 2.0) * WildlifeStats.ESCORT_BOB,
                g.getZ() + 0.5 + Math.sin(a) * WildlifeStats.ESCORT_RADIUS);
    }

    // ------------------------------------------------------------------ perching

    private @Nullable BlockPos findPerch(ServerLevel level) {
        BlockPos at = blockPosition();
        int r = WildlifeStats.PERCH_SEARCH_RADIUS;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int i = 0; i < WildlifeStats.PERCH_SEARCH_TRIES; i++) {
            m.set(at.getX() + this.random.nextInt(2 * r + 1) - r, at.getY() - 4 + this.random.nextInt(6), at.getZ() + this.random.nextInt(2 * r + 1) - r);
            if (!level.isLoaded(m)) continue;
            BlockState state = level.getBlockState(m);
            if (isPerchBlock(state) && level.getBlockState(m.above()).isAir()) return m.immutable();
        }
        return null;
    }

    private static boolean isPerchBlock(BlockState state) {
        if (state.isAir()) return false;
        return state.is(BlockTags.FLOWERS) || state.is(BlockTags.FENCES) || state.is(spiritLantern());
    }

    /** Top of what it can stand on: the collision shape (a fence is 1.5 high), else the outline (a flower). */
    private static Vec3 perchSeat(ServerLevel level, BlockPos pos, BlockState state) {
        var collision = state.getCollisionShape(level, pos);
        var outline = state.getShape(level, pos);
        double top = !collision.isEmpty() ? collision.max(Direction.Axis.Y) : outline.isEmpty() ? 0.5 : outline.max(Direction.Axis.Y);
        return new Vec3(pos.getX() + 0.5, pos.getY() + top, pos.getZ() + 0.5);
    }

    private static @Nullable Block lantern, portal;

    /** The World lane's open Senkaimon cell, looked up by id; a closing gate turns its cells back into Shoji Doors. */
    private static Block senkaimonPortal() {
        if (portal == null) portal = BuiltInRegistries.BLOCK.getOptional(BleachMod.id("senkaimon_portal")).orElse(net.minecraft.world.level.block.Blocks.AIR);
        return portal;
    }
    private static @Nullable Item butterflyItem;

    private static Block spiritLantern() {
        if (lantern == null) lantern = BuiltInRegistries.BLOCK.getOptional(BleachMod.id("spirit_lantern")).orElse(net.minecraft.world.level.block.Blocks.AIR);
        return lantern;
    }

    /** The World lane's Hell Butterfly item, looked up by id (no class import across lanes). */
    private static Item hellButterflyItem() {
        if (butterflyItem == null) butterflyItem = BuiltInRegistries.ITEM.getOptional(BleachMod.id("hell_butterfly")).orElse(Items.AIR);
        return butterflyItem;
    }

    // ------------------------------------------------------------------ signpost lookup

    /**
     * The nearest {@code senkaimon_shrine} referenced by an already loaded chunk within {@code range} blocks, or null.
     * Reads only the structure references every generated chunk already stores (no chunk is loaded or generated and
     * no structure placement search runs): at most (2 * range / 16 + 1)^2 map lookups, once per butterfly.
     */
    static @Nullable BlockPos findShrine(ServerLevel level, BlockPos from, int range) {
        Structure structure = level.registryAccess().lookupOrThrow(Registries.STRUCTURE).getValue(SHRINE);
        if (structure == null) return null;
        int cr = Math.ceilDiv(range, 16);
        ChunkPos centre = ChunkPos.containing(from);
        BlockPos best = null;
        double bestD = Double.MAX_VALUE;
        double reach = (range + 8.0) * (range + 8.0);
        for (int cx = centre.x() - cr; cx <= centre.x() + cr; cx++) {
            for (int cz = centre.z() - cr; cz <= centre.z() + cr; cz++) {
                double ex = cx * 16 + 8 - from.getX(), ez = cz * 16 + 8 - from.getZ();
                if (ex * ex + ez * ez > reach) continue;
                LevelChunk chunk = level.getChunkSource().getChunkNow(cx, cz);
                if (chunk == null) continue;
                LongSet refs = chunk.getReferencesForStructure(structure);
                if (refs.isEmpty()) continue;
                // The structure touches this loaded chunk: aim at its start.
                for (long packed : refs) {
                    ChunkPos start = ChunkPos.unpack(packed);
                    BlockPos at = new BlockPos(start.getMiddleBlockX(), from.getY(), start.getMiddleBlockZ());
                    LevelChunk startChunk = level.getChunkSource().getChunkNow(start.x(), start.z());
                    StructureStart s = startChunk == null ? null : startChunk.getStartForStructure(structure);
                    if (s != null && s.isValid()) at = s.getBoundingBox().getCenter();
                    double sx = at.getX() - from.getX(), sz = at.getZ() - from.getZ();
                    double d = sx * sx + sz * sz;
                    if (best == null || d < bestD) {
                        best = at;
                        bestD = d;
                    }
                }
            }
        }
        return best;
    }

    // ------------------------------------------------------------------ vanilla bits: no pushing, no falls, quiet

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
        if (isInvulnerableTo(level, source)) return false;
        if (isPerched()) setPerched(false);
        this.perch = null;
        return super.hurtServer(level, source, damage);
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    protected void doPush(Entity entity) {
    }

    @Override
    protected void pushEntities() {
    }

    @Override
    protected void checkFallDamage(double ya, boolean onGround, BlockState onState, BlockPos pos) {
    }

    @Override
    public boolean isIgnoringBlockTriggers() {
        return true;
    }

    @Override
    protected Entity.MovementEmission getMovementEmission() {
        return Entity.MovementEmission.EVENTS;
    }

    @Override
    protected boolean shouldDropLoot(ServerLevel level) {
        return false;
    }

    @Override
    protected @Nullable SoundEvent getHurtSound(DamageSource source) {
        return null;
    }

    @Override
    protected @Nullable SoundEvent getDeathSound() {
        return null;
    }

    // ------------------------------------------------------------------ animation, showcase

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<HellButterflyEntity>("main", 3, this::animate));
    }

    private PlayState animate(AnimationTest<HellButterflyEntity> test) {
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, modelKey(), show, true);
        if (isDeadOrDying()) return Anim.play(test, modelKey(), Anim.DIE, false);
        return Anim.play(test, modelKey(), isPerched() ? Anim.IDLE : Anim.FLY, true);
    }

    @Override
    public String modelKey() {
        return ID;
    }

    @Override
    public void showcase(String animation) {
        this.showcaseMode = true;
        setNoAi(true);
        setDeltaMovement(Vec3.ZERO);
        this.entityData.set(SHOWCASE, animation == null ? "" : animation);
    }

    @Override
    public List<String> showcaseAnimations() {
        return new ArrayList<>(List.of(Anim.IDLE, Anim.FLY, Anim.DIE));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    // ------------------------------------------------------------------ save (wild ones only; escorts are never saved)

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        if (this.shrine != null) output.store("bleachmod_shrine", BlockPos.CODEC, this.shrine);
        output.putBoolean("bleachmod_signpost_pending", this.signpostPending);
        if (isEscort()) output.putBoolean("bleachmod_escort", true);
        output.putBoolean("bleachmod_showcase_mode", this.showcaseMode);
        output.putString("bleachmod_showcase", this.entityData.get(SHOWCASE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.shrine = input.read("bleachmod_shrine", BlockPos.CODEC).orElse(null);
        this.signpostPending = input.getBooleanOr("bleachmod_signpost_pending", false);
        this.staleEscort = input.getBooleanOr("bleachmod_escort", false);
        setNoGravity(true);
        if (input.getBooleanOr("bleachmod_showcase_mode", false)) showcase(input.getStringOr("bleachmod_showcase", ""));
    }
}
