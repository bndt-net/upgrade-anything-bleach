package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.jspecify.annotations.Nullable;

/**
 * The Proving Pit (Design/Expansion.md 21.2), as a service for the Structure lane's gong block: ringing the gong with a
 * Kan offering starts a tier (I..V) of five waves around it; the fifth is a named champion with a boss bar. Everyone
 * inside the arena when it starts fights; nobody leaves the arena (they are pushed back); the run ends when the champion
 * falls (rewards dropped at the gong) or when every fighter has died, left or logged out (all Hollows cleared). Tiers
 * unlock in order per player; the first clear of a tier each real day pays double Kan and always a relic. Runs are in
 * memory: a restart clears them and their Hollows. All numbers are in {@link PitStats}.
 *
 * <p>Gong block call: {@code player.sendOverlayMessage(ProvingPit.start(player, gongPos, ProvingPit.nextTier(player)))}.
 */
public final class ProvingPit {
    /** Entity tag on every Hollow of a pit run. */
    public static final String PIT_TAG = "bleachmod.pit";
    private static final Identifier CHAMPION_HEALTH = BleachMod.id("pit_champion_health");
    private static final Identifier CHAMPION_ATTACK = BleachMod.id("pit_champion_attack");

    private static final class Run {
        final ServerLevel level;
        final BlockPos gong;
        final Vec3 centre;
        final int tier;
        final UUID starter;
        final Set<UUID> players = new LinkedHashSet<>();
        final Set<UUID> mobs = new LinkedHashSet<>();
        int wave;
        int pause = PitStats.WAVE_PAUSE_TICKS;
        int age;
        @Nullable ServerBossEvent bar;
        @Nullable UUID champion;

        Run(ServerLevel level, BlockPos gong, int tier, UUID starter) {
            this.level = level;
            this.gong = gong.immutable();
            this.centre = Vec3.atBottomCenterOf(gong);
            this.tier = tier;
            this.starter = starter;
        }
    }

    /** Runs by dimension + gong position. */
    private static final Map<String, Run> RUNS = new HashMap<>();

    private ProvingPit() {
    }

    private static String key(Level level, BlockPos gong) {
        return level.dimension().identifier() + "@" + gong.asLong();
    }

    // ------------------------------------------------------------------ the gong's API

    /** The highest tier this player may ring now (tiers unlock in order). */
    public static int nextTier(Player player) {
        return Math.min(PitStats.TIERS, Ledger.get(player).pitCleared() + 1);
    }

    /** Highest tier this player has cleared (0 = none). */
    public static int clearedTier(Player player) {
        return Ledger.get(player).pitCleared();
    }

    /** Kan offering a tier costs. */
    public static int cost(int tier) {
        return PitStats.COST[Math.clamp(tier, 1, PitStats.TIERS) - 1];
    }

    /** True while a run is going at this gong. */
    public static boolean running(Level level, BlockPos gong) {
        return RUNS.containsKey(key(level, gong));
    }

