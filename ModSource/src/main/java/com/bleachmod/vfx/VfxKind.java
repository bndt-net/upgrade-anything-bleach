package com.bleachmod.vfx;

/** Every named effect. Sent server to client by ordinal; never reorder, only append. See Design/VFX.md. */
public enum VfxKind {
    RELEASE_SHIKAI,
    RELEASE_BANKAI,
    RELEASE_SEAL,
    MASK_ON,
    MASK_BREAK,
    GETSUGA_IMPACT,
    GETSUGA_BLACK_IMPACT,
    CERO_CHARGE,
    CERO_IMPACT,
    SHUNPO,
    SLASH,
    HOLLOW_PURIFY,
    KONSO,
    IMPRINT_COMPLETE,
    LEVEL_UP,
    GARGANTA_OPEN,
    SENKAIMON_OPEN,
    BOSS_ROAR,
    /** Client-driven (continuous while a form is active); a server call plays a short 2 s burst of it. */
    AURA,
    /** Client-driven (attached to projectiles); a server call plays one short trail segment along the direction. */
    GETSUGA_TRAIL,
    /** Client-driven (attached to projectiles); a server call plays one short beam segment along the direction. */
    CERO_TRAIL,
    /** The slow streak drift around an open Garganta, 2 s long: call again every 40 ticks while the rift stays open. */
    GARGANTA_DRIFT,

    // ---- appended 2026-12-03 (VFX pass 2). See Design/VFX.md "Wiring" for each kind's play() arguments.
    // Zanpakuto
    ICE_DRAGON_TRAIL,
    ICE_IMPACT,
    TSUKISHIRO,
    HAKUREN,
    HAKKA_NO_TOGAME,
    PETAL_CONE,
    PETAL_STORM,
    SENKEI_AURA,
    ZABIMARU_LASH,
    HIKOTSU_TAIHO_CHARGE,
    HIKOTSU_TAIHO_BEAM,
    FLAME_WAVE_TRAIL,
    KYOKUJITSUJIN,
    ZANKA_HEAT,
    SHINSO_EXTEND,
    NAKE_IMPACT,
    BLOOD_MIST_SHIELD,
    RESTRUCTURE,
    HOMONKA_MARK,
    HOMONKA_TRIGGER,
    RAIKOBEN_TRAIL,
    RAIKOBEN_EXPLOSION,
    /**
     * Client-driven while {@code bleachmod:daiguren_hyorinmaru} is held. A server call attaches 2 s of it to the nearest
     * living entity within 2 blocks of the position (e.g. Captain Hitsugaya in phase 2); calling again while it runs
     * extends it without re-opening the wings, so call every 20 to 40 ticks to keep them.
     */
    ICE_WINGS,
    NAME_SLIP,
    // World
    /** Client-driven while in {@code bleachmod:dangai}; a server call plays 2 s of drift around the position. */
    DANGAI_KORYU,
    KOTOTSU_APPROACH,
    CANNON_CHARGE,
    CANNON_FIRE,
    HEALING_SPRING,
    REFORGE,
    // Pressure and paths
    /** Streaks and (for the local player when they are the target) a vignette pulse; see VfxClient.pressure(int). */
    PRESSURE_CRUSH,
    QUINCY_ARROW_TRAIL,
    LICHT_REGEN,
    /** Client-driven for a Quincy in release 2; a server call plays 2 s of it. */
    VOLLSTANDIG_WINGS,
    BLUT_VENE,
    HIRENKYAKU,
    BRINGER_LIGHT,
    BRINGER_BLAST,
    /** Client-driven for a Fullbringer in release 1 or 2; a server call plays 2 s of it. */
    FULLBRING_CLAD,
    RESURRECCION,
    DUEL_START,
    DUEL_END,

    // ---- appended 2026-12-03 (VFX pass 3, requests from other lanes). See Design/VFX.md "New kinds (pass 3)".
    /** The summoning circle's rising Reishi column, 3 s, bursting as the summons arrive. */
    SUMMON_COLUMN,
    /** Shunko: white lightning and wind off the shoulders and back, a gust ahead along the direction. */
    SHUNKO_BURST,
    /** A technique or Reiatsu snuffed out by Sekkiseki: dull grey-violet sparks collapsing inward. */
    SEKKISEKI_FIZZLE,
    /** Client-driven (attached to thrown Bone Spears); a server call plays one short trail segment along the direction. */
    BONE_SPEAR_TRAIL,

