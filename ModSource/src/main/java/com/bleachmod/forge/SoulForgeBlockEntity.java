package com.bleachmod.forge;

import com.bleachmod.forge.ForgeComponents.Workpiece;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * The hearth's fire and the piece in it. A piece glows after {@link ForgeStats#HEAT_TICKS} in a fuelled forge (one heat
 * of fuel is burnt then). Bellows raise the fire to white heat for a while ({@link #whiteUntil}).
 */
public class SoulForgeBlockEntity extends StationBlockEntity {
    private long heatStart;
    private boolean heated;
    private long whiteUntil;
    /** Heats in the hearth that came from Menos Ember (at most the fuel level). Asauchi billets heat only while this is above 0. */
    private int emberHeats;

    public SoulForgeBlockEntity(BlockPos pos, BlockState state) {
        super(ForgeBlocks.SOUL_FORGE_ENTITY.get(), pos, state);
    }

    public boolean heated() {
        return this.heated;
    }

    public boolean whiteHot(long now) {
        return now < this.whiteUntil;
    }

    public boolean emberFed() {
        return this.emberHeats > 0;
    }

    /** Menos Ember fed: the whole hearth ({@code fuel} heats) is now an ember fire, white hot at once. */
    public void feedEmber(int fuel, long now) {
        this.emberHeats = fuel;
        this.whiteUntil = Math.max(this.whiteUntil, now + ForgeStats.EMBER_WHITE_HEAT_TICKS);
        sync();
    }

    public void setWhiteUntil(long until) {
        this.whiteUntil = until;
        sync();
    }

    public void insert(ItemStack stack, long now) {
        this.piece = stack;
        this.heatStart = now;
        this.heated = false;
        sync();
    }

    /** Takes the piece out. A heated piece comes out glowing (struck pieces become quenchable again). */
    public ItemStack take(long now) {
        ItemStack out = this.piece;
        this.piece = ItemStack.EMPTY;
        if (this.heated && out.getItem() instanceof WorkpieceItem item) {
            Workpiece w = WorkpieceItem.state(out);
            boolean struck = w.strikes() >= item.kind().strikes();
            out.set(ForgeComponents.WORKPIECE.get(), w.heated(struck ? Workpiece.STRUCK : Workpiece.HOT,
                    now + (struck ? item.kind().quenchTicks() : ForgeStats.COOL_TICKS), whiteHot(now)));
        }
        this.heated = false;
        sync();
        return out;
    }

    @Override
    public boolean pieceGlowing() {
        return this.heated || (this.level != null && this.level.getGameTime() - this.heatStart > ForgeStats.HEAT_TICKS / 2);
    }

    @Override
    public float pieceHeight() {
        return 0.45f;
    }

    static void serverTick(Level level, BlockPos pos, BlockState state, SoulForgeBlockEntity forge) {
        if (forge.piece.isEmpty() || forge.heated || level.getGameTime() - forge.heatStart < ForgeStats.HEAT_TICKS) {
            return;
        }
        int fuel = state.getValue(SoulForgeBlock.FUEL);
        if (fuel <= 0) {
            return;
        }
        // An Asauchi billet heats only in an ember fire (Expansion.md 21.1).
        if (forge.piece.getItem() instanceof WorkpieceItem item && item.kind() == WorkpieceItem.Kind.ASAUCHI && forge.emberHeats <= 0) {
            return;
        }
        forge.heated = true;
        // Ember heats burn first, so a fragment-topped hearth does not stay an ember fire forever.
        forge.emberHeats = Math.max(0, Math.min(fuel - 1, forge.emberHeats - 1));
        level.setBlock(pos, SoulForgeBlock.withFuel(state, fuel - 1), Block.UPDATE_ALL);
        level.playSound(null, pos, SoundEvents.BLAZE_SHOOT, SoundSource.BLOCKS, 0.5f, 1.4f);
        if (level instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.LAVA, pos.getX() + 0.5, pos.getY() + 0.6, pos.getZ() + 0.5, 4, 0.15, 0.05, 0.15, 0.0);
        }
        forge.sync();
    }

    static void clientTick(Level level, BlockPos pos, BlockState state, SoulForgeBlockEntity forge) {
        if (!state.getValue(SoulForgeBlock.LIT)) {
            return;
        }
        RandomSource random = level.getRandom();
        if (random.nextInt(3) == 0) {
            level.addParticle(ParticleTypes.SOUL_FIRE_FLAME, pos.getX() + 0.3 + random.nextDouble() * 0.4, pos.getY() + 0.5,
                    pos.getZ() + 0.3 + random.nextDouble() * 0.4, 0, 0.02, 0);
        }
        if (forge.whiteHot(level.getGameTime()) && random.nextInt(2) == 0) {
            level.addParticle(ParticleTypes.END_ROD, pos.getX() + 0.3 + random.nextDouble() * 0.4, pos.getY() + 0.6,
                    pos.getZ() + 0.3 + random.nextDouble() * 0.4, 0, 0.04, 0);
        }
        if (forge.heated && random.nextInt(4) == 0) {
            level.addParticle(ParticleTypes.SMALL_FLAME, pos.getX() + 0.5, pos.getY() + 0.55, pos.getZ() + 0.5, 0, 0.01, 0);
        }
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        output.putLong("heat_start", this.heatStart);
        output.putBoolean("heated", this.heated);
        output.putLong("white_until", this.whiteUntil);
        output.putInt("ember_heats", this.emberHeats);
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        this.heatStart = input.getLongOr("heat_start", 0L);
        this.heated = input.getBooleanOr("heated", false);
        this.whiteUntil = input.getLongOr("white_until", 0L);
        this.emberHeats = input.getIntOr("ember_heats", 0);
    }
}
