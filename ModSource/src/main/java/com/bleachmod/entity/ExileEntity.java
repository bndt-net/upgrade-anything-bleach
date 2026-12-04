package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import net.minecraft.core.BlockPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The wandering exiles of Hueco Mundo (Design/Expansion.md 21.2), a trio of Arrancar of our own design who roam the
 * desert together with a Bawabawa, cannot be hurt, and trade for Kan:
 * <ul>
 * <li>{@code exile_chispa}, a small masked child: buys Hollow materials at the best rate in the game;</li>
 * <li>{@code exile_caparazon}, a bug-masked knight: sells moon lily bulbs, quartz sap and a map to the nearest Proving Pit;</li>
 * <li>{@code exile_pinto}, a spotted giant and the band's leader: one relic per real day per player.</li>
 * </ul>
 * Spawned and despawned by {@link ExileBand}.
 */
public class ExileEntity extends TraderEntity {
    public enum Role {
        CHISPA("exile_chispa", 0.5f, 1.3f),
        CAPARAZON("exile_caparazon", 0.6f, 2.0f),
        PINTO("exile_pinto", 1.2f, 3.2f);

        public final String id;
        public final float width, height;

        Role(String id, float width, float height) {
            this.id = id;
            this.width = width;
            this.height = height;
        }

        static Role byId(String id) {
            for (Role r : values()) if (r.id.equals(id)) return r;
            return CHISPA;
        }
    }

    private static final List<Trade> CHISPA_TRADES = buyRows();
    private static final List<Trade> CAPARAZON_TRADES = List.of(
            Trade.kan(KanStats.MOON_LILY_PRICE, "moon_lily", 2, 8),
            Trade.kan(KanStats.QUARTZ_SAP_PRICE, "quartz_sap", 1, 8),
            Trade.kan(KanStats.PIT_MAP_PRICE, "minecraft:paper", 1, 4));
    private static final int PIT_MAP_ROW = 2;
    /** Ticks a located pit is remembered before looking again. */
    private static final int PIT_CACHE_TICKS = 6000;

    private Role role;
    /** The band leader (Pinto), or null for the leader itself / a lone exile. */
    @Nullable UUID leader;
    /** Ticks no player has been within {@link CompanionStats#EXILE_DESPAWN_RANGE}. */
    int lonelyTicks;
    private @Nullable BlockPos pitCache;
    private long pitCachedAt = Long.MIN_VALUE;

    public ExileEntity(EntityType<? extends ExileEntity> type, Level level) {
        super(type, level);
    }

    public Role role() {
        if (this.role == null) this.role = Role.byId(BuiltInRegistries.ENTITY_TYPE.getKey(getType()).getPath());
        return this.role;
    }

    private static List<Trade> buyRows() {
        List<Trade> out = new ArrayList<>();
        UraharaEntity.addBuyRows(out, KanStats.EXILE_BUY_RATE);
        return List.copyOf(out);
    }

    @Override
    protected void registerGoals() {
        super.registerGoals();
        this.goalSelector.addGoal(4, new FollowLeaderGoal());
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.6) {
            @Override
            public boolean canUse() {
                return ExileEntity.this.leader == null && getTradingPlayer() == null && super.canUse();
            }
        });
    }

    // ------------------------------------------------------------------ trades

    @Override
    protected List<Trade> trades() {
        return switch (role()) {
            case CHISPA -> CHISPA_TRADES;
            case CAPARAZON -> CAPARAZON_TRADES;
            case PINTO -> List.of(relicOfTheDay());
        };
    }

    /** The relic the band sells today (the same for everyone; each player may buy it once a real day). */
    private static Trade relicOfTheDay() {
        String id = KanStats.EXILE_RELICS[(int) Math.floorMod(KanStats.realDay(), (long) KanStats.EXILE_RELICS.length)];
        int count = id.equals("shrieker_leech") ? EncounterStats.FIRST_KILL_LEECHES : 1;
        return Trade.kan(KanStats.EXILE_RELIC_PRICE, id, count, 1);
    }

    @Override
    protected boolean offeredTo(@Nullable Player player, int row) {
        if (role() != Role.PINTO || player == null) return true;
        return Ledger.get(player).relicDay() != KanStats.realDay();
    }

    /** The relic row counts per player (the ledger), not per trader: every player starts with one use. */
    @Override
    protected int usesFor(Player player, int row, int stored) {
        return role() == Role.PINTO ? 0 : stored;
    }

    @Override
    protected void onTraded(Player player, int row) {
        if (role() == Role.PINTO) {
            Ledger.set(player, Ledger.get(player).withRelicDay(KanStats.realDay()));
        }
    }

    @Override
    protected ItemStack resultFor(Player player, int row, ItemStack base) {
        if (role() != Role.CAPARAZON || row != PIT_MAP_ROW || !(level() instanceof ServerLevel level)) return base;
        BlockPos pit = nearestPit(level);
        if (pit == null) return ItemStack.EMPTY;
        return Notes.note(Component.translatable("item.bleachmod.pit_map"),
                Component.translatable("item.bleachmod.pit_map.line", pit.getX(), pit.getZ()),
                Component.translatable("item.bleachmod.pit_map.signed"));
    }

    private @Nullable BlockPos nearestPit(ServerLevel level) {
        long now = level.getGameTime();
        if (this.pitCachedAt == Long.MIN_VALUE || now - this.pitCachedAt > PIT_CACHE_TICKS) {
            this.pitCache = Notes.locate(level, "proving_pit", blockPosition());
            this.pitCachedAt = now;
        }
        return this.pitCache;
    }

    @Override
    protected boolean onTalk(net.minecraft.server.level.ServerPlayer player) {
        if (role() == Role.PINTO && Ledger.get(player).relicDay() == KanStats.realDay()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.exile.relic_sold"));
            return false;
        }
        return true;
    }

    // ------------------------------------------------------------------ band, despawning

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.showcaseMode || this.tickCount % 20 != 0) return;
        Player near = level.getNearestPlayer(this, CompanionStats.EXILE_DESPAWN_RANGE);
        if (near != null && !near.isSpectator()) this.lonelyTicks = 0;
        else if ((this.lonelyTicks += 20) >= CompanionStats.EXILE_DESPAWN_TICKS) discard();
    }

    @Nullable Entity leaderEntity() {
        return this.leader == null || !(level() instanceof ServerLevel level) ? null : level.getEntity(this.leader);
    }

    @Override
    public String modelKey() {
        return role().id;
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        if (this.leader != null) output.store("bleachmod_leader", UUIDUtil.CODEC, this.leader);
        output.putInt("bleachmod_lonely", this.lonelyTicks);
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.leader = input.read("bleachmod_leader", UUIDUtil.CODEC).orElse(null);
        this.lonelyTicks = input.getIntOr("bleachmod_lonely", 0);
    }

    /** Keeps a follower within a few blocks of the band leader. */
    private final class FollowLeaderGoal extends Goal {
        @Override
        public boolean canUse() {
            Entity l = leaderEntity();
            return l != null && getTradingPlayer() == null && distanceToSqr(l) > CompanionStats.BAND_SPREAD * CompanionStats.BAND_SPREAD;
        }

        @Override
        public void tick() {
            Entity l = leaderEntity();
            if (l == null) return;
            if (distanceToSqr(l) > CompanionStats.BAND_TELEPORT * CompanionStats.BAND_TELEPORT) {
                Vec3 at = l.position();
                teleportTo(at.x, at.y, at.z);
            } else if (getNavigation().isDone()) {
                getNavigation().moveTo(l, 0.9);
            }
        }
    }
}