    /**
     * Starts a tier at this gong for this player and everyone in the arena. Takes the Kan offering from the player (free
     * in creative, where every tier is open). Returns the message to show: the start, or why it was refused.
     */
    public static Component start(ServerPlayer player, BlockPos gong, int tier) {
        if (!(player.level() instanceof ServerLevel level) || player.isSpectator()) return Component.translatable("message.bleachmod.pit.refused");
        if (level.getDifficulty() == Difficulty.PEACEFUL) return Component.translatable("message.bleachmod.pit.peaceful").withStyle(ChatFormatting.RED);
        if (tier < 1 || tier > PitStats.TIERS) return Component.translatable("message.bleachmod.pit.no_tier");
        if (running(level, gong)) return Component.translatable("message.bleachmod.pit.busy").withStyle(ChatFormatting.RED);
        for (Run r : RUNS.values()) {
            if (r.players.contains(player.getUUID())) return Component.translatable("message.bleachmod.pit.already").withStyle(ChatFormatting.RED);
        }
        boolean creative = player.isCreative();
        if (!creative && tier > nextTier(player)) {
            return Component.translatable("message.bleachmod.pit.locked", roman(tier), roman(nextTier(player))).withStyle(ChatFormatting.RED);
        }
        int cost = cost(tier);
        if (!creative && !Kan.take(player, cost)) {
            return Component.translatable("message.bleachmod.pit.poor", cost, roman(tier)).withStyle(ChatFormatting.RED);
        }
        Run run = new Run(level, gong, tier, player.getUUID());
        double r = PitStats.ARENA_RADIUS;
        for (ServerPlayer p : level.players()) {
            if (p.isSpectator() || !p.isAlive()) continue;
            if (p == player || horizontal(p.position(), run.centre) <= r && Math.abs(p.getY() - run.centre.y) <= r) run.players.add(p.getUUID());
        }
        RUNS.put(key(level, gong), run);
        level.playSound(null, gong, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 3f, 0.5f);
        Vfx.play(level, run.centre.add(0, 1, 0), VfxKind.PRESSURE_CRUSH, Vec3.ZERO, 3f, 0xE8E0C8);
        tell(run, Component.translatable("message.bleachmod.pit.begin", roman(tier)).withStyle(ChatFormatting.GOLD));
        return Component.translatable("message.bleachmod.pit.started", roman(tier), cost);
    }

    private static Component roman(int tier) {
        return Component.translatable("pit.bleachmod.tier." + tier);
    }

    // ------------------------------------------------------------------ the run

    static void onServerTick(ServerTickEvent.Post event) {
        if (RUNS.isEmpty()) return;
        MinecraftServer server = event.getServer();
        for (Iterator<Run> it = RUNS.values().iterator(); it.hasNext(); ) {
            Run run = it.next();
            Boolean result = tick(run, server);
            if (result != null) {
                it.remove();
                finish(run, server, result);
            }
        }
    }

    /** One tick of a run: null while it goes on, true when cleared, false when lost. */
    private static @Nullable Boolean tick(Run run, MinecraftServer server) {
        if (++run.age > PitStats.MAX_RUN_TICKS) return false;
        double r = PitStats.ARENA_RADIUS;
        // Fighters: the dead, the departed and the logged out drop out; nobody walks out of the arena.
        run.players.removeIf(id -> {
            ServerPlayer p = server.getPlayerList().getPlayer(id);
            return p == null || !p.isAlive() || p.level() != run.level || p.isSpectator();
        });
        if (run.players.isEmpty()) return false;
        for (UUID id : run.players) {
            ServerPlayer p = server.getPlayerList().getPlayer(id);
            if (p == null) continue;
            double d = horizontal(p.position(), run.centre);
            if (d > r) {
                Vec3 dir = new Vec3(p.getX() - run.centre.x, 0, p.getZ() - run.centre.z).normalize();
                Vec3 back = run.centre.add(dir.scale(r - 1.5));
                p.teleportTo(back.x, Math.max(p.getY(), run.centre.y), back.z);
                p.fallDistance = 0;
                p.sendOverlayMessage(Component.translatable("message.bleachmod.pit.no_leaving").withStyle(ChatFormatting.RED));
            }
        }
        if (run.age % 20 == 0) ring(run);
        // Hollows: forget the fallen, keep the rest inside and on the fighters.
        for (Iterator<UUID> it = run.mobs.iterator(); it.hasNext(); ) {
            Entity e = run.level.getEntity(it.next());
            if (!(e instanceof HollowEntity h) || !h.isAlive()) {
                it.remove();
                continue;
            }
            if (horizontal(h.position(), run.centre) > r + PitStats.LEASH_MARGIN) h.teleportTo(run.centre.x, run.centre.y + 1, run.centre.z);
            if (run.age % 20 == 0 && !(h.getTarget() instanceof ServerPlayer t && run.players.contains(t.getUUID()))
                    && !(h.getTarget() instanceof ModSoulEntity)) {
                ServerPlayer t = nearestFighter(run, server, h);
                if (t != null) h.setTarget(t);
            }
        }
        if (run.bar != null) {
            Entity c = run.champion == null ? null : run.level.getEntity(run.champion);
            run.bar.setProgress(c instanceof HollowEntity h && h.isAlive() ? Math.clamp(h.getHealth() / h.getMaxHealth(), 0f, 1f) : 0f);
        }
        if (run.pause > 0) {
            if (--run.pause == 0) spawnWave(run, server);
            return null;
        }
        if (run.mobs.isEmpty()) {
            if (run.wave >= PitStats.WAVES) return true;
            run.pause = PitStats.WAVE_PAUSE_TICKS;
            tell(run, Component.translatable("message.bleachmod.pit.wave_clear", run.wave, PitStats.WAVES).withStyle(ChatFormatting.YELLOW));
        }
        return null;
    }

