package com.bleachmod.goods;

import java.util.ArrayList;
import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A class bait (Design/Expansion.md 23.3): set down, it draws one Hollow of its class out of a Garganta 10 to 30 s
 * later, at a safe distance, and is used up. Gillian and Adjuchas baits work only in Hueco Mundo (the only place those
 * classes exist), keyed baits in the Overworld and Hueco Mundo; none in Soul Society or the Dangai, none on Peaceful
 * (the bait drops back). Vasto Lorde are never baited. The placing rules (dimension, Peaceful, cooldown) are checked
 * first by {@link BaitItem}; the tick checks the world rules again. Mobs are found by id or tag, never by class.
 */
public class LureBaitBlock extends Block {
    /** What a bait draws. */
    public enum Lure {
        GILLIAN(GoodsStats.GILLIAN_BAIT_MIN_DELAY, GoodsStats.GILLIAN_BAIT_MAX_DELAY, GoodsStats.GILLIAN_BAIT_SPAWN_MIN,
                GoodsStats.GILLIAN_BAIT_SPAWN_MAX, GoodsStats.GILLIAN_BAIT_COOLDOWN),
        ADJUCHAS(GoodsStats.ADJUCHAS_BAIT_MIN_DELAY, GoodsStats.ADJUCHAS_BAIT_MAX_DELAY, GoodsStats.ADJUCHAS_BAIT_SPAWN_MIN,
                GoodsStats.ADJUCHAS_BAIT_SPAWN_MAX, GoodsStats.ADJUCHAS_BAIT_COOLDOWN),
        KEYED(GoodsStats.KEYED_BAIT_MIN_DELAY, GoodsStats.KEYED_BAIT_MAX_DELAY, GoodsStats.KEYED_BAIT_SPAWN_MIN,
                GoodsStats.KEYED_BAIT_SPAWN_MAX, GoodsStats.KEYED_BAIT_COOLDOWN);

        final int minDelay;
        final int maxDelay;
        final int spawnMin;
        final int spawnMax;
        public final int cooldown;

        Lure(int minDelay, int maxDelay, int spawnMin, int spawnMax, int cooldown) {
            this.minDelay = minDelay;
            this.maxDelay = maxDelay;
            this.spawnMin = spawnMin;
            this.spawnMax = spawnMax;
            this.cooldown = cooldown;
        }

        /** Where this class of Hollow exists, so where its bait works. */
        public boolean worksIn(ResourceKey<Level> dimension) {
            return dimension == ModKeys.HUECO_MUNDO || this == KEYED && dimension == Level.OVERWORLD;
        }
    }

    private static final List<String> GILLIANS = List.of("gillian", "forest_gillian", "evolving_gillian");
    private static final List<String> ADJUCHAS = List.of("adjuchas_grimmjow", "adjuchas_shawlong", "adjuchas_yylfordt",
            "adjuchas_apacci", "adjuchas_sung_sun");
    private static final VoxelShape SHAPE = Block.box(3.0, 0.0, 3.0, 13.0, 6.0, 13.0);

    protected final Lure lure;

    public LureBaitBlock(Properties properties, Lure lure) {
        super(properties);
        this.lure = lure;
    }

    public Lure lure() {
        return this.lure;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState oldState, boolean movedByPiston) {
        if (!level.isClientSide() && !oldState.is(this)) {
            RandomSource random = level.getRandom();
            level.scheduleTick(pos, this, this.lure.minDelay + random.nextInt(this.lure.maxDelay - this.lure.minDelay + 1));
        }
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (level.getDifficulty() == Difficulty.PEACEFUL || !this.lure.worksIn(level.dimension())) {
            // Nothing will come: give the bait back.
            level.removeBlock(pos, false);
            popResource(level, pos, asItem(state));
            return;
        }
        EntityType<?> type = choose(state, random);
        level.removeBlock(pos, false);
        level.sendParticles(ParticleTypes.SMOKE, pos.getX() + 0.5, pos.getY() + 0.3, pos.getZ() + 0.5, 10, 0.2, 0.1, 0.2, 0.01);
        if (type != null) {
            spawn(level, pos, state, type, random);
        }
    }

