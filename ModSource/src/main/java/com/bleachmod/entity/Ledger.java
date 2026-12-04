package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.world.entity.player.Player;

/**
 * A player's record with the Hueco Mundo challenges and traders: the highest Proving Pit tier cleared, the real day each
 * tier last paid its daily reward, the real day the exiles last sold this player a relic, and when the mod soul pill
 * may be used again (epoch ms). Player attachment {@link ExpansionInit#LEDGER}: saved, kept through death, not synced.
 */
public record Ledger(int pitCleared, List<Long> pitDay, long relicDay, long modSoulReadyMs) {
    public static final int TIERS = 5;
    public static final Ledger EMPTY = new Ledger(0, List.of(-1L, -1L, -1L, -1L, -1L), -1L, 0L);
    public static final MapCodec<Ledger> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.INT.optionalFieldOf("pit_cleared", 0).forGetter(Ledger::pitCleared),
            Codec.LONG.listOf().optionalFieldOf("pit_day", EMPTY.pitDay).forGetter(Ledger::pitDay),
            Codec.LONG.optionalFieldOf("relic_day", -1L).forGetter(Ledger::relicDay),
            Codec.LONG.optionalFieldOf("mod_soul_ready", 0L).forGetter(Ledger::modSoulReadyMs)).apply(i, Ledger::new));

    public static Ledger get(Player player) {
        return player.getData(ExpansionInit.LEDGER);
    }

    public static void set(Player player, Ledger ledger) {
        player.setData(ExpansionInit.LEDGER, ledger);
    }

    /** Real day the tier (1..5) last paid its daily reward, or -1. */
    public long dayOf(int tier) {
        return tier >= 1 && tier <= this.pitDay.size() ? this.pitDay.get(tier - 1) : -1L;
    }

    public Ledger withCleared(int tier) {
        return new Ledger(Math.max(this.pitCleared, tier), this.pitDay, this.relicDay, this.modSoulReadyMs);
    }

    public Ledger withPitDay(int tier, long day) {
        List<Long> days = new ArrayList<>(this.pitDay);
        while (days.size() < TIERS) days.add(-1L);
        days.set(tier - 1, day);
        return new Ledger(this.pitCleared, List.copyOf(days), this.relicDay, this.modSoulReadyMs);
    }

    public Ledger withRelicDay(long day) {
        return new Ledger(this.pitCleared, this.pitDay, day, this.modSoulReadyMs);
    }

    public Ledger withModSoulReady(long ms) {
        return new Ledger(this.pitCleared, this.pitDay, this.relicDay, ms);
    }
}
