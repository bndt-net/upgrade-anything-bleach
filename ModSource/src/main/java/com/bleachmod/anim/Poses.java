package com.bleachmod.anim;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatStats;
import com.bleachmod.combat.PathTechnique;
import com.bleachmod.combat.Technique;
import com.bleachmod.combat.ZanpakutoItem;

import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * The server half of the player animations: tells the player and everyone tracking them which {@link Pose} to play.
 * Combat calls it from a few central points only:
 * <ul>
 * <li>{@link #charged} from {@code Delayed.charge}: a wind-up of so many ticks has started;</li>
 * <li>{@link #technique} / {@link #path} right after a technique's act ran: picks the move's pose, as its wind-up if
 * the act started a charge;</li>
 * <li>{@link #play} / {@link #release} / {@link #empowered} / {@link #stop} for the few moves outside those (Shunpo,
 * the Zanpakuto release, an empowered hit, a cancelled charge).</li>
 * </ul>
 * A charge started outside any technique (the mask's Cero) is sent at the end of the tick with the palm. Drawing only:
 * nothing here changes what a move does or when it lands.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class Poses {
    /** Protocol version of {@link PosePayload}; bump when its fields change. */
    private static final String PROTOCOL = "1";

    /** Planted stance of a Shikai and of a Bankai release, in ticks (the release burst plays meanwhile). */
    public static final int SHIKAI_STANCE_TICKS = 14;
    public static final int BANKAI_STANCE_TICKS = 24;
    /** Planted stance of a form entered with a key (Resurreccion, Vollstandig, Fullbring, Blut Vene, Hierro). */
    public static final int FORM_STANCE_TICKS = 18;
    /** How hard the body moves for an ordinary move, a Bankai one, and the biggest ones (Gran Rey Cero, La Muerte). */
    public static final float NORMAL = 1f;
    public static final float STRONG = 1.3f;
    public static final float HUGE = 1.6f;

    /** A move's pose, its first frame's hold (0: the table's) and strength. */
    private record Move(Pose pose, int ticks, float strength) {
    }

    /** Charges started this tick that no technique has claimed yet: player to wind-up ticks. */
    private static final Map<UUID, Pending> PENDING = new HashMap<>();

    private record Pending(ServerPlayer player, int ticks) {
    }

    private Poses() {
    }

    @SubscribeEvent
    static void registerPayloads(RegisterPayloadHandlersEvent event) {
        // The client handler is added by client.anim.AnimClient through RegisterClientPayloadHandlersEvent.
        event.registrar(PROTOCOL).playToClient(PosePayload.TYPE, PosePayload.STREAM_CODEC);
    }

    /**
     * Shows {@code player} doing {@code pose} to themselves and to everyone tracking them. {@code ticks} holds the
     * pose's first frame (0 = its own), {@code strength} 1 for normal. Call on the server.
     */
    public static void play(ServerPlayer player, Pose pose, int ticks, float strength) {
        if (player == null || pose == null || player.isRemoved()) {
            return;
        }
        float s = Float.isFinite(strength) ? Math.clamp(strength, 0f, 2f) : NORMAL;
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player,
                new PosePayload(player.getId(), pose.ordinal(), Math.clamp(ticks, 0, 600), s));
    }

    /** Ends whatever pose is playing (a charge that did not fire). Nothing is sent for a dead player: death ends it. */
    public static void stop(ServerPlayer player) {
        if (player != null && player.isAlive() && !player.isRemoved()) {
            play(player, Pose.NONE, 0, 0f);
        }
    }

    /** From {@code Delayed.charge}: a wind-up of {@code ticks} started; the technique that started it names the pose. */
    public static void charged(ServerPlayer player, int ticks) {
        if (player != null) {
            PENDING.put(player.getUUID(), new Pending(player, ticks));
        }
    }

    /** From {@code Techniques.use}, after the act: a Zanpakuto technique of form {@code form} went off (or began to gather). */
    public static void technique(ServerPlayer player, Technique technique, int form) {
        Move move = of(technique);
        send(player, move, form == ZanpakutoItem.BANKAI ? STRONG : NORMAL);
    }

    /** From {@code PathTechniques.use}, after the act: a path technique went off (or began to gather). */
    public static void path(ServerPlayer player, PathTechnique technique) {
        send(player, of(technique), NORMAL);
    }

    /** A Zanpakuto release to {@code next} (Shikai or Bankai); sealing it plays nothing. */
    public static void release(ServerPlayer player, int next) {
        if (next == ZanpakutoItem.SHIKAI) {
            play(player, Pose.RELEASE, SHIKAI_STANCE_TICKS, NORMAL);
        } else if (next == ZanpakutoItem.BANKAI) {
            play(player, Pose.RELEASE, BANKAI_STANCE_TICKS, HUGE);
        }
    }

    /** An empowered melee hit landed: a heavy punch with a bare hand, else a heavy cut. */
    public static void empowered(ServerPlayer player) {
        play(player, player.getMainHandItem().isEmpty() ? Pose.PUNCH : Pose.CUT_DOWN, 1, STRONG);
    }

    private static void send(ServerPlayer player, @Nullable Move move, float scale) {
        Pending pending = player == null ? null : PENDING.remove(player.getUUID());
        if (pending != null) {
            Pose pose = move == null ? Pose.CHARGE_PALM : move.pose().charged();
            play(player, pose, Math.max(1, pending.ticks()), (move == null ? NORMAL : move.strength()) * scale);
        } else if (move != null) {
            play(player, move.pose(), move.ticks(), move.strength() * scale);
        }
    }

    /** End of the server tick: a charge no technique claimed (the mask's Cero) gathers in the palm. */
    @SubscribeEvent
    static void onServerTick(ServerTickEvent.Post event) {
        if (PENDING.isEmpty()) {
            return;
        }
        List<Pending> left = new ArrayList<>(PENDING.values());
        PENDING.clear();
        for (Pending p : left) {
            play(p.player(), Pose.CHARGE_PALM, Math.max(1, p.ticks()), NORMAL);
        }
    }

    // ------------------------------------------------------------------ which move looks like what

    private static Move move(Pose pose) {
        return new Move(pose, 0, NORMAL);
    }

    private static @Nullable Move of(Technique technique) {
        return switch (technique) {
            case GETSUGA, KYOKUJITSUJIN, GETSUGA_JUJISHO, TENCHI_KAIJIN -> move(Pose.CUT_DOWN);
            case GETSUGA_BLACK -> move(Pose.CHARGE_BLADE_HIGH);
            case RYUSENKA -> move(Pose.CHARGE_BLADE_LOW);
            case ICE_DRAGON, HAKUREN, HOWL, FLAME_WAVE, BUTO, GUNCHO_TSURARA, WHIP_SWEEP, EXTENDING_SWEEP -> move(Pose.CUT_SWEEP);
            case SHOOT_TO_KILL, KAMISHINI_NO_YARI, NAKE, NAKE_BANKAI, FLASH_STING, RUSHING_CUT, SHIRAFUNE,
                 NIGEKI_KESSATSU -> move(Pose.THRUST);
            case HIKOTSU_TAIHO, JAKUHO_RAIKOBEN -> move(Pose.CHARGE_PALM);
            case CHIKASUMI_NO_TATE -> move(Pose.BAKUDO);
            case SHUNKO_STRIKE -> move(Pose.PUNCH);
            case TSUKISHIRO, HAKKA_NO_TOGAME, SCATTER, KAGEYOSHI, SENKEI, RESTRUCTURE, SENNEN_HYORO, GOKEI, HIGA_ZEKKO,
                 JOKAKU_ENJO -> move(Pose.RELEASE);
            default -> move(Pose.CUT_DOWN);
        };
    }

    private static @Nullable Move of(PathTechnique technique) {
        return switch (technique) {
            // the bow's own shots: vanilla already draws the bow
            case HEILIG_PFEIL, SEELE_SCHNEIDER_SHOT, PFEIL_BURST, LICHT_REGEN, LICHT_REGEN_VOLLSTANDIG -> null;
            case HIRENKYAKU, BRINGER_LIGHT, SONIDO, SENKA -> move(Pose.FLASH);
            case BLUT_VENE, HIERRO, SKLAVEREI, HEIZEN -> new Move(Pose.RELEASE, 0, NORMAL);
            case VOLLSTANDIG, CLAD_FULLBRING, COMPLETED_FULLBRING, RESURRECCION -> new Move(Pose.RELEASE, FORM_STANCE_TICKS, HUGE);
            case BRINGER_BLAST, HOLLOW_CERO -> move(Pose.CHARGE_PALM);
            case GRAN_REY_CERO -> new Move(Pose.CHARGE_PALM, 0, HUGE);
            case BRINGER_BLADE, BRINGER_BLAST_COMPLETED, ZANJUTSU_CUT -> move(Pose.CUT_DOWN);
            case SEELE_SLASH -> move(Pose.CUT_SWEEP);
            case SOUL_PULL, DESCORRER, SAI, HAINAWA, RIKUJOKORO, GRITZ, SANKT_ZWINGER -> move(Pose.BAKUDO);
            case BYAKURAI, SHAKKAHO, SOKATSUI -> move(Pose.HADO);
            case HOLLOW_LUNGE, POUNCE -> move(Pose.POUNCE);
            case REND -> move(Pose.REND);
            case BALA, EL_DIRECTO -> move(Pose.PUNCH);
            case LA_MUERTE -> new Move(Pose.PUNCH, 0, HUGE);
            case DIRTY_BOOTS -> move(Pose.STOMP);
            case HOLLOW_ROAR -> move(Pose.ROAR);
            case ACID_SPIT, CERO_DOBLE -> move(Pose.CERO_MOUTH);
            case COUNTER_STANCE -> new Move(Pose.COUNTER, CombatStats.COUNTER_WINDOW_TICKS, NORMAL);
            default -> null;
        };
    }
}
