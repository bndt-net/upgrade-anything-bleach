package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * The Reiatsu Goggles at work (Design/MobAttacks.md section 6), server side. While any player wears them on the head,
 * awakened or not and on any path:
 * <ul>
 *   <li>Sight: Hollows and Plus souls are sent to them ({@link CombatHooks#seesSpirits}, asked by
 *       {@code entity.SpiritSense.aware}). Sight only; contact and being noticed are unchanged.</li>
 *   <li>Auras: Reikaku's view ({@link Stances#render}) every {@link CombatStats#SENSE_INTERVAL} ticks with no key and
 *       no cost, read by the true rating, so a hidden presence still shows (in a pale colour). A wearer who also has
 *       Reikaku open gets that one pass, not two.</li>
 *   <li>Readout: every {@link CombatStats#GOGGLES_READ_INTERVAL} ticks the living thing looked at within
 *       {@link CombatStats#GOGGLES_READ_RANGE} blocks (blocks stop the look) is read and sent to the wearer alone
 *       ({@link GogglesReadPayload}), only when the reading changes.</li>
 * </ul>
 * Nothing is saved: the last reading sent is kept per player only to avoid sending it again.
 */
public final class Goggles {
    /** The reading last sent to each wearer (absent: nothing has been sent, or the "nothing" reading was). */
    private static final Map<UUID, GogglesReadPayload> SENT = new HashMap<>();

    /** True while this player wears the goggles on the head. Both sides. */
    public static boolean worn(Player player) {
        return player.getItemBySlot(EquipmentSlot.HEAD).is(CombatItems.REIATSU_GOGGLES.get());
    }

    static void registerPayloads(RegisterPayloadHandlersEvent event) {
        event.registrar("1").playToClient(GogglesReadPayload.TYPE, GogglesReadPayload.STREAM_CODEC);
    }

    // ------------------------------------------------------------------ the true reading

    /**
     * The being's real spiritual pressure, what the goggles show: hiding it (sneaking, a Gigai charm), Sekkiseki and
     * cuffs do not lower it. A player with a role reads by the rating formula (at least 1); anyone else by the larger
     * of latent Reiatsu and, in the pack, the rating of their own path ({@link SpiritPressure#outsideRating}). A Hollow
     * or Plus soul is at least 1; any other mob its registered or default rating (a plain animal 0).
     */
    public static int trueRating(LivingEntity entity) {
        if (entity instanceof Player player) {
            SoulData data = Progression.get(player);
            if (data.isAwakened()) {
                return Math.max(1, SpiritPressure.playerRating(data));
            }
            return Math.max(0, Math.max(SpiritPressure.latent(player), SpiritPressure.outsideRating.applyAsInt(player)));
        }
        int rating = SpiritPressure.mobRating(entity.getType());
        boolean spirit = entity.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS)
                || entity.getType().builtInRegistryHolder().is(ModKeys.PLUS_SOULS);
        return spirit ? Math.max(1, rating) : Math.max(0, rating);
    }

    /** True while the being's pressure is masked to everyone else: cuffed, or a player hiding or sealed. */
    public static boolean hidden(LivingEntity entity) {
        if (CombatHooks.bound(entity)) {
            return true;
        }
        return entity instanceof Player player && (SpiritPressure.hidesPressure(player) || SpiritPressure.suppressed(player));
    }

    /** The class word for a rating: -1 none, 0 Faint, 1 Present, 2 Heavy, 3 Crushing, 4 Overwhelming. */
    public static int word(int rating) {
        if (rating <= 0) {
            return -1;
        }
        if (rating >= CombatStats.GOGGLES_OVERWHELMING) {
            return 4;
        }
        if (rating >= CombatStats.GOGGLES_CRUSHING) {
            return 3;
        }
        if (rating >= CombatStats.GOGGLES_HEAVY) {
            return 2;
        }
        return rating >= CombatStats.GOGGLES_PRESENT ? 1 : 0;
    }

    // ------------------------------------------------------------------ every tick

    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        if (!worn(player) || !player.isAlive() || player.isSpectator()) {
            GogglesReadPayload last = SENT.remove(player.getUUID());
            if (last != null) {
                PacketDistributor.sendToPlayer(player, GogglesReadPayload.NONE);
            }
            return;
        }
        // Reikaku open as well: its own pass already reads true while the goggles are on (Stances.tickStances).
        if (player.tickCount % CombatStats.SENSE_INTERVAL == 0 && !Stances.sense(player)) {
            Stances.render(player, player.level(), true);
        }
        if (player.tickCount % CombatStats.GOGGLES_READ_INTERVAL == 0) {
            read(player);
        }
    }

    private static void read(ServerPlayer player) {
        HitResult hit = ProjectileUtil.getHitResultOnViewVector(player,
                e -> e instanceof LivingEntity living && living.isAlive() && !living.isSpectator()
                        && !(living instanceof net.minecraft.world.entity.decoration.ArmorStand)
                        && living.getRootVehicle() != player.getRootVehicle()
                        && SpiritPressure.perceives.test(player, living),
                CombatStats.GOGGLES_READ_RANGE);
        GogglesReadPayload next = GogglesReadPayload.NONE;
        if (hit instanceof EntityHitResult entityHit && entityHit.getEntity() instanceof LivingEntity target) {
            int rating = trueRating(target);
            next = new GogglesReadPayload(target.getId(), rating, word(rating), rating > 0 && hidden(target));
        }
        GogglesReadPayload last = SENT.get(player.getUUID());
        if (next.equals(last) || last == null && next.equals(GogglesReadPayload.NONE)) {
            return;
        }
        PacketDistributor.sendToPlayer(player, next);
        if (next.equals(GogglesReadPayload.NONE)) {
            SENT.remove(player.getUUID());
        } else {
            SENT.put(player.getUUID(), next);
        }
    }

    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        SENT.remove(event.getEntity().getUUID());
    }

    /** Static state outlives a world in single player. */
    static void clearAll() {
        SENT.clear();
    }

    private Goggles() {
    }
}
