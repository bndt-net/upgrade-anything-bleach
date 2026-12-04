package com.bleachmod.devtest;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.entity.BleachAnimatable;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Util;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Runs gallery work over many ticks (a per-player queue with a time budget), drives the {@code /test vfx all} loop and
 * the {@code /test anim cycle} loop, and drops gallery entities whose section was cleared while they were unloaded.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class GalleryJobs {
    /** Milliseconds of gallery work per server tick, across all players. */
    private static final long BUDGET_NANOS = 20_000_000L;
    /**
     * Gallery work waits while the server is further behind its tick schedule than this (two ticks). One step can take far
     * longer than the budget (it may generate a chunk), and a server that is late every tick for a minute is shut down by
     * the dedicated server's watchdog, which reads the same clock ({@link MinecraftServer#getNextTickTime()}).
     */
    private static final long MAX_BEHIND_NANOS = 100_000_000L;
    private static final int PROGRESS_EVERY = 10;
    static final int VFX_INTERVAL = 60;
    static final int ANIM_INTERVAL = 80;

    private static final class Job {
        final UUID player;
        final ResourceKey<Level> dimension;
        final ArrayDeque<Steps.Task> tasks;
        final int total;
        final Component done;

        Job(UUID player, ResourceKey<Level> dimension, List<Steps.Task> tasks, Component done) {
            this.player = player;
            this.dimension = dimension;
            this.tasks = new ArrayDeque<>(tasks);
            this.total = Math.max(1, tasks.size());
            this.done = done;
        }
    }

    private static final Map<UUID, Job> JOBS = new HashMap<>();
    private static final Map<UUID, Loop> VFX_LOOPS = new HashMap<>();
    private static final Map<UUID, Loop> ANIM_LOOPS = new HashMap<>();
    /** While a structure is being placed: tag entities it spawns (guards) with this run. */
    static @Nullable Long captureRun;
    /** Set by a step that is waiting for something (a game test, chunks loading): its job is left alone until next tick. */
    static boolean pause;
    private static @Nullable Job current;
    private static @Nullable MinecraftServer server;

    private static final class Loop {
        int step;
        long next;
    }

    static boolean busy(UUID player) {
        return JOBS.containsKey(player);
    }

    static void start(ServerPlayer player, ResourceKey<Level> dimension, List<Steps.Task> tasks, Component done) {
        JOBS.put(player.getUUID(), new Job(player.getUUID(), dimension, tasks, done));
    }

    static void cancel(UUID player) {
        JOBS.remove(player);
        VFX_LOOPS.remove(player);
        ANIM_LOOPS.remove(player);
    }

    /** Sends a chat line to the player whose job is running right now. */
    static void tellCurrent(Component message) {
        Job job = current;
        if (job != null && server != null) {
            ServerPlayer p = server.getPlayerList().getPlayer(job.player);
            if (p != null) {
                p.sendSystemMessage(message);
            }
        }
    }

    @SubscribeEvent
    public static void onTick(ServerTickEvent.Post event) {
        MinecraftServer srv = event.getServer();
        server = srv;
        long tick = srv.getTickCount();
        if (Util.getNanos() - srv.getNextTickTime() > MAX_BEHIND_NANOS) {
            // A late server only makes up one tick length per tick, so the queue waits for as long as that takes.
            loops(srv, tick);
            return;
        }
        long started = System.nanoTime();
        Iterator<Job> it = JOBS.values().iterator();
        while (it.hasNext()) {
            Job job = it.next();
            ServerLevel level = srv.getLevel(job.dimension);
            if (level == null) {
                it.remove();
                continue;
            }
            current = job;
            try {
                while (!job.tasks.isEmpty() && System.nanoTime() - started < BUDGET_NANOS) {
                    Steps.Task task = job.tasks.peek();
                    ServerLevel where = task.dimension() == null ? level : srv.getLevel(task.dimension());
                    if (where == null || task.step().run(where)) {
                        job.tasks.poll();
                    }
                    if (pause) {
                        pause = false;
                        break;
                    }
                }
            } catch (RuntimeException e) {
                BleachMod.LOGGER.error("Gallery job failed", e);
                job.tasks.clear();
            } finally {
                current = null;
            }
            ServerPlayer player = srv.getPlayerList().getPlayer(job.player);
            if (job.tasks.isEmpty()) {
                it.remove();
                if (player != null) {
                    player.sendOverlayMessage(job.done);
                    player.sendSystemMessage(job.done);
                }
            } else if (player != null && tick % PROGRESS_EVERY == 0) {
                int pct = 100 * (job.total - job.tasks.size()) / job.total;
                player.sendOverlayMessage(Component.translatable("message.bleachmod.devtest.progress", pct, job.tasks.peek().label()));
            }
        }
        loops(srv, tick);
    }

    // ------------------------------------------------------------------ vfx and animation loops

    static void startVfxLoop(UUID player) {
        Loop loop = new Loop();
        VFX_LOOPS.put(player, loop);
    }

    static boolean stopVfxLoop(UUID player) {
        return VFX_LOOPS.remove(player) != null;
    }

    static void startAnimLoop(UUID player) {
        ANIM_LOOPS.put(player, new Loop());
    }

    static boolean stopAnimLoop(UUID player) {
        return ANIM_LOOPS.remove(player) != null;
    }

    private static void loops(MinecraftServer srv, long tick) {
        GalleryData data = null;
        for (Iterator<Map.Entry<UUID, Loop>> it = VFX_LOOPS.entrySet().iterator(); it.hasNext();) {
            Map.Entry<UUID, Loop> e = it.next();
            Loop loop = e.getValue();
            if (tick < loop.next) {
                continue;
            }
            ServerPlayer player = srv.getPlayerList().getPlayer(e.getKey());
            data = data == null ? GalleryData.get(srv) : data;
            GalleryData.Gallery g = data.gallery(e.getKey());
            GalleryData.Section vfx = g == null ? null : g.sections().get("vfx");
            ServerLevel level = g == null ? null : srv.getLevel(g.dimension());
            if (player == null || vfx == null || level == null || vfx.pads().isEmpty()) {
                it.remove();
                continue;
            }
            GalleryData.Pad pad = vfx.pads().get(loop.step % vfx.pads().size());
            play(level, pad, g.forward());
            player.sendOverlayMessage(padName(pad));
            loop.step++;
            loop.next = tick + VFX_INTERVAL;
        }
        for (Iterator<Map.Entry<UUID, Loop>> it = ANIM_LOOPS.entrySet().iterator(); it.hasNext();) {
            Map.Entry<UUID, Loop> e = it.next();
            Loop loop = e.getValue();
            if (tick < loop.next) {
                continue;
            }
            ServerPlayer player = srv.getPlayerList().getPlayer(e.getKey());
            if (player == null) {
                it.remove();
                continue;
            }
            int played = 0;
            for (Entity mob : galleryMobs(srv, e.getKey())) {
                List<String> anims = animations(mob);
                if (!anims.isEmpty() && showcase(mob, anims.get(loop.step % anims.size()))) {
                    played++;
                }
            }
            if (played == 0) {
                player.sendSystemMessage(Component.translatable("message.bleachmod.devtest.anim_none"));
                it.remove();
                continue;
            }
            player.sendOverlayMessage(Component.translatable("message.bleachmod.devtest.anim_step", loop.step + 1, played));
            loop.step++;
            loop.next = tick + ANIM_INTERVAL;
        }
    }

    static Component padName(GalleryData.Pad pad) {
        String color = GalleryPlan.colorName(pad.color());
        Component name = Component.literal(pad.kind().toLowerCase(java.util.Locale.ROOT));
        return color.isEmpty() ? Component.translatable("message.bleachmod.devtest.vfx_play", name)
                : Component.translatable("message.bleachmod.devtest.vfx_play_color", name, Component.translatable("sign.bleachmod.devtest.color." + color));
    }

    /** Plays a pad's effect: travelling kinds go along the row, the rest face the walkway. */
    static boolean play(ServerLevel level, GalleryData.Pad pad, Direction forward) {
        VfxKind kind;
        try {
            kind = VfxKind.valueOf(pad.kind());
        } catch (IllegalArgumentException e) {
            return false;
        }
        Direction right = forward.getClockWise();
        Vec3 along = new Vec3(right.getStepX(), 0, right.getStepZ());
        Vec3 facing = new Vec3(-forward.getStepX(), 0, -forward.getStepZ());
        String n = kind.name();
        boolean travels = n.contains("IMPACT") || n.contains("TRAIL") || n.contains("SLASH") || n.contains("SHUNPO") || n.contains("CHARGE");
        Vec3 pos = new Vec3(pad.pos().getX() + 0.5, pad.pos().getY() + 1.5, pad.pos().getZ() + 0.5);
        if (n.contains("TRAIL")) {
            pos = pos.subtract(along.scale(1.5));
        }
        Vfx.play(level, pos, kind, travels ? along : facing, 1f, pad.color());
        return true;
    }

    // ------------------------------------------------------------------ mob showcase hooks (looked up at run time)

    /** Loaded gallery mobs of the player's mobs section. */
    static List<Entity> galleryMobs(MinecraftServer srv, UUID player) {
        GalleryData.Gallery g = GalleryData.get(srv).gallery(player);
        GalleryData.Section mobs = g == null ? null : g.sections().get("mobs");
        ServerLevel level = g == null ? null : srv.getLevel(g.dimension());
        if (mobs == null || level == null) {
            return List.of();
        }
        String tag = Steps.runTag(mobs.run());
        List<Entity> out = new ArrayList<>();
        for (BoundingBox b : mobs.boxes()) {
            out.addAll(level.getEntities((Entity) null, AABB.of(b), e -> e.entityTags().contains(tag) && e instanceof net.minecraft.world.entity.Mob));
        }
        return out;
    }

    /** The mob's {@code showcaseAnimations()} list, or empty if it is not a {@link BleachAnimatable}. */
    static List<String> animations(Entity mob) {
        if (!(mob instanceof BleachAnimatable a)) {
            return List.of();
        }
        try {
            List<String> list = a.showcaseAnimations();
            return list == null ? List.of() : list;
        } catch (RuntimeException ex) {
            BleachMod.LOGGER.warn("showcaseAnimations failed on {}", mob, ex);
            return List.of();
        }
    }

    static boolean hasShowcase(Entity mob) {
        return mob instanceof BleachAnimatable;
    }

    /** Calls the mob's {@code showcase(String)} and shows the animation in its name tag. */
    static boolean showcase(Entity mob, String animation) {
        if (!(mob instanceof BleachAnimatable a)) {
            return false;
        }
        try {
            a.showcase(animation);
            mob.setCustomName(animation == null || animation.isEmpty() ? mob.getType().getDescription()
                    : mob.getType().getDescription().copy().append(" [" + animation + "]"));
            return true;
        } catch (RuntimeException ex) {
            BleachMod.LOGGER.warn("showcase({}) failed on {}", animation, mob, ex);
            return false;
        }
    }

    /** Every animation name the loaded gallery mobs offer. */
    static Set<String> allAnimations(MinecraftServer srv, UUID player) {
        Set<String> out = new LinkedHashSet<>();
        for (Entity mob : galleryMobs(srv, player)) {
            out.addAll(animations(mob));
        }
        return out;
    }

    // ------------------------------------------------------------------ entity bookkeeping

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (!(event.getLevel() instanceof ServerLevel level)) {
            return;
        }
        Entity entity = event.getEntity();
        Long capture = captureRun;
        if (capture != null && !(entity instanceof Player)) {
            entity.addTag(Steps.TAG);
            entity.addTag(Steps.runTag(capture));
            return;
        }
        if (!entity.entityTags().contains(Steps.TAG)) {
            return;
        }
        Long run = Steps.runOf(entity);
        if (run == null || !GalleryData.get(level.getServer()).isActive(run)) {
            event.setCanceled(true);
        }
    }

    private GalleryJobs() {
    }
}
