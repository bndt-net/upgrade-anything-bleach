package com.bleachmod.combat;

import java.util.EnumSet;
import java.util.Set;

import org.jspecify.annotations.Nullable;

/**
 * The nine spirits an Asauchi can become (Design/Zanpakuto.md). This table drives the sword items, their stats, the
 * release calls, the specials and the form passives; nothing else in the lane lists the spirits.
 * Lang keys: {@code spirit.bleachmod.<id>}, {@code message.bleachmod.release_call.<id>.shikai|bankai},
 * {@code tooltip.bleachmod.spirit_hint.<id>}.
 */
public enum ZanpakutoSpirit {
    ZANGETSU("zangetsu", "zanpakuto_sealed", "zangetsu", "tensa_zangetsu", 0x9FE6FF,
            Form.of(15f, 1.2f, 0, Technique.GETSUGA, Technique.RUSHING_CUT), // +2 weapon damage 2026-12-05, was 13; +3 weapon damage 2026-12-05, was 10
            Form.of(18f, 2.0f, 0, Technique.GETSUGA_BLACK, Technique.GETSUGA_JUJISHO, Trait.SWIFT, Trait.LONG_SHUNPO)), // +2 weapon damage 2026-12-05, was 16; +3 weapon damage 2026-12-05, was 13
    HYORINMARU("hyorinmaru", "hyorinmaru_sealed", "hyorinmaru", "daiguren_hyorinmaru", 0x7FD8FF,
            Form.of(15f, 1.4f, 0, Technique.ICE_DRAGON, Technique.GUNCHO_TSURARA), // +2 weapon damage 2026-12-05, was 13; +3 weapon damage 2026-12-05, was 10
            Form.of(19f, 1.8f, 0, Technique.RYUSENKA, Technique.SENNEN_HYORO, Trait.ICE_WINGS, Trait.CHILL_ON_HIT)), // +2 weapon damage 2026-12-05, was 17; +3 weapon damage 2026-12-05, was 14
    SODE_NO_SHIRAYUKI("sode_no_shirayuki", "sode_no_shirayuki_sealed", "sode_no_shirayuki", "hakka_no_togame", 0xF2FBFF,
            Form.of(14f, 1.6f, 0, Technique.TSUKISHIRO, Technique.HAKUREN), // +2 weapon damage 2026-12-05, was 12; +3 weapon damage 2026-12-05, was 9
            Form.of(19f, 1.8f, 0, Technique.HAKKA_NO_TOGAME, Technique.SHIRAFUNE)), // +2 weapon damage 2026-12-05, was 17; +3 weapon damage 2026-12-05, was 14
    SENBONZAKURA("senbonzakura", "senbonzakura_sealed", "senbonzakura", "senbonzakura_kageyoshi", 0xFFA6C9,
            Form.of(13f, 1.6f, 0, Technique.SCATTER, Technique.GOKEI), // +2 weapon damage 2026-12-05, was 11; +3 weapon damage 2026-12-05, was 8
            Form.of(17f, 1.8f, 0, Technique.KAGEYOSHI, Technique.SENKEI)), // +2 weapon damage 2026-12-05, was 15; +3 weapon damage 2026-12-05, was 12
    ZABIMARU("zabimaru", "zabimaru_sealed", "zabimaru", "hihio_zabimaru", 0xC8463A,
            Form.of(18f, 1.1f, CombatStats.ZABIMARU_SHIKAI_REACH, Technique.HOWL, Technique.WHIP_SWEEP), // +2 weapon damage 2026-12-05, was 16; +3 weapon damage 2026-12-05, was 13
            Form.of(23f, 1.4f, CombatStats.ZABIMARU_BANKAI_REACH, Technique.HIKOTSU_TAIHO, Technique.HIGA_ZEKKO)), // +2 weapon damage 2026-12-05, was 21; +3 weapon damage 2026-12-05, was 18
    RYUJIN_JAKKA("ryujin_jakka", "ryujin_jakka_sealed", "ryujin_jakka", "zanka_no_tachi", 0xFF7A1A,
            Form.of(16f, 1.2f, 0, Technique.FLAME_WAVE, Technique.JOKAKU_ENJO, Trait.BURN_ON_HIT), // +2 weapon damage 2026-12-05, was 14; +3 weapon damage 2026-12-05, was 11
            Form.of(20f, 1.8f, 0, Technique.KYOKUJITSUJIN, Technique.TENCHI_KAIJIN, Trait.ZANJITSU_GOKUI, Trait.EXTRA_DRAIN)), // +2 weapon damage 2026-12-05, was 18; +3 weapon damage 2026-12-05, was 15
    SHINSO("shinso", "shinso_sealed", "shinso", "kamishini_no_yari", 0xE8E8F0,
            Form.of(13f, 1.8f, 0, Technique.SHOOT_TO_KILL, Technique.EXTENDING_SWEEP), // +2 weapon damage 2026-12-05, was 11; +3 weapon damage 2026-12-05, was 8
            Form.of(17f, 2.0f, 0, Technique.KAMISHINI_NO_YARI, Technique.BUTO)), // +2 weapon damage 2026-12-05, was 15; +3 weapon damage 2026-12-05, was 12
    BENIHIME("benihime", "benihime_sealed", "benihime", "benihime_aratame", 0xD0103A,
            Form.of(14f, 1.6f, 0, Technique.NAKE, Technique.CHIKASUMI_NO_TATE), // +2 weapon damage 2026-12-05, was 12; +3 weapon damage 2026-12-05, was 9
            Form.of(18f, 1.8f, 0, Technique.RESTRUCTURE, Technique.NAKE_BANKAI)), // +2 weapon damage 2026-12-05, was 16; +3 weapon damage 2026-12-05, was 13
    SUZUMEBACHI("suzumebachi", "suzumebachi_sealed", "suzumebachi", "jakuho_raikoben", 0xFFD23A,
            Form.of(10f, 2.0f, 0, Technique.FLASH_STING, Technique.NIGEKI_KESSATSU, Trait.HOMONKA), // +2 weapon damage 2026-12-05, was 8; +3 weapon damage 2026-12-05, was 5
            Form.of(12f, 2.0f, 0, Technique.JAKUHO_RAIKOBEN, Technique.SHUNKO_STRIKE, Trait.HOMONKA)); // +2 weapon damage 2026-12-05, was 10; +3 weapon damage 2026-12-05, was 7

