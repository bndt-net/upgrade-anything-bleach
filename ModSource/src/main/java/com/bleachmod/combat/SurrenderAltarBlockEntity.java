package com.bleachmod.combat;

import java.util.List;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.geckolib.animatable.GeoBlockEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Containers;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/**
 * The Altar of Surrender: the sword laid on it, the shrine check and the ritual.
 * <p>
 * Every {@link CombatStats#SHRINE_CHECK_TICKS} the shrine around it is checked and {@code consecrated} kept in step.
 * While a sword lies on a consecrated altar and its owner kneels (sneaks) on the mat in front, the ritual runs; after
 * {@link CombatStats#SURRENDER_TICKS} the sword becomes a blank Asauchi bound to the owner, lying on the altar
 * ({@link Surrender#sever}). Standing up, stepping off the mat or a broken shrine ends it.
 * <p>
 * It is also the shrine's animated model (geckolib/models/block/surrender_shrine, drawn by
 * {@code combat.client.SurrenderAltarRenderer} while consecrated): "idle" always runs, "assemble" plays when the shrine
 * is completed, "ritual" while the owner kneels (the chain of the bond is drawn only then) and "sever" at the end.
 */
public class SurrenderAltarBlockEntity extends BlockEntity implements GeoBlockEntity {
    private static final int SECOND = 20;
    private static final int COLOR_MISSING = 0x55D8FF;
    private static final int COLOR_WRONG = 0xFF3030;
    private static final double[] CORNERS = {0.02, 0.98};
    /** Height of the sword on the rest, in blocks above the altar's base. */
    public static final double SWORD_HEIGHT = 12.0 / 16.0;

    public static final String BUILD = "build";
    public static final String ASSEMBLE = "assemble";
    public static final String RITUAL = "ritual";
    public static final String SEVER = "sever";
    private static final RawAnimation IDLE_ANIM = RawAnimation.begin().thenLoop("idle");
    private static final RawAnimation ASSEMBLE_ANIM = RawAnimation.begin().thenPlay(ASSEMBLE);
    private static final RawAnimation RITUAL_ANIM = RawAnimation.begin().thenPlay(RITUAL);
    private static final RawAnimation SEVER_ANIM = RawAnimation.begin().thenPlay(SEVER);

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private ItemStack sword = ItemStack.EMPTY;
    /** Game time the ritual began, or -1 when none runs. Synced: the client draws the chain while it runs. */
    private long ritualSince = -1;
    /** The blade on the altar is what a finished ritual left (so kneeling again does nothing). */
    private boolean spent;
    private @Nullable UUID ghostFor;
    private long ghostUntil;
    private List<SurrenderShrine.Fault> ghost = List.of();

    public SurrenderAltarBlockEntity(BlockPos pos, BlockState state) {
        super(CombatBlocks.SURRENDER_ALTAR_ENTITY.get(), pos, state);
    }

    public ItemStack sword() {
        return this.sword;
    }

    /** Client: whether the ritual runs (the chain is drawn). */
    public boolean ritualRunning() {
        return this.ritualSince >= 0;
    }

    void lay(ItemStack stack) {
        this.sword = stack;
        this.spent = false;
        this.ritualSince = -1;
        sync();
    }

    ItemStack take() {
        ItemStack out = this.sword;
        this.sword = ItemStack.EMPTY;
        this.spent = false;
        if (this.ritualSince >= 0) {
            endRitual(null);
        }
        sync();
        return out;
    }

    /** The rotation the shrine stands in around this altar, from the way the altar faces. */
    public int rotation() {
        return SurrenderShrine.rotation(getBlockState().getValue(SurrenderAltarBlock.FACING));
    }

