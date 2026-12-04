package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

import com.bleachmod.BleachMod;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

/**
 * Slain Espada waiting to return to their halls (Design/Balance.md section 10): once no player has been within
 * {@link NpcKind#RESET_RANGE} of the hall for {@link NpcKind#ESPADA_RETURN_TICKS}, and the hall is loaded, the Espada
 * stands there again. Saved per level.
 */
final class EspadaReturns extends SavedData {
    /** One pending return. {@code emptySince} is the game time the hall was last seen empty, or -1 while occupied. */
    private record Pending(String type, BlockPos hall, long emptySince) {
        static final Codec<Pending> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("type").forGetter(Pending::type),
                BlockPos.CODEC.fieldOf("hall").forGetter(Pending::hall),
                Codec.LONG.fieldOf("empty_since").forGetter(Pending::emptySince)).apply(i, Pending::new));
    }

    private static final Codec<EspadaReturns> CODEC = Pending.CODEC.listOf().xmap(EspadaReturns::new, r -> r.pending);
    private static final SavedDataType<EspadaReturns> TYPE = new SavedDataType<>(BleachMod.id("espada_returns"), EspadaReturns::new, CODEC);
    /** How often (ticks) the halls are checked. */
    private static final int CHECK_INTERVAL = 20;

    private final List<Pending> pending;

    private EspadaReturns() {
        this(List.of());
    }

    private EspadaReturns(List<Pending> pending) {
        this.pending = new ArrayList<>(pending);
    }

    private static EspadaReturns get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(TYPE);
    }

    static void schedule(ServerLevel level, EntityType<?> type, BlockPos hall) {
        EspadaReturns data = get(level);
        data.pending.add(new Pending(BuiltInRegistries.ENTITY_TYPE.getKey(type).toString(), hall.immutable(), -1L));
        data.setDirty();
    }

    static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.getGameTime() % CHECK_INTERVAL != 0) return;
        EspadaReturns data = level.getDataStorage().get(TYPE);
        if (data == null || data.pending.isEmpty()) return;
        long now = level.getGameTime();
        boolean dirty = false;
        for (int i = 0; i < data.pending.size(); i++) {
            Pending p = data.pending.get(i);
            Vec3 at = Vec3.atBottomCenterOf(p.hall());
            boolean occupied = level.getNearestPlayer(at.x, at.y, at.z, NpcKind.RESET_RANGE, false) != null;
            if (occupied) {
                if (p.emptySince() >= 0) {
                    data.pending.set(i, new Pending(p.type(), p.hall(), -1L));
                    dirty = true;
                }
            } else if (p.emptySince() < 0) {
                data.pending.set(i, new Pending(p.type(), p.hall(), now));
                dirty = true;
            }
        }
        for (Iterator<Pending> it = data.pending.iterator(); it.hasNext(); ) {
            Pending p = it.next();
            NpcKind kind = NpcKind.byId(Identifier.parse(p.type()).getPath());
            int wait = kind == null ? NpcKind.ESPADA_RETURN_TICKS : kind.returnTicks();
            if (p.emptySince() < 0 || now - p.emptySince() < wait || !level.isLoaded(p.hall())) continue;
            EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.getOptional(Identifier.parse(p.type())).orElse(null);
            Entity e = type == null ? null : type.create(level, EntitySpawnReason.TRIGGERED);
            if (e != null) {
                Vec3 at = Vec3.atBottomCenterOf(p.hall());
                e.snapTo(at.x, at.y, at.z);
                if (e instanceof NpcEntity npc) npc.setHomeTo(p.hall(), NpcKind.HALL_RADIUS);
                level.addFreshEntity(e);
            }
            it.remove();
            dirty = true;
        }
        if (dirty) data.setDirty();
    }
}
