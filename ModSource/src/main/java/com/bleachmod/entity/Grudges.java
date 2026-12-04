package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.UUID;

import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Grudge Hollows (Design/Expansion.md section 4). Each player carries a grudge counter ({@link Data}, a player
 * attachment of this lane): +1 per passive mob they kill with their own hand (babies +2), -1 every 2 minutes. A kill at
 * grudge 8 or more may raise a Hollow from the body 2 seconds later; the Hollow always notices its maker and the maker
 * can always hurt it. Not in Soul Society, Hueco Mundo or the Dangai, and never for a Reishi Ward wearer.
 */
public final class Grudges {
    /** Counter step per kill, the threshold, the chance per point above 7 and its cap, the drop after a rise. */
    public static final int THRESHOLD = 8, BABY_WEIGHT = 2, DROP_ON_RISE = 6;
    public static final float CHANCE_PER_POINT = 0.04f, MAX_CHANCE = 0.40f;
    /** Ticks per point of decay (2 minutes); ticks from the kill to the rise (2 seconds). */
    public static final int DECAY_TICKS = 2 * 60 * 20, RISE_DELAY = 40;
    /** At this spirit level or above, a risen Hollow is a Gillian with this chance. */
    public static final int GILLIAN_LEVEL = 20;
    public static final float GILLIAN_CHANCE = 0.2f;
    /** Size of the small Garganta the Hollow climbs out of. */
    public static final float RIFT_SCALE = 0.6f;
    /** The ordinary-class kinds a grudge can take. */
    private static final HollowKind[] ORDINARY = {HollowKind.FISHBONE_D, HollowKind.HEXAPODUS, HollowKind.ACIDWIRE, HollowKind.SHRIEKER};

    /** A player's grudge: the counter and the game time it was last brought up to date. */
    public record Data(int grudge, long updatedAt) {
        public static final Data EMPTY = new Data(0, 0L);
        public static final MapCodec<Data> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
                Codec.INT.optionalFieldOf("grudge", 0).forGetter(Data::grudge),
                Codec.LONG.optionalFieldOf("updated_at", 0L).forGetter(Data::updatedAt)).apply(i, Data::new));

        /** The counter with decay applied up to {@code now}. */
        Data decayed(long now) {
            if (this.grudge <= 0 || now < this.updatedAt) return new Data(Math.max(0, this.grudge), now);
            long steps = (now - this.updatedAt) / DECAY_TICKS;
            int g = (int) Math.max(0, this.grudge - steps);
            return new Data(g, g == 0 ? now : this.updatedAt + steps * DECAY_TICKS);
        }
    }

    private record Rise(ResourceKey<Level> dimension, Vec3 pos, UUID maker, int at) {
    }

    private static final List<Rise> RISES = new ArrayList<>();
    private static int clock;

    private Grudges() {
    }

    private static long now(ServerPlayer player) {
        return ((ServerLevel) player.level()).getServer().overworld().getGameTime();
    }

    /** The player's current grudge (decay applied). */
    public static int grudge(ServerPlayer player) {
        return player.getData(EntityInit.GRUDGE).decayed(now(player)).grudge();
    }

    static void onLivingDeath(LivingDeathEvent event) {
        if (event.isCanceled()) return;
        LivingEntity victim = event.getEntity();
        MobCategory category = victim.getType().getCategory();
        if (category != MobCategory.CREATURE && category != MobCategory.WATER_CREATURE && category != MobCategory.AMBIENT) return;
        // Farm-proof: only a direct blow from the player's own hand counts (no arrows, traps, pets or techniques at range).
        if (!(event.getSource().getEntity() instanceof ServerPlayer player) || event.getSource().getDirectEntity() != player) return;
        if (player.isCreative() || player.isSpectator() || !(victim.level() instanceof ServerLevel level)) return;

        long now = now(player);
        Data data = player.getData(EntityInit.GRUDGE).decayed(now);
        int g = data.grudge() + (victim.isBaby() ? BABY_WEIGHT : 1);
        if (g >= THRESHOLD && mayRise(level, player)
                && player.getRandom().nextFloat() < Math.min(MAX_CHANCE, (g - (THRESHOLD - 1)) * CHANCE_PER_POINT)) {
            g = Math.max(0, g - DROP_ON_RISE);
            RISES.add(new Rise(level.dimension(), victim.position(), player.getUUID(), clock + RISE_DELAY));
        }
        player.setData(EntityInit.GRUDGE, new Data(g, data.updatedAt() == 0 ? now : data.updatedAt()));
    }

    private static boolean mayRise(ServerLevel level, ServerPlayer player) {
        var dim = level.dimension();
        if (dim == ModKeys.SOUL_SOCIETY || dim == ModKeys.HUECO_MUNDO || dim == NpcKind.DANGAI) return false;
        if (level.getDifficulty() == Difficulty.PEACEFUL) return false;
        return !SpiritSense.wears(player, SpiritSense.REISHI_WARD);
    }

    static void onServerTick(ServerTickEvent.Post event) {
        clock++;
        if (RISES.isEmpty()) return;
        MinecraftServer server = event.getServer();
        for (Iterator<Rise> it = RISES.iterator(); it.hasNext(); ) {
            Rise r = it.next();
            if (clock < r.at()) continue;
            it.remove();
            ServerLevel level = server.getLevel(r.dimension());
            ServerPlayer maker = server.getPlayerList().getPlayer(r.maker());
            if (level != null && maker != null && level.isLoaded(net.minecraft.core.BlockPos.containing(r.pos()))) rise(level, r.pos(), maker);
        }
    }

    private static void rise(ServerLevel level, Vec3 pos, ServerPlayer maker) {
        boolean gillian = Progression.get(maker).level() >= GILLIAN_LEVEL && level.getRandom().nextFloat() < GILLIAN_CHANCE;
        HollowKind kind = gillian ? HollowKind.GILLIAN : ORDINARY[level.getRandom().nextInt(ORDINARY.length)];
        HollowEntity hollow = EntityInit.type(kind).create(level, EntitySpawnReason.EVENT);
        if (hollow == null) return;
        hollow.snapTo(pos.x, pos.y, pos.z);
        hollow.setYRot(level.getRandom().nextFloat() * 360f);
        hollow.setGrudgeMaker(maker.getUUID());
        Vfx.play(level, pos.add(0, 1, 0), VfxKind.GARGANTA_OPEN, Vec3.ZERO, RIFT_SCALE, Vfx.DEFAULT_COLOR, p -> SpiritSense.perceives(p, hollow));
        SpiritSense.sound(hollow, pos.x, pos.y, pos.z, SoundEvents.SCULK_SHRIEKER_SHRIEK, SoundSource.HOSTILE, 1.0f, 0.6f);
        level.addFreshEntity(hollow);
        if (maker.level() == level) hollow.setTarget(maker);
        maker.sendSystemMessage(Component.translatable("message.bleachmod.grudge.rise").withStyle(ChatFormatting.DARK_RED));
    }
}
