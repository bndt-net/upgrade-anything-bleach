package com.bleachmod.combat;

import java.util.function.Consumer;
import java.util.function.Supplier;

import org.jspecify.annotations.Nullable;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.Holder;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * What a {@link BleachProjectile} is. The kind travels with the projectile as its display item, so the client
 * knows it without extra data. Damage is not part of the kind: whoever fires it decides (see {@link Projectiles}).
 */
public enum ProjectileKind {
    /** Shikai Getsuga Tensho: a blue-white crescent that cuts through everything in its path. */
    GETSUGA(() -> CombatItems.GETSUGA_TENSHO.get(), 0, true, 0.9, 0, 40, ParticleTypes.END_ROD, null, 0),
    /** Bankai Getsuga Tensho: black with a red edge, wider and longer lived. */
    GETSUGA_BLACK(() -> CombatItems.GETSUGA_TENSHO_BLACK.get(), 0, true, 1.4, 0, 50, new DustParticleOptions(0x9A0F12, 1.5f), null, 0),
    /** Red Cero (Hollows, and the player while masked). Bursts on impact; every Cero carves a crater ({@link WorldDamage}). */
    CERO(() -> CombatItems.CERO.get(), 0, false, 0.4, 2.5, 60, new DustParticleOptions(0xFF2A2A, 2f), null, 0),
    /** Green Cero. */
    CERO_GREEN(() -> CombatItems.CERO_GREEN.get(), 0, false, 0.4, 2.5, 60, new DustParticleOptions(0x3CFF6A, 2f), null, 0),
    /** Black Cero (Cero Oscuras). */
    CERO_BLACK(() -> CombatItems.CERO_BLACK.get(), 0, false, 0.5, 3.5, 60, new DustParticleOptions(0x1A0A22, 2.5f), null, 0),
    /** A lobbed glob of acid: poisons what it hits. */
    ACID_SPIT(() -> CombatItems.ACID_SPIT.get(), 0.03, false, 0, 0, 100, ParticleTypes.ITEM_SLIME, MobEffects.POISON, 80),
    /** A lobbed leech bomb: bursts, slows everything near and heals its thrower for part of the damage. */
    LEECH_BOMB(() -> CombatItems.LEECH_BOMB.get(), 0.04, false, 0, 3, 100, new DustParticleOptions(0x6E1030, 1.2f), MobEffects.SLOWNESS, 60),
    /** Hyorinmaru: a dragon of ice. Freezes what it strikes. */
    ICE_DRAGON(() -> CombatItems.ICE_DRAGON.get(), 0, false, 0.6, 0, 40, ParticleTypes.SNOWFLAKE, 1f, false,
            target -> ProjectileKind.freeze(target, CombatStats.ICE_DRAGON_FREEZE_TICKS)),
    /** Daiguren Hyorinmaru's Ryusenka: a larger dragon that flies through everything. */
    RYUSENKA(() -> CombatItems.RYUSENKA.get(), 0, true, 1.6, 0, 50, ParticleTypes.SNOWFLAKE, 1f, false,
            target -> ProjectileKind.freeze(target, CombatStats.RYUSENKA_FREEZE_TICKS)),
    /** Ryujin Jakka: a crescent of fire. Burns what it cuts; scorches the ground it passes ({@link TerrainMarks}). */
    FLAME_WAVE(() -> CombatItems.FLAME_WAVE.get(), 0, true, 1.0, 0, 35, ParticleTypes.FLAME, 1f, false,
            target -> target.igniteForSeconds(CombatStats.FLAME_WAVE_BURN_SECONDS)),
    /** Benihime: a crimson blast. Burst radius is set per shot ({@link BleachProjectile#setBlast}). */
    NAKE(() -> CombatItems.NAKE.get(), 0, false, 0.3, 2, 40, new DustParticleOptions(0xD0103A, 1.6f), 1f, true, null),
    /** Zabimaru Bankai: Hikotsu Taiho, a red beam that bursts on impact. */
    HIKOTSU_TAIHO(() -> CombatItems.HIKOTSU_TAIHO.get(), 0, false, 0.6, 4, 40, new DustParticleOptions(0xE0201A, 2f), 1f, true, null),
    /** Suzumebachi Bankai: Jakuho Raikoben's missile. Huge burst and the largest crater in the mod ({@link TerrainMarks}). */
    RAIKOBEN_MISSILE(() -> CombatItems.RAIKOBEN_MISSILE.get(), 0, false, 0.4, 6, 60, ParticleTypes.ELECTRIC_SPARK, 1f, true, null),
    /** Quincy: Heilig Pfeil, a blue-white arrow of Reishi. Flies straight for 40 blocks, then dissolves. */
    HEILIG_PFEIL(() -> CombatItems.HEILIG_PFEIL.get(), 0, false, 0.2, 0, PathStats.HEILIG_LIFETIME, new DustParticleOptions(0xBFE8FF, 0.8f), null, 0),
    /** Quincy: a Seele Schneider fired from Kojaku. Pierces; the blade drops where it lands (the real item flies). */
    SEELE_SCHNEIDER(() -> CombatItems.SEELE_SCHNEIDER.get(), 0, true, 0.25, 0, PathStats.HEILIG_LIFETIME, ParticleTypes.END_ROD, null, 0),
    /** Quincy: a thrown Ginto tube. The real stack flies; its spell ({@link GintoSpell}) acts where it breaks. */
    GINTO(() -> CombatItems.GINTO.get(), PathStats.GINTO_GRAVITY, false, 0, 0, PathStats.GINTO_LIFETIME, ParticleTypes.END_ROD, null, 0),
    /** Fullbringer stage 1: Bringer Blast, a black-edged green wave. Knockback is set per shot. */
    BRINGER_BLAST(() -> CombatItems.BRINGER_BLAST.get(), 0, false, 0.6, 0, 30, new DustParticleOptions(0x4CFF7A, 1.3f), null, 0),
    /** Fullbringer stage 2 and 3: the blade wave. Pierces in Completed Fullbring (set per shot). */
    BRINGER_BLADE(() -> CombatItems.BRINGER_BLADE.get(), 0, false, 0.9, 0, 35, new DustParticleOptions(0xE8F5E0, 1.4f), null, 0),
    /** Fullbringer Soul Pull: a block torn toward the puller. Displayed as the pulled block's item. */
    SOUL_PULL(() -> Items.DIRT, 0.02, false, 0.4, 0, 60, new DustParticleOptions(0x4CFF7A, 1f), null, 0),
    /** Arrancar Bala: a fast, small red bolt of hardened Reiatsu. Weak; the shooter picks the damage. */
    BALA(() -> CombatItems.BALA.get(), 0, false, 0.1, 0, 40, new DustParticleOptions(0xD8202A, 0.9f), null, 0),
    /** Ulquiorra's Luz de la Luna: a green javelin of Reiatsu that flies through everything in its path. */
    LUZ_DE_LA_LUNA(() -> CombatItems.LUZ_DE_LA_LUNA.get(), 0, true, 0.4, 0, 50, new DustParticleOptions(0x3CFF6A, 1.3f), null, 0),
    /** A thrown Bone Spear (Design/Expansion.md section 17). The real spear flies and drops where it stops. Not an ability. */
    BONE_SPEAR(() -> CombatItems.BONE_SPEAR.get(), CombatStats.BONE_SPEAR_GRAVITY, false, 0, 0, CombatStats.BONE_SPEAR_LIFETIME,
            ParticleTypes.CRIT, null, 0),
    /**
     * The Hollow player's Gran Rey Cero (Design/Paths.md): a Cero with its own kind so the client can give it its own
     * trail. The Cero rules (Sekkiseki, crater, impact) apply; crater {@link PathStats#GRAN_REY_CERO_CRATER}.
     */
    GRAN_REY_CERO(() -> CombatItems.GRAN_REY_CERO.get(), 0, false, 0.6, PathStats.GRAN_REY_CERO_BLAST, PathStats.GRAN_REY_CERO_LIFETIME,
            new DustParticleOptions(0x8A0A14, 2.5f), null, 0),
    /** Hado 31 Shakkaho: a red ball of Reiatsu that bursts where it lands. Burst radius is set per shot ({@link BleachProjectile#setBlast}). */
    SHAKKAHO(() -> CombatItems.SHAKKAHO.get(), 0, false, 0.3, 2, 40, new DustParticleOptions(0xFF3A1E, 1.4f), 1f, true, null);

