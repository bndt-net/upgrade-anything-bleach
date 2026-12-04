package com.bleachmod.forge;

import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.buffer.ByteBuf;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Data components of the forge: the state of a workpiece, the forging on a sword, and the quality of a forged item. */
public final class ForgeComponents {
    static final DeferredRegister.DataComponents REGISTER =
            DeferredRegister.createDataComponents(Registries.DATA_COMPONENT_TYPE, BleachMod.MODID);

    /**
     * A workpiece in progress. The kind and tier come from the item itself ({@link WorkpieceItem}).
     *
     * @param stage   {@link #COLD}, {@link #HOT} (glowing, ready to strike) or {@link #STRUCK} (ready to quench)
     * @param until   game time at which a hot or struck piece cools
     * @param shape   tsuba shape chosen by sneak-use (ForgeStats.TSUBA_*); 0 for other kinds
     * @param strikes strikes made so far (0..5)
     * @param perfect Perfect strikes so far
     * @param good    Good strikes so far
     * @param white   taken from a hearth at white heat (bellows); lost when the piece cools
     * @param sure    the plate forged from it never fails to temper (tier II billet made with a Gillian mask plate)
     */
    public record Workpiece(int stage, long until, int shape, int strikes, int perfect, int good, boolean white, boolean sure) {
        public static final int COLD = 0;
        public static final int HOT = 1;
        public static final int STRUCK = 2;
        public static final Workpiece EMPTY = new Workpiece(COLD, 0L, 0, 0, 0, 0, false, false);

