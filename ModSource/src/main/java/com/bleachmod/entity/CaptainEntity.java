package com.bleachmod.entity;

import java.util.UUID;

import com.bleachmod.core.ModKeys;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * A Gotei 13 captain. Neutral and untouchable until challenged: use a Zanpakuto on the captain to start a duel
 * ({@link Duels}). During a duel only the duelist can hurt the captain and the captain fights only the duelist; at 0
 * health the captain yields (kneels, heals fully after a minute) instead of dying.
 */
public class CaptainEntity extends NpcEntity {
    private UUID duelist;
    private int restTicks;

    public CaptainEntity(EntityType<? extends NpcEntity> type, Level level) {
        super(type, level);
    }

    public UUID duelist() {
        return this.duelist;
    }

    boolean isResting() {
        return this.restTicks > 0;
    }

    // ------------------------------------------------------------------ duel

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || this.showcaseMode || !player.getItemInHand(hand).is(ModKeys.ZANPAKUTO)) {
            return super.mobInteract(player, hand);
        }
        if (player instanceof ServerPlayer sp) Duels.challenge(sp, this);
        return InteractionResult.SUCCESS;
    }

    void startDuel(ServerPlayer player) {
        this.duelist = player.getUUID();
        setHealth(getMaxHealth());
        setPhase(1);
        if (level() instanceof ServerLevel sl) NpcMoves.onPhase(this, sl, 1); // eyepatch back on, feet on the ground
        lookAt(player, 30f, 30f);
        playAnim(Anim.A_CHALLENGE, NpcKind.CHALLENGE_TICKS);
        this.meleeCooldown = this.shotCooldown = NpcKind.CHALLENGE_TICKS;
        this.sigCooldown[0] = NpcKind.CHALLENGE_TICKS + NpcKind.SIGNATURE_GAP;
        this.sigCooldown[1] = NpcKind.CHALLENGE_TICKS + 2 * NpcKind.SIGNATURE_GAP;
        this.lastSignature = this.forcedSignature = -1;
        setTarget(player);
        if (this.bar != null) {
            this.bar.setProgress(1f);
            this.bar.addPlayer(player);
        }
        CreatureSounds.play(this, CreatureSounds.Cue.CHALLENGE); // the blade drawn, the captain's pressure rises
    }

    /** Ends the duel and puts the captain back to rest at the post. */
    void endDuel(boolean captainWon) {
        this.duelist = null;
        cancelMove();
        setTarget(null);
        this.hazards.clear();
        this.marks.clear();
        if (this.bar != null) this.bar.removeAllPlayers();
        setPhase(1);
        NpcMoves.onPhase(this, (ServerLevel) level(), 1);
        if (captainWon) {
            setHealth(getMaxHealth());
            playAnim(Anim.NONE, 0);
        }
    }

    /** Health reached 0 in a duel: kneel; the duelist wins. */
    void yieldDuel() {
        ServerPlayer player = this.duelist != null && level() instanceof ServerLevel sl && sl.getEntity(this.duelist) instanceof ServerPlayer p ? p : null;
        UUID who = this.duelist;
        endDuel(false);
        this.restTicks = NpcKind.YIELD_TICKS;
        playAnim(Anim.A_YIELD, NpcKind.YIELD_TICKS);
        getNavigation().stop();
        if (player != null) Duels.playerWon(player, this);
        else if (who != null) Duels.clear(who);
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.restTicks > 0 && --this.restTicks == 0) {
            setHealth(getMaxHealth());
            playAnim(Anim.NONE, 0);
        }
        if (this.duelist != null && this.tickCount % 10 == 0) {
            Entity e = level.getEntity(this.duelist);
            if (!(e instanceof ServerPlayer player) || !player.isAlive()) {
                UUID who = this.duelist;
                endDuel(true);
                Duels.clear(who);
            } else if (!Vec3.atBottomCenterOf(getHomePosition()).closerThan(player.position(), NpcKind.RING_RADIUS + NpcKind.FORFEIT_MARGIN)) {
                Duels.playerLost(player, this, true);
            } else if (getTarget() != player) {
                setTarget(player);
            }
        }
        if (this.duelist == null && getTarget() != null) setTarget(null);
    }

    /**
     * The duel is not saved, so a captain loaded from disk has none: back to the sealed phase with its extras undone
     * (Hitsugaya's flight, Kenpachi's eyepatch). A /test exhibit keeps the phase it was shown in.
     */
    @Override
    protected void readAdditionalSaveData(net.minecraft.world.level.storage.ValueInput input) {
        super.readAdditionalSaveData(input);
        if (this.showcaseMode || phase() == 1) return;
        setPhase(1);
        if (level() instanceof ServerLevel sl) NpcMoves.onPhase(this, sl, 1);
        else setNoGravity(kind().flies(1));
    }

    @Override
    protected boolean phasesActive() {
        return this.duelist != null;
    }

    @Override
    protected boolean barForAll() {
        return false;
    }

    // ------------------------------------------------------------------ damage: only the duelist counts

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return super.hurtServer(level, source, amount);
        Entity attacker = source.getEntity();
        if (this.duelist == null) {
            if (attacker instanceof ServerPlayer p && !this.showcaseMode) {
                p.sendOverlayMessage(Component.translatable("message.bleachmod.duel.no_challenge"));
            }
            return false;
        }
        if (attacker == null || !this.duelist.equals(attacker.getUUID())) return false; // outside interference is ignored
        return super.hurtServer(level, source, amount);
    }

    @Override
    boolean canHarm(LivingEntity e) {
        return e == getTarget() && e.isAlive();
    }

    @Override
    public void remove(RemovalReason reason) {
        if (this.duelist != null) Duels.clear(this.duelist);
        super.remove(reason);
    }
}
