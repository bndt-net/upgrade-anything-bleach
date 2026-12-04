package com.bleachmod.entity;

import java.util.UUID;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;

/** A Vasto Lorde: a Hollow with a boss bar, shown to every player who can see it. */
public class VastoLordeEntity extends HollowEntity {
    private final ServerBossEvent bar;
    /** Players this Vasto Lorde is tracked by; the bar shows only to those who sense it (spirit sense). */
    private final java.util.Set<ServerPlayer> seen = new java.util.HashSet<>();

    public VastoLordeEntity(EntityType<? extends HollowEntity> type, Level level) {
        super(type, level);
        BossEvent.BossBarColor colour = switch (kind()) {
            case VASTO_HARRIBEL -> BossEvent.BossBarColor.YELLOW;
            case VASTO_BARAGGAN -> BossEvent.BossBarColor.PURPLE;
            case VASTO_ULQUIORRA -> BossEvent.BossBarColor.GREEN;
            case VASTO_WHITE -> BossEvent.BossBarColor.WHITE;
            default -> BossEvent.BossBarColor.RED;
        };
        this.bar = new ServerBossEvent(UUID.randomUUID(), getDisplayName(), colour, BossEvent.BossBarOverlay.NOTCHED_10);
    }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        this.seen.add(player);
        if (!isShowcase() && com.bleachmod.entity.bossbar.BossBarRules.wants(this.bar, this, player)) this.bar.addPlayer(player);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        this.seen.remove(player);
        this.bar.removePlayer(player);
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        this.bar.setProgress(Math.clamp(getHealth() / getMaxHealth(), 0f, 1f));
        if (this.tickCount % 20 == 0) {
            if (isShowcase()) this.bar.removeAllPlayers();
            else SpiritSense.syncBar(this.bar, this, this.seen);
        }
    }

    @Override
    public void setCustomName(Component name) {
        super.setCustomName(name);
        if (this.bar != null) this.bar.setName(getDisplayName());
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        this.bar.setProgress(0f);
    }

    @Override
    public void remove(RemovalReason reason) {
        super.remove(reason);
        this.bar.removeAllPlayers();
        this.seen.clear();
    }
}