    private static final int CERO_RED = 0xFF2A2A;
    /** Gran Rey Cero: crimson (VFX palette CERO_RED darkened; the black band is the VFX lane's). */
    private static final int GRAN_REY_COLOR = 0xB0101E;
    private static final int CERO_GREEN_COLOR = 0x3CFF6A;
    private static final int CERO_BLACK_COLOR = 0x1A0A22;
    /** The red Cero's burst radius: the size the VFX lane's CERO_IMPACT is drawn for at scale 1. */
    private static final double CERO_BASE_BLAST = 2.5;

    /** Splash damage, as a fraction of the direct-hit damage, for things caught in a burst. */
    public static final float BLAST_FRACTION = 0.6f;
    private static final float BLAST_FRACTION_DEFAULT = 0.6f;
    /** Leech bomb: fraction of all damage dealt that heals the thrower. */
    public static final float LEECH_HEAL_FRACTION = 0.5f;

    private final Supplier<Item> item;
    final double gravity;
    /** Keeps flying through what it hits (each target is hit once). */
    final boolean pierce;
    /** Extra reach around the projectile for hitting things while flying; 0 = only its own box. */
    final double sweep;
    /** Burst radius on impact or expiry; 0 = no burst. */
    final double blast;
    final int lifetime;
    final ParticleOptions trail;
    final Holder<MobEffect> effect;
    final int effectTicks;
    /** Splash damage as a fraction of the direct-hit damage. */
    final float blastFraction;
    /** Plays an explosion sound and big particles when it bursts. */
    final boolean loud;
    /** Extra effect on each living thing it damages, or null. */
    final Consumer<LivingEntity> onHit;