    // ---- appended 2026-12-04 (VFX pass 4). See Design/VFX.md "Pass 4".
    // One release per sword: each its own sequence (wind-up, a still beat, the release, an afterglow), recognisable
    // without its colour. Client-driven by VfxWatch from the held sword's spirit and the release level; a server call
    // (bosses, borrowed releases) plays the same sequence at the position, colour ignored unless stated.
    /** Zangetsu, Shikai: the wrapping cloth unwinds up a blue-white pillar. */
    REL_ZANGETSU,
    /** Tensa Zangetsu, Bankai: black-red Reiatsu compresses to a point, then a flat shockwave and a thin black blade. */
    REL_TENSA_ZANGETSU,
    /** Senbonzakura, Shikai: the blade dissolves from the tip into streams of petals. */
    REL_SENBONZAKURA,
    /** Senbonzakura Kageyoshi, Bankai: two rows of giant blades rise from the ground, then scatter into a storm. */
    REL_KAGEYOSHI,
    /** Hyorinmaru, Shikai: a dragon of water coils up and freezes. */
    REL_HYORINMARU,
    /** Daiguren Hyorinmaru, Bankai: wings of ice unfold and three ice flowers open behind. */
    REL_DAIGUREN,
    /** Sode no Shirayuki, Shikai: a white circle is drawn on the ground and a white ribbon turns. */
    REL_SHIRAYUKI,
    /** Hakka no Togame, Bankai: everything goes still and white; frost creeps outward. */
    REL_HAKKA,
    /** Zabimaru, Shikai: the blade's segments snap apart and lash around the wielder. */
    REL_ZABIMARU,
    /** Hihio Zabimaru, Bankai: a serpent of bone vertebrae coils up, its skull rears and roars. */
    REL_HIHIO_ZABIMARU,
    /** Ryujin Jakka, Shikai: a spiral wall of fire. */
    REL_RYUJIN_JAKKA,
    /** Zanka no Tachi, Bankai: every flame is drawn into the blade; silence, heat, scorched ground; no fire. */
    REL_ZANKA,
    /** Shinso, Shikai: no wind-up at all, one flash of extension. */
    REL_SHINSO,
    /** Kamishini no Yari, Bankai: a line of light to the horizon, rings shed along it. */
    REL_KAMISHINI,
    /** Benihime, Shikai: a crimson scream and blood-mist. */
    REL_BENIHIME,
    /** Kannonbiraki Benihime Aratame, Bankai: seams open across the ground and are stitched shut. */
    REL_BENIHIME_ARATAME,
    /** Suzumebachi, Shikai: the stinger forms in a gold flash; the hornet crest. */
    REL_SUZUMEBACHI,
    /** Jakuho Raikoben, Bankai: heavy gold plating slams on; the missile. */
    REL_JAKUHO_RAIKOBEN,
    /** Quincy, release 1: Reishi is torn from the air into the spirit weapon. */
    REL_QUINCY,
    /** Quincy Vollstandig, release 2: a shaft of light from above, the halo, the wings. */
    REL_VOLLSTANDIG,
    /** Fullbring, release 1: green Bringer Light flickers and clads the body in plates. */
    REL_FULLBRING,
    /** Completed Fullbring, release 2: the plates burst and re-form as a white suit with black marks. */
    REL_FULLBRING_COMPLETE,
    // Attacks that used another effect in a different colour
    /** Client-driven (Tensa Zangetsu's Getsuga): a tall black crescent with a red edge. A server call plays a segment. */
    GETSUGA_BLACK_TRAIL,
    /** Client-driven (Ryusenka): an ice lance. A server call plays a segment along the direction. */
    RYUSENKA_TRAIL,
    /** Client-driven (Hikotsu Taiho's blast): a red ball ringed with bone. A server call plays a segment. */
    HIKOTSU_TRAIL,
    /** Client-driven (Nake, Benihime): a crimson crescent trailing blood-mist. A server call plays a segment. */
    NAKE_TRAIL,
    /** Suzumebachi's Flash Sting: a gold needle line from the position along the direction (its length = the dash). */
    FLASH_STING,
    /** Ryujin Jakka's flame wave striking: a fan of fire and a scorch. */
    FLAME_IMPACT,
    /** Jakuho Raikoben firing: back-blast and a gold muzzle ring along the direction. */
    RAIKOBEN_LAUNCH,
    /** Senbonzakura Kageyoshi's Senkei being cast: four tiers of pink blades rise in a ring around the position. */
    SENKEI_CAST,
    /** Kamishini no Yari's thrust: the blade crossing the distance (direction length = reach), sonic rings along it. */
    KAMISHINI_EXTEND,
    /** A target frozen solid: ice closes over the position (scale = the target's height in blocks / 2). */
    FREEZE_ENCASE,
    /** Hikotsu Taiho's blast landing: a red burst ringed with flying bone. */
    HIKOTSU_IMPACT,
    /** Terrain hit: chunks and grit thrown up from the position, in the given colour (the block's, or the attack's). */
    TERRAIN_DEBRIS,
    /** Terrain hit: a burnt patch that keeps glowing for a few seconds (scale = radius in blocks / 2). */
    TERRAIN_SCORCH,
    /** Terrain hit: frost spreading over the ground with a breath of cold mist (scale = radius in blocks / 2). */
    TERRAIN_FROST,
    /** Terrain hit: a cut gouged along the direction, with sparks (scale = half its length in blocks). */
    TERRAIN_CUT,
    /** Terrain hit: a rolling cloud of dust (colour = the dust's; scale = radius in blocks / 2). */
    TERRAIN_DUST,
    /** Ice standing up out of the ground: a spike or pillar rising at the position (scale = its height in blocks / 3). */
    ICE_ERUPTION,
    /** A block of spirit ice breaking at the end of its life: shards, a glint and a breath of cold at the block centre. */
    ICE_SHATTER,
    /** A ring of frost racing outward along the ground from the position (scale = the final radius in blocks / 4). */
    FROST_SPREAD,
    /** Scorched ground still hot: embers and standing heat over the position, no flame (scale = radius in blocks / 2). */
    SCORCH_EMBERS,
    /** Cherry petals drifting down and settling on the ground around the position (scale = radius in blocks / 3). */
    PETAL_SETTLE,

