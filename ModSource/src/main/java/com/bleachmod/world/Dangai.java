package com.bleachmod.world;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.level.block.BreakBlockEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * The Dangai (Design/Dimensions.md, "The Dangai"): where a Senkaimon sends a traveller who carries no Hell Butterfly.
 *
 * <p>The dimension is one endless tunnel along X (data: dimension/dangai.json, noise_settings/dangai.json). Each
 * crossing gets its own stretch of tunnel, {@link WorldRules#DANGAI_CROSSING_SPACING} blocks from the next; players who
 * enter the same gate within 10 seconds share one. The exit doorway is placed 220 blocks ahead when the crossing starts
 * and removed when the last member leaves. The Kototsu (Creature lane) is spawned by id 15 seconds in, 40 blocks behind.
 *
 * <p>Public API for other lanes: {@link #isDangai(Level)} (Shunpo-type movement off, Jinzen x10, spirit XP x2).
 */
public final class Dangai {
    public static final ResourceKey<Level> DANGAI = ResourceKey.create(Registries.DIMENSION, BleachMod.id("dangai"));

    /** Players who walked into an exit this tick; carried out in the server tick (never teleport mid-movement). */
    private static final Set<UUID> PENDING_EXITS = new HashSet<>();
    /** Standing-still bookkeeping (not saved: a fresh count after a restart is fine). */
    private static final Map<UUID, Vec3> LAST_POS = new HashMap<>();
    private static final Map<UUID, Integer> STILL_TICKS = new HashMap<>();

    /** True in the Dangai, on either side. Other lanes use this to switch off Shunpo-type movement and scale rewards. */
    public static boolean isDangai(Level level) {
        return level.dimension() == DANGAI;
    }

    // ------------------------------------------------------------------ entering

    /**
     * A Senkaimon traveller without a Hell Butterfly: remembers where the gate was taking them and sends them to the
     * start of their crossing instead. Falls back to direct travel if the Dangai is not loaded.
     */
    static @Nullable TeleportTransition enter(ServerLevel current, ServerPlayer player, BlockPos entry) {
        TeleportTransition direct = Travel.senkaimon(current, player);
        ServerLevel dangai = current.getServer().getLevel(DANGAI);
        if (direct == null || dangai == null || isDangai(current)) {
            return direct;
        }
        WorldAttachments.DangaiTrip old = player.getData(WorldAttachments.DANGAI_TRIP);
        if (old.active()) {
            leaveCrossing(dangai, old.crossing, player.getUUID());
        }
        Crossings data = Crossings.get(dangai);
        long now = dangai.getGameTime();
        Crossing crossing = data.findShared(current.dimension(), entry, now);
        if (crossing == null) {
            crossing = data.create(current.dimension(), entry, now);
            placeExit(dangai, crossing);
        }
        if (!crossing.members.contains(player.getUUID())) {
            crossing.members.add(player.getUUID());
        }
        data.setDirty();
        player.setData(WorldAttachments.DANGAI_TRIP, new WorldAttachments.DangaiTrip(crossing.id, direct.newLevel().dimension(),
                BlockPos.containing(direct.position()), 0));
        int lane = (crossing.members.size() - 1) % 3 - 1;
        Vec3 start = new Vec3(crossing.startX + 0.5, WorldRules.DANGAI_FLOOR_Y, 0.5 + lane * 2);
        return new TeleportTransition(dangai, start, Vec3.ZERO, -90f, 0f, TeleportTransition.PLAY_PORTAL_SOUND.then(e -> {
            e.setPortalCooldown(WorldRules.ARRIVAL_COOLDOWN_TICKS);
            if (e instanceof ServerPlayer p) {
                p.sendOverlayMessage(Component.translatable("message.bleachmod.dangai_enter"));
                // The quest lane's own dimension watcher only names Soul Society and Hueco Mundo.
                Quests.trigger(p, QuestEvent.ENTER_DIMENSION, "dangai", 1);
            }
        }));
    }

    // ------------------------------------------------------------------ leaving

    /** Called by the exit doorway. The actual move happens in the server tick. */
    static void finish(ServerPlayer player) {
        if (isDangai(player.level())) {
            PENDING_EXITS.add(player.getUUID());
        }
    }

    private static void doFinish(ServerPlayer player) {
        ServerLevel dangai = player.level();
        if (!isDangai(dangai)) {
            return;
        }
        MinecraftServer server = dangai.getServer();
        WorldAttachments.DangaiTrip trip = player.getData(WorldAttachments.DANGAI_TRIP);
        ServerLevel target = trip.active() ? server.getLevel(trip.destination) : null;
        if (target == null) {
            target = server.overworld();
        }
        BlockPos wanted = trip.active() ? trip.destinationPos : player.blockPosition().atY(target.getSeaLevel());
        BlockPos arrival = Travel.isSafe(target, wanted) ? wanted : Travel.findSafeSpot(target, wanted);
        int ticks = trip.active() ? trip.ticksInside : 0;
        player.removeData(WorldAttachments.DANGAI_TRIP);
        if (trip.active()) {
            leaveCrossing(dangai, trip.crossing, player.getUUID());
        }
        forgetStill(player);
        double days = ticks / 20.0 * WorldRules.DANGAI_TIME_FACTOR / 86400.0;
        String shown = String.format(java.util.Locale.ROOT, "%.1f", days);
        player.teleport(new TeleportTransition(target, Vec3.atBottomCenterOf(arrival), Vec3.ZERO, player.getYRot(), player.getXRot(),
                TeleportTransition.PLAY_PORTAL_SOUND.then(e -> {
                    e.setPortalCooldown(WorldRules.ARRIVAL_COOLDOWN_TICKS);
                    if (e instanceof ServerPlayer p && ticks > 0) {
                        p.sendSystemMessage(Component.translatable("message.bleachmod.dangai_time_outside", shown));
                    }
                })));
    }

    /** Removes a member; the crossing ends (exit removed, Kototsu gone) when nobody is left. */
    private static void leaveCrossing(ServerLevel dangai, int crossingId, UUID member) {
        Crossings data = Crossings.get(dangai);
        Crossing crossing = data.byId(crossingId);
        if (crossing == null) {
            return;
        }
        crossing.members.remove(member);
        if (crossing.members.isEmpty()) {
            removeExit(dangai, crossing);
            discardKototsu(dangai, crossing);
            data.crossings.remove(crossing);
        }
        data.setDirty();
    }

    private static void placeExit(ServerLevel dangai, Crossing crossing) {
        BlockState exit = WorldBlocks.DANGAI_EXIT.get().defaultBlockState();
        forExit(crossing, pos -> dangai.setBlock(pos, exit, Block.UPDATE_ALL));
    }

    private static void removeExit(ServerLevel dangai, Crossing crossing) {
        forExit(crossing, pos -> {
            if (dangai.getBlockState(pos).is(WorldBlocks.DANGAI_EXIT.get())) {
                dangai.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
            }
        });
    }

    private static void forExit(Crossing crossing, java.util.function.Consumer<BlockPos> action) {
        int x = crossing.startX + WorldRules.DANGAI_EXIT_DISTANCE;
        for (int z = -WorldRules.DANGAI_HALF_WIDTH; z <= WorldRules.DANGAI_HALF_WIDTH; z++) {
            for (int dy = 0; dy < WorldRules.DANGAI_HEIGHT; dy++) {
                action.accept(new BlockPos(x, WorldRules.DANGAI_FLOOR_Y + dy, z));
            }
        }
    }

    // ------------------------------------------------------------------ the Kototsu

    private static boolean isKototsu(Entity entity) {
        return BleachMod.id(WorldRules.DANGAI_KOTOTSU_ID).equals(BuiltInRegistries.ENTITY_TYPE.getKey(entity.getType()));
    }

    private static void spawnKototsu(ServerLevel dangai, Crossing crossing, double behindX) {
        Optional<EntityType<?>> type = BuiltInRegistries.ENTITY_TYPE.getOptional(BleachMod.id(WorldRules.DANGAI_KOTOTSU_ID));
        if (type.isEmpty() || !BleachMod.id(WorldRules.DANGAI_KOTOTSU_ID).equals(BuiltInRegistries.ENTITY_TYPE.getKey(type.get()))) {
            return; // not registered yet (the defaulted registry would hand back its default): skip silently
        }
        Entity kototsu = type.get().create(dangai, EntitySpawnReason.EVENT);
        if (kototsu == null) {
            return;
        }
        kototsu.snapTo(behindX, WorldRules.DANGAI_FLOOR_Y, 0.5, -90f, 0f);
        kototsu.setYHeadRot(-90f);
        crossing.kototsu = Optional.of(kototsu.getUUID());
        crossing.kototsuSpawned = true;
        dangai.addFreshEntity(kototsu);
    }

    private static void discardKototsu(ServerLevel dangai, Crossing crossing) {
        crossing.kototsu.ifPresent(id -> {
            Entity entity = dangai.getEntity(id);
            if (entity != null) {
                entity.discard();
            }
        });
        crossing.kototsu = Optional.empty();
    }

    /** A Kototsu loaded back from disk that no crossing owns any more (logout, crossing ended) is dropped. */
    static void onEntityJoin(EntityJoinLevelEvent event) {
        if (!(event.getLevel() instanceof ServerLevel level) || !isDangai(level) || !event.loadedFromDisk() || !isKototsu(event.getEntity())) {
            return;
        }
        UUID id = event.getEntity().getUUID();
        for (Crossing crossing : Crossings.get(level).crossings) {
            if (crossing.kototsu.isPresent() && crossing.kototsu.get().equals(id)) {
                return;
            }
        }
        event.setCanceled(true);
    }

    // ------------------------------------------------------------------ ticks

    static void onServerTick(ServerTickEvent.Post event) {
        if (PENDING_EXITS.isEmpty()) {
            return;
        }
        List<UUID> exits = new ArrayList<>(PENDING_EXITS);
        PENDING_EXITS.clear();
        for (UUID id : exits) {
            ServerPlayer player = event.getServer().getPlayerList().getPlayer(id);
            if (player != null && player.isAlive()) {
                doFinish(player);
            }
        }
    }

    /** Crossing upkeep, run from the Dangai's level tick: spawns (or re-spawns) each crossing's Kototsu. */
    static void tickLevel(ServerLevel dangai) {
        if (dangai.getGameTime() % WorldRules.DANGAI_CHECK_INTERVAL != 0) {
            return;
        }
        Crossings data = Crossings.get(dangai);
        long now = dangai.getGameTime();
        Iterator<Crossing> it = data.crossings.iterator();
        while (it.hasNext()) {
            Crossing crossing = it.next();
            double rearmost = Double.MAX_VALUE;
            for (UUID id : crossing.members) {
                ServerPlayer member = dangai.getServer().getPlayerList().getPlayer(id);
                if (member != null && member.level() == dangai) {
                    rearmost = Math.min(rearmost, member.getX());
                }
            }
            if (rearmost == Double.MAX_VALUE || now - crossing.startTime < WorldRules.DANGAI_KOTOTSU_DELAY_TICKS) {
                continue;
            }
            boolean present = crossing.kototsu.isPresent() && dangai.getEntity(crossing.kototsu.get()) != null;
            if (!present) {
                double x = crossing.kototsuSpawned
                        ? Math.min(rearmost, crossing.startX + 0.5) - WorldRules.DANGAI_KOTOTSU_BEHIND
                        : crossing.startX + 0.5 - WorldRules.DANGAI_KOTOTSU_BEHIND;
                spawnKototsu(dangai, crossing, x);
                data.setDirty();
            }
        }
    }

    /** Time inside, the Koryu's slowness (wall touch, standing still), and abandoned trips. */
    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        if (!isDangai(player.level())) {
            if (LAST_POS.containsKey(player.getUUID())) {
                forgetStill(player);
            }
            return;
        }
        WorldAttachments.DangaiTrip trip = player.getData(WorldAttachments.DANGAI_TRIP);
        if (trip.active()) {
            trip.ticksInside++;
        }
        if (player.isSpectator() || player.isCreative()) {
            return;
        }
        Vec3 pos = player.position();
        Vec3 last = LAST_POS.put(player.getUUID(), pos);
        boolean still = last != null && player.onGround()
                && Math.abs(pos.x - last.x) < WorldRules.DANGAI_STILL_EPSILON && Math.abs(pos.z - last.z) < WorldRules.DANGAI_STILL_EPSILON;
        int stillTicks = still ? STILL_TICKS.merge(player.getUUID(), 1, Integer::sum) : 0;
        if (!still) {
            STILL_TICKS.remove(player.getUUID());
        }
        if (stillTicks > WorldRules.DANGAI_STILL_TICKS || touchesKoryuWall(player)) {
            MobEffectInstance current = player.getEffect(MobEffects.SLOWNESS);
            if (current == null || current.getAmplifier() < WorldRules.DANGAI_SLOW_AMPLIFIER || current.getDuration() < WorldRules.DANGAI_SLOW_TICKS - 10) {
                player.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, WorldRules.DANGAI_SLOW_TICKS, WorldRules.DANGAI_SLOW_AMPLIFIER));
            }
        }
    }

    /** True if the player's box, grown a little, touches Koryu anywhere but the floor under their feet. */
    private static boolean touchesKoryuWall(Player player) {
        AABB box = player.getBoundingBox().inflate(0.05, 0.05, 0.05);
        int feetY = Mth.floor(player.getY() + 0.01);
        Level level = player.level();
        for (BlockPos pos : BlockPos.betweenClosed(Mth.floor(box.minX), Mth.floor(box.minY), Mth.floor(box.minZ),
                Mth.floor(box.maxX), Mth.floor(box.maxY), Mth.floor(box.maxZ))) {
            if (pos.getY() >= feetY && level.getBlockState(pos).is(WorldBlocks.KORYU.get())) {
                return true;
            }
        }
        return false;
    }

    private static void forgetStill(Player player) {
        LAST_POS.remove(player.getUUID());
        STILL_TICKS.remove(player.getUUID());
    }

    // ------------------------------------------------------------------ events

    /** No blocks are placed or broken in the Dangai (creative players excepted). Runs on both sides. */
    static void onBreak(BreakBlockEvent event) {
        if (event.getLevel() instanceof Level level && isDangai(level) && !event.getPlayer().isCreative()) {
            event.setCanceled(true);
        }
    }

    static void onPlace(BlockEvent.EntityPlaceEvent event) {
        if (event.getLevel() instanceof Level level && isDangai(level)
                && !(event.getEntity() instanceof Player player && player.isCreative())) {
            event.setCanceled(true);
        }
    }

    /** Dying ends the player's crossing; the respawn is normal. */
    static void onDeath(LivingDeathEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            abandon(player);
        }
    }

    /** Left the Dangai some other way (command, another mod): the crossing is over for them. */
    static void onChangedDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getFrom() == DANGAI && event.getEntity() instanceof ServerPlayer player) {
            abandon(player);
        }
    }

    private static void abandon(ServerPlayer player) {
        WorldAttachments.DangaiTrip trip = player.getData(WorldAttachments.DANGAI_TRIP);
        if (!trip.active()) {
            return;
        }
        player.removeData(WorldAttachments.DANGAI_TRIP);
        ServerLevel dangai = player.level().getServer().getLevel(DANGAI);
        if (dangai != null) {
            leaveCrossing(dangai, trip.crossing, player.getUUID());
        }
        forgetStill(player);
    }

    /** Logging out mid-crossing: the Kototsu is put away while none of its crossing is online; re-spawned on return. */
    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !isDangai(player.level())) {
            return;
        }
        forgetStill(player);
        PENDING_EXITS.remove(player.getUUID());
        WorldAttachments.DangaiTrip trip = player.getData(WorldAttachments.DANGAI_TRIP);
        if (!trip.active()) {
            return;
        }
        ServerLevel dangai = player.level();
        Crossings data = Crossings.get(dangai);
        Crossing crossing = data.byId(trip.crossing);
        if (crossing == null) {
            return;
        }
        for (UUID id : crossing.members) {
            ServerPlayer other = dangai.getServer().getPlayerList().getPlayer(id);
            if (other != null && other != player && other.level() == dangai) {
                return;
            }
        }
        discardKototsu(dangai, crossing);
        data.setDirty();
    }

    /** Back in the tunnel after logging in. A player with no crossing (or a lost one) is let out at once. */
    static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !isDangai(player.level())) {
            return;
        }
        WorldAttachments.DangaiTrip trip = player.getData(WorldAttachments.DANGAI_TRIP);
        if (!trip.active() || Crossings.get(player.level()).byId(trip.crossing) == null) {
            PENDING_EXITS.add(player.getUUID());
        }
        // Otherwise tickLevel re-spawns the Kototsu 40 blocks behind the rearmost member once the crossing is due.
    }

    // ------------------------------------------------------------------ saved crossings

    /** One crossing: its stretch of tunnel, the gate it came from, its members and its Kototsu. */
    static final class Crossing {
        static final Codec<Crossing> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.INT.fieldOf("id").forGetter(c -> c.id),
                Codec.INT.fieldOf("start_x").forGetter(c -> c.startX),
                Codec.LONG.fieldOf("start_time").forGetter(c -> c.startTime),
                Level.RESOURCE_KEY_CODEC.fieldOf("source").forGetter(c -> c.source),
                BlockPos.CODEC.fieldOf("gate").forGetter(c -> c.gate),
                UUIDUtil.CODEC.listOf().fieldOf("members").forGetter(c -> c.members),
                UUIDUtil.CODEC.optionalFieldOf("kototsu").forGetter(c -> c.kototsu),
                Codec.BOOL.fieldOf("kototsu_spawned").forGetter(c -> c.kototsuSpawned))
                .apply(i, Crossing::new));

        final int id;
        final int startX;
        final long startTime;
        final ResourceKey<Level> source;
        final BlockPos gate;
        final List<UUID> members;
        Optional<UUID> kototsu;
        boolean kototsuSpawned;

        Crossing(int id, int startX, long startTime, ResourceKey<Level> source, BlockPos gate, List<UUID> members, Optional<UUID> kototsu,
                boolean kototsuSpawned) {
            this.id = id;
            this.startX = startX;
            this.startTime = startTime;
            this.source = source;
            this.gate = gate;
            this.members = new ArrayList<>(members);
            this.kototsu = kototsu;
            this.kototsuSpawned = kototsuSpawned;
        }
    }

    /** Every open crossing, saved with the Dangai level. */
    static final class Crossings extends SavedData {
        private static final Codec<Crossings> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.INT.fieldOf("next_id").forGetter(d -> d.nextId),
                Codec.INT.fieldOf("next_slot").forGetter(d -> d.nextSlot),
                Crossing.CODEC.listOf().fieldOf("crossings").forGetter(d -> d.crossings))
                .apply(i, Crossings::new));
        private static final SavedDataType<Crossings> TYPE = new SavedDataType<>(BleachMod.id("dangai_crossings"), Crossings::new, CODEC);

        private int nextId;
        private int nextSlot;
        final List<Crossing> crossings;

        private Crossings() {
            this(0, 0, List.of());
        }

        private Crossings(int nextId, int nextSlot, List<Crossing> crossings) {
            this.nextId = nextId;
            this.nextSlot = nextSlot;
            this.crossings = new ArrayList<>(crossings);
        }

        static Crossings get(ServerLevel dangai) {
            return dangai.getDataStorage().computeIfAbsent(TYPE);
        }

        @Nullable Crossing byId(int id) {
            for (Crossing crossing : this.crossings) {
                if (crossing.id == id) {
                    return crossing;
                }
            }
            return null;
        }

        /** A crossing started from the same gate less than 10 seconds ago, if any. */
        @Nullable Crossing findShared(ResourceKey<Level> source, BlockPos entry, long now) {
            for (Crossing crossing : this.crossings) {
                if (crossing.source == source && now - crossing.startTime <= WorldRules.DANGAI_SHARE_TICKS
                        && crossing.gate.closerThan(entry, WorldRules.DANGAI_SAME_GATE_RANGE)) {
                    return crossing;
                }
            }
            return null;
        }

        Crossing create(ResourceKey<Level> source, BlockPos entry, long now) {
            int slot = Math.floorMod(this.nextSlot++, WorldRules.DANGAI_CROSSING_SLOTS);
            Crossing crossing = new Crossing(this.nextId++, slot * WorldRules.DANGAI_CROSSING_SPACING, now, source, entry.immutable(),
                    List.of(), Optional.empty(), false);
            this.crossings.add(crossing);
            this.setDirty();
            return crossing;
        }
    }

    private Dangai() {
    }
}
