package com.bleachmod.entity.bossbar;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.entity.Encounters;
import com.bleachmod.entity.HollowEntity;
import com.bleachmod.entity.HollowKind;
import com.bleachmod.entity.NpcEntity;
import com.bleachmod.entity.NpcKind;
import com.bleachmod.entity.VastoLordeEntity;
import com.bleachmod.world.WorldHooks;

import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Boss bars for the strong mobs that have none of their own: the field bosses (Grand Fisher, Hooleer, Runuganga),
 * Jidanbo when he fights a trespasser, and the Adjuchas that lead packs during a Hollow tide. A bar starts when the mob
 * targets a player or is hurt by one, shows only to players in the fight ({@link BossBarRules#wants}), and ends when
 * the mob dies or nobody has been in the fight for {@link #IDLE_SECONDS}. A player who already sees the mob's
 * first-encounter bar ({@link Encounters}) is not shown this one. Server side; nothing saved (a reload simply starts
 * a new bar on the next blow).
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class FieldBossBars {
    /** Hollows that always fight with a bar. */
    public static final Set<HollowKind> FIELD_HOLLOWS = Set.of(HollowKind.GRAND_FISHER, HollowKind.HOOLEER, HollowKind.RUNUGANGA);
    /** A bar with no one in the fight and no target ends after this many seconds. */
    public static final int IDLE_SECONDS = 15;

    private static final class Tracked {
        final LivingEntity mob;
        final ServerBossEvent bar;
        final String context;
        int idleSeconds;

        Tracked(LivingEntity mob, String context) {
            this.mob = mob;
            this.context = context;
            this.bar = new ServerBossEvent(UUID.randomUUID(), BossBarRules.inContext(context, mob), BossEvent.BossBarColor.RED,
                    BossEvent.BossBarOverlay.PROGRESS);
        }
    }

    /** By mob UUID. */
    private static final Map<UUID, Tracked> ACTIVE = new HashMap<>();

    private FieldBossBars() {
    }

    /** The context of a mob that should carry a field bar ("field" or "tide"), or null. */
    static @Nullable String context(LivingEntity e) {
        if (e instanceof HollowEntity h) {
            if (h instanceof VastoLordeEntity || !h.kind().isHollow() || h.isShowcase() || h.isPit() || h.isSummoned()) return null;
            if (FIELD_HOLLOWS.contains(h.kind())) return "field";
            if (h.kind().tier == 3 && WorldHooks.tideActive(h.level())) return "tide";
            return null;
        }
        if (e instanceof NpcEntity n && n.kind() == NpcKind.JIDANBO && !n.isNoAi()) return "field";
        return null;
    }

    private static void engage(LivingEntity mob) {
        if (!(mob.level() instanceof ServerLevel level) || !mob.isAlive() || ACTIVE.containsKey(mob.getUUID())) return;
        String context = context(mob);
        if (context == null) return;
        Tracked t = new Tracked(mob, context);
        ACTIVE.put(mob.getUUID(), t);
        sync(t, level.getServer());
    }

    private static void sync(Tracked t, MinecraftServer server) {
        LivingEntity mob = t.mob;
        t.bar.setName(BossBarRules.inContext(t.context, mob));
        int present = 0;
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            boolean in = BossBarRules.wants(t.bar, mob, p);
            if (in) present++;
            // The encounter bar already shows this fight to its first-timers.
            if (in && !Encounters.showsBarTo(mob, p)) t.bar.addPlayer(p);
            else t.bar.removePlayer(p);
        }
        boolean fighting = mob instanceof Mob m && m.getTarget() != null;
        t.idleSeconds = present > 0 || fighting ? 0 : t.idleSeconds + 1;
    }

    // ------------------------------------------------------------------ events (game bus)

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onChangeTarget(LivingChangeTargetEvent event) {
        if (!event.getEntity().level().isClientSide() && event.getNewAboutToBeSetTarget() instanceof ServerPlayer) engage(event.getEntity());
    }

    @SubscribeEvent
    public static void onDamagePost(LivingDamageEvent.Post event) {
        if (!event.getEntity().level().isClientSide() && event.getSource().getEntity() instanceof ServerPlayer) engage(event.getEntity());
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event) {
        if (ACTIVE.isEmpty()) return;
        MinecraftServer server = event.getServer();
        boolean second = server.getTickCount() % 20 == 0;
        for (Iterator<Tracked> it = ACTIVE.values().iterator(); it.hasNext(); ) {
            Tracked t = it.next();
            LivingEntity mob = t.mob;
            if (mob.isRemoved()) {
                t.bar.removeAllPlayers();
                it.remove();
                continue;
            }
            t.bar.setProgress(mob.isAlive() ? Math.clamp(mob.getHealth() / mob.getMaxHealth(), 0f, 1f) : 0f);
            if (!mob.isAlive() || !second) continue; // a dying mob keeps its audience until it is removed
            sync(t, server);
            if (t.idleSeconds >= IDLE_SECONDS) {
                t.bar.removeAllPlayers();
                it.remove();
            }
        }
    }

    @SubscribeEvent
    public static void onServerStopping(ServerStoppingEvent event) {
        for (Tracked t : ACTIVE.values()) t.bar.removeAllPlayers();
        ACTIVE.clear();
    }
}