    // ---- appended 2026-12-04 (empowered hits). See Design/VFX.md "Empowered hits".
    /**
     * One empowered melee hit (the strike stance): a small flare, the role's mark, a thin ring and a few sparks at the
     * point of contact, about half a block at the stance's scale and gone in 8 ticks. Play it at the target's surface
     * facing the attacker; direction = the hit's (eye to target) scaled to the role, one of {@link #HIT_SOUL_REAPER} ..
     * {@link #HIT_HOLLOW}; colour = the Soul Reaper's spirit colour (the other roles have their own, the colour tints them).
     */
    EMPOWERED_HIT,

    // ---- appended 2026-12-04 (the Hollow path). See Design/VFX.md "Hollow path: the effects it needs".
    /** Lunge: a low dark-red streak with bone scratches. Position = start (feet); direction = to the end point (length = the leap). */
    HOLLOW_LUNGE,
    /** Rend: three bone-white claw arcs, 90 degrees. Position = chest; direction = facing; scale = reach / 3.5. */
    REND,
    /** Client-driven (attached to {@code ProjectileKind.BALA}); a server call plays one segment along the direction (travel per tick). */
    BALA_TRAIL,
    /** A Bala hits: a white point, a red four-point star, six sparks. Position = hit point; direction = travel; scale = size. */
    BALA_IMPACT,
    /** Sonido: the body splits into slices, thin rings at both ends, a crack. Position = start (feet); direction = to the end point. */
    SONIDO,
    /** Hierro turned on: a steel sheen runs up the body and a plate flashes on the chest. Position = feet; scale = size. */
    HIERRO_ON,
    /** A blow or shot stopped by Hierro: a pale plate and five sparks thrown back. Position = hit point; direction = the blow's travel. */
    HIERRO_BLOCK,
    /**
     * A kill eaten: the remains break into motes that are pulled along a curve into the eater's chest. Position = the dead
     * Hollow's middle; direction = to the eater's chest (length = the distance); colour = HOLLOW_RED, or pale gold for a Plus soul.
     */
    DEVOUR,
    /**
     * The Broken Chain trial, 2 s a call (call every 40 ticks). Position = chest. Direction = straight up, its length = how far
     * the trial has run (0 to 1): the chain links circle tighter and faster in three steps. Length {@link #ENCROACHMENT_FAILED}
     * = the trial failed: the links fall as grey sparks.
     */
    ENCROACHMENT,
    /** Gran Rey Cero's 1.5 s charge (30 ticks): the blood price, the orb with its black band. Position = the open hand; direction = aim. */
    GRAN_REY_CERO_CHARGE,
    /** Client-driven (attached to {@code ProjectileKind.GRAN_REY_CERO}); a server call plays one segment along the direction. */
    GRAN_REY_CERO_TRAIL,
    /** Gran Rey Cero lands: a crimson dome with a black rim, two ground rings, wisps for 3 s. Scale 1 = blast radius 5. */
    GRAN_REY_CERO_IMPACT,
    /** A Hollow player's Resurreccion (client-driven by VfxWatch at release 2; a server call plays it at the feet). Colour ignored. */
    REL_RESURRECCION,
    /** Client-driven while a Hollow-path player is in release 2: bone plates on the body; a server call plays 2 s of it. */
    RESURRECCION_FORM,

