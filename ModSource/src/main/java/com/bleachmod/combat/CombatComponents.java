package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;

import net.minecraft.core.GlobalPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Data stored on sword stacks. Kept when a sword changes form, because form swaps copy the component patch. */
public final class CombatComponents {
    static final DeferredRegister.DataComponents REGISTER =
            DeferredRegister.createDataComponents(Registries.DATA_COMPONENT_TYPE, BleachMod.MODID);

    /** Asauchi growth, 0..{@link CombatStats#imprintMax()}. */
    public static final Supplier<DataComponentType<Integer>> IMPRINT = REGISTER.registerComponentType("imprint",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));
    /** The player the sword is bound to. */
    public static final Supplier<DataComponentType<UUID>> OWNER = REGISTER.registerComponentType("owner",
            b -> b.persistent(UUIDUtil.CODEC).networkSynchronized(UUIDUtil.STREAM_CODEC));
    /** Seconds of Jinzen meditated with this sealed sword. */
    public static final Supplier<DataComponentType<Integer>> JINZEN_SECONDS = REGISTER.registerComponentType("jinzen_seconds",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));

    /**
     * Spirit id ({@link ZanpakutoSpirit#id()}). On a sword: its spirit, carried through every form swap (a sealed
     * sword without it is Zangetsu). On an Asauchi: the fixed outcome from a Name Slip. On a Name Slip: its name.
     */
    public static final Supplier<DataComponentType<String>> SPIRIT = REGISTER.registerComponentType("spirit",
            b -> b.persistent(Codec.STRING).networkSynchronized(ByteBufCodecs.STRING_UTF8));
    /** Soul Affinity tallies on an Asauchi: spirit id to tally. */
    public static final Supplier<DataComponentType<Map<String, Integer>>> AFFINITY = REGISTER.registerComponentType("affinity",
            b -> b.persistent(Codec.unboundedMap(Codec.STRING, Codec.INT))
                    .networkSynchronized(ByteBufCodecs.<ByteBuf, String, Integer, Map<String, Integer>>map(HashMap::new,
                            ByteBufCodecs.STRING_UTF8, ByteBufCodecs.VAR_INT)));

    /** Old single-item Ginto's spell. Unused since the four spell tubes became items (section 14); kept so old stacks load. */
    public static final Supplier<DataComponentType<Integer>> GINTO_SPELL = REGISTER.registerComponentType("ginto_spell",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));
    /** Captain's Haori: bears the First Division mark (Captain-Commander). Set by the Systems lane on promotion. */
    public static final Supplier<DataComponentType<Boolean>> FIRST_DIVISION = REGISTER.registerComponentType("first_division",
            b -> b.persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL));

    /** Reiraku Compass: the structure id it seeks (one of {@code #bleachmod:sites}). Changed by sneak + use. */
    public static final Supplier<DataComponentType<String>> COMPASS_TARGET = REGISTER.registerComponentType("compass_target",
            b -> b.persistent(Codec.STRING).networkSynchronized(ByteBufCodecs.STRING_UTF8));
    /** Reiraku Compass upgraded with a Hooleer eye (crafting_transmute recipe): double search radius. */
    public static final Supplier<DataComponentType<Boolean>> COMPASS_UPGRADED = REGISTER.registerComponentType("compass_upgraded",
            b -> b.persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL));
    /** Recall Talisman: where it returns its user. Set by sneak + use. */
    public static final Supplier<DataComponentType<GlobalPos>> RECALL_POINT = REGISTER.registerComponentType("recall_point",
            b -> b.persistent(GlobalPos.CODEC).networkSynchronized(GlobalPos.STREAM_CODEC));

    /** Bond of an ordinary sword (Design/Expansion.md 12.3): kills and hits; at a break it may become an Asauchi. */
    public static final Supplier<DataComponentType<Integer>> BOND = REGISTER.registerComponentType("bond",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));
    /** Hits toward the next point of Bond (0..19). */
    public static final Supplier<DataComponentType<Integer>> BOND_HITS = REGISTER.registerComponentType("bond_hits",
            b -> b.persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT));

    private CombatComponents() {
    }
}