    ProjectileKind(Supplier<Item> item, double gravity, boolean pierce, double sweep, double blast, int lifetime, ParticleOptions trail,
                   Holder<MobEffect> effect, int effectTicks) {
        this(item, gravity, pierce, sweep, blast, lifetime, trail, effect, effectTicks, BLAST_FRACTION_DEFAULT, false, null);
    }

    ProjectileKind(Supplier<Item> item, double gravity, boolean pierce, double sweep, double blast, int lifetime, ParticleOptions trail,
                   float blastFraction, boolean loud, Consumer<LivingEntity> onHit) {
        this(item, gravity, pierce, sweep, blast, lifetime, trail, null, 0, blastFraction, loud, onHit);
    }

    ProjectileKind(Supplier<Item> item, double gravity, boolean pierce, double sweep, double blast, int lifetime, ParticleOptions trail,
                   Holder<MobEffect> effect, int effectTicks, float blastFraction, boolean loud, Consumer<LivingEntity> onHit) {
        this.blastFraction = blastFraction;
        this.loud = loud;
        this.onHit = onHit;
        this.item = item;
        this.gravity = gravity;
        this.pierce = pierce;
        this.sweep = sweep;
        this.blast = blast;
        this.lifetime = lifetime;
        this.trail = trail;
        this.effect = effect;
        this.effectTicks = effectTicks;
    }

    private static void freeze(LivingEntity target, int ticks) {
        Techniques.applyFreeze(target, ticks, null);
    }