    // ---- appended 2026-12-04 (VFX pass 5). See Design/VFX.md "Pass 5".
    // Charges: play with Vfx.charge(level, caster, kind, ticks, scale, color) so they follow the caster and release on
    // time; CERO_CHARGE, HIKOTSU_TAIHO_CHARGE and GRAN_REY_CERO_CHARGE are charges too. A plain Vfx.play shows them in place.
    /** Tensa Zangetsu's black Getsuga gathering on the blade: a black crescent with a red edge grows, black Reiatsu licks off. */
    GETSUGA_CHARGE,
    /** Ice gathering: flakes drift in, six crystal shards close round the point, a white heart. Colour = the ice's. */
    ICE_CHARGE,
    /** Fire gathering: flames and embers sucked into an orange orb that goes white. Colour = the fire's. */
    FIRE_CHARGE,
    /** Quincy Reishi: straight blue-white lines converge, a five-point cross swells and turns. */
    REISHI_CHARGE,
    /** Bringer Light: green motes and black streaks, a green hexagon with a black edge swells on the fist. */
    BRINGER_CHARGE,
    /** A Kido spoken: a ring drawn round the palm, a sigil (no writing) swelling in it. Colour = the spell's. */
    KIDO_CHARGE,
    /** Jakuho Raikoben locking on: three gold reticles along the line of fire narrow on it. */
    RAIKOBEN_CHARGE,
    // Moves that borrowed another's effect (position, direction and scale as Combat played the stand-in)
    /** Byakurai: position = eye; direction = to the end (length = reach). A white bolt, electric sheath, forks, a spark burst. */
    KIDO_BYAKURAI,
    /** Sokatsui's wave: position = feet; direction = flat look. Blue fire from the palm, a crescent wave-front ten blocks out. */
    SOKATSUI_WAVE,
    /** Hainawa's rope: position = eye; direction = to the target's eyes. A gold rope of light that coils at the far end. */
    KIDO_ROPE,
    /** A Bakudo hold: position = the target's middle; scale = its height / 2. Gold bands close, six rods lock, a sigil underfoot. */
    KIDO_BIND,
    /** Seele Schneider's cut: position = chest; direction = look. A thin doubled blue-white cut, shards, motes drunk back. */
    SEELE_SLASH,
    /** Ginto Gritz's cage: position = the target's middle; scale = its height / 2. Five bars of light on a five-point seal. */
    QUINCY_CAGE,
    /** Sankt Zwinger marked: position = the spot on the ground; scale = radius / 2.5. A drawn ring, a seal, eight pillars. */
    ZWINGER_MARK,
    /** Sankt Zwinger cutting: position = 4 above the spot; direction = down; scale = radius / 2.5. Pillars flare, cuts flash. */
    ZWINGER_PULSE,
    /** The Hollow's Roar: position = the mouth; direction = look; scale = 1 (1.6 released). Rings of sound step out a cone. */
    HOLLOW_ROAR,
    /** Cero Doble opened: position = the mouth; direction = look. A red ring round a black void, a spiral drawn in. */
    CERO_DOBLE_OPEN,
    /** Dirty Boots: position = feet; scale = radius / 3. A green hexagon of force races over the ground, chunks thrown up. */
    DIRTY_BOOTS,
    /** El Directo: position = eye; direction = look (a fixed 12-block line). A hard green beam, hexagons punched along it. */
    EL_DIRECTO,
    /** A Fullbring blow landing: position = the hit; direction = travel. A green hexagon over a black one, a ring, sparks. */
    FULLBRING_IMPACT,
    /** La Muerte: position = the spot; scale = radius / 2.5. A green dome, a column of light, hexagons over the ground. */
    LA_MUERTE,
    /** One cut of Getsuga Jujisho: position = ahead of the chest; direction = look, reversed for the second (they cross). */
    JUJISHO_CUT,