    /** Shows {@code player} the shrine's missing or wrong blocks, or that it is complete. */
    void showFaults(ServerPlayer player) {
        List<SurrenderShrine.Fault> faults = SurrenderShrine.faults(player.level(), this.worldPosition, rotation());
        if (faults.isEmpty()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.shrine_complete"));
            return;
        }
        SurrenderShrine.Fault first = faults.get(0);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.shrine_missing", faults.size(),
                first.expected().getName()).withStyle(ChatFormatting.GRAY));
        this.ghostFor = player.getUUID();
        this.ghostUntil = player.level().getGameTime() + CombatStats.SHRINE_GHOST_TICKS;
        this.ghost = faults;
    }

    static void serverTick(Level level, BlockPos pos, BlockState state, SurrenderAltarBlockEntity altar) {
        if (!(level instanceof ServerLevel server)) {
            return;
        }
        long now = level.getGameTime();
        int r = altar.rotation();
        if ((now + pos.asLong()) % CombatStats.SHRINE_CHECK_TICKS == 0) {
            boolean complete = SurrenderShrine.complete(level, pos, r);
            if (complete != state.getValue(SurrenderAltarBlock.CONSECRATED)) {
                state = state.setValue(SurrenderAltarBlock.CONSECRATED, complete);
                level.setBlock(pos, state, Block.UPDATE_ALL);
                if (complete) {
                    Vfx.play(server, Vec3.atCenterOf(pos).add(0, 1, 0), VfxKind.RELEASE_SHIKAI, Vec3.ZERO, 1.2f, 0xFFE8B0);
                    level.playSound(null, pos, SoundEvents.BEACON_ACTIVATE, SoundSource.BLOCKS, 1f, 1.1f);
                    level.playSound(null, pos, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 0.8f, 0.6f);
                    altar.triggerAnim(BUILD, ASSEMBLE);
                    altar.ghostFor = null;
                    altar.ghost = List.of();
                } else {
                    level.playSound(null, pos, SoundEvents.BEACON_DEACTIVATE, SoundSource.BLOCKS, 1f, 1.1f);
                }
            }
        }
        altar.ritualTick(server, pos, state, r, now);
        altar.drawGhost(server, now);
    }

    private void ritualTick(ServerLevel level, BlockPos pos, BlockState state, int r, long now) {
        UUID owner = this.sword.isEmpty() ? null : this.sword.get(CombatComponents.OWNER.get());
        ServerPlayer player = owner == null ? null : level.getServer().getPlayerList().getPlayer(owner);
        BlockPos mat = SurrenderShrine.at(pos, SurrenderShrine.MAT, r);
        boolean kneeling = player != null && player.level() == level && player.isAlive() && !player.isSpectator()
                && player.isShiftKeyDown() && player.blockPosition().equals(mat);
        boolean ready = state.getValue(SurrenderAltarBlock.CONSECRATED) && !this.spent && owner != null;
        if (this.ritualSince < 0) {
            if (ready && kneeling) {
                this.ritualSince = now;
                triggerAnim(RITUAL, RITUAL);
                player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.begin"));
                level.playSound(null, pos, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 0.7f, 0.5f);
                sync();
            }
            return;
        }
        if (!ready || !kneeling) {
            endRitual(player);
            return;
        }
        long used = now - this.ritualSince;
        Vec3 swordAt = Vec3.atBottomCenterOf(pos).add(0, SWORD_HEIGHT, 0);
        if (used % 5 == 0) {
            // the bond, a thread of soul particles from the kneeling chest to the sword
            Vec3 chest = player.position().add(0, player.getBbHeight() * 0.6, 0);
            for (int i = 1; i < 8; i++) {
                Vec3 p = chest.lerp(swordAt, i / 8.0);
                level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, p.x, p.y, p.z, 1, 0.03, 0.03, 0.03, 0.0);
            }
        }
        if (used > 0 && used % SECOND == 0) {
            int left = (int) ((CombatStats.SURRENDER_TICKS - used + SECOND - 1) / SECOND);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.progress", Math.max(0, left)));
            level.sendParticles(ParticleTypes.SOUL, player.getX(), player.getY() + 1, player.getZ(), 6, 0.4, 0.5, 0.4, 0.02);
            level.playSound(null, pos, SoundEvents.SOUL_ESCAPE.value(), SoundSource.BLOCKS, 0.7f, 0.6f + 0.05f * (used / SECOND));
        }
        if (used >= CombatStats.SURRENDER_TICKS) {
            complete(level, pos, player, swordAt);
        }
    }

    private void complete(ServerLevel level, BlockPos pos, ServerPlayer player, Vec3 swordAt) {
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(this.sword);
        int color = spirit != null ? spirit.color() : Vfx.DEFAULT_COLOR;
        ItemStack blank = new ItemStack(CombatItems.ASAUCHI.get());
        blank.set(CombatComponents.OWNER.get(), player.getUUID());
        blank.set(CombatComponents.IMPRINT.get(), 0);
        this.sword = blank;
        this.spent = true;
        this.ritualSince = -1;
        triggerAnim(SEVER, SEVER);
        Surrender.sever(player, color, swordAt, "message.bleachmod.surrender.done_altar");
        level.sendParticles(ParticleTypes.END_ROD, swordAt.x, swordAt.y + 0.3, swordAt.z, 30, 0.4, 0.3, 0.4, 0.08);
        sync();
    }

    /** Ends a running ritual without its outcome. {@code player}: told why, if known. */
    private void endRitual(@Nullable ServerPlayer player) {
        this.ritualSince = -1;
        stopTriggeredAnim(RITUAL, RITUAL);
        if (player != null) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.broken"));
        }
        if (this.level != null) {
            this.level.playSound(null, this.worldPosition, SoundEvents.CHAIN_BREAK, SoundSource.BLOCKS, 0.6f, 0.8f);
        }
        sync();
    }

    private void drawGhost(ServerLevel server, long now) {
        if (this.ghostFor == null || now % CombatStats.SHRINE_GHOST_REDRAW_TICKS != 0) {
            return;
        }
        if (now >= this.ghostUntil || !(server.getPlayerByUUID(this.ghostFor) instanceof ServerPlayer player)) {
            this.ghostFor = null;
            this.ghost = List.of();
            return;
        }
        for (SurrenderShrine.Fault fault : this.ghost) {
            DustParticleOptions dust = new DustParticleOptions(fault.empty() ? COLOR_MISSING : COLOR_WRONG, 1.0f);
            BlockPos p = fault.pos();
            for (double cx : CORNERS) {
                for (double cy : CORNERS) {
                    for (double cz : CORNERS) {
                        server.sendParticles(player, dust, true, true, p.getX() + cx, p.getY() + cy, p.getZ() + cz, 1, 0, 0, 0, 0);
                    }
                }
            }
            server.sendParticles(player, dust, true, true, p.getX() + 0.5, p.getY() + 0.5, p.getZ() + 0.5, 1, 0, 0, 0, 0);
        }
    }

    // ------------------------------------------------------------------ saving and syncing

    private void sync() {
        setChanged();
        if (this.level != null) {
            this.level.sendBlockUpdated(this.worldPosition, getBlockState(), getBlockState(), Block.UPDATE_ALL);
        }
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        if (!this.sword.isEmpty()) {
            output.store("sword", ItemStack.CODEC, this.sword);
        }
        output.putLong("ritual_since", this.ritualSince);
        output.putBoolean("spent", this.spent);
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        this.sword = input.read("sword", ItemStack.CODEC).orElse(ItemStack.EMPTY);
        this.ritualSince = input.getLongOr("ritual_since", -1L);
        this.spent = input.getBooleanOr("spent", false);
    }

    @Override
    public ClientboundBlockEntityDataPacket getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return saveCustomOnly(registries);
    }

    @Override
    public void preRemoveSideEffects(BlockPos pos, BlockState state) {
        if (this.level != null && !this.sword.isEmpty()) {
            Containers.dropItemStack(this.level, pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5, this.sword);
            this.sword = ItemStack.EMPTY;
        }
    }

    // ------------------------------------------------------------------ GeckoLib

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<SurrenderAltarBlockEntity>("idle", 0, test -> test.setAndContinue(IDLE_ANIM)));
        controllers.add(new AnimationController<SurrenderAltarBlockEntity>(BUILD, 0, test -> PlayState.STOP)
                .triggerableAnim(ASSEMBLE, ASSEMBLE_ANIM));
        controllers.add(new AnimationController<SurrenderAltarBlockEntity>(RITUAL, 5, test -> PlayState.STOP)
                .triggerableAnim(RITUAL, RITUAL_ANIM));
        controllers.add(new AnimationController<SurrenderAltarBlockEntity>(SEVER, 0, test -> PlayState.STOP)
                .triggerableAnim(SEVER, SEVER_ANIM));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
