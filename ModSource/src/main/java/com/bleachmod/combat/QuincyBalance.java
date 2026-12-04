package com.bleachmod.combat;

import com.bleachmod.progression.Progression;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

/**
 * The balance of souls (Design/Paths.md): a Quincy who destroys more than 30 Hollows in one in-game day makes Hollow
 * spawns near them rise by 50% for a day. The Entity lane multiplies its Hollow spawn chance by
 * {@link #spawnMultiplier}.
 */
public final class QuincyBalance {
    /**
     * Hollow spawn multiplier at {@code pos}: {@link PathStats#BALANCE_SPAWN_MULTIPLIER} if a Quincy who upset the
     * balance is within {@link PathStats#BALANCE_RADIUS} blocks, else 1. Call on the server.
     */
    public static float spawnMultiplier(ServerLevel level, BlockPos pos) {
        long now = level.getGameTime();
        Vec3 at = Vec3.atCenterOf(pos);
        double reach = PathStats.BALANCE_RADIUS * PathStats.BALANCE_RADIUS;
        for (ServerPlayer player : level.players()) {
            if (player.position().distanceToSqr(at) <= reach && CombatAttachments.get(player).balanceUntil() > now) {
                return PathStats.BALANCE_SPAWN_MULTIPLIER;
            }
        }
        return 1f;
    }

    /** A Quincy destroyed a Hollow: counts toward today's tally, and tips the balance past the limit. */
    static void onHollowDestroyed(ServerPlayer player) {
        if (!Progression.get(player).isQuincy()) {
            return;
        }
        long now = player.level().getGameTime();
        PathData data = CombatAttachments.get(player);
        boolean newDay = now - data.dayStart() >= PathStats.DAY_TICKS || now < data.dayStart();
        int kills = (newDay ? 0 : data.dayKills()) + 1;
        data = data.withDay(newDay ? now : data.dayStart(), kills);
        if (kills > PathStats.BALANCE_KILLS_PER_DAY && data.balanceUntil() <= now) {
            data = data.withBalanceUntil(now + PathStats.DAY_TICKS);
            player.sendSystemMessage(net.minecraft.network.chat.Component.translatable("message.bleachmod.quincy.balance_tipped")
                    .withStyle(net.minecraft.ChatFormatting.DARK_RED));
        }
        CombatAttachments.set(player, data);
    }

    private QuincyBalance() {
    }
}