    private static void spawnWave(Run run, MinecraftServer server) {
        run.wave++;
        RandomSource random = run.level.getRandom();
        int t = run.tier - 1;
        if (run.wave < PitStats.WAVES) {
            int w = run.wave - 1;
            List<HollowKind> light = PitStats.LIGHT_POOL.get(t), heavy = PitStats.HEAVY_POOL.get(t);
            for (int i = 0; i < PitStats.LIGHT[t][w] && !light.isEmpty(); i++) spawn(run, server, light.get(random.nextInt(light.size())), false);
            for (int i = 0; i < PitStats.HEAVY[t][w] && !heavy.isEmpty(); i++) spawn(run, server, heavy.get(random.nextInt(heavy.size())), false);
            tell(run, Component.translatable("message.bleachmod.pit.wave", run.wave, PitStats.WAVES).withStyle(ChatFormatting.GOLD));
        } else {
            List<HollowKind> pool = PitStats.CHAMPION_POOL.get(t);
            spawn(run, server, pool.get(random.nextInt(pool.size())), true);
        }
        run.level.playSound(null, run.gong, SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 2f, 0.8f);
    }

    private static void spawn(Run run, MinecraftServer server, HollowKind kind, boolean champion) {
        HollowEntity h = EntityInit.type(kind).create(run.level, EntitySpawnReason.EVENT);
        if (h == null) return;
        Vec3 at = spawnSpot(run, h);
        h.snapTo(at.x, at.y, at.z, run.level.getRandom().nextFloat() * 360f, 0f);
        h.markPit();
        h.setPersistenceRequired();
        run.mobs.add(h.getUUID()); // before it joins, so the join check keeps it
        if (champion) {
            double hp = PitStats.CHAMPION_HEALTH[run.tier - 1] - 1.0, atk = PitStats.CHAMPION_ATTACK - 1.0;
            modifier(h.getAttribute(Attributes.MAX_HEALTH), CHAMPION_HEALTH, hp);
            modifier(h.getAttribute(Attributes.ATTACK_DAMAGE), CHAMPION_ATTACK, atk);
            h.setHealth(h.getMaxHealth());
            Component name = Component.translatable("pit.bleachmod.champion." + run.level.getRandom().nextInt(PitStats.CHAMPION_NAMES));
            h.setCustomName(name);
            h.setCustomNameVisible(true);
            run.champion = h.getUUID();
            // Tagged with the champion's entity hover so the client draws it in the pit champion's style.
            run.bar = new ServerBossEvent(UUID.randomUUID(), com.bleachmod.entity.bossbar.BossBarRules.tagged(
                    Component.translatable("pit.bleachmod.champion_bar", name, h.getType().getDescription()), h),
                    BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.NOTCHED_10);
            for (UUID id : run.players) {
                ServerPlayer p = server.getPlayerList().getPlayer(id);
                if (p != null) {
                    run.bar.addPlayer(p);
                    p.sendOverlayMessage(Component.translatable("message.bleachmod.pit.champion", name).withStyle(ChatFormatting.DARK_RED));
                }
            }
        }
        run.level.addFreshEntity(h);
        ServerPlayer target = nearestFighter(run, server, h);
        if (target != null) h.setTarget(target);
        run.level.sendParticles(ParticleTypes.SOUL, at.x, at.y + 1, at.z, 20, 0.5, 1, 0.5, 0.05);
    }

