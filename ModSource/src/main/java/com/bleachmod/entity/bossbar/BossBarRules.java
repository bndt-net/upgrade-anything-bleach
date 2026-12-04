package com.bleachmod.entity.bossbar;

import com.bleachmod.entity.SpiritSense;

import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;

/**
 * Who sees a boss bar, and how a bar names its boss so the client can draw it in the boss's own style. Server side,
 * shared by every bar of the mod (Espada, captains, Vasto Lordes, encounters, the pit, field bosses).
 *
 * <p><b>How the client knows the boss.</b> A bar's name is the boss's {@link Entity#getDisplayName() display name},
 * which already carries a {@link HoverEvent.ShowEntity} with the entity type and UUID. The client reads the type for
 * the style and the UUID to find the entity (phase). Nothing else is sent, and since the vanilla boss-event packet
 * carries it, it survives relog and dimension change. A bar whose name is not the display name (the pit champion,
 * a field boss) wraps it in a translatable whose key names the context ({@link #CONTEXT_PREFIX}) or tags its own
 * component with {@link #tagged}.
 */
public final class BossBarRules {
    /** A player sees a bar from this far when the boss is in sight, its target, or recently hurt by them. */
    public static final double SHOW_RANGE = 40;
    /** Closer than this the bar shows without line of sight (pillars, corners). */
    public static final double CLOSE_RANGE = 16;
    /** Once shown, the bar stays until the player is farther than this (no flicker behind cover). */
    public static final double KEEP_RANGE = 64;
    /** Translation key prefix of a bar name that wraps the display name with a context ("field", "tide"). Value "%s". */
    public static final String CONTEXT_PREFIX = "bossbar.bleachmod.context.";

    private BossBarRules() {
    }

    /**
     * True if this player is in the fight with this boss: same level, within range, and (for a Hollow) able to sense
     * it. Creative and spectating players always count as sensing it. A player already shown the bar keeps it up to
     * {@link #KEEP_RANGE}; a new one needs {@link #SHOW_RANGE} and line of interest (close, sight, target or attacker).
     */
    public static boolean wants(ServerBossEvent bar, LivingEntity boss, ServerPlayer p) {
        if (boss.isRemoved() || p.level() != boss.level() || p.isRemoved()) return false;
        if (!p.isAlive() && !p.isSpectator()) return false;
        boolean free = p.isCreative() || p.isSpectator();
        if (!free && SpiritSense.isHollow(boss) && !SpiritSense.senses(boss, p)) return false;
        double d2 = p.distanceToSqr(boss);
        if (bar.getPlayers().contains(p)) return d2 <= KEEP_RANGE * KEEP_RANGE;
        if (d2 > SHOW_RANGE * SHOW_RANGE) return false;
        if (d2 <= CLOSE_RANGE * CLOSE_RANGE) return true;
        if (boss instanceof Mob m && m.getTarget() == p) return true;
        if (boss.getLastHurtByMob() == p) return true;
        return boss.hasLineOfSight(p);
    }

    /** Adds or removes each candidate by {@link #wants}. Call about once a second. */
    public static void sync(ServerBossEvent bar, LivingEntity boss, Iterable<ServerPlayer> candidates) {
        for (ServerPlayer p : candidates) {
            if (wants(bar, boss, p)) bar.addPlayer(p);
            else bar.removePlayer(p);
        }
    }

    /**
     * Keeps the bar's name equal to the boss's display name (custom names, and the UUID in its hover after a reload:
     * a bar made in the constructor holds the pre-load UUID). Sends nothing when unchanged.
     */
    public static void refreshName(ServerBossEvent bar, Entity boss) {
        bar.setName(boss.getDisplayName());
    }

    /** {@code shown} with the boss's entity hover on its root, so the client can find the boss behind any bar name. */
    public static MutableComponent tagged(Component shown, Entity boss) {
        HoverEvent hover = new HoverEvent.ShowEntity(new HoverEvent.EntityTooltipInfo(boss.getType(), boss.getUUID(), boss.getName()));
        return shown.copy().withStyle(s -> s.withHoverEvent(hover));
    }

    /** A bar name for a boss in a context ("field", "tide"): the display name wrapped in {@link #CONTEXT_PREFIX}{@code context}. */
    public static MutableComponent inContext(String context, Entity boss) {
        return tagged(Component.translatable(CONTEXT_PREFIX + context, boss.getDisplayName()), boss);
    }
}
