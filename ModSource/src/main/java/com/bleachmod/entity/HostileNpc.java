package com.bleachmod.entity;

import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.level.Level;

/** An NPC that counts as an enemy (Arrancar, and through {@link EspadaEntity} the Espada): golems and the like treat it as one. */
public class HostileNpc extends NpcEntity implements Enemy {
    public HostileNpc(EntityType<? extends NpcEntity> type, Level level) {
        super(type, level);
    }

    /** Arrancar grunts count as Adjuchas-class Hollows (tier 3 tag) for spirit XP and quests. */
    @Override
    public void die(DamageSource source) {
        boolean wasDead = this.dead;
        super.die(source);
        if (wasDead || !this.dead || !(level() instanceof ServerLevel) || kind().role != NpcKind.Role.ARRANCAR) return;
        ServerPlayer player = source.getEntity() instanceof ServerPlayer p ? p
                : getLastHurtByPlayer() instanceof ServerPlayer p ? p : null;
        if (player == null) return;
        Progression.awardXp(player, Progression.xpForTier(3));
        Quests.trigger(player, QuestEvent.KILL_HOLLOW, kind().id, 1);
        Quests.trigger(player, QuestEvent.KILL_TIER, "3", 1);
    }
}
