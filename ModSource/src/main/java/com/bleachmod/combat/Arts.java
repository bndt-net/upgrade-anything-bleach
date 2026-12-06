package com.bleachmod.combat;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Relative;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * The Soul Reaper's arts off the sword (Kido, the sealed blade's Zanjutsu, Senka, the Counter Stance; path techniques
 * fired through {@link PathTechniques#use}) and the second technique of every Zanpakuto form that had only one (sword
 * techniques fired through {@link Techniques#use}). Numbers in {@link CombatStats}. Server only.
 *
 * <p>Every visual here is a stand-in from the existing {@link VfxKind}s in the move's colour; the VFX pass replaces them.
 * Every call plays its own effect (VFX passes 5 and 6).
 */
final class Arts {
    static final int KIDO_WHITE = 0xE8F4FF;
    static final int SHAKKAHO_RED = 0xFF3A1E;
    static final int SOKATSUI_BLUE = 0x3C7DFF;
    static final int BAKUDO_GOLD = 0xFFE27A;
    static final int ZANJUTSU_STEEL = 0xD8E0EA;
    static final int TENSA_RED = 0x9A0F12;

    /** Counter Stance: game time until which the stance is up. */
    private static final Map<UUID, Long> COUNTER = new HashMap<>();

    // ================================================================== Soul Reaper: off the sword

    /** Counter Stance: the next melee blow within the window is turned aside and answered ({@link #onIncomingDamage}). */
    static void counterStance(ServerPlayer player, ServerLevel level) {
        COUNTER.put(player.getUUID(), level.getGameTime() + CombatStats.COUNTER_WINDOW_TICKS);
        // COUNTER_GUARD: a blade-glint and a ring at the feet for the stance's window.
        Vfx.play(level, player.position(), VfxKind.COUNTER_GUARD, Vec3.ZERO, 1f, ZANJUTSU_STEEL);
        sound(level, player, SoundEvents.ANVIL_LAND, 0.4f, 1.9f);
    }

    /** Zanjutsu Cut: one heavy cut in front, the sealed blade's (or a bare hand's) technique. */
    static void zanjutsuCut(ServerPlayer player, ServerLevel level) {
        for (LivingEntity target : Techniques.inCone(player, CombatStats.ZANJUTSU_CUT_RANGE, CombatStats.ZANJUTSU_CUT_HALF_ANGLE)) {
            Techniques.hurt(player, target, CombatStats.ZANJUTSU_CUT_DAMAGE);
        }
        // ZANJUTSU_CUT: one heavy steel crescent.
        Vfx.play(level, chest(player), VfxKind.ZANJUTSU_CUT, player.getLookAngle(), 1.1f, ZANJUTSU_STEEL);
        sound(level, player, SoundEvents.PLAYER_ATTACK_STRONG, 1f, 0.7f);
    }

    static boolean hasSenkaTarget(ServerPlayer player, ServerLevel level) {
        return needTarget(player, CombatStats.SENKA_RANGE);
    }

    /** Senka: a flash step to the foe's back and a blow there that slows it. */
    static void senka(ServerPlayer player, ServerLevel level) {
        LivingEntity target = lineTarget(player, CombatStats.SENKA_RANGE);
        if (target == null) {
            PathTechniques.abort();
            return;
        }
        Vec3 start = player.position();
        Vec3 away = target.position().subtract(start).multiply(1, 0, 1);
        Vec3 dir = away.lengthSqr() < 1.0E-4 ? Techniques.flatLook(player) : away.normalize();
        Vec3 behind = target.position().add(dir.scale(target.getBbWidth() / 2 + 0.9));
        AABB box = player.getBoundingBox().move(behind.subtract(start));
        // No room at its back: the nearest footing on the way to it (FlashStep), or no step at all.
        Vec3 to = level.noCollision(player, box) ? behind
                : start.add(FlashStep.offsetOrStay(player, dir, start.distanceTo(target.position()) - (target.getBbWidth() / 2 + 0.6)));
        float yaw = (float) Math.toDegrees(Math.atan2(-(target.getX() - to.x), target.getZ() - to.z));
        player.teleportTo(level, to.x, to.y, to.z, Set.<Relative>of(), yaw, player.getXRot(), false);
        player.resetFallDistance();
        // SENKA_STRIKE: an afterimage along the step, two pierce flashes at the foe's back.
        Vfx.play(level, start, VfxKind.SENKA_STRIKE, to.subtract(start), 1f, ZANJUTSU_STEEL);
        if (Techniques.hurt(player, target, CombatStats.SENKA_DAMAGE)) {
            target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.SENKA_SLOW_TICKS, 1), player);
        }
        sound(level, player, SoundEvents.PLAYER_ATTACK_CRIT, 1f, 1.2f);
    }

    /** Hado 4 Byakurai: a bolt of white lightning from the fingertip, through everything on the line. */
    static void byakurai(ServerPlayer player, ServerLevel level) {
        Vec3 from = player.getEyePosition();
        Vec3 to = Techniques.blockEnd(player, CombatStats.BYAKURAI_RANGE);
        for (LivingEntity target : Techniques.onLine(player, from, to, 0.4)) {
            Techniques.hurt(player, target, CombatStats.BYAKURAI_DAMAGE);
        }
        // KIDO_BYAKURAI: a white lightning line as long as the direction, in Kido white.
        Vfx.play(level, from, VfxKind.KIDO_BYAKURAI, to.subtract(from), 1f, KIDO_WHITE);
        TerrainMarks.byakurai(level, player, from, player.getLookAngle(), CombatStats.BYAKURAI_RANGE);
        sound(level, player, SoundEvents.LIGHTNING_BOLT_IMPACT, 0.8f, 1.8f);
    }

    /** Hado 31 Shakkaho: a red ball of Reiatsu that bursts where it lands. */
    static void shakkaho(ServerPlayer player, ServerLevel level) {
        // Its own projectile: a red ball with a short trail that bursts (SHAKKAHO_TRAIL, SHAKKAHO_IMPACT).
        BleachProjectile ball = Projectiles.shoot(player, ProjectileKind.SHAKKAHO, CombatStats.SHAKKAHO_DAMAGE, CombatStats.SHAKKAHO_SPEED);
        if (ball != null) {
            ball.setBlast(CombatStats.SHAKKAHO_BLAST);
        }
        sound(level, player, SoundEvents.FIRECHARGE_USE, 1f, 0.9f);
    }

    /** Hado 33 Sokatsui: blue fire gathered in the palm, then a wide wave that throws foes back. */
    static void sokatsui(ServerPlayer player, ServerLevel level) {
        // KIDO_CHARGE: the sigil drawn round the palm, in Sokatsui blue.
        Delayed.charge(player, CombatStats.SOKATSUI_CHARGE_TICKS, VfxKind.KIDO_CHARGE, 1.1f, SOKATSUI_BLUE, () -> {
            Vec3 look = player.getLookAngle();
            for (LivingEntity target : Techniques.inCone(player, CombatStats.SOKATSUI_RANGE, CombatStats.SOKATSUI_HALF_ANGLE)) {
                if (Techniques.hurt(player, target, CombatStats.SOKATSUI_DAMAGE)) {
                    Techniques.push(target, target.getDeltaMovement().add(flat(look).scale(CombatStats.SOKATSUI_KNOCKBACK)).add(0, 0.3, 0));
                    target.igniteForSeconds(2);
                }
            }
            // SOKATSUI_WAVE: a wall of blue fire rolling out along the look.
            Vfx.play(level, player.position(), VfxKind.SOKATSUI_WAVE, Techniques.flatLook(player), 1f, SOKATSUI_BLUE);
            TerrainMarks.sokatsui(player, level);
            sound(level, player, SoundEvents.BLAZE_SHOOT, 1f, 0.6f);
        });
    }

    static boolean hasSaiTarget(ServerPlayer player, ServerLevel level) {
        return needTarget(player, CombatStats.SAI_RANGE);
    }

    static boolean hasHainawaTarget(ServerPlayer player, ServerLevel level) {
        return needTarget(player, CombatStats.HAINAWA_RANGE);
    }

    static boolean hasRikujokoroTarget(ServerPlayer player, ServerLevel level) {
        return needTarget(player, CombatStats.RIKUJOKORO_RANGE);
    }

    /** Bakudo 1 Sai: the foe's arms are locked behind its back for a moment. */
    static void sai(ServerPlayer player, ServerLevel level) {
        LivingEntity target = lineTarget(player, CombatStats.SAI_RANGE);
        if (target == null) {
            PathTechniques.abort();
            return;
        }
        bind(player, target, CombatStats.SAI_TICKS, 0.6f);
        sound(level, player, SoundEvents.CHAIN_PLACE, 1f, 1.4f);
    }

    /** Bakudo 4 Hainawa: a rope of light that pulls the foe in and holds it. */
    static void hainawa(ServerPlayer player, ServerLevel level) {
        LivingEntity target = lineTarget(player, CombatStats.HAINAWA_RANGE);
        if (target == null) {
            PathTechniques.abort();
            return;
        }
        Vec3 from = player.getEyePosition();
        // KIDO_ROPE: a gold rope of light thrown along the direction.
        Vfx.play(level, from, VfxKind.KIDO_ROPE, target.getEyePosition().subtract(from), 1f, BAKUDO_GOLD);
        if (Techniques.hurt(player, target, CombatStats.HAINAWA_DAMAGE)) {
            Vec3 pull = player.position().subtract(target.position()).multiply(1, 0, 1);
            if (pull.lengthSqr() > 1.0E-4) {
                Techniques.push(target, pull.normalize().scale(CombatStats.HAINAWA_PULL).add(0, 0.25, 0));
            }
        }
        bind(player, target, CombatStats.HAINAWA_TICKS, 0.8f);
        sound(level, player, SoundEvents.CHAIN_PLACE, 1f, 0.9f);
    }

    /** Bakudo 61 Rikujokoro: six rods of light strike the foe's middle and hold it longest. */
    static void rikujokoro(ServerPlayer player, ServerLevel level) {
        LivingEntity target = lineTarget(player, CombatStats.RIKUJOKORO_RANGE);
        if (target == null) {
            PathTechniques.abort();
            return;
        }
        Techniques.hurt(player, target, CombatStats.RIKUJOKORO_DAMAGE);
        bind(player, target, CombatStats.RIKUJOKORO_TICKS, 1.1f);
        sound(level, player, SoundEvents.AMETHYST_BLOCK_CHIME, 1.2f, 0.6f);
        sound(level, player, SoundEvents.CHAIN_PLACE, 1f, 0.6f);
    }

    // ================================================================== second sword techniques (Technique acts)

    /** Zangetsu Shikai, Rushing Cut: a flash step along the look, cutting everything on the way. */
    static void rushingCut(ServerPlayer player, ServerLevel level) {
        Vec3 start = player.position();
        Vec3 offset = FlashStep.offsetOrStay(player, player.getLookAngle(), CombatStats.RUSHING_CUT_DISTANCE);
        Vec3 chestFrom = chest(player);
        for (LivingEntity target : Techniques.onLine(player, chestFrom, chestFrom.add(player.getLookAngle().scale(offset.length() + 1)), 0.8)) {
            Techniques.hurt(player, target, CombatStats.RUSHING_CUT_DAMAGE);
        }
        player.teleportTo(player.getX() + offset.x, player.getY() + offset.y, player.getZ() + offset.z);
        player.resetFallDistance();
        // RUSHING_CUT along the path, ZANJUTSU_CUT at the end, in Zangetsu blue.
        Vfx.play(level, start, VfxKind.RUSHING_CUT, offset, 1f, ZanpakutoSpirit.ZANGETSU.color());
        Vfx.play(level, chest(player), VfxKind.ZANJUTSU_CUT, player.getLookAngle(), 1.2f, ZanpakutoSpirit.ZANGETSU.color());
        sound(level, player, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, 1.3f);
    }

    /** Tensa Zangetsu, Getsuga Jujisho: two point-blank Getsuga crossing, the second a moment after the first. */
    static void getsugaJujisho(ServerPlayer player, ServerLevel level) {
        Delayed.repeat(0, CombatStats.JUJISHO_GAP_TICKS, 2, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            for (LivingEntity target : Techniques.inCone(player, CombatStats.JUJISHO_RANGE, CombatStats.JUJISHO_HALF_ANGLE)) {
                if (Techniques.hurt(player, target, CombatStats.JUJISHO_DAMAGE) && i == 1) {
                    Techniques.push(target, target.getDeltaMovement().add(flat(player.getLookAngle()).scale(0.9)).add(0, 0.3, 0));
                }
            }
            // JUJISHO_CUT, one per cut, rolled the other way for the second.
            Vec3 look = player.getLookAngle();
            Vfx.play(level, chest(player).add(look.scale(2)), VfxKind.JUJISHO_CUT, i == 0 ? look : look.scale(-1), 0.9f, TENSA_RED);
            TerrainMarks.jujisho(player, level, i);
            sound(level, player, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, i == 0 ? 0.55f : 0.45f);
        });
    }

    /** Hyorinmaru Shikai, Guncho Tsurara: three volleys of icicles in a narrow fan; each slows. */
    static void gunchoTsurara(ServerPlayer player, ServerLevel level) {
        Delayed.repeat(0, CombatStats.TSURARA_INTERVAL, CombatStats.TSURARA_VOLLEYS, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            for (LivingEntity target : Techniques.inCone(player, CombatStats.TSURARA_RANGE, CombatStats.TSURARA_HALF_ANGLE)) {
                if (Techniques.hurt(player, target, CombatStats.TSURARA_DAMAGE)) {
                    target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.TSURARA_SLOW_TICKS, 1), player);
                }
            }
            // TSURARA_VOLLEY: a narrow fan of icicles, in Hyorinmaru blue.
            Vfx.play(level, player.position(), VfxKind.TSURARA_VOLLEY, Techniques.flatLook(player), 1f, ZanpakutoSpirit.HYORINMARU.color());
            sound(level, player, SoundEvents.GLASS_BREAK, 0.6f, 1.6f);
        });
    }

    /** Daiguren Hyorinmaru, Sennen Hyoro: pillars of ice rise round a spot and close on it. */
    static void sennenHyoro(ServerPlayer player, ServerLevel level) {
        Vec3 spot = Techniques.lookSpot(player, CombatStats.SENNEN_HYORO_RANGE);
        // SENNEN_HYORO_MARK: a frost ring and the first ice stubs mark the spot at the press, in Hyorinmaru blue.
        Vfx.play(level, spot, VfxKind.SENNEN_HYORO_MARK, Vec3.ZERO, (float) (CombatStats.SENNEN_HYORO_RADIUS / 2.5), ZanpakutoSpirit.HYORINMARU.color());
        Delayed.charge(player, CombatStats.SENNEN_HYORO_CHARGE_TICKS, VfxKind.ICE_CHARGE, 1.3f, ZanpakutoSpirit.HYORINMARU.color(), () -> {
            for (LivingEntity target : Techniques.around(player, spot, CombatStats.SENNEN_HYORO_RADIUS)) {
                if (Techniques.hurt(player, target, CombatStats.SENNEN_HYORO_DAMAGE)) {
                    Techniques.freeze(player, target, CombatStats.SENNEN_HYORO_FREEZE_TICKS);
                }
            }
            // SENNEN_HYORO_CLOSE: the pillars shoot up and slam shut, in Hyorinmaru blue.
            Vfx.play(level, spot, VfxKind.SENNEN_HYORO_CLOSE, Vec3.ZERO, (float) (CombatStats.SENNEN_HYORO_RADIUS / 2), ZanpakutoSpirit.HYORINMARU.color());
            TerrainMarks.sennenHyoro(level, player, spot, CombatStats.SENNEN_HYORO_RADIUS);
            sound(level, spot, SoundEvents.GLASS_BREAK, 1.2f, 0.5f);
        });
    }

    /** Hakka no Togame, San no Mai: Shirafune: the broken blade re-grown in ice and thrust out along the look. */
    static void shirafune(ServerPlayer player, ServerLevel level) {
        Vec3 from = player.getEyePosition();
        Vec3 to = Techniques.blockEnd(player, CombatStats.SHIRAFUNE_RANGE);
        for (LivingEntity target : Techniques.onLine(player, from, to, 0.5)) {
            if (Techniques.hurt(player, target, CombatStats.SHIRAFUNE_DAMAGE)) {
                target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, CombatStats.TSURARA_SLOW_TICKS, 2), player);
            }
        }
        // SHIRAFUNE_BLADE: the white ice blade extending, in Sode no Shirayuki white.
        Vfx.play(level, from, VfxKind.SHIRAFUNE_BLADE, to.subtract(from), 1f, ZanpakutoSpirit.SODE_NO_SHIRAYUKI.color());
        sound(level, player, SoundEvents.PLAYER_HURT_FREEZE, 1f, 1.2f);
    }

    /** Senbonzakura Shikai, Gokei: the petals close on a spot from every side, three times. */
    static void gokei(ServerPlayer player, ServerLevel level) {
        Vec3 spot = Techniques.lookSpot(player, CombatStats.GOKEI_RANGE);
        Delayed.repeat(0, CombatStats.GOKEI_INTERVAL, CombatStats.GOKEI_HITS, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            for (LivingEntity target : Techniques.around(player, spot, CombatStats.GOKEI_RADIUS)) {
                hurtPetals(player, target, CombatStats.GOKEI_DAMAGE);
            }
            if (i == 0) {
                // GOKEI_SPHERE: a sphere of petals closing in three times, in Senbonzakura pink.
                Vfx.play(level, spot, VfxKind.GOKEI_SPHERE, Vec3.ZERO, (float) CombatStats.GOKEI_RADIUS, ZanpakutoSpirit.SENBONZAKURA.color());
                TerrainMarks.gokei(player, level, spot);
            }
        });
    }

    /** Zabimaru Shikai, Whip Sweep: the extended blade swung in a wide arc that throws foes aside. */
    static void whipSweep(ServerPlayer player, ServerLevel level) {
        Vec3 look = player.getLookAngle();
        for (LivingEntity target : Techniques.inCone(player, CombatStats.WHIP_SWEEP_RANGE, CombatStats.WHIP_SWEEP_HALF_ANGLE)) {
            if (Techniques.hurt(player, target, CombatStats.WHIP_SWEEP_DAMAGE)) {
                Vec3 side = target.position().subtract(player.position()).multiply(1, 0, 1);
                Vec3 push = side.lengthSqr() < 1.0E-4 ? flat(look) : side.normalize();
                Techniques.push(target, target.getDeltaMovement().add(push.scale(CombatStats.WHIP_SWEEP_KNOCKBACK)).add(0, 0.25, 0));
            }
        }
        // WHIP_SWEEP: the segmented blade swung in a wide arc, in Zabimaru red, scaled to the reach.
        Vfx.play(level, chest(player), VfxKind.WHIP_SWEEP, look, (float) (CombatStats.WHIP_SWEEP_RANGE / 3.5), ZanpakutoSpirit.ZABIMARU.color());
        sound(level, player, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, 0.5f);
    }

    /** Hihio Zabimaru, Higa Zekko: the snake's segments fly apart and strike a spot from all sides. */
    static void higaZekko(ServerPlayer player, ServerLevel level) {
        Vec3 spot = Techniques.lookSpot(player, CombatStats.HIGA_ZEKKO_RANGE);
        Delayed.repeat(0, CombatStats.HIGA_ZEKKO_INTERVAL, CombatStats.HIGA_ZEKKO_HITS, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            for (LivingEntity target : Techniques.around(player, spot, CombatStats.HIGA_ZEKKO_RADIUS)) {
                Techniques.hurt(player, target, CombatStats.HIGA_ZEKKO_DAMAGE);
            }
            // HIGA_ZEKKO: bone segments raining on the spot like fangs, in Zabimaru red, one per strike.
            Vfx.play(level, spot.add(0, 1, 0), VfxKind.HIGA_ZEKKO, Vec3.ZERO, 0.8f, ZanpakutoSpirit.ZABIMARU.color());
            TerrainMarks.higaZekko(player, level, spot);
            sound(level, spot, SoundEvents.IRON_GOLEM_ATTACK, 1f, 0.8f + 0.15f * i);
        });
    }

    /** Ryujin Jakka Shikai, Jokaku Enjo: a ring of fire round the wielder; whoever stays inside burns. */
    static void jokakuEnjo(ServerPlayer player, ServerLevel level) {
        Vec3 centre = player.position();
        Delayed.repeat(0, CombatStats.JOKAKU_ENJO_INTERVAL, CombatStats.JOKAKU_ENJO_PULSES, i -> {
            if (!stillThere(player, level)) {
                return;
            }
            for (LivingEntity target : Techniques.around(player, centre.add(0, 1, 0), CombatStats.JOKAKU_ENJO_RADIUS)) {
                if (Techniques.hurt(player, target, CombatStats.JOKAKU_ENJO_DAMAGE)) {
                    target.igniteForSeconds(CombatStats.JOKAKU_ENJO_BURN_SECONDS);
                }
            }
            if (i % 2 == 0) {
                // JOKAKU_ENJO: the wall of flame standing in a ring, renewed every second, in Ryujin Jakka orange.
                Vfx.play(level, centre, VfxKind.JOKAKU_ENJO, Vec3.ZERO, (float) (CombatStats.JOKAKU_ENJO_RADIUS / 3), ZanpakutoSpirit.RYUJIN_JAKKA.color());
                sound(level, centre, SoundEvents.FIRE_AMBIENT, 1.2f, 0.7f);
            }
            if (i == 0) {
                TerrainMarks.jokakuEnjo(player, level, centre);
            }
        });
    }

    /** Zanka no Tachi, North: Tenchi Kaijin: the gathered cut that unmakes everything on its line. */
    static void tenchiKaijin(ServerPlayer player, ServerLevel level) {
        Delayed.charge(player, CombatStats.TENCHI_KAIJIN_CHARGE_TICKS, VfxKind.FIRE_CHARGE, 1.5f, ZanpakutoSpirit.RYUJIN_JAKKA.color(), () -> {
            Vec3 from = chest(player);
            Vec3 to = from.add(player.getLookAngle().scale(CombatStats.TENCHI_KAIJIN_RANGE));
            for (LivingEntity target : Techniques.onLine(player, from, to, CombatStats.TENCHI_KAIJIN_WIDTH)) {
                if (Techniques.hurt(player, target, CombatStats.TENCHI_KAIJIN_DAMAGE)) {
                    target.igniteForSeconds(CombatStats.KYOKUJITSUJIN_BURN_SECONDS);
                }
            }
            // TENCHI_KAIJIN_CUT along the line in Zanka orange, FLAME_IMPACT at its end.
            Vfx.play(level, from, VfxKind.TENCHI_KAIJIN_CUT, to.subtract(from), 1.2f, ZanpakutoSpirit.RYUJIN_JAKKA.color());
            Vfx.play(level, to, VfxKind.FLAME_IMPACT, player.getLookAngle(), 1.4f, ZanpakutoSpirit.RYUJIN_JAKKA.color());
            TerrainMarks.tenchiKaijin(player, level, from, to);
            sound(level, player, SoundEvents.WARDEN_SONIC_BOOM, 1f, 0.5f);
        });
    }

    /** Shinso Shikai, Extending Sweep: the blade shot out to its length and swung sideways. */
    static void extendingSweep(ServerPlayer player, ServerLevel level) {
        for (LivingEntity target : Techniques.inCone(player, CombatStats.EXTENDING_SWEEP_RANGE, CombatStats.EXTENDING_SWEEP_HALF_ANGLE)) {
            Techniques.hurt(player, target, CombatStats.EXTENDING_SWEEP_DAMAGE);
        }
        Vec3 from = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        // EXTENDING_SWEEP at both ends of the arc, in Shinso silver.
        Vfx.play(level, from, VfxKind.EXTENDING_SWEEP, look.yRot(0.5f).scale(CombatStats.EXTENDING_SWEEP_RANGE), 1f, ZanpakutoSpirit.SHINSO.color());
        Vfx.play(level, from, VfxKind.EXTENDING_SWEEP, look.yRot(-0.5f).scale(CombatStats.EXTENDING_SWEEP_RANGE), 1f, ZanpakutoSpirit.SHINSO.color());
        sound(level, player, SoundEvents.PLAYER_ATTACK_SWEEP, 1f, 1.5f);
    }

    static boolean hasNigekiTarget(ServerPlayer player, ServerLevel level) {
        return needTarget(player, CombatStats.NIGEKI_RANGE);
    }

    /** Suzumebachi Shikai, Nigeki Kessatsu: a sting, then a second on the same spot; it hits hard only if the first landed. */
    static void nigekiKessatsu(ServerPlayer player, ServerLevel level) {
        LivingEntity target = lineTarget(player, CombatStats.NIGEKI_RANGE);
        if (target == null) {
            return;
        }
        boolean first = Techniques.hurt(player, target, CombatStats.NIGEKI_FIRST_DAMAGE);
        // NIGEKI_FIRST: the Homonka crest flashes onto the target, in Suzumebachi gold.
        Vfx.play(level, new Vec3(target.getX(), target.getY(0.6), target.getZ()), VfxKind.NIGEKI_FIRST, Vec3.ZERO, 1f, ZanpakutoSpirit.SUZUMEBACHI.color());
        sound(level, player, SoundEvents.PLAYER_ATTACK_CRIT, 1f, 1.8f);
        if (!first) {
            return;
        }
        Delayed.after(CombatStats.NIGEKI_GAP_TICKS, () -> {
            if (!stillThere(player, level) || !target.isAlive() || target.level() != level
                    || target.distanceTo(player) > CombatStats.NIGEKI_RANGE + 1.5) {
                return;
            }
            Techniques.hurt(player, target, CombatStats.NIGEKI_SECOND_DAMAGE);
            // NIGEKI_SECOND: the crest flashes again and bursts, in Suzumebachi gold.
            Vfx.play(level, new Vec3(target.getX(), target.getY(0.6), target.getZ()), VfxKind.NIGEKI_SECOND, Vec3.ZERO, 1f,
                    ZanpakutoSpirit.SUZUMEBACHI.color());
            sound(level, player, SoundEvents.PLAYER_ATTACK_CRIT, 1f, 1.2f);
        });
    }

    /** Jakuho Raikoben, Shunko: Kido and Hakuda burst from the back and shoulders and throw everything near away. */
    static void shunkoStrike(ServerPlayer player, ServerLevel level) {
        Vec3 centre = player.position().add(0, 1, 0);
        for (LivingEntity target : Techniques.around(player, centre, CombatStats.SHUNKO_STRIKE_RADIUS)) {
            if (Techniques.hurt(player, target, CombatStats.SHUNKO_STRIKE_DAMAGE)) {
                Vec3 out = target.position().subtract(player.position()).multiply(1, 0, 1);
                Vec3 dir = out.lengthSqr() < 1.0E-4 ? Techniques.flatLook(player) : out.normalize();
                Techniques.push(target, dir.scale(CombatStats.SHUNKO_STRIKE_KNOCKBACK).add(0, 0.4, 0));
            }
        }
        // SHUNKO_STRIKE: force bursting from the back and shoulders, in Suzumebachi gold.
        Vfx.play(level, player.position(), VfxKind.SHUNKO_STRIKE, Techniques.flatLook(player), 1.2f, ZanpakutoSpirit.SUZUMEBACHI.color());
        TerrainMarks.shunko(player, level);
        sound(level, player, SoundEvents.LIGHTNING_BOLT_IMPACT, 0.8f, 1.4f);
    }

    // ================================================================== the Counter Stance's hook

    /** A melee blow on a player whose Counter Stance is up: turned aside, the attacker cut and thrown back. */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        Long until = COUNTER.get(player.getUUID());
        if (until == null) {
            return;
        }
        ServerLevel level = player.level();
        if (level.getGameTime() > until) {
            COUNTER.remove(player.getUUID());
            return;
        }
        DamageSource source = event.getSource();
        Entity direct = source.getDirectEntity();
        if (!(direct instanceof LivingEntity attacker) || direct != source.getEntity() || attacker == player
                || attacker.distanceTo(player) > CombatStats.ZANJUTSU_CUT_RANGE + 2) {
            return; // only a blow struck in reach is countered, never a shot
        }
        if (CombatHooks.bound(player) || com.bleachmod.core.SpiritPressure.suppressed(player)) {
            COUNTER.remove(player.getUUID());
            return;
        }
        COUNTER.remove(player.getUUID());
        event.setCanceled(true);
        Techniques.hurt(player, attacker, CombatStats.COUNTER_DAMAGE);
        Vec3 back = attacker.position().subtract(player.position()).multiply(1, 0, 1);
        if (back.lengthSqr() > 1.0E-4) {
            Techniques.push(attacker, back.normalize().scale(CombatStats.COUNTER_KNOCKBACK).add(0, 0.3, 0));
        }
        // COUNTER_FLASH where the blow was turned, ZANJUTSU_CUT in steel at the attacker.
        Vfx.play(level, chest(player), VfxKind.COUNTER_FLASH, attacker.position().subtract(player.position()), 1f, ZANJUTSU_STEEL);
        Vfx.play(level, new Vec3(attacker.getX(), attacker.getY(0.6), attacker.getZ()), VfxKind.ZANJUTSU_CUT, back, 1f, ZANJUTSU_STEEL);
        sound(level, player, SoundEvents.ANVIL_LAND, 0.5f, 1.6f);
        sound(level, player, SoundEvents.PLAYER_ATTACK_STRONG, 1f, 0.8f);
    }

    static void forget(Player player) {
        COUNTER.remove(player.getUUID());
    }

    static void clear() {
        COUNTER.clear();
    }

    // ================================================================== shared helpers

    /** The first foe on the look line within {@code range} (stopped by blocks), or null. */
    static @Nullable LivingEntity lineTarget(ServerPlayer player, double range) {
        List<LivingEntity> found = Techniques.onLine(player, player.getEyePosition(), Techniques.blockEnd(player, range), 0.5);
        return found.isEmpty() ? null : found.getFirst();
    }

    /** A check for moves that need a foe in sight: says so and refuses (nothing paid) when there is none. */
    static boolean needTarget(ServerPlayer player, double range) {
        if (lineTarget(player, range) != null) {
            return true;
        }
        player.sendOverlayMessage(Component.translatable("message.bleachmod.no_target"));
        return false;
    }

    /** A hold: the one freeze rule ({@link Techniques#applyFreeze}: bosses only slowed, players 40%), drawn as a bind. */
    static void bind(ServerPlayer player, LivingEntity target, int ticks, float scale) {
        if (!target.isAlive()) {
            return;
        }
        Techniques.applyFreeze(target, ticks, player);
        // KIDO_BIND: gold bands closing round the target (one look for Sai, Hainawa and Rikujokoro).
        Vfx.play(player.level(), new Vec3(target.getX(), target.getY(0.5), target.getZ()), VfxKind.KIDO_BIND, Vec3.ZERO,
                target.getBbHeight() / 2f * scale, BAKUDO_GOLD);
    }

    private static void hurtPetals(ServerPlayer player, LivingEntity target, float amount) {
        Techniques.halfArmor = true;
        try {
            Techniques.hurt(player, target, amount);
        } finally {
            Techniques.halfArmor = false;
        }
    }

    static Vec3 chest(Entity entity) {
        return entity.position().add(0, entity.getBbHeight() * 0.6, 0);
    }

    static Vec3 flat(Vec3 v) {
        Vec3 h = v.multiply(1, 0, 1);
        return h.lengthSqr() < 1.0E-4 ? Vec3.ZERO : h.normalize();
    }

    static boolean stillThere(ServerPlayer player, ServerLevel level) {
        return player.isAlive() && !player.isRemoved() && player.level() == level && !CombatHooks.bound(player)
                && !com.bleachmod.core.SpiritPressure.suppressed(player);
    }

    static void sound(ServerLevel level, ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        level.playSound(null, player.blockPosition(), sound, player.getSoundSource(), volume, pitch);
    }

    static void sound(ServerLevel level, Vec3 at, SoundEvent sound, float volume, float pitch) {
        level.playSound(null, at.x, at.y, at.z, sound, net.minecraft.sounds.SoundSource.PLAYERS, volume, pitch);
    }

    private Arts() {
    }
}
