package com.bleachmod.entity;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.throwableitemprojectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * A thrown Shrieker leech (Design/Expansion.md section 13.1): sticks to the first living thing it hits, rides on it,
 * and bursts {@link EncounterStats#LEECH_FUSE_TICKS} ticks later for {@link EncounterStats#LEECH_BURST_DAMAGE} damage
 * (credited to the thrower). Splats harmlessly on a block. Drawn with the item's own sprite.
 */
public class ShriekerLeech extends ThrowableItemProjectile {
    /** Entity id of what it is stuck to, or -1 while flying. Synced so the client draws it riding the target. */
    private static final EntityDataAccessor<Integer> STUCK = SynchedEntityData.defineId(ShriekerLeech.class, EntityDataSerializers.INT);
    private int fuse;

    public ShriekerLeech(EntityType<? extends ShriekerLeech> type, Level level) {
        super(type, level);
    }

    public ShriekerLeech(Level level, LivingEntity owner, ItemStack stack) {
        super(BossDrops.LEECH_ENTITY.get(), owner, level, stack);
    }

    @Override
    protected Item getDefaultItem() {
        return BossDrops.SHRIEKER_LEECH.get();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(STUCK, -1);
    }

    @Override
    public void tick() {
        int stuck = this.entityData.get(STUCK);
        if (stuck < 0) {
            super.tick();
            return;
        }
        Entity target = level().getEntity(stuck);
        if (target == null || !target.isAlive()) {
            if (!level().isClientSide()) discard();
            return;
        }
        setPos(target.getX(), target.getY() + target.getBbHeight() * 0.6, target.getZ());
        setDeltaMovement(Vec3.ZERO);
        if (level() instanceof ServerLevel level) {
            this.fuse++;
            if (this.fuse >= EncounterStats.LEECH_FUSE_TICKS) {
                burst(level, target);
            } else if (this.fuse % 10 == 0) {
                level.sendParticles(ParticleTypes.ITEM_SLIME, getX(), getY(), getZ(), 3, 0.15, 0.15, 0.15, 0.02);
            }
        }
    }

    private void burst(ServerLevel level, Entity target) {
        level.sendParticles(ParticleTypes.ITEM_SLIME, getX(), getY(), getZ(), 24, 0.4, 0.4, 0.4, 0.15);
        level.playSound(null, target.blockPosition(), SoundEvents.SLIME_SQUISH, SoundSource.PLAYERS, 1.2f, 0.6f);
        target.hurtServer(level, damageSources().thrown(this, getOwner()), EncounterStats.LEECH_BURST_DAMAGE);
        discard();
    }

    @Override
    protected void onHitEntity(EntityHitResult hit) {
        if (level().isClientSide()) return;
        Entity entity = hit.getEntity();
        if (entity instanceof LivingEntity living && living != getOwner() && this.entityData.get(STUCK) < 0) {
            this.entityData.set(STUCK, living.getId());
            setNoGravity(true);
            level().playSound(null, living.blockPosition(), SoundEvents.SLIME_SQUISH, SoundSource.PLAYERS, 0.8f, 1.4f);
        }
    }

    @Override
    protected void onHitBlock(BlockHitResult hit) {
        super.onHitBlock(hit);
        if (level() instanceof ServerLevel level && this.entityData.get(STUCK) < 0) {
            level.sendParticles(ParticleTypes.ITEM_SLIME, getX(), getY(), getZ(), 8, 0.1, 0.1, 0.1, 0.05);
            discard();
        }
    }
}
