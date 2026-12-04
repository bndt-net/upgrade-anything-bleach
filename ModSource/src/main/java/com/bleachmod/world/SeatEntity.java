package com.bleachmod.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/**
 * An invisible seat on a {@link ZabutonBlock}. Spawned when a player sits; removes itself as soon as it has no rider or
 * the cushion under it is gone. Never written to the chunk ({@link #shouldBeSaved}); vanilla stores it only inside the
 * sitting player's data (as with a boat), and after a reload it removes itself again if the cushion is gone.
 */
public class SeatEntity extends Entity {
    /** Height of the cushion top above the block's base (the zabuton is 3 pixels thick). */
    static final double SEAT_HEIGHT = 3.0 / 16.0;

    public SeatEntity(EntityType<? extends SeatEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
    }

    /** Sits the player on the cushion at {@code pos}, unless someone already sits there. */
    static boolean sit(ServerLevel level, BlockPos pos, Player player) {
        if (player.isPassenger() || !level.getEntitiesOfClass(SeatEntity.class, new net.minecraft.world.phys.AABB(pos)).isEmpty()) {
            return false;
        }
        SeatEntity seat = new SeatEntity(BuildingBlocks.SEAT.get(), level);
        seat.setPos(pos.getX() + 0.5, pos.getY() + SEAT_HEIGHT, pos.getZ() + 0.5);
        seat.setYRot(player.getYRot());
        if (!level.addFreshEntity(seat)) {
            return false;
        }
        if (!player.startRiding(seat)) {
            seat.discard();
            return false;
        }
        return true;
    }

    @Override
    public void tick() {
        super.tick();
        if (!this.level().isClientSide()
                && (!this.isVehicle() || !this.level().getBlockState(this.blockPosition()).is(BuildingBlocks.ZABUTON.get()))) {
            this.ejectPassengers();
            this.discard();
        }
    }

    @Override
    public Vec3 getDismountLocationForPassenger(net.minecraft.world.entity.LivingEntity passenger) {
        return Vec3.atBottomCenterOf(this.blockPosition().above());
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
        return false;
    }

    @Override
    protected void defineSynchedData(net.minecraft.network.syncher.SynchedEntityData.Builder entityData) {
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
    }
}
