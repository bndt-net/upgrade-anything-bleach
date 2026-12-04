package com.bleachmod.combat;

import org.jspecify.annotations.Nullable;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

/**
 * Every sword technique: quest/lang id, Reiatsu cost, cooldown (ticks) and what it does (in {@link Techniques}).
 * The quest trigger is {@code ABILITY <id>}; the name is lang key {@code technique.bleachmod.<id>}.
 * Numbers live in {@link CombatStats}.
 */
public enum Technique {
    GETSUGA("getsuga", CombatStats.COST_GETSUGA, CombatStats.COOLDOWN_GETSUGA, Techniques::getsuga),
    GETSUGA_BLACK("getsuga_black", CombatStats.COST_GETSUGA_BLACK, CombatStats.COOLDOWN_GETSUGA_BLACK, Techniques::getsugaBlack),
    ICE_DRAGON("ice_dragon", CombatStats.COST_ICE_DRAGON, CombatStats.COOLDOWN_ICE_DRAGON, Techniques::iceDragon),
    RYUSENKA("ryusenka", CombatStats.COST_RYUSENKA, CombatStats.COOLDOWN_RYUSENKA, Techniques::ryusenka),
    TSUKISHIRO("tsukishiro", CombatStats.COST_TSUKISHIRO, CombatStats.COOLDOWN_TSUKISHIRO, Techniques::tsukishiro),
    HAKUREN("hakuren", CombatStats.COST_HAKUREN, CombatStats.COOLDOWN_HAKUREN, Techniques::hakuren),
    HAKKA_NO_TOGAME("hakka_no_togame", CombatStats.COST_HAKKA, CombatStats.COOLDOWN_HAKKA, Techniques::hakkaNoTogame),
    SCATTER("scatter", CombatStats.COST_SCATTER, CombatStats.COOLDOWN_SCATTER, Techniques::scatter),
    KAGEYOSHI("kageyoshi", CombatStats.COST_KAGEYOSHI, CombatStats.COOLDOWN_KAGEYOSHI, Techniques::kageyoshi),
    SENKEI("senkei", CombatStats.COST_SENKEI, CombatStats.COOLDOWN_SENKEI, Techniques::senkei),
    HOWL("howl", CombatStats.COST_HOWL, CombatStats.COOLDOWN_HOWL, Techniques::howl),
    HIKOTSU_TAIHO("hikotsu_taiho", CombatStats.COST_HIKOTSU, CombatStats.COOLDOWN_HIKOTSU, Techniques::hikotsuTaiho),
    FLAME_WAVE("flame_wave", CombatStats.COST_FLAME_WAVE, CombatStats.COOLDOWN_FLAME_WAVE, Techniques::flameWave),
    KYOKUJITSUJIN("kyokujitsujin", CombatStats.COST_KYOKUJITSUJIN, CombatStats.COOLDOWN_KYOKUJITSUJIN, Techniques::kyokujitsujin),
    SHOOT_TO_KILL("shoot_to_kill", CombatStats.COST_SHOOT_TO_KILL, CombatStats.COOLDOWN_SHOOT_TO_KILL, Techniques::shootToKill),
    KAMISHINI_NO_YARI("kamishini_no_yari", CombatStats.COST_KAMISHINI, CombatStats.COOLDOWN_KAMISHINI, Techniques::kamishiniNoYari),
    BUTO("buto", CombatStats.COST_BUTO, CombatStats.COOLDOWN_BUTO, Techniques::buto),
    NAKE("nake", CombatStats.COST_NAKE, CombatStats.COOLDOWN_NAKE, Techniques::nake),
    CHIKASUMI_NO_TATE("chikasumi_no_tate", CombatStats.COST_CHIKASUMI, CombatStats.COOLDOWN_CHIKASUMI, Techniques::chikasumiNoTate),
    RESTRUCTURE("restructure", CombatStats.COST_RESTRUCTURE, CombatStats.COOLDOWN_RESTRUCTURE, Techniques::restructure),
    /** Benihime Aratame's Nake: same technique id, bigger numbers. */
    NAKE_BANKAI("nake", CombatStats.COST_NAKE, CombatStats.COOLDOWN_NAKE, Techniques::nakeBankai),
    FLASH_STING("flash_sting", CombatStats.COST_FLASH_STING, CombatStats.COOLDOWN_FLASH_STING, Techniques::flashSting, Techniques::hasStingTarget),
    JAKUHO_RAIKOBEN("jakuho_raikoben", CombatStats.COST_RAIKOBEN, CombatStats.COOLDOWN_RAIKOBEN, Techniques::jakuhoRaikoben),
    // ---- appended 2026-12-04: a second technique (Sneak + V) for every form that had one only. Effects in Arts.
    RUSHING_CUT("rushing_cut", CombatStats.COST_RUSHING_CUT, CombatStats.COOLDOWN_RUSHING_CUT, Arts::rushingCut),
    GETSUGA_JUJISHO("getsuga_jujisho", CombatStats.COST_JUJISHO, CombatStats.COOLDOWN_JUJISHO, Arts::getsugaJujisho),
    GUNCHO_TSURARA("guncho_tsurara", CombatStats.COST_TSURARA, CombatStats.COOLDOWN_TSURARA, Arts::gunchoTsurara),
    SENNEN_HYORO("sennen_hyoro", CombatStats.COST_SENNEN_HYORO, CombatStats.COOLDOWN_SENNEN_HYORO, Arts::sennenHyoro),
    SHIRAFUNE("shirafune", CombatStats.COST_SHIRAFUNE, CombatStats.COOLDOWN_SHIRAFUNE, Arts::shirafune),
    GOKEI("gokei", CombatStats.COST_GOKEI, CombatStats.COOLDOWN_GOKEI, Arts::gokei),
    WHIP_SWEEP("whip_sweep", CombatStats.COST_WHIP_SWEEP, CombatStats.COOLDOWN_WHIP_SWEEP, Arts::whipSweep),
    HIGA_ZEKKO("higa_zekko", CombatStats.COST_HIGA_ZEKKO, CombatStats.COOLDOWN_HIGA_ZEKKO, Arts::higaZekko),
    JOKAKU_ENJO("jokaku_enjo", CombatStats.COST_JOKAKU_ENJO, CombatStats.COOLDOWN_JOKAKU_ENJO, Arts::jokakuEnjo),
    TENCHI_KAIJIN("tenchi_kaijin", CombatStats.COST_TENCHI_KAIJIN, CombatStats.COOLDOWN_TENCHI_KAIJIN, Arts::tenchiKaijin),
    EXTENDING_SWEEP("extending_sweep", CombatStats.COST_EXTENDING_SWEEP, CombatStats.COOLDOWN_EXTENDING_SWEEP, Arts::extendingSweep),
    NIGEKI_KESSATSU("nigeki_kessatsu", CombatStats.COST_NIGEKI, CombatStats.COOLDOWN_NIGEKI, Arts::nigekiKessatsu, Arts::hasNigekiTarget),
    SHUNKO_STRIKE("shunko_strike", CombatStats.COST_SHUNKO_STRIKE, CombatStats.COOLDOWN_SHUNKO_STRIKE, Arts::shunkoStrike);

    /** The effect of a technique, run on the server after the cost is paid. */
    @FunctionalInterface
    interface Act {
        void run(ServerPlayer player, ServerLevel level);
    }

    /** Whether the technique can fire right now; checked before the cost is paid. */
    @FunctionalInterface
    interface Check {
        boolean ok(ServerPlayer player, ServerLevel level);
    }

    private final String id;
    private final float cost;
    private final int cooldown;
    final Act act;
    final @Nullable Check check;

    Technique(String id, float cost, int cooldown, Act act) {
        this(id, cost, cooldown, act, null);
    }

    Technique(String id, float cost, int cooldown, Act act, @Nullable Check check) {
        this.id = id;
        this.cost = cost;
        this.cooldown = cooldown;
        this.act = act;
        this.check = check;
    }

    public String id() {
        return id;
    }

    public float cost() {
        return cost;
    }

    public int cooldown() {
        return cooldown;
    }

    public String nameKey() {
        return "technique.bleachmod." + id;
    }
}