    /** A free spot on the arena floor (searched near the gong's height), else the surface there. */
    private static Vec3 spawnSpot(Run run, HollowEntity h) {
        RandomSource random = run.level.getRandom();
        for (int attempt = 0; attempt < 12; attempt++) {
            double a = random.nextDouble() * Math.PI * 2;
            double d = PitStats.SPAWN_MIN + random.nextDouble() * (PitStats.SPAWN_MAX - PitStats.SPAWN_MIN);
            double x = run.centre.x + Math.cos(a) * d, z = run.centre.z + Math.sin(a) * d;
            for (int dy = 3; dy >= -3; dy--) {
                double y = run.gong.getY() + dy;
                BlockPos below = BlockPos.containing(x, y - 1, z);
                if (!run.level.getBlockState(below).isFaceSturdy(run.level, below, net.minecraft.core.Direction.UP)) continue;
                if (run.level.noCollision(h, h.getType().getDimensions().makeBoundingBox(x, y, z))) return new Vec3(x, y, z);
            }
        }
        int x = (int) Math.floor(run.centre.x + 4), z = (int) Math.floor(run.centre.z);
        return new Vec3(x + 0.5, run.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z + 0.5);
    }

    private static @Nullable ServerPlayer nearestFighter(Run run, MinecraftServer server, Entity from) {
        ServerPlayer best = null;
        double bestD = Double.MAX_VALUE;
        for (UUID id : run.players) {
            ServerPlayer p = server.getPlayerList().getPlayer(id);
            if (p == null) continue;
            double d = p.distanceToSqr(from);
            if (d < bestD) {
                best = p;
                bestD = d;
            }
        }
        return best;
    }

    private static void finish(Run run, MinecraftServer server, boolean cleared) {
        if (run.bar != null) run.bar.removeAllPlayers();
        for (UUID id : run.mobs) {
            Entity e = run.level.getEntity(id);
            if (e != null) e.discard();
        }
        run.mobs.clear();
        if (!cleared) {
            for (UUID id : run.players) {
                ServerPlayer p = server.getPlayerList().getPlayer(id);
                if (p != null) p.sendSystemMessage(Component.translatable("message.bleachmod.pit.failed", roman(run.tier)).withStyle(ChatFormatting.RED));
            }
            ServerPlayer starter = server.getPlayerList().getPlayer(run.starter);
            if (starter != null && !run.players.contains(run.starter)) {
                starter.sendSystemMessage(Component.translatable("message.bleachmod.pit.failed", roman(run.tier)).withStyle(ChatFormatting.RED));
            }
            return;
        }
        // Everyone still standing clears the tier.
        for (UUID id : run.players) {
            ServerPlayer p = server.getPlayerList().getPlayer(id);
            if (p == null) continue;
            Ledger.set(p, Ledger.get(p).withCleared(run.tier));
            Progression.awardXp(p, Progression.xpForTier(PitStats.CLEAR_XP_TIER[run.tier - 1]));
            Quests.trigger(p, QuestEvent.KILL_HOLLOW, "proving_pit_" + run.tier, 1);
            p.sendSystemMessage(Component.translatable("message.bleachmod.pit.cleared", roman(run.tier)).withStyle(ChatFormatting.GOLD));
        }
        // The reward pile at the gong: the day's first clear of this tier (by whoever rang it) is the fullest.
        ServerPlayer starter = server.getPlayerList().getPlayer(run.starter);
        long today = KanStats.realDay();
        boolean daily = starter != null && Ledger.get(starter).dayOf(run.tier) != today;
        if (daily) Ledger.set(starter, Ledger.get(starter).withPitDay(run.tier, today));
        int t = run.tier - 1;
        Vec3 at = run.centre.add(0, 1.2, 0);
        int kan = PitStats.REWARD_KAN[t] * (daily ? PitStats.DAILY_KAN_MULTIPLIER : 1);
        Kan.drop(run.level, at, (int) Math.round(kan * com.bleachmod.core.Balance.kan()));
        RandomSource random = run.level.getRandom();
        if (daily || random.nextFloat() < PitStats.RELIC_CHANCE[t]) dropItem(run, at, relicRoll(run.tier, random));
        if (run.tier == PitStats.TIERS) {
            Item core = TraderEntity.item(PitStats.TIER_V_REWARD);
            if (core != null) dropItem(run, at, new ItemStack(core));
        }
        run.level.playSound(null, run.gong, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1.5f, 1f);
        Vfx.play(run.level, at, VfxKind.PRESSURE_CRUSH, Vec3.ZERO, 2f, 0xFFD700);
    }