    /** The item drawn for this projectile (and stored on it). */
    public Item displayItem() {
        return item.get();
    }

    /**
     * The kind shown by a display item: any block item is a {@link #SOUL_PULL}; anything else unknown is
     * {@link #GETSUGA}.
     */
    public static ProjectileKind byItem(Item item) {
        if (item instanceof GintoItem) {
            // Every Ginto tube (the spell items share the one kind).
            return GINTO;
        }
        for (ProjectileKind kind : values()) {
            if (kind.displayItem() == item) {
                return kind;
            }
        }
        return item instanceof BlockItem ? SOUL_PULL : GETSUGA;
    }

    /** True if the projectile is a real item that falls to the ground where it stops (Seele Schneider, Bone Spear). */
    public boolean dropsItem() {
        return this == SEELE_SCHNEIDER || this == BONE_SPEAR;
    }

    /**
     * True if the VFX lane draws this kind's trail on the client (client/vfx/VfxTrails), so the server sends no
     * particles of its own for it. Since VFX pass 2 every kind has one (its own *_TRAIL, or the Quincy arrow, Getsuga or
     * Cero trail tinted); a kind added later without a case in VfxTrails gets the default trail there too.
     */
    public boolean clientTrail() {
        return switch (this) {
            case GETSUGA, GETSUGA_BLACK, CERO, CERO_GREEN, CERO_BLACK, ACID_SPIT, LEECH_BOMB, ICE_DRAGON, RYUSENKA, FLAME_WAVE, NAKE,
                    HIKOTSU_TAIHO, RAIKOBEN_MISSILE, HEILIG_PFEIL, SEELE_SCHNEIDER, GINTO, BRINGER_BLAST, BRINGER_BLADE, SOUL_PULL, BALA,
                    LUZ_DE_LA_LUNA, BONE_SPEAR, GRAN_REY_CERO, SHAKKAHO -> true;
        };
    }

    /** The VFX lane's impact effect for this kind, or null (then plain particles mark the burst). */
    public @Nullable VfxKind impactVfx() {
        return switch (this) {
            case GETSUGA -> VfxKind.GETSUGA_IMPACT;
            case GETSUGA_BLACK -> VfxKind.GETSUGA_BLACK_IMPACT;
            case CERO, CERO_GREEN, CERO_BLACK -> VfxKind.CERO_IMPACT;
            case GRAN_REY_CERO -> VfxKind.GRAN_REY_CERO_IMPACT;
            case BALA -> VfxKind.BALA_IMPACT;
            case ICE_DRAGON, RYUSENKA -> VfxKind.ICE_IMPACT;
            case FLAME_WAVE -> VfxKind.FLAME_IMPACT;
            case NAKE -> VfxKind.NAKE_IMPACT;
            case SHAKKAHO -> VfxKind.SHAKKAHO_IMPACT;
            case HIKOTSU_TAIHO -> VfxKind.HIKOTSU_IMPACT;
            case RAIKOBEN_MISSILE -> VfxKind.RAIKOBEN_EXPLOSION;
            default -> null;
        };
    }

    /** Tint passed with {@link #impactVfx()}: the Cero's colour, else the effect's own. */
    public int vfxColor() {
        return switch (this) {
            case CERO -> CERO_RED;
            case CERO_GREEN -> CERO_GREEN_COLOR;
            case CERO_BLACK -> CERO_BLACK_COLOR;
            case GRAN_REY_CERO -> GRAN_REY_COLOR;
            default -> Vfx.DEFAULT_COLOR;
        };
    }

    /** Impact scale: Cero by its burst radius (2.5 is size 1), everything else 1. */
    public float vfxScale(double blastRadius) {
        return impactVfx() == VfxKind.CERO_IMPACT ? (float) (blastRadius / CERO_BASE_BLAST) : 1f;
    }
}
