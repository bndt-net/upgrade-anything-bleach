package com.bleachmod.goods;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.ModKeys;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Hollow Bait: a lump of Hollow bone and rotten flesh. Placed, it arms on its first scheduled tick; 20 to 60 seconds
 * later one ordinary-class Hollow (a random type from {@code #bleachmod:hollow_tier_1}) comes out of a small Garganta
 * nearby and the bait is used up. Only one bait within 32 blocks works at a time (the others wait their turn). Never
 * works in Soul Society. Like the class baits it cannot be placed on Peaceful (an armed one drops back if the
 * difficulty changes) and placing one starts the player's bait cooldown ({@code GoodsStats.KEYED_BAIT_COOLDOWN}).
 */
public class HollowBaitBlock extends Block {
    private static final VoxelShape SHAPE = Block.box(4.0, 0.0, 4.0, 12.0, 5.0, 12.0);
    /** Armed baits per level (server only, rebuilt from scheduled ticks after a restart). */
    private static final Map<ResourceKey<Level>, Set<Long>> ARMED = new HashMap<>();

    public HollowBaitBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    private static boolean inSoulSociety(Level level) {
        return level.dimension() == ModKeys.SOUL_SOCIETY;
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState oldState, boolean movedByPiston) {
        if (!level.isClientSide() && !oldState.is(this) && !inSoulSociety(level)) {
            level.scheduleTick(pos, this, 1);
        }
    }

    /** Refused on Peaceful and while the placer's bait cooldown runs (same rules as {@link BaitItem}). */
    @Override
    public @Nullable BlockState getStateForPlacement(BlockPlaceContext context) {
        Level level = context.getLevel();
        Player player = context.getPlayer();
        String refusal = null;
        if (level.getDifficulty() == Difficulty.PEACEFUL) {
            refusal = "message.bleachmod.bait.peaceful";
        } else if (player != null && player.getCooldowns().isOnCooldown(context.getItemInHand())) {
            refusal = "message.bleachmod.bait.cooldown";
        }
        if (refusal != null) {
            if (player != null && !level.isClientSide()) {
                player.sendOverlayMessage(Component.translatable(refusal).withStyle(ChatFormatting.GRAY));
            }
            return null;
        }
        return super.getStateForPlacement(context);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity by, ItemStack stack) {
        if (!level.isClientSide() && by instanceof Player player) {
            boolean inert = inSoulSociety(level);
            if (!inert) {
                // The plain bait calls one random ordinary Hollow, like an unkeyed keyed bait: same cooldown.
                player.getCooldowns().addCooldown(stack, GoodsStats.KEYED_BAIT_COOLDOWN);
            }
            player.sendOverlayMessage(Component.translatable(inert ? "message.bleachmod.hollow_bait.soul_society"
                    : "message.bleachmod.hollow_bait.placed").withStyle(ChatFormatting.GRAY));
        }
    }

    @Override
    protected void affectNeighborsAfterRemoval(BlockState state, ServerLevel level, BlockPos pos, boolean movedByPiston) {
        Set<Long> set = ARMED.get(level.dimension());
        if (set != null) {
            set.remove(pos.asLong());
        }
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (inSoulSociety(level)) {
            return;
        }
        if (level.getDifficulty() == Difficulty.PEACEFUL) {
            // Nothing will come (difficulty changed after placing): give the bait back.
            Set<Long> armed = ARMED.get(level.dimension());
            if (armed != null) {
                armed.remove(pos.asLong());
            }
            level.removeBlock(pos, false);
            popResource(level, pos, new ItemStack(this));
            return;
        }
        Set<Long> set = ARMED.computeIfAbsent(level.dimension(), k -> new HashSet<>());
        long me = pos.asLong();
        if (!set.contains(me)) {
            if (otherArmedNear(level, set, pos)) {
                level.scheduleTick(pos, this, GoodsStats.BAIT_RETRY_DELAY);
                return;
            }
            set.add(me);
            level.scheduleTick(pos, this, GoodsStats.BAIT_MIN_DELAY + random.nextInt(GoodsStats.BAIT_MAX_DELAY - GoodsStats.BAIT_MIN_DELAY + 1));
            level.sendParticles(ParticleTypes.SMOKE, pos.getX() + 0.5, pos.getY() + 0.4, pos.getZ() + 0.5, 6, 0.15, 0.1, 0.15, 0.01);
            return;
        }
        set.remove(me);
        level.removeBlock(pos, false);
        spawnHollow(level, pos, random);
    }

    /** Another armed bait within range? Forgets entries whose block is gone (loaded chunks only). */
    private boolean otherArmedNear(ServerLevel level, Set<Long> set, BlockPos pos) {
        double r2 = (double) GoodsStats.BAIT_EXCLUSION_RANGE * GoodsStats.BAIT_EXCLUSION_RANGE;
        for (Iterator<Long> it = set.iterator(); it.hasNext(); ) {
            BlockPos other = BlockPos.of(it.next());
            if (other.equals(pos) || other.distSqr(pos) > r2) {
                continue;
            }
            if (level.isLoaded(other) && !level.getBlockState(other).is(this)) {
                it.remove();
                continue;
            }
            return true;
        }
        return false;
    }

    /** Forgets every armed bait (server stopped). */
    static void clearAll() {
        ARMED.clear();
    }

    private static void spawnHollow(ServerLevel level, BlockPos bait, RandomSource random) {
        List<EntityType<?>> types = new ArrayList<>();
        for (Holder<EntityType<?>> holder : BuiltInRegistries.ENTITY_TYPE.getTagOrEmpty(ModKeys.hollowTier(1))) {
            types.add(holder.value());
        }
        if (types.isEmpty()) {
            return;
        }
        EntityType<?> type = types.get(random.nextInt(types.size()));
        BlockPos at = findSpot(level, bait, random);
        Vfx.play(level, Vec3.atBottomCenterOf(at), VfxKind.GARGANTA_OPEN);
        level.playSound(null, at, SoundEvents.WITHER_AMBIENT, SoundSource.HOSTILE, 0.6f, 0.6f);
        type.spawn(level, at, EntitySpawnReason.EVENT);
    }

    /** A free standing spot 6 to 12 blocks from the bait, at about its height; the bait itself if none is found. */
    private static BlockPos findSpot(ServerLevel level, BlockPos bait, RandomSource random) {
        for (int attempt = 0; attempt < 16; attempt++) {
            double angle = random.nextDouble() * Math.PI * 2;
            int dist = GoodsStats.BAIT_SPAWN_MIN + random.nextInt(GoodsStats.BAIT_SPAWN_MAX - GoodsStats.BAIT_SPAWN_MIN + 1);
            BlockPos column = bait.offset((int) Math.round(Math.cos(angle) * dist), 0, (int) Math.round(Math.sin(angle) * dist));
            for (int dy = 3; dy >= -3; dy--) {
                BlockPos p = column.above(dy);
                if (level.isLoaded(p) && level.getBlockState(p).isAir() && level.getBlockState(p.above()).isAir()
                        && level.getBlockState(p.below()).isSolidRender()) {
                    return p;
                }
            }
        }
        return bait;
    }
}