    // ---- pass 6: the last stand-ins, Kido Shakkaho's ball, the Quincy arrow strike (Design/VFX.md "Pass 6")
    /** Counter Stance raised: position = feet. */
    COUNTER_GUARD,
    /** The counter landing: position = the defender's chest, direction = toward the attacker. */
    COUNTER_FLASH,
    /** Zanjutsu Cut: position = chest, direction = look. */
    ZANJUTSU_CUT,
    /** Senka: position = where the player stood, direction = the step to the foe's back (two pierce flashes at its end). */
    SENKA_STRIKE,
    /** Rushing Cut: position = start, direction = the dash. */
    RUSHING_CUT,
    /** Guncho Tsurara, one volley: position = feet, direction = flat look. */
    TSURARA_VOLLEY,
    /** Sennen Hyoro marked: position = the spot, scale = radius / 2.5. */
    SENNEN_HYORO_MARK,
    /** Sennen Hyoro closing: position = the spot, scale = radius / 2. */
    SENNEN_HYORO_CLOSE,
    /** Shirafune: position = eye, direction = to the end (length = reach). */
    SHIRAFUNE_BLADE,
    /** Gokei: position = the spot, scale = radius; closes three times, six ticks apart. */
    GOKEI_SPHERE,
    /** Whip Sweep: position = chest, direction = look, scale = reach / 3.5. */
    WHIP_SWEEP,
    /** Higa Zekko, one strike: position = 1 above the spot, scale 0.8. */
    HIGA_ZEKKO,
    /** Jokaku Enjo, one beat: position = the centre, scale = radius / 3. */
    JOKAKU_ENJO,
    /** Tenchi Kaijin's cut: position = chest, direction = to the end. */
    TENCHI_KAIJIN_CUT,
    /** Extending Sweep, one edge: position = eye, direction = to the edge's end. */
    EXTENDING_SWEEP,
    /** Nigeki Kessatsu, the first sting: position = the target. */
    NIGEKI_FIRST,
    /** Nigeki Kessatsu, the second sting: position = the target. */
    NIGEKI_SECOND,
    /** Shunko strike: position = feet, direction = flat look. */
    SHUNKO_STRIKE,
    /** Kido Shakkaho in flight (attached by the client to ProjectileKind.SHAKKAHO). */
    SHAKKAHO_TRAIL,
    /** Kido Shakkaho bursting: position = where it lands. */
    SHAKKAHO_IMPACT,
    /** A Heilig Pfeil striking (client-side, when an arrow ends against something): position = the hit, direction = flight. */
    REISHI_IMPACT,

    // ---- pass 8: mob and boss attacks (Design/MobAttacks.md section 5, Design/VFX.md "Pass 8"). Colour = the mob's;
    // direction length = reach where the attack runs along a line; scale 1 = a person-sized mob.
    MOB_CLEAVER_SHOCK,
    MOB_LEG_STAB_RING,
    MOB_ACID_SPLASH,
    MOB_SCREECH_RING,
    MOB_HAIR_TENDRIL,
    MOB_STOMP_QUAKE,
    MOB_TONGUE_SPEAR,
    MOB_ABYSS_BREATH,
    MOB_SAND_HAND,
    MOB_PANTHER_STREAK,
    MOB_LONG_RAKE,
    MOB_CHARGE_DUST,
    MOB_HORN_IMPACT,
    MOB_KICK_BURST,
    MOB_COIL_BIND,
    MOB_AXE_SLAM,
    BOSS_OLA_AZUL,
    BOSS_CASCADA,
    BOSS_RESPIRA,
    BOSS_SENESCENCIA,
    BOSS_WING_DIVE,
    BOSS_BLADE_RUSH,
    BOSS_BLADE_SWEEP,
    BOSS_SONIDO_CUT,
    BOSS_BLADE_THROW,
    BOSS_BYAKURAI,
    BOSS_SENNEN_HYORO,
    BOSS_KENDO_CLEAVE,
    BOSS_REIATSU_FLARE,
    BOSS_FLAME_PILLAR,
    BOSS_DESGARRON,
    BOSS_CHAIN_AXE,
    BOSS_LANZA,
    BOSS_WOLF,
    BOSS_WOLF_BURST,
    BOSS_CYCLONE,
    BOSS_SPIN_KICK,
    BOSS_DISC,
    BOSS_FEATHER_FAN,
    BOSS_PUNCH_FLURRY,
    BOSS_DRAGON_FIST,
    /** Pass 9: Sklaverei, the Quincy pulling Reishi in from the ground and everything round them (Quincy.sklaverei). */
    SKLAVEREI,
    // ---- pass 12 (2026-12-05): the Hollow's Acid Spit, drawn by the client from the shot itself (client/vfx/VfxTrails)
    /** Acid Spit in flight: a glossy green gob with a dripping, spattering trail (rides the shot). */
    ACID_TRAIL,
    /** Acid Spit lands (position = where; direction = its flight): a splash, hissing droplets, a corrosive stain, smoke. */
    ACID_SPLASH,
    /** Acid Spit leaves the mouth (position = the shot's start; direction = its flight): a spray of drops and a wet puff. */
    ACID_MUZZLE;