    /** A relic from the 13.1 list, better ones from higher tiers. */
    private static ItemStack relicRoll(int tier, RandomSource random) {
        List<String> pool = new ArrayList<>(List.of("grand_fisher_lure", "shrieker_leech", "acidwire_gland"));
        if (tier >= 2) pool.addAll(List.of("gillian_mask_plate", "hooleer_eye", "runuganga_heart"));
        if (tier >= 3) pool.addAll(List.of("adjuchas_horn", "adjuchas_pelt"));
        if (tier >= 5) pool.addAll(List.of("vasto_crown_shard", "vasto_shark_tooth", "vasto_wing_bone", "vasto_horn", "vasto_pale_mask"));
        String id = pool.get(random.nextInt(pool.size()));
        Item item = TraderEntity.item(id);
        if (item == null) return ItemStack.EMPTY;
        return new ItemStack(item, id.equals("shrieker_leech") ? EncounterStats.FIRST_KILL_LEECHES : 1);
    }

    private static void dropItem(Run run, Vec3 at, ItemStack stack) {
        if (stack.isEmpty()) return;
        ItemEntity e = new ItemEntity(run.level, at.x, at.y, at.z, stack);
        e.setDefaultPickUpDelay();
        run.level.addFreshEntity(e);
    }

    /** The barrier: a ring of pale motes at the arena edge. */
    private static void ring(Run run) {
        double r = PitStats.ARENA_RADIUS;
        for (int i = 0; i < 36; i++) {
            double a = Math.PI * 2 * i / 36;
            run.level.sendParticles(ParticleTypes.END_ROD, run.centre.x + Math.cos(a) * r, run.centre.y + 1, run.centre.z + Math.sin(a) * r,
                    1, 0, 0.6, 0, 0);
        }
    }

    private static void tell(Run run, Component message) {
        MinecraftServer server = run.level.getServer();
        for (UUID id : run.players) {
            ServerPlayer p = server.getPlayerList().getPlayer(id);
            if (p != null) p.sendOverlayMessage(message);
        }
    }

    private static double horizontal(Vec3 a, Vec3 b) {
        double dx = a.x - b.x, dz = a.z - b.z;
        return Math.sqrt(dx * dx + dz * dz);
    }

    private static void modifier(@Nullable AttributeInstance attr, Identifier id, double amount) {
        if (attr != null && amount != 0) {
            attr.addOrUpdateTransientModifier(new AttributeModifier(id, amount, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
    }

    // ------------------------------------------------------------------ housekeeping

    /** A pit Hollow that belongs to no running run (after a restart or an unload) is removed as it loads. */
    static void onEntityJoin(EntityJoinLevelEvent event) {
        Entity e = event.getEntity();
        if (event.getLevel().isClientSide() || !e.entityTags().contains(PIT_TAG)) return;
        for (Run run : RUNS.values()) {
            if (run.mobs.contains(e.getUUID())) return;
        }
        event.setCanceled(true);
    }

    static void onServerStopping(ServerStoppingEvent event) {
        for (Run run : RUNS.values()) {
            if (run.bar != null) run.bar.removeAllPlayers();
            for (UUID id : run.mobs) {
                Entity e = run.level.getEntity(id);
                if (e != null) e.discard();
            }
        }
        RUNS.clear();
    }
}
