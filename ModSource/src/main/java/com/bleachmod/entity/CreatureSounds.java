package com.bleachmod.entity;

import java.util.function.Supplier;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import org.jspecify.annotations.Nullable;

import static com.bleachmod.entity.CreatureSoundEvents.*;

/**
 * Every creature sound choice in one table: each creature's voice (ambient, hurt, death, heavy step, pitch, volume,
 * ambient interval) and each move's cue (one or more layered sounds). The entity classes' sound overrides and the move
 * code read from here; nothing else picks a creature sound.
 *
 * <p>Rules (owner, after play-testing): Hollows sound hollow and inhuman, pitch and weight follow size, a Menos is heard
 * from far away, a Vasto Lorde is quiet and almost human; people (Soul Reapers, captains, Arrancar and Espada in human
 * form, traders) make no monster or villager noises; ambient chatter is rare; bosses are mostly silent between moves.
 *
 * <p>Volume: the audible loudness is capped at 1; a volume above 1 only carries further (range 16 x volume blocks).
 * Interval: Mob ambient ticks; a sound comes on average about interval + 2 s apart. All sounds go through
 * {@link SpiritSense#sound} so a player who cannot perceive a Hollow does not hear it.
 */
public final class CreatureSounds {
    /** Random pitch spread of every play, plus or minus. */
    public static final float JITTER = 0.05f;

    private CreatureSounds() {
    }

    // ------------------------------------------------------------------ voices

    /**
     * A creature's voice. {@code ambient} null = silent when idle; {@code step} null = only the block's own step sound,
     * else this sound is layered on each footstep at {@code volume * STEP_SHARE}.
     */
    public record Voice(@Nullable Supplier<SoundEvent> ambient, Supplier<SoundEvent> hurt, Supplier<SoundEvent> death,
                        @Nullable Supplier<SoundEvent> step, float pitch, float volume, int interval) {
        public @Nullable SoundEvent ambientSound() {
            return this.ambient == null ? null : this.ambient.get();
        }

        public SoundEvent hurtSound() {
            return this.hurt.get();
        }

        public SoundEvent deathSound() {
            return this.death.get();
        }

        /** Voice pitch with the per-play spread. */
        public float pitch(Entity e) {
            return this.pitch * (1f + (e.getRandom().nextFloat() * 2f - 1f) * JITTER);
        }
    }

    /** Share of the voice volume a heavy footstep layer plays at. */
    public static final float STEP_SHARE = 0.6f;
    /** People: no idle sound. */
    private static final int SILENT = 80;

    private static Voice hollowVoice(Supplier<SoundEvent> ambient, float pitch, float volume, int interval) {
        return new Voice(ambient, HOLLOW_HURT, HOLLOW_DEATH, null, pitch, volume, interval);
    }

    private static Voice menosVoice(Supplier<SoundEvent> ambient, float pitch, float volume, int interval) {
        return new Voice(ambient, MENOS_HURT, MENOS_DEATH, MENOS_STEP, pitch, volume, interval);
    }

    private static Voice vastoVoice(float pitch) {
        return new Voice(VASTO_BREATH, VASTO_HURT, VASTO_DEATH, null, pitch, 0.8f, 700);
    }

    private static Voice person(float pitch) {
        return new Voice(null, NPC_HURT, NPC_DEATH, null, pitch, 1.0f, SILENT);
    }