    /** What a released form does on its own while held in the main hand. Applied by {@link FormEffects}. */
    public enum Trait {
        /** +30% move speed. */
        SWIFT,
        /** Shunpo reaches {@link CombatStats#SHUNPO_DISTANCE_BANKAI}. */
        LONG_SHUNPO,
        /** Slow falling, no fall damage, frost trail. */
        ICE_WINGS,
        /** Melee hits add Slowness II. */
        CHILL_ON_HIT,
        /** Melee hits set the target alight. */
        BURN_ON_HIT,
        /** Melee attackers of the wielder catch fire. */
        ZANJITSU_GOKUI,
        /** Extra Reiatsu drain on top of the Bankai upkeep. */
        EXTRA_DRAIN,
        /** Death in Two Steps: mark, then a 2.5x strike. */
        HOMONKA
    }

    /**
     * One released form: total attack damage and speed as shown, extra melee reach, the special (X) technique and the
     * Sneak + X technique (null: Sneak + X does the same as X).
     */
    public record Form(float damage, float speed, double reach, Technique special, @Nullable Technique sneak, Set<Trait> traits) {
        static Form of(float damage, float speed, double reach, Technique special, @Nullable Technique sneak, Trait... traits) {
            Set<Trait> set = EnumSet.noneOf(Trait.class);
            set.addAll(java.util.Arrays.asList(traits));
            return new Form(damage, speed, reach, special, sneak, Set.copyOf(set));
        }

        public boolean has(Trait trait) {
            return traits.contains(trait);
        }

        public Technique technique(boolean sneaking) {
            return sneaking && sneak != null ? sneak : special;
        }
    }

    private final String id;
    private final String[] itemIds;
    private final int color;
    private final Form shikai;
    private final Form bankai;

    ZanpakutoSpirit(String id, String sealedId, String shikaiId, String bankaiId, int color, Form shikai, Form bankai) {
        this.id = id;
        this.itemIds = new String[] {sealedId, shikaiId, bankaiId};
        this.color = color;
        this.shikai = shikai;
        this.bankai = bankai;
    }

    public String id() {
        return id;
    }

    /** Item id of a form: {@link ZanpakutoItem#SEALED}, {@link ZanpakutoItem#SHIKAI} or {@link ZanpakutoItem#BANKAI}. */
    public String itemId(int form) {
        return itemIds[Math.clamp(form, 0, 2)];
    }

    /** 0xRRGGBB tint for this spirit's release and technique effects. */
    public int color() {
        return color;
    }

    /** The released form, or null for the sealed form (which has no technique). */
    public @Nullable Form form(int form) {
        return form == ZanpakutoItem.SHIKAI ? shikai : form == ZanpakutoItem.BANKAI ? bankai : null;
    }

    public float damage(int form) {
        Form f = form(form);
        return f == null ? CombatStats.SEALED_DAMAGE : f.damage();
    }

    public float speed(int form) {
        Form f = form(form);
        return f == null ? CombatStats.SEALED_SPEED : f.speed();
    }

    public String nameKey() {
        return "spirit.bleachmod." + id;
    }

    public String releaseCallKey(int form) {
        return "message.bleachmod.release_call." + id + (form == ZanpakutoItem.BANKAI ? ".bankai" : ".shikai");
    }

    public String hintKey() {
        return "tooltip.bleachmod.spirit_hint." + id;
    }

    public static @Nullable ZanpakutoSpirit byId(@Nullable String id) {
        if (id == null) {
            return null;
        }
        for (ZanpakutoSpirit spirit : values()) {
            if (spirit.id.equals(id)) {
                return spirit;
            }
        }
        return null;
    }
}
