package com.bleachmod.entity;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.core.Balance;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.entity.EncounterStats.Gap;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.UUIDUtil;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * First encounters (Design/Expansion.md section 13). The first time a Hollow of a kind the player has never killed
 * targets them or is hurt by them, an Encounter starts on that one Hollow: a name card, a roar, a pressure burst and
 * (unless the Hollow is "beneath you") a boss bar shown only to the encounter's players. The Hollow is scaled by the
 * pressure gap with transient attribute modifiers (gone when it unloads or the encounter ends). A Hollow is one
 * encounter at a time; every first-timer who joins it sees the card and the bar, the highest gap sets the scaling, and
 * every first-timer who dealt damage gets the first-kill reward. All server side. The running encounter is in memory;
 * the minimum to resume it (gap, enraged, first-timers, damagers) is also kept in the Hollow's own NeoForge persistent
 * data ({@link #SAVE_KEY}), so after a restart or chunk reload the bar, scaling and helper list come back the first time
 * the Hollow targets or is hurt by a player, and the first-kill reward still reaches every helper.
 *
 * <p>Not for: Hollows the player cannot notice, /test showcase mobs, Gillians called by a Hooleer (they never give
 * rewards), creative or spectator players. Summoning-circle Hollows do count.
 */
public final class Encounters {
    private static final Identifier HEALTH_ID = BleachMod.id("encounter_health");
    private static final Identifier DAMAGE_ID = BleachMod.id("encounter_damage");
    private static final Identifier SPEED_ID = BleachMod.id("encounter_enrage");
    /** Key in the Hollow's persistent data holding a running encounter. */
    private static final String SAVE_KEY = "bleachmod_encounter";

    private static final class Encounter {
        final HollowEntity hollow;
        int gap;
        Gap scale;
        /** First-timers who joined: they see the bar. */
        final Set<UUID> firstTimers = new LinkedHashSet<>();
        /** Everyone who dealt damage while it ran. */
        final Set<UUID> damagers = new HashSet<>();
        ServerBossEvent bar;
        boolean enraged;
        int idleSeconds;

        Encounter(HollowEntity hollow) {
            this.hollow = hollow;
        }
    }

    /** By Hollow UUID. */
    private static final Map<UUID, Encounter> ACTIVE = new HashMap<>();

    private Encounters() {
    }

    /** True if this Hollow can be an encounter at all. */
    static boolean eligible(HollowEntity hollow) {
        return hollow.kind().isHollow() && !hollow.isShowcase() && !hollow.isSummoned() && !hollow.isPit() && hollow.isAlive() && !hollow.isRemoved();
    }

    /** True if this player is being shown this Hollow's encounter bar (field bars stay out of the way). */
    public static boolean showsBarTo(LivingEntity hollow, ServerPlayer player) {
        Encounter e = ACTIVE.get(hollow.getUUID());
        return e != null && e.bar != null && e.bar.getPlayers().contains(player);
    }

    /** True if this Hollow is in an encounter right now. */
    public static boolean inEncounter(LivingEntity hollow) {
        return ACTIVE.containsKey(hollow.getUUID());
    }

    // ------------------------------------------------------------------ starting and joining

    private static void engage(HollowEntity hollow, ServerPlayer player, boolean dealtDamage) {
        if (!(hollow.level() instanceof ServerLevel level) || player.isCreative() || player.isSpectator()) return;
        Encounter e = active(hollow, true);
        if (e != null && dealtDamage && e.damagers.add(player.getUUID())) persist(e);
        if (!eligible(hollow) || !SpiritSense.senses(hollow, player)) return;
        HollowKind kind = hollow.kind();
        if (Bestiary.get(player).hasKilled(kind)) return;
        if (e != null && e.firstTimers.contains(player.getUUID())) return;

        Bestiary.markMet(player, kind);
        int gap = SpiritPressure.rating(hollow) - SpiritPressure.rating(player);
        Gap g = Gap.of(gap);
        boolean fresh = e == null;
        if (fresh) {
            e = new Encounter(hollow);
            e.gap = gap;
            e.scale = g;
            ACTIVE.put(hollow.getUUID(), e);
            scale(hollow, g, true);
        } else if (gap > e.gap) {
            // Group rule: the highest gap sets the scaling. Never scales down.
            e.gap = gap;
            if (g.ordinal() > e.scale.ordinal()) {
                e.scale = g;
                scale(hollow, g, false);
            }
        }
        e.firstTimers.add(player.getUUID());
        if (dealtDamage) e.damagers.add(player.getUUID());
        persist(e);

        card(player, hollow, g);
        if (g != Gap.BENEATH_YOU) {
            Vfx.play(level, player.position(), VfxKind.PRESSURE_CRUSH, Vec3.ZERO, EncounterStats.BURST_SCALE, hollow.bossColor(),
                    p -> SpiritSense.perceives(p, hollow));
            if (fresh) hollow.roar(level, false);
        }
        syncBar(e, level.getServer());
    }

    // ------------------------------------------------------------------ saving with the Hollow

    /**
     * The running encounter of this Hollow: in memory, or resumed from its persistent data after a reload. With
     * {@code resume} false (the Hollow is dying) only the lists are read back, nothing is re-applied to the Hollow.
     */
    private static Encounter active(HollowEntity hollow, boolean resume) {
        Encounter e = ACTIVE.get(hollow.getUUID());
        if (e != null || !hollow.getPersistentData().contains(SAVE_KEY)) return e;
        CompoundTag tag = hollow.getPersistentData().getCompoundOrEmpty(SAVE_KEY);
        e = new Encounter(hollow);
        e.gap = tag.getIntOr("gap", 0);
        e.scale = Gap.of(e.gap);
        tag.read("first", UUIDUtil.CODEC_LINKED_SET).ifPresent(e.firstTimers::addAll);
        tag.read("damagers", UUIDUtil.CODEC_SET).ifPresent(e.damagers::addAll);
        if (!resume) return e;
        if (!eligible(hollow)) {
            forget(hollow);
            return null;
        }
        ACTIVE.put(hollow.getUUID(), e);
        // Transient modifiers were lost with the unload: put them back, keeping the saved health share.
        scale(hollow, e.scale, false);
        if (tag.getBooleanOr("enraged", false)) {
            e.enraged = true;
            modifier(hollow, Attributes.MOVEMENT_SPEED, SPEED_ID, EncounterStats.ENRAGE_SPEED);
            modifier(hollow, Attributes.FLYING_SPEED, SPEED_ID, EncounterStats.ENRAGE_SPEED);
        }
        return e;
    }

    private static void persist(Encounter e) {
        CompoundTag tag = new CompoundTag();
        tag.putInt("gap", e.gap);
        tag.putBoolean("enraged", e.enraged);
        tag.store("first", UUIDUtil.CODEC_LINKED_SET, e.firstTimers);
        tag.store("damagers", UUIDUtil.CODEC_SET, e.damagers);
        e.hollow.getPersistentData().put(SAVE_KEY, tag);
    }

    private static void forget(HollowEntity hollow) {
        hollow.getPersistentData().remove(SAVE_KEY);
    }

    /** Health and damage bonuses for the band; heals to full at the start, keeps the health share on a rescale. */
    private static void scale(HollowEntity hollow, Gap g, boolean healFull) {
        float share = hollow.getHealth() / Math.max(1f, hollow.getMaxHealth());
        // The larger of the encounter bonus and the strength buff the mob already carries, never their sum.
        modifier(hollow, Attributes.MAX_HEALTH, HEALTH_ID, Balance.encounterBonus(hollow, true, g.health));
        modifier(hollow, Attributes.ATTACK_DAMAGE, DAMAGE_ID, Balance.encounterBonus(hollow, false, g.damage));
        hollow.setHealth(healFull ? hollow.getMaxHealth() : share * hollow.getMaxHealth());
    }

    private static void modifier(LivingEntity mob, Holder<Attribute> attribute, Identifier id, double amount) {
        AttributeInstance inst = mob.getAttribute(attribute);
        if (inst == null) return;
        if (amount == 0) inst.removeModifier(id);
        else inst.addOrUpdateTransientModifier(new AttributeModifier(id, amount, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
    }

    /** Name card: "GRAND FISHER" over "Hollow — Dangerous" ("… Run." when Overwhelming). */
    private static void card(ServerPlayer player, HollowEntity hollow, Gap g) {
        HollowKind k = hollow.kind();
        Component cls = Component.translatable("encounter.bleachmod.class." + k.tier);
        Component band = Component.translatable("encounter.bleachmod.gap." + g.id);
        MutableComponent sub = Component.translatable(g == Gap.OVERWHELMING ? "encounter.bleachmod.subtitle_run" : "encounter.bleachmod.subtitle",
                cls, band);
        ChatFormatting colour = switch (g) {
            case BENEATH_YOU -> ChatFormatting.GRAY;
            case WORTHY -> ChatFormatting.WHITE;
            case DANGEROUS -> ChatFormatting.GOLD;
            case OVERWHELMING -> ChatFormatting.DARK_RED;
        };
        player.connection.send(new ClientboundSetTitlesAnimationPacket(EncounterStats.CARD_FADE_IN, EncounterStats.CARD_STAY,
                EncounterStats.CARD_FADE_OUT));
        player.connection.send(new ClientboundSetSubtitleTextPacket(sub.withStyle(colour)));
        player.connection.send(new ClientboundSetTitleTextPacket(Component.translatable("encounter.bleachmod.name." + k.id)
                .withStyle(ChatFormatting.BOLD, colour)));
    }

    // ------------------------------------------------------------------ the bar, enrage, ending

    /** Shows the bar to the first-timers who are near and alive; hides it from the rest. Creates it once the band has one. */
    private static int syncBar(Encounter e, MinecraftServer server) {
        // A Vasto Lorde already carries its own bar for everyone who senses it.
        boolean wantsBar = e.scale.bar && !(e.hollow instanceof VastoLordeEntity);
        if (wantsBar && e.bar == null) {
            e.bar = new ServerBossEvent(UUID.randomUUID(), e.hollow.getDisplayName(), e.scale.colour,
                    e.scale == Gap.WORTHY ? BossEvent.BossBarOverlay.PROGRESS : BossEvent.BossBarOverlay.NOTCHED_10);
        }
        if (e.bar != null) {
            e.bar.setColor(e.scale.colour);
            e.bar.setProgress(Math.clamp(e.hollow.getHealth() / e.hollow.getMaxHealth(), 0f, 1f));
        }
        int present = 0;
        double leash = EncounterStats.ENCOUNTER_LEASH;
        for (UUID id : e.firstTimers) {
            ServerPlayer p = server.getPlayerList().getPlayer(id);
            boolean near = p != null && p.isAlive() && p.level() == e.hollow.level() && p.distanceToSqr(e.hollow) <= leash * leash
                    && SpiritSense.senses(e.hollow, p);
            if (near) present++;
            if (e.bar != null && p != null) {
                // Present players see the bar while they are in the fight itself (range and line of interest).
                if (near && com.bleachmod.entity.bossbar.BossBarRules.wants(e.bar, e.hollow, p)) e.bar.addPlayer(p);
                else e.bar.removePlayer(p);
            }
        }
        return present;
    }

    static void onServerTick(ServerTickEvent.Post event) {
        if (ACTIVE.isEmpty()) return;
        MinecraftServer server = event.getServer();
        boolean second = server.getTickCount() % 20 == 0;
        for (Iterator<Encounter> it = ACTIVE.values().iterator(); it.hasNext(); ) {
            Encounter e = it.next();
            HollowEntity h = e.hollow;
            if (h.isRemoved() || !h.isAlive()) {
                if (e.bar != null) e.bar.removeAllPlayers();
                it.remove();
                continue;
            }
            if (e.bar != null) e.bar.setProgress(Math.clamp(h.getHealth() / h.getMaxHealth(), 0f, 1f));
            if (e.scale.enrage && !e.enraged && h.getHealth() <= h.getMaxHealth() * EncounterStats.ENRAGE_AT
                    && h.level() instanceof ServerLevel level) {
                e.enraged = true;
                modifier(h, Attributes.MOVEMENT_SPEED, SPEED_ID, EncounterStats.ENRAGE_SPEED);
                modifier(h, Attributes.FLYING_SPEED, SPEED_ID, EncounterStats.ENRAGE_SPEED);
                h.roar(level, true);
                persist(e);
                for (UUID id : e.firstTimers) {
                    ServerPlayer p = server.getPlayerList().getPlayer(id);
                    if (p != null && p.level() == level) {
                        p.sendOverlayMessage(Component.translatable("encounter.bleachmod.enrage", h.getDisplayName()).withStyle(ChatFormatting.RED));
                    }
                }
            }
            if (second) {
                if (syncBar(e, server) > 0) {
                    e.idleSeconds = 0;
                } else if (++e.idleSeconds >= EncounterStats.ENCOUNTER_IDLE_SECONDS) {
                    end(e);
                    it.remove();
                }
            }
        }
    }

    /** Everyone left or fell: the Hollow returns to normal (scaling off, health clamped) and may start a new encounter later. */
    private static void end(Encounter e) {
        if (e.bar != null) e.bar.removeAllPlayers();
        HollowEntity h = e.hollow;
        modifier(h, Attributes.MAX_HEALTH, HEALTH_ID, 0);
        modifier(h, Attributes.ATTACK_DAMAGE, DAMAGE_ID, 0);
        modifier(h, Attributes.MOVEMENT_SPEED, SPEED_ID, 0);
        modifier(h, Attributes.FLYING_SPEED, SPEED_ID, 0);
        if (h.getHealth() > h.getMaxHealth()) h.setHealth(h.getMaxHealth());
        forget(h);
    }

    static void onServerStopping(ServerStoppingEvent event) {
        for (Encounter e : ACTIVE.values()) {
            if (e.bar != null) e.bar.removeAllPlayers();
        }
        ACTIVE.clear();
    }

    // ------------------------------------------------------------------ triggers

    /** Runs after spirit sense and the crown have had their say (registered at LOWEST, cancelled events skipped). */
    static void onChangeTarget(LivingChangeTargetEvent event) {
        if (event.getEntity() instanceof HollowEntity hollow && !hollow.level().isClientSide()
                && event.getNewAboutToBeSetTarget() instanceof ServerPlayer player) {
            engage(hollow, player, false);
        }
    }

    static void onDamagePost(LivingDamageEvent.Post event) {
        if (event.getEntity() instanceof HollowEntity hollow && !hollow.level().isClientSide()
                && event.getSource().getEntity() instanceof ServerPlayer player && event.getHealthDamage() > 0) {
            engage(hollow, player, true);
        }
    }

    // ------------------------------------------------------------------ the first kill

    /**
     * Called by {@link HollowEntity#die} after the normal kill reward (never for summoned or showcase Hollows). The killer
     * and every first-timer who dealt damage during the encounter get the first-kill reward if they have never killed
     * this kind: the killer 2x more spirit XP on top of the normal kill (3x in all), other first-timers 3x; the mask
     * trophy, the kind's relic(s), the quest trigger {@code first_<kind>}, and the bestiary entry.
     */
    static void onHollowDeath(HollowEntity hollow, ServerPlayer killer) {
        if (!(hollow.level() instanceof ServerLevel level)) return;
        Encounter e = active(hollow, false);
        ACTIVE.remove(hollow.getUUID());
        forget(hollow);
        if (e != null && e.bar != null) {
            e.bar.setProgress(0f);
            e.bar.removeAllPlayers();
        }
        HollowKind kind = hollow.kind();
        Set<UUID> due = new LinkedHashSet<>();
        if (killer != null) due.add(killer.getUUID());
        if (e != null) {
            for (UUID id : e.firstTimers) if (e.damagers.contains(id)) due.add(id);
        }
        for (UUID id : due) {
            ServerPlayer p = level.getServer().getPlayerList().getPlayer(id);
            if (p == null || p.isSpectator()) continue;
            if (!Bestiary.get(p).hasKilled(kind)) firstKill(p, hollow, p == killer);
            Bestiary.markKilled(p, kind);
        }
    }

    private static void firstKill(ServerPlayer player, HollowEntity hollow, boolean killer) {
        HollowKind k = hollow.kind();
        int base = (int) Math.round(Progression.xpForTier(k.tier) * k.xpScale() * EntityHooks.xpMultiplier.applyAsDouble(player, hollow));
        int times = killer ? EncounterStats.FIRST_KILL_XP_MULTIPLIER - 1 : EncounterStats.FIRST_KILL_XP_MULTIPLIER;
        if (base > 0) Progression.awardXp(player, base * times);
        Item mask = BossDrops.mask(k);
        if (mask != null) give(player, new ItemStack(mask));
        for (ItemStack relic : BossDrops.firstKillRelics(k)) give(player, relic);
        Quests.trigger(player, QuestEvent.KILL_HOLLOW, "first_" + k.id, 1);
        player.sendSystemMessage(Component.translatable("message.bleachmod.first_kill", hollow.getType().getDescription())
                .withStyle(ChatFormatting.GOLD));
    }

    /** Into the inventory, or at the player's feet if it is full. */
    private static void give(ServerPlayer player, ItemStack stack) {
        if (!player.getInventory().add(stack) && !stack.isEmpty()) player.spawnAtLocation((ServerLevel) player.level(), stack);
    }
}