    /** The voice of a Hollow kind (Design/HollowRoster.md for each one's nature). */
    public static Voice hollow(HollowKind k) {
        return switch (k) {
            //                                    ambient            pitch  vol   interval
            case FISHBONE_D        -> hollowVoice(HOLLOW_WAIL,       1.0f,  1.0f, 200);
            case HEXAPODUS         -> hollowVoice(HEXAPODUS_CHITTER, 1.2f,  0.9f, 160);
            case ACIDWIRE          -> hollowVoice(ACIDWIRE_HISS,     1.0f,  1.0f, 200);
            case SHRIEKER          -> hollowVoice(SHRIEKER_SHRIEK,   1.15f, 1.0f, 180);
            case GRAND_FISHER      -> hollowVoice(GRAND_FISHER_LURE, 0.85f, 0.8f, 260);
            case GILLIAN           -> menosVoice(MENOS_MOAN,         1.0f,  3.0f, 360);
            case FOREST_GILLIAN    -> menosVoice(MENOS_MOAN,         1.08f, 3.0f, 360);
            case EVOLVING_GILLIAN  -> menosVoice(MENOS_MOAN,         0.92f, 3.0f, 320);
            case HOOLEER           -> menosVoice(MENOS_MOAN,         0.8f,  4.0f, 420);
            case RUNUGANGA         -> menosVoice(SAND_RUMBLE,        0.85f, 4.0f, 360);
            case ADJUCHAS_GRIMMJOW -> hollowVoice(ADJUCHAS_GROWL,    1.0f,  1.2f, 240);
            case ADJUCHAS_SHAWLONG -> hollowVoice(ADJUCHAS_GROWL,    1.1f,  1.2f, 240);
            case ADJUCHAS_YYLFORDT -> hollowVoice(ADJUCHAS_GROWL,    0.85f, 1.3f, 240);
            case ADJUCHAS_APACCI   -> hollowVoice(ADJUCHAS_GROWL,    1.25f, 1.1f, 240);
            case ADJUCHAS_SUNG_SUN -> hollowVoice(ACIDWIRE_HISS,     1.2f,  1.1f, 240);
            case VASTO_HARRIBEL    -> vastoVoice(1.1f);
            case VASTO_BARAGGAN    -> vastoVoice(0.8f);
            case VASTO_ULQUIORRA   -> vastoVoice(1.0f);
            case VASTO_WHITE       -> vastoVoice(0.95f);
            case VASTO_HORNED      -> vastoVoice(0.85f);
            case PLUS              -> PLUS_SOUL;
        };
    }

    /** The voice of a Gotei 13 / Las Noches NPC: a person, pitched per character (lower for big or old, higher for small). */
    public static Voice npc(NpcKind k) {
        return switch (k) {
            case JIDANBO -> new Voice(null, NPC_HURT, NPC_DEATH, JIDANBO_STEP, 0.55f, 1.6f, SILENT);
            case CAPTAIN_SOI_FON -> person(1.2f);
            case CAPTAIN_BYAKUYA -> person(0.95f);
            case CAPTAIN_HITSUGAYA -> person(1.25f);
            case CAPTAIN_KENPACHI -> person(0.75f);
            case CAPTAIN_YAMAMOTO -> person(0.7f);
            case ARRANCAR, ESPADA_GRIMMJOW -> person(0.95f);
            case ESPADA_NNOITRA, PRIVARON_GANTENBAINNE -> person(0.85f);
            case ESPADA_STARRK -> person(0.9f);
            case PRIVARON_CIRUCCI -> person(1.25f);
            case ICHIBE_HYOSUBE -> person(0.75f);
            case TENJIRO_KIRINJI -> person(0.95f);
            case KIRIO_HIKIFUNE, SENJUMARU_SHUTARA -> person(1.15f);
            case OETSU_NIMAIYA -> person(1.05f);
            case XCUTION_GINJO -> person(0.85f);
            case PIT_MASTER -> person(0.8f);
            case QUINCY_WANDERER -> person(1.05f);
            case KUKAKU_SHIBA -> person(1.15f);
            case CLINIC_DOCTOR -> person(0.9f);
            default -> person(1.0f); // Soul Reapers, Ulquiorra, Dordoni (the Kototsu is not an NpcEntity)
        };
    }

    /** Urahara, merchants, the expedition survivor and the exiles: people; the exiles pitched by size. */
    public static Voice trader(Entity trader) {
        if (trader instanceof ExileEntity exile) {
            return switch (exile.role()) {
                case CHISPA -> person(1.35f);
                case CAPARAZON -> person(0.95f);
                case PINTO -> new Voice(null, NPC_HURT, NPC_DEATH, null, 0.6f, 1.4f, SILENT);
            };
        }
        return person(1.0f);
    }

