package com.bleachmod.entity;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.entity.player.Player;

/**
 * A player's bestiary (Design/Expansion.md section 13): the Hollow kinds (by {@link HollowKind#id}) they have met in an
 * encounter and the kinds they have killed. Player attachment {@link EntityInit#BESTIARY}: saved, kept through death,
 * synced to its own player only (the handbook shows a Hollow's page once met; the server still decides). Immutable; change it with {@link #markMet} / {@link #markKilled}.
 */
public record Bestiary(Set<String> met, Set<String> killed) {
    public static final Bestiary EMPTY = new Bestiary(Set.of(), Set.of());
    private static final Codec<Set<String>> SET = Codec.STRING.listOf().xmap(Set::copyOf, List::copyOf);
    public static final MapCodec<Bestiary> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            SET.optionalFieldOf("met", Set.of()).forGetter(Bestiary::met),
            SET.optionalFieldOf("killed", Set.of()).forGetter(Bestiary::killed)).apply(i, Bestiary::new));

    private static final StreamCodec<ByteBuf, Set<String>> SET_STREAM =
            ByteBufCodecs.STRING_UTF8.apply(ByteBufCodecs.list()).map(Set::copyOf, List::copyOf);
    public static final StreamCodec<ByteBuf, Bestiary> STREAM_CODEC =
            StreamCodec.composite(SET_STREAM, Bestiary::met, SET_STREAM, Bestiary::killed, Bestiary::new);

    /** Handbook hook: a Hollow kind's page shows once met or killed; any other being (not tracked here) always shows. */
    public static boolean visibleInHandbook(Player player, String id) {
        for (HollowKind kind : HollowKind.values()) {
            if (kind.isHollow() && kind.id.equals(id)) {
                Bestiary b = get(player);
                return b.met.contains(id) || b.killed.contains(id);
            }
        }
        return true;
    }

    public boolean hasMet(HollowKind kind) {
        return this.met.contains(kind.id);
    }

    public boolean hasKilled(HollowKind kind) {
        return this.killed.contains(kind.id);
    }

    public static Bestiary get(Player player) {
        return player.getData(EntityInit.BESTIARY);
    }

    public static void markMet(Player player, HollowKind kind) {
        Bestiary b = get(player);
        if (b.hasMet(kind)) return;
        Set<String> met = new HashSet<>(b.met);
        met.add(kind.id);
        player.setData(EntityInit.BESTIARY, new Bestiary(Set.copyOf(met), b.killed));
    }

    /** Marks the kind killed (and met). */
    public static void markKilled(Player player, HollowKind kind) {
        Bestiary b = get(player);
        if (b.hasKilled(kind) && b.hasMet(kind)) return;
        Set<String> met = new HashSet<>(b.met);
        Set<String> killed = new HashSet<>(b.killed);
        met.add(kind.id);
        killed.add(kind.id);
        player.setData(EntityInit.BESTIARY, new Bestiary(Set.copyOf(met), Set.copyOf(killed)));
    }
}
