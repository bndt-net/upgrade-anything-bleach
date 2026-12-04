package com.bleachmod.combat;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.charm.Charms;
import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/**
 * The Substitute Badge's Hollow sense (Design/Expansion.md section 3), server side. Once a second, for each player
 * with the badge in the inventory or a charm slot: the nearest Hollow within 64 blocks is sent to that player only
 * ({@link HollowSensePayload}); the badge rattles when a new Hollow comes into range, at most once every 20 s.
 */
final class HollowSense {
    private record State(Set<UUID> inRange, long lastRattle, boolean shown) {
    }

    private static final Map<UUID, State> STATES = new HashMap<>();

    static void registerPayloads(RegisterPayloadHandlersEvent event) {
        event.registrar("1").playToClient(HollowSensePayload.TYPE, HollowSensePayload.STREAM_CODEC);
    }

    /** The badge counts in a charm slot or anywhere in the inventory. */
    static boolean hasBadge(Player player) {
        return Paths.carries(player, CombatItems.SUBSTITUTE_BADGE.get()) || Charms.has(player, CombatItems.SUBSTITUTE_BADGE.get());
    }

    /** Hollows within {@code range} of the player, alive. */
    static List<LivingEntity> hollowsNear(Player player, double range) {
        return player.level().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range),
                e -> e.isAlive() && e.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS) && e.distanceTo(player) <= range);
    }

    static void tick(ServerPlayer player) {
        if (player.tickCount % CombatStats.BADGE_CHECK_INTERVAL != 0) {
            return;
        }
        UUID id = player.getUUID();
        State state = STATES.get(id);
        // Reikaku (Stances.sense) shows the nearest-Hollow marker as the badge does; only the badge rattles.
        boolean badge = hasBadge(player);
        if (!(badge || Stances.sense(player)) || player.isSpectator()) {
            if (state != null && state.shown()) {
                PacketDistributor.sendToPlayer(player, new HollowSensePayload(HollowSensePayload.NONE, 0, 0f));
            }
            STATES.remove(id);
            return;
        }
        List<LivingEntity> hollows = hollowsNear(player, CombatStats.BADGE_SENSE_RANGE);
        Set<UUID> now = new HashSet<>();
        LivingEntity nearest = null;
        double best = Double.MAX_VALUE;
        for (LivingEntity hollow : hollows) {
            now.add(hollow.getUUID());
            double d = hollow.distanceToSqr(player);
            if (d < best) {
                best = d;
                nearest = hollow;
            }
        }
        long time = player.level().getGameTime();
        long lastRattle = state == null ? Long.MIN_VALUE / 2 : state.lastRattle();
        boolean newcomer = false;
        for (UUID hollow : now) {
            if (state == null || !state.inRange().contains(hollow)) {
                newcomer = true;
                break;
            }
        }
        if (badge && newcomer && (time - lastRattle >= CombatStats.BADGE_RATTLE_INTERVAL || time < lastRattle)) {
            lastRattle = time;
            player.level().playSound(null, player.blockPosition(), SoundEvents.CHAIN_HIT, player.getSoundSource(), 1f, 1.4f);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.badge_rattle").withStyle(ChatFormatting.RED));
        }
        if (nearest != null) {
            double distance = Math.sqrt(best);
            int band = distance < CombatStats.BADGE_BAND_NEAR ? HollowSensePayload.NEAR
                    : distance < CombatStats.BADGE_BAND_MID ? HollowSensePayload.MID : HollowSensePayload.FAR;
            double dx = nearest.getX() - player.getX();
            double dz = nearest.getZ() - player.getZ();
            float yaw = (float) (Mth.atan2(-dx, dz) * Mth.RAD_TO_DEG);
            PacketDistributor.sendToPlayer(player, new HollowSensePayload(band, Math.max(1, ModKeys.tierOf(nearest)), yaw));
        } else if (state != null && state.shown()) {
            PacketDistributor.sendToPlayer(player, new HollowSensePayload(HollowSensePayload.NONE, 0, 0f));
        }
        STATES.put(id, new State(now, lastRattle, nearest != null));
    }

    static void forget(Player player) {
        STATES.remove(player.getUUID());
    }

    private HollowSense() {
    }
}