    /** This bait as an item (the keyed bait keeps its kind). */
    protected ItemStack asItem(BlockState state) {
        return new ItemStack(this);
    }

    /** The Hollow this bait calls, or null if none is registered. */
    protected @Nullable EntityType<?> choose(BlockState state, RandomSource random) {
        return switch (this.lure) {
            case GILLIAN -> pick(GILLIANS, random);
            case ADJUCHAS -> pick(ADJUCHAS, random);
            case KEYED -> anyOrdinary(random);
        };
    }

    static @Nullable EntityType<?> pick(List<String> ids, RandomSource random) {
        List<EntityType<?>> found = new ArrayList<>();
        for (String id : ids) {
            BuiltInRegistries.ENTITY_TYPE.getOptional(BleachMod.id(id)).ifPresent(found::add);
        }
        return found.isEmpty() ? null : found.get(random.nextInt(found.size()));
    }

    static @Nullable EntityType<?> byId(String id) {
        Identifier key = BleachMod.id(id);
        return BuiltInRegistries.ENTITY_TYPE.getOptional(key).orElse(null);
    }

    static @Nullable EntityType<?> anyOrdinary(RandomSource random) {
        List<EntityType<?>> types = new ArrayList<>();
        for (Holder<EntityType<?>> holder : BuiltInRegistries.ENTITY_TYPE.getTagOrEmpty(ModKeys.hollowTier(1))) {
            types.add(holder.value());
        }
        return types.isEmpty() ? null : types.get(random.nextInt(types.size()));
    }

    private void spawn(ServerLevel level, BlockPos bait, BlockState state, EntityType<?> type, RandomSource random) {
        BlockPos at = findSpot(level, bait, type, random);
        if (at == null) {
            popResource(level, bait, asItem(state));
            return;
        }
        Vfx.play(level, Vec3.atBottomCenterOf(at), VfxKind.GARGANTA_OPEN);
        level.playSound(null, at, SoundEvents.WITHER_AMBIENT, SoundSource.HOSTILE, 0.7f, 0.5f);
        Entity entity = type.spawn(level, at, EntitySpawnReason.EVENT);
        if (entity instanceof Mob mob) {
            mob.setPersistenceRequired();
            Player near = level.getNearestPlayer(bait.getX() + 0.5, bait.getY(), bait.getZ() + 0.5, GoodsStats.BAIT_TARGET_RANGE, true);
            if (near != null && !near.isSpectator()) {
                mob.setTarget(near);
            }
        }
    }

    /**
     * A spot min..max blocks from the bait, at about its height, with solid ground below and room for the Hollow's whole
     * body. Null if none is found in 24 tries (the bait then drops back).
     */
    private @Nullable BlockPos findSpot(ServerLevel level, BlockPos bait, EntityType<?> type, RandomSource random) {
        for (int attempt = 0; attempt < 24; attempt++) {
            double angle = random.nextDouble() * Math.PI * 2;
            int dist = this.lure.spawnMin + random.nextInt(this.lure.spawnMax - this.lure.spawnMin + 1);
            BlockPos column = bait.offset((int) Math.round(Math.cos(angle) * dist), 0, (int) Math.round(Math.sin(angle) * dist));
            for (int dy = 4; dy >= -4; dy--) {
                BlockPos p = column.above(dy);
                if (!level.isLoaded(p) || !level.getBlockState(p.below()).isSolidRender() || !level.getBlockState(p).isAir()) {
                    continue;
                }
                if (level.noCollision(type.getSpawnAABB(p.getX() + 0.5, p.getY(), p.getZ() + 0.5))) {
                    return p;
                }
            }
        }
        return null;
    }
}
