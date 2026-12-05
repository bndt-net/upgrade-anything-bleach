package com.bleachmod.entity;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * One of the four Espada of Las Noches. Sealed, then Resurrección at half health (model {@code <id>_released}), and
 * for Ulquiorra Segunda Etapa at 20% ({@code espada_ulquiorra_segunda}). Never leaves its hall; resets when no player
 * is near for 30 s. Each player who dealt at least 20% of the damage gets the Espada Sigil (by id); Nnoitra's Hierro
 * shrugs off weak blows.
 */
public class EspadaEntity extends HostileNpc {
    private final Map<UUID, Float> damageBy = new HashMap<>();
    private int aloneTicks;
    private boolean hadTarget;

    public EspadaEntity(EntityType<? extends NpcEntity> type, Level level) {
        super(type, level);
        if (kind().flies(1)) setNoGravity(true); // Cirucci hovers from the start
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean bypass = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (!bypass && kind() == NpcKind.ESPADA_NNOITRA && amount < NpcKind.HIERRO_MIN && SpiritSense.meleeBlow(source, level)) {
            // Hierro: the blade does not cut.
            CreatureSounds.play(this, CreatureSounds.Cue.HIERRO); // gated: unheard by players who cannot perceive it
            return false;
        }
        float before = getHealth();
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && source.getEntity() instanceof ServerPlayer p) {
            damageBy.merge(p.getUUID(), Math.max(0f, before - getHealth()), Float::sum);
            if (kind() == NpcKind.ESPADA_STARRK && phase() < 2 && isAlive()) {
                // A blow: the counter step (sidestep and a point-blank Cero) when ready; otherwise now and then a lazy sidestep.
                boolean countered = SpiritSense.meleeBlow(source, level) && NpcMoves.counterStep(this, p, level);
                if (!countered && getRandom().nextInt(3) == 0) NpcMoves.dodge(this, p, level);
            }
        }
        return hurt;
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.showcaseMode) return;
        LivingEntity target = getTarget();
        boolean hasTarget = target != null && target.isAlive();
        if (hasTarget && !this.hadTarget && anim() == Anim.NONE) {
            playAnim(Anim.A_ROAR, NpcKind.ROAR_TICKS);
            Vfx.play(level, position().add(0, getBbHeight() * 0.5, 0), VfxKind.BOSS_ROAR, Vec3.ZERO, getBbHeight() / 3f, NpcMoves.color(kind()),
                    p -> SpiritSense.shownTo(p, this, this.showcaseMode));
            CreatureSounds.play(this, CreatureSounds.Cue.ESPADA_NOTICE); // human form: a surge of pressure, not a beast's roar
        }
        this.hadTarget = hasTarget;
        // Reset: nobody within 48 blocks for 30 s.
        Player near = level.getNearestPlayer(this, NpcKind.RESET_RANGE);
        if (near != null && !near.isSpectator()) {
            this.aloneTicks = 0;
        } else if (++this.aloneTicks >= NpcKind.RESET_TICKS && (getHealth() < getMaxHealth() || phase() > 1)) {
            resetFight(level);
        }
    }

    private void resetFight(ServerLevel level) {
        this.aloneTicks = 0;
        this.damageBy.clear();
        this.hazards.clear();
        cancelMove();
        setTarget(null);
        setPhase(1);
        NpcMoves.onPhase(this, level, 1);
        setHealth(getMaxHealth());
        playAnim(Anim.NONE, 0);
        if (hasHome() && !isWithinHome()) {
            Vec3 home = Vec3.atBottomCenterOf(getHomePosition());
            teleportTo(home.x, home.y, home.z);
        }
    }

    /**
     * Rewards go straight to each player who dealt at least 20% of the damage (the Espada itself drops nothing): the
     * Sigil and full spirit XP once per player per real day, 375 XP for a repeat inside the day. The Espada returns to
     * its hall 20 minutes after the hall is empty ({@link EspadaReturns}).
     */
    @Override
    public void die(DamageSource source) {
        boolean wasDead = this.dead;
        super.die(source);
        if (wasDead || !this.dead || !(level() instanceof ServerLevel level)) return;
        if (!this.showcaseMode) EspadaReturns.schedule(level, getType(), hasHome() ? getHomePosition() : blockPosition());
        float total = 0;
        for (float f : this.damageBy.values()) total += f;
        if (total <= 0) return;
        NpcKind k = kind();
        long now = System.currentTimeMillis();
        for (Map.Entry<UUID, Float> e : this.damageBy.entrySet()) {
            if (e.getValue() / total < NpcKind.SIGIL_SHARE || !(level.getEntity(e.getKey()) instanceof ServerPlayer player)) continue;
            DuelRecord rec = Duels.record(player);
            long last = rec.espadaRewardAt(k.id);
            if (last <= 0 || now - last >= NpcKind.ESPADA_REWARD_PERIOD_MS || now < last) {
                player.setData(EntityInit.DUEL_RECORD, rec.withEspadaReward(k.id, now));
                Duels.give(player, NpcKind.Reward.of(k.sigilId()));
                Progression.awardXp(player, Progression.xpForTier(k.isPrivaron() ? NpcKind.PRIVARON_XP_TIER : 4));
            } else {
                Progression.awardXp(player, NpcKind.ESPADA_REPEAT_XP);
            }
            Quests.trigger(player, QuestEvent.KILL_HOLLOW, k.id, 1);
            Quests.trigger(player, QuestEvent.KILL_TIER, k.isPrivaron() ? "3" : "4", 1);
        }
    }

    @Override
    boolean canHarm(LivingEntity e) {
        return super.canHarm(e) && !e.is(ModKeys.HOLLOWS);
    }
}