    /** {@link #ENCROACHMENT}: the direction's length that means "the trial failed" (anything from 1.5 up). */
    public static final float ENCROACHMENT_FAILED = 2f;

    /** {@link #EMPOWERED_HIT} roles, sent as the length of its direction. Never renumber: clients read them by value. */
    public static final int HIT_SOUL_REAPER = 1;
    /** A Soul Reaper with the Hollow mask on: black-red core. */
    public static final int HIT_SOUL_REAPER_MASKED = 2;
    /** A Quincy (Blut Arterie): pale blue-white five-point cross and Reishi shards. */
    public static final int HIT_QUINCY = 3;
    /** A Fullbringer (Bringer strike): green hexagon and a Bringer Light skid. */
    public static final int HIT_FULLBRINGER = 4;
    /** A Hollow (claws or the Sealed Blade): dark Cero red with a bone-white rim, a three-score claw rake. */
    public static final int HIT_HOLLOW = 5;

    /** The {@code HIT_*} role carried by a direction of this length (0 or nonsense = the Soul Reaper's). */
    public static int hitRole(float directionLength) {
        return Float.isFinite(directionLength) ? Math.round(directionLength) : HIT_SOUL_REAPER;
    }

    private static final VfxKind[] VALUES = values();

    public static VfxKind byId(int id) {
        return id >= 0 && id < VALUES.length ? VALUES[id] : SLASH;
    }

    /**
     * The release sequence of a Zanpakuto by its spirit id ({@code bleachmod:spirit}): its Shikai, or its Bankai. A null
     * or unknown spirit gets the plain pillar ({@link #RELEASE_SHIKAI} / {@link #RELEASE_BANKAI}, which take a colour).
     * Players' own releases are played by the client; this is for server calls (bosses, borrowed swords).
     */
    public static VfxKind forRelease(String spirit, boolean bankai) {
        if (spirit == null) {
            return bankai ? RELEASE_BANKAI : RELEASE_SHIKAI;
        }
        return switch (spirit) {
            case "zangetsu" -> bankai ? REL_TENSA_ZANGETSU : REL_ZANGETSU;
            case "senbonzakura" -> bankai ? REL_KAGEYOSHI : REL_SENBONZAKURA;
            case "hyorinmaru" -> bankai ? REL_DAIGUREN : REL_HYORINMARU;
            case "sode_no_shirayuki" -> bankai ? REL_HAKKA : REL_SHIRAYUKI;
            case "zabimaru" -> bankai ? REL_HIHIO_ZABIMARU : REL_ZABIMARU;
            case "ryujin_jakka" -> bankai ? REL_ZANKA : REL_RYUJIN_JAKKA;
            case "shinso" -> bankai ? REL_KAMISHINI : REL_SHINSO;
            case "benihime" -> bankai ? REL_BENIHIME_ARATAME : REL_BENIHIME;
            case "suzumebachi" -> bankai ? REL_JAKUHO_RAIKOBEN : REL_SUZUMEBACHI;
            default -> bankai ? RELEASE_BANKAI : RELEASE_SHIKAI;
        };
    }
}