    /** The Plus soul: a faint Chain of Fate clink, a sigh. */
    public static final Voice PLUS_SOUL = new Voice(PLUS_AMBIENT, PLUS_HURT, SoundEvents.SOUL_ESCAPE::value, null, 1.0f, 0.6f, 400);
    /** The mod soul: small and light. */
    public static final Voice MOD_SOUL = new Voice(MOD_SOUL_CHIRP, MOD_SOUL_HURT, MOD_SOUL_DEATH, null, 1.0f, 0.8f, 600);
    /** Bawabawa: a deep sand rumble; a big gentle animal when hurt. */
    public static final Voice BAWABAWA = new Voice(SAND_RUMBLE, BAWABAWA_HURT, BAWABAWA_DEATH, null, 1.0f, 2.0f, 400);
    /** The Kototsu: a rushing, train-like rumble (every RUMBLE ticks) and a roar (every ROAR ticks); carries far. */
    public static final int KOTOTSU_RUMBLE_TICKS = 40, KOTOTSU_ROAR_TICKS = 160;

    // ------------------------------------------------------------------ cues: moves and scripted moments

    /** One sound of a cue. */
    public record Layer(Supplier<SoundEvent> sound, float volume, float pitch) {
    }

    private static Layer l(Supplier<SoundEvent> sound, float volume, float pitch) {
        return new Layer(sound, volume, pitch);
    }

    private static Supplier<SoundEvent> v(SoundEvent vanilla) {
        return () -> vanilla;
    }

