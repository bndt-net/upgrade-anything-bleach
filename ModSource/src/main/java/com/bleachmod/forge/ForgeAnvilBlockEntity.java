package com.bleachmod.forge;

import com.bleachmod.forge.ForgeComponents.Workpiece;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * The anvil's piece and its strike rhythm. While a glowing piece lies here a ring pulses: tight every
 * {@link ForgeStats#PULSE_PERIOD} ticks counted from {@link #pulseOrigin} (synced, so the client draws the ring). The
 * server judges each strike by how many ticks it is from the nearest tight ring.
 */
public class ForgeAnvilBlockEntity extends StationBlockEntity {
    private static final float RING_MIN = 0.08f;
    private static final float RING_MAX = 0.6f;
    private static final int RING_POINTS = 14;
    private static final int COLOR_PERFECT = 0xFFF4C0;
    private static final int COLOR_GOOD = 0xFF9A2E;
    private static final int COLOR_WAIT = 0x8A3A1A;

    /** Game time the current rhythm started, or -1 when there is none. */
    private long pulseOrigin = -1;
    private long lastAttempt = -100;
    private long lastPulse = Long.MIN_VALUE;

    public ForgeAnvilBlockEntity(BlockPos pos, BlockState state) {
        super(ForgeBlocks.FORGE_ANVIL_ENTITY.get(), pos, state);
    }

    public void place(ItemStack stack, long now) {
        this.piece = stack;
        this.pulseOrigin = now;
        this.lastPulse = Long.MIN_VALUE;
        sync();
    }

    public ItemStack take() {
        ItemStack out = this.piece;
        this.piece = ItemStack.EMPTY;
        this.pulseOrigin = -1;
        sync();
        return out;
    }

    public boolean glowing(long now) {
        return !this.piece.isEmpty() && WorkpieceItem.state(this.piece).glowing(now);
    }

    @Override
    public boolean pieceGlowing() {
        return this.level != null && glowing(this.level.getGameTime());
    }

    @Override
    public float pieceHeight() {
        return 0.72f;
    }

    /** A hammer strike from {@code player} (server). */
    public void strike(ServerPlayer player, ServerLevel level) {
        long now = level.getGameTime();
        if (this.piece.isEmpty() || !(this.piece.getItem() instanceof WorkpieceItem item) || now - this.lastAttempt < ForgeStats.STRIKE_DEBOUNCE) {
            return;
        }
        this.lastAttempt = now;
        Workpiece w = WorkpieceItem.state(this.piece);
        if (w.strikes() >= item.kind().strikes() || this.pulseOrigin < 0) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.quench_now"));
            return;
        }
        if (!w.glowing(now)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.too_cold"));
            return;
        }
        if (item.kind() == WorkpieceItem.Kind.ASAUCHI && !Forging.mayForgeAsauchi(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.steel_refuses").withStyle(ChatFormatting.GRAY));
            return;
        }
        long pulse = Forging.pulseIndex(this.pulseOrigin, now);
        if (pulse == this.lastPulse) {
            return;
        }
        this.lastPulse = pulse;
        int result = Forging.judge(Forging.pulseOffset(this.pulseOrigin, now));
        w = w.withStrike(result);
        int needed = item.kind().strikes();
        if (w.strikes() >= needed) {
            w = w.heated(Workpiece.STRUCK, now + item.kind().quenchTicks(), w.white());
            this.pulseOrigin = -1;
        }
        this.piece.set(ForgeComponents.WORKPIECE.get(), w);
        player.getMainHandItem().hurtAndBreak(result == Forging.MISS ? ForgeStats.HAMMER_WEAR_MISS : ForgeStats.HAMMER_WEAR, player,
                InteractionHand.MAIN_HAND);

        BlockPos pos = getBlockPos();
        double x = pos.getX() + 0.5;
        double y = pos.getY() + pieceHeight() + 0.05;
        double z = pos.getZ() + 0.5;
        String key = result == Forging.PERFECT ? "perfect" : result == Forging.GOOD ? "good" : "miss";
        BlockState below = level.getBlockState(pos.below());
        if (below.is(ForgeBlocks.FORGE_HEART.get()) && below.getValue(ForgeHeartBlock.KINDLED)
                && level.getBlockEntity(pos.below()) instanceof ForgeHeartBlockEntity heart) {
            heart.strikeAnimation(); // the Great Forge's drop hammer falls with the blow
        }
        ChatFormatting colour = result == Forging.PERFECT ? ChatFormatting.GOLD : result == Forging.GOOD ? ChatFormatting.YELLOW : ChatFormatting.RED;
        player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.strike." + key, w.strikes(), needed).withStyle(colour));
        level.playSound(null, pos, SoundEvents.ANVIL_USE, SoundSource.BLOCKS, result == Forging.MISS ? 0.4f : 0.8f,
                result == Forging.PERFECT ? 1.6f : result == Forging.GOOD ? 1.3f : 0.7f);
        level.sendParticles(result == Forging.MISS ? ParticleTypes.SMOKE : ParticleTypes.ELECTRIC_SPARK, x, y, z,
                result == Forging.PERFECT ? 16 : 8, 0.15, 0.05, 0.15, 0.15);
        if (w.stage() == Workpiece.STRUCK) {
            player.sendSystemMessage(Component.translatable("message.bleachmod.forge.struck_done", w.perfect(), w.good(),
                    needed - w.hits()).withStyle(ChatFormatting.GOLD));
        }
        sync();
    }

    static void serverTick(Level level, BlockPos pos, BlockState state, ForgeAnvilBlockEntity anvil) {
        if (anvil.piece.isEmpty() || !(level instanceof ServerLevel server)) {
            return;
        }
        long now = level.getGameTime();
        Workpiece w = WorkpieceItem.state(anvil.piece);
        if (w.stage() != Workpiece.COLD && now >= w.until()) {
            anvil.piece.set(ForgeComponents.WORKPIECE.get(), w.cooled());
            anvil.pulseOrigin = -1;
            server.sendParticles(ParticleTypes.SMOKE, pos.getX() + 0.5, pos.getY() + 0.8, pos.getZ() + 0.5, 6, 0.1, 0.05, 0.1, 0.01);
            level.playSound(null, pos, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.4f, 1.4f);
            anvil.sync();
            return;
        }
        // The ring is tight: a spark and a soft ring of the anvil, so the beat can be heard as well as seen.
        if (anvil.pulseOrigin >= 0 && now - anvil.pulseOrigin >= ForgeStats.PULSE_LEAD && Forging.pulseOffset(anvil.pulseOrigin, now) == 0) {
            server.sendParticles(ParticleTypes.ELECTRIC_SPARK, pos.getX() + 0.5, pos.getY() + anvil.pieceHeight() + 0.1, pos.getZ() + 0.5,
                    3, 0.05, 0.02, 0.05, 0.02);
            level.playSound(null, pos, SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.BLOCKS, 0.25f, 1.8f);
        }
    }

    /** The contracting ring, drawn from the synced rhythm. Its colour shows the strike window. */
    static void clientTick(Level level, BlockPos pos, BlockState state, ForgeAnvilBlockEntity anvil) {
        long now = level.getGameTime();
        if (anvil.pulseOrigin < 0 || !anvil.glowing(now)) {
            return;
        }
        int offset = Forging.pulseOffset(anvil.pulseOrigin, now);
        float t = Math.min(1f, Math.abs(offset) / (ForgeStats.PULSE_PERIOD / 2f));
        float radius = RING_MIN + (RING_MAX - RING_MIN) * t;
        int result = Forging.judge(offset);
        int color = result == Forging.PERFECT ? COLOR_PERFECT : result == Forging.GOOD ? COLOR_GOOD : COLOR_WAIT;
        DustParticleOptions dust = new DustParticleOptions(color, result == Forging.PERFECT ? 0.9f : 0.6f);
        double cx = pos.getX() + 0.5;
        double cy = pos.getY() + anvil.pieceHeight() + 0.08;
        double cz = pos.getZ() + 0.5;
        for (int i = 0; i < RING_POINTS; i++) {
            double a = (Math.PI * 2 * i) / RING_POINTS;
            level.addParticle(dust, cx + Math.cos(a) * radius, cy, cz + Math.sin(a) * radius, 0, 0, 0);
        }
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        output.putLong("pulse_origin", this.pulseOrigin);
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        this.pulseOrigin = input.getLongOr("pulse_origin", -1L);
    }
}