        public static final Codec<Workpiece> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.INT.optionalFieldOf("stage", COLD).forGetter(Workpiece::stage),
                Codec.LONG.optionalFieldOf("until", 0L).forGetter(Workpiece::until),
                Codec.INT.optionalFieldOf("shape", 0).forGetter(Workpiece::shape),
                Codec.INT.optionalFieldOf("strikes", 0).forGetter(Workpiece::strikes),
                Codec.INT.optionalFieldOf("perfect", 0).forGetter(Workpiece::perfect),
                Codec.INT.optionalFieldOf("good", 0).forGetter(Workpiece::good),
                Codec.BOOL.optionalFieldOf("white", false).forGetter(Workpiece::white),
                Codec.BOOL.optionalFieldOf("sure", false).forGetter(Workpiece::sure)).apply(i, Workpiece::new));
        public static final StreamCodec<ByteBuf, Workpiece> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Workpiece::stage,
                ByteBufCodecs.VAR_LONG, Workpiece::until,
                ByteBufCodecs.VAR_INT, Workpiece::shape,
                ByteBufCodecs.VAR_INT, Workpiece::strikes,
                ByteBufCodecs.VAR_INT, Workpiece::perfect,
                ByteBufCodecs.VAR_INT, Workpiece::good,
                ByteBufCodecs.BOOL, Workpiece::white,
                ByteBufCodecs.BOOL, Workpiece::sure,
                Workpiece::new);

        /** Glowing (hot or struck) and not yet cooled at {@code now}. */
        public boolean glowing(long now) {
            return this.stage != COLD && now < this.until;
        }

        /** Same strikes and shape, new stage, expiry and white heat. */
        public Workpiece heated(int newStage, long newUntil, boolean newWhite) {
            return new Workpiece(newStage, newUntil, this.shape, this.strikes, this.perfect, this.good, newWhite, this.sure);
        }

        /** Cooled: no longer glowing or white, strikes kept. */
        public Workpiece cooled() {
            return new Workpiece(COLD, 0L, this.shape, this.strikes, this.perfect, this.good, false, this.sure);
        }

        public Workpiece withShape(int newShape) {
            return new Workpiece(this.stage, this.until, newShape, this.strikes, this.perfect, this.good, this.white, this.sure);
        }

        public Workpiece withStrike(int result) {
            return new Workpiece(this.stage, this.until, this.shape, this.strikes + 1,
                    this.perfect + (result == Forging.PERFECT ? 1 : 0), this.good + (result == Forging.GOOD ? 1 : 0), this.white, this.sure);
        }

        /** Strikes that landed (Perfect or Good). */
        public int hits() {
            return this.perfect + this.good;
        }
    }

    /**
     * The forging carried by a sword: Temper level and its Masterwork bonus, and the three fittings.
     *
     * @param temper        0..5
     * @param bonus         extra melee damage from Masterwork plates
     * @param tsuba         tsuba shape (ForgeStats.TSUBA_*), or -1 for none
     * @param tsubaQuality  quality of the tsuba
     * @param wrap          hilt wrap colour (RGB), or -1 for none
     * @param menuki        quality of the menuki, or -1 for none
     */
    public record Forged(int temper, float bonus, int tsuba, int tsubaQuality, int wrap, int menuki) {
        public static final Forged EMPTY = new Forged(0, 0f, -1, 0, -1, -1);

        public static final Codec<Forged> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.INT.optionalFieldOf("temper", 0).forGetter(Forged::temper),
                Codec.FLOAT.optionalFieldOf("bonus", 0f).forGetter(Forged::bonus),
                Codec.INT.optionalFieldOf("tsuba", -1).forGetter(Forged::tsuba),
                Codec.INT.optionalFieldOf("tsuba_quality", 0).forGetter(Forged::tsubaQuality),
                Codec.INT.optionalFieldOf("wrap", -1).forGetter(Forged::wrap),
                Codec.INT.optionalFieldOf("menuki", -1).forGetter(Forged::menuki)).apply(i, Forged::new));
        public static final StreamCodec<ByteBuf, Forged> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Forged::temper,
                ByteBufCodecs.FLOAT, Forged::bonus,
                ByteBufCodecs.INT, Forged::tsuba,
                ByteBufCodecs.VAR_INT, Forged::tsubaQuality,
                ByteBufCodecs.INT, Forged::wrap,
                ByteBufCodecs.INT, Forged::menuki,
                Forged::new);

        public Forged withTemper(int level, float extra) {
            return new Forged(level, this.bonus + extra, this.tsuba, this.tsubaQuality, this.wrap, this.menuki);
        }

        public Forged withTsuba(int shape, int quality) {
            return new Forged(this.temper, this.bonus, shape, quality, this.wrap, this.menuki);
        }

        public Forged withWrap(int rgb) {
            return new Forged(this.temper, this.bonus, this.tsuba, this.tsubaQuality, rgb, this.menuki);
        }

        public Forged withMenuki(int quality) {
            return new Forged(this.temper, this.bonus, this.tsuba, this.tsubaQuality, this.wrap, quality);
        }
    }

    public static final Supplier<DataComponentType<Workpiece>> WORKPIECE = REGISTER.registerComponentType("forge_workpiece",
            b -> b.persistent(Workpiece.CODEC).networkSynchronized(Workpiece.STREAM_CODEC));
    public static final Supplier<DataComponentType<Forged>> FORGED = REGISTER.registerComponentType("forged",
            b -> b.persistent(Forged.CODEC).networkSynchronized(Forged.STREAM_CODEC));
    /** Quality (ForgeStats.CRUDE..MASTERWORK) of a temper plate, tsuba, menuki or spirit steel tool. */
    public static final Supplier<DataComponentType<Integer>> QUALITY = REGISTER.registerComponentType("forge_quality",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));
    /** On a temper plate: it never fails to temper (forged from a "sure" billet, see {@link Workpiece#sure}). */
    public static final Supplier<DataComponentType<Boolean>> FLAWLESS = REGISTER.registerComponentType("forge_flawless",
            b -> b.persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL));
    /** Shape (ForgeStats.TSUBA_*) of a finished tsuba. */
    public static final Supplier<DataComponentType<Integer>> TSUBA_SHAPE = REGISTER.registerComponentType("tsuba_shape",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));

    /** On a forged Asauchi: the Imprint it was forged with (record for the Combat lane; the Imprint itself is also set). */
    public static final Supplier<DataComponentType<Integer>> IMPRINT_BONUS = REGISTER.registerComponentType("forge_imprint_bonus",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));

    static void init() {
    }

    private ForgeComponents() {
    }
}