    /** Each move's sound: its layers play together. */
    public enum Cue {
        // Hollow roars (first sight, half health) and calls
        MENOS_ROAR_CUE(l(MENOS_ROAR, 1.3f, 1.0f), l(HOLLOW_WAIL, 0.8f, 0.6f)),
        ADJUCHAS_ROAR(l(HOLLOW_ROAR, 1.5f, 1.0f), l(ADJUCHAS_GROWL, 1.0f, 1.0f)),
        VASTO_ROAR(l(CreatureSoundEvents.VASTO_ROAR, 1.5f, 1.0f), l(REIATSU_PRESSURE, 1.0f, 1.0f)),
        SUMMON_GILLIAN(l(MENOS_ROAR, 1.0f, 0.9f), l(REIATSU_PRESSURE, 0.8f, 0.7f)),
        // Hollow melee
        BITE(l(HOLLOW_BITE, 0.9f, 1.0f)),
        CLAW(l(v(SoundEvents.PLAYER_ATTACK_SWEEP), 0.8f, 0.8f)),
        HEAVY_CLAW(l(v(SoundEvents.PLAYER_ATTACK_KNOCKBACK), 1.0f, 0.6f), l(TechniqueSoundEvents.SLASH, 0.8f, 0.6f)),
        CONSTRICT(l(ACIDWIRE_HISS, 1.0f, 1.3f)),
        // Hollow signature moves
        LEAP(l(TechniqueSoundEvents.SHUNPO, 0.9f, 0.7f), l(HEXAPODUS_CHITTER, 0.8f, 1.3f)),
        POUNCE(l(ADJUCHAS_GROWL, 1.0f, 1.1f), l(TechniqueSoundEvents.SHUNPO, 0.9f, 0.6f)),
        PULL(l(v(SoundEvents.FISHING_BOBBER_RETRIEVE), 1.2f, 0.6f), l(GRAND_FISHER_LURE, 1.0f, 0.8f)),
        SAND_GRAB(l(SAND_RUMBLE, 1.5f, 0.8f), l(MENOS_MOAN, 0.8f, 0.8f)),
        STOMP(l(v(SoundEvents.MACE_SMASH_GROUND_HEAVY), 1.2f, 0.6f), l(MENOS_STEP, 1.2f, 0.8f)),
        BREATH(l(MENOS_ROAR, 1.0f, 0.9f), l(v(SoundEvents.BREEZE_WHIRL), 0.8f, 0.5f)),
        CHARGE(l(HOLLOW_ROAR, 1.3f, 1.0f), l(ADJUCHAS_GROWL, 0.8f, 0.85f)),
        BLADE_RUSH(l(NPC_BLADE, 1.5f, 0.8f), l(NPC_FLASH_STEP, 1.0f, 0.9f)),
        SONIDO(l(TechniqueSoundEvents.SHUNPO, 1.0f, 0.85f)),
        RESPIRA(l(VASTO_BREATH, 1.5f, 0.7f), l(REIATSU_PRESSURE, 1.0f, 0.6f)),
        FEED(l(HOLLOW_BITE, 1.0f, 0.7f), l(SoundEvents.GENERIC_EAT::value, 0.8f, 0.5f)),
        WATER_SLASH(l(NPC_BLADE, 1.5f, 0.8f), l(v(SoundEvents.GENERIC_SPLASH), 1.2f, 1.0f)),
        // Shots
        CERO_CHARGE_CUE(l(CERO_CHARGE, 1.0f, 1.0f), l(TechniqueSoundEvents.PRESSURE_DRONE, 0.5f, 1.3f)),
        CERO_FIRE_CUE(l(CERO_FIRE, 1.2f, 1.0f), l(SoundEvents.GENERIC_EXPLODE::value, 0.5f, 1.5f)),
        ACID_SPIT(l(v(SoundEvents.LLAMA_SPIT), 1.0f, 0.7f), l(ACIDWIRE_HISS, 0.8f, 1.1f)),
        LEECH_BOMB(l(v(SoundEvents.SLIME_JUMP), 1.0f, 0.7f), l(SHRIEKER_SHRIEK, 0.6f, 1.3f)),
        BALA(l(BALA_FIRE, 1.0f, 1.0f)),
        METRALLETA(l(CERO_FIRE, 0.6f, 1.5f)),
        JAVELIN(l(SoundEvents.TRIDENT_THROW::value, 1.0f, 0.8f), l(CERO_FIRE, 0.5f, 1.6f)),
        ICE_DRAGON(l(RELEASE_HYORINMARU, 1.2f, 1.1f), l(v(SoundEvents.BREEZE_WHIRL), 0.8f, 0.8f)),
        // People: swords, Shunpo / Sonido, signature moves
        BLADE(l(NPC_BLADE, 1.0f, 1.0f), l(NPC_BLADE_RING, 0.6f, 1.0f)),
        HEAVY_BLADE(l(NPC_BLADE, 1.2f, 0.75f), l(NPC_BLADE_RING, 0.8f, 0.7f)),
        PUNCH(l(v(SoundEvents.PLAYER_ATTACK_STRONG), 1.0f, 1.4f)),
        KICK(l(v(SoundEvents.PLAYER_ATTACK_KNOCKBACK), 1.0f, 1.2f)),
        FLASH_STEP(l(NPC_FLASH_STEP, 1.0f, 1.0f)),
        DASH(l(NPC_FLASH_STEP, 1.0f, 0.85f), l(v(SoundEvents.BREEZE_JUMP), 0.6f, 1.3f)),
        STING(l(RELEASE_SUZUMEBACHI, 1.5f, 1.0f)),
        PETAL_CONE(l(RELEASE_SENBONZAKURA, 1.0f, 1.2f), l(NPC_BLADE, 0.6f, 1.3f)),
        PETAL_STORM(l(RELEASE_SENBONZAKURA, 1.5f, 1.0f)),
        FROST(l(RELEASE_HYORINMARU, 1.2f, 1.0f)),
        FLAME_WAVE(l(RELEASE_RYUJIN_JAKKA, 2.0f, 1.0f)),
        JIDANBO_SLAM(l(v(SoundEvents.MACE_SMASH_GROUND_HEAVY), 1.5f, 0.7f), l(JIDANBO_STEP, 1.5f, 0.6f)),
        DESGARRON(l(NPC_BLADE, 2.0f, 0.6f), l(ADJUCHAS_GROWL, 1.2f, 1.1f)),
        CHAIN_AXE(l(v(SoundEvents.CHAIN_BREAK), 1.2f, 0.8f), l(NPC_BLADE, 1.2f, 0.7f)),
        CERO_WOLVES(l(CERO_CHARGE, 1.0f, 0.8f), l(v(SoundEvents.FIRECHARGE_USE), 0.8f, 0.6f)),
        REMOLINO(l(SoundEvents.BREEZE_WIND_CHARGE_BURST::value, 1.5f, 0.7f)),
        FEATHERS(l(v(SoundEvents.PHANTOM_FLAP), 1.5f, 0.8f), l(NPC_BLADE, 1.0f, 1.3f)),
        DISC(l(SoundEvents.TRIDENT_THROW::value, 1.2f, 1.2f)),
        DRAGON_FIST(l(SoundEvents.GENERIC_EXPLODE::value, 1.5f, 1.2f), l(RELEASE_RYUJIN_JAKKA, 1.0f, 1.3f)),
        HIERRO(l(v(SoundEvents.ANVIL_LAND), 0.6f, 1.6f)),
        /** Ginjo's Cross of Scaffold blade wave. */
        BLADE_WAVE(l(NPC_BLADE, 1.5f, 0.9f), l(v(SoundEvents.BREEZE_WHIRL), 0.8f, 1.2f)),
        /** The Quincy's Heilig Pfeil: a bow loosed, a bright ring of Reishi. */
        HEILIG_PFEIL(l(v(SoundEvents.ARROW_SHOOT), 1.0f, 1.4f), l(v(SoundEvents.AMETHYST_BLOCK_CHIME), 0.6f, 1.6f)),
        /** A gated explosion (Ulquiorra's Lanza, hazard blasts): the vanilla blast sound, heard only by those who perceive. */
        BLAST(l(SoundEvents.GENERIC_EXPLODE::value, 4.0f, 0.75f)),
        CHALLENGE(l(NPC_BLADE_RING, 1.0f, 1.2f), l(REIATSU_PRESSURE, 0.6f, 1.0f)),
        ESPADA_NOTICE(l(REIATSU_PRESSURE, 2.0f, 1.0f)),
        // Releases (phase changes)
        BANKAI_SENBONZAKURA(l(RELEASE_SENBONZAKURA, 2.0f, 0.9f), l(TechniqueSoundEvents.BANKAI, 1.5f, 1.0f)),
        BANKAI_HYORINMARU(l(RELEASE_HYORINMARU, 2.0f, 0.9f), l(TechniqueSoundEvents.ICE_FREEZE, 1.5f, 0.9f),
                l(TechniqueSoundEvents.BANKAI, 1.2f, 1.1f)),
        KENPACHI_UNLEASHED(l(RELEASE_KENPACHI, 2.0f, 1.0f), l(REIATSU_PRESSURE, 1.2f, 0.8f)),
        BANKAI_RYUJIN_JAKKA(l(RELEASE_RYUJIN_JAKKA, 2.5f, 0.8f), l(TechniqueSoundEvents.BANKAI, 1.5f, 0.8f)),
        SHIKAI_SUZUMEBACHI(l(RELEASE_SUZUMEBACHI, 2.0f, 1.0f), l(TechniqueSoundEvents.SHIKAI, 1.2f, 1.1f)),
        RESURRECCION(l(RELEASE_RESURRECCION, 2.5f, 1.0f), l(TechniqueSoundEvents.BANKAI, 1.5f, 0.8f)),
        SEGUNDA_ETAPA(l(RELEASE_RESURRECCION, 3.0f, 0.8f), l(REIATSU_PRESSURE, 2.0f, 0.6f)),
        /** A Visored's Hollow mask coming on: a Hollow's roar through a person's throat, the pressure jumping. */
        MASK_ON(l(HOLLOW_ROAR, 1.5f, 1.25f), l(REIATSU_PRESSURE, 1.5f, 0.8f)),
        // Others
        KOTOTSU_RUMBLE_CUE(l(KOTOTSU_RUMBLE, 4.0f, 1.0f)),
        KOTOTSU_ROAR_CUE(l(KOTOTSU_ROAR, 4.0f, 1.0f));

        final Layer[] layers;

        Cue(Layer... layers) {
            this.layers = layers;
        }
    }

    /** A Hollow's roar by class: Menos, Adjuchas, Vasto Lorde (ordinary Hollows do not roar). */
    public static Cue roar(HollowKind k) {
        if (k.isBoss()) return Cue.VASTO_ROAR;
        return k.tier == 3 ? Cue.ADJUCHAS_ROAR : Cue.MENOS_ROAR_CUE;
    }

    /** A Hollow's melee blow. */
    public static Cue melee(HollowKind k) {
        if (k.has(HollowKind.Special.HEAVY_CLAW)) return Cue.HEAVY_CLAW;
        if (k.has(HollowKind.Special.CONSTRICT)) return Cue.CONSTRICT;
        return k.tier >= 3 ? Cue.CLAW : Cue.BITE;
    }

    /** An NPC's melee blow (null: the move code plays its own, as for Gantenbainne's punches). */
    public static @Nullable Cue melee(NpcKind k) {
        return switch (k) {
            case PRIVARON_DORDONI -> Cue.KICK;
            case CAPTAIN_KENPACHI, ESPADA_NNOITRA, JIDANBO -> Cue.HEAVY_BLADE;
            case PRIVARON_GANTENBAINNE, KOTOTSU -> null; // Gantenbainne's punch flurry plays PUNCH itself
            case KUKAKU_SHIBA, CLINIC_DOCTOR -> null; // they never strike; Kukaku's punch back plays PUNCH itself
            default -> Cue.BLADE;
        };
    }

    /** The release cue of a phase change. */
    public static Cue release(NpcKind k, int phase) {
        return switch (k) {
            case CAPTAIN_BYAKUYA -> Cue.BANKAI_SENBONZAKURA;
            case CAPTAIN_HITSUGAYA -> Cue.BANKAI_HYORINMARU;
            case CAPTAIN_KENPACHI -> Cue.KENPACHI_UNLEASHED;
            case CAPTAIN_YAMAMOTO -> Cue.BANKAI_RYUJIN_JAKKA;
            case CAPTAIN_SOI_FON -> Cue.SHIKAI_SUZUMEBACHI;
            case VISORED_SHINJI -> Cue.MASK_ON;
            default -> phase >= 3 ? Cue.SEGUNDA_ETAPA : Cue.RESURRECCION;
        };
    }

    /** The voice (pitch and volume) a creature's cues are scaled by, or null for a plain play. */
    public static @Nullable Voice voiceOf(Entity e) {
        if (e instanceof HollowEntity h) return hollow(h.kind());
        if (e instanceof NpcEntity n) return npc(n.kind());
        return null;
    }

    // ------------------------------------------------------------------ playing

    /** Plays a cue at {@code source}'s position, at the cue's own volume and pitch. Server side; no-op on the client. */
    public static void play(Entity source, Cue cue) {
        play(source, source.getX(), source.getY(), source.getZ(), cue, 1f, 1f);
    }

    /** Plays a cue at a position, made by {@code source} (so players who cannot perceive it do not hear it). */
    public static void play(Entity source, double x, double y, double z, Cue cue) {
        play(source, x, y, z, cue, 1f, 1f);
    }

    /** Plays a cue at {@code source}, scaled by its voice: louder and further for big bodies, pitched to the creature. */
    public static void playVoiced(Entity source, Cue cue) {
        Voice voice = voiceOf(source);
        play(source, source.getX(), source.getY(), source.getZ(), cue, voice == null ? 1f : voice.volume(), voice == null ? 1f : voice.pitch());
    }

    /** Plays a cue scaled by the voice of {@code source} at another position (a summoned Gillian's arrival). */
    public static void playVoiced(Entity source, double x, double y, double z, Cue cue) {
        Voice voice = voiceOf(source);
        play(source, x, y, z, cue, voice == null ? 1f : voice.volume(), voice == null ? 1f : voice.pitch());
    }

    /**
     * Every layer goes through {@link SpiritSense#sound}: sent to players in range who perceive the source (everyone,
     * for a non-spirit), nothing for a silent source. Pitch gets the {@link #JITTER} spread per layer.
     */
    public static void play(Entity source, double x, double y, double z, Cue cue, float volumeScale, float pitchScale) {
        if (source.level().isClientSide()) return;
        for (Layer layer : cue.layers) {
            float pitch = layer.pitch() * pitchScale * (1f + (source.getRandom().nextFloat() * 2f - 1f) * JITTER);
            SpiritSense.sound(source, x, y, z, layer.sound().get(), source.getSoundSource(), layer.volume() * volumeScale,
                    Math.clamp(pitch, 0.5f, 2.0f));
        }
    }
}
