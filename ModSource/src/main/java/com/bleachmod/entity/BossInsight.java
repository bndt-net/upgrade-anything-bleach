package com.bleachmod.entity;

import java.util.Set;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.level.storage.loot.LootTable;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;

/**
 * Upgrade Arsenal's Awakening Insight ({@code upgradearsenal:awakening_insight}, one skill point) from our bosses, 10% a
 * kill as from Upgrade Arsenal's own bosses. The roll is the loot table {@link #TABLE}
 * ({@code data/bleachmod/loot_table/entities/boss_insight.json}): its pool carries {@code neoforge:conditions}
 * ({@code neoforge:mod_loaded upgradearsenal} and {@code neoforge:registered} for the item), so without Upgrade Arsenal
 * (or with a version that has no such item) the pool is not even read and Bleach loads alone; its own condition is
 * killed_by_player and random_chance 0.1.
 *
 * <p>Rolled here rather than in each boss's table because the NPC bosses drop nothing by the owner's rule
 * ({@link NpcEntity#shouldDropLoot}) and a captain is never killed (he yields: {@link Duels#playerWon} rolls it), and
 * because the exclusions are not loot predicates: Upgrade Arsenal's Domain mobs, Proving Pit fighters, Hooleer summons,
 * /test exhibits and the showcase gallery's mobs never roll it.
 */
public final class BossInsight {
    public static final ResourceKey<LootTable> TABLE = ResourceKey.create(Registries.LOOT_TABLE, BleachMod.id("entities/boss_insight"));
    /** The item, for the test: never referenced as an object, so nothing here needs Upgrade Arsenal. */
    public static final String ITEM = "upgradearsenal:awakening_insight";
    /** Lowest Hollow tier that counts as a boss: Menos Grande (tier 2), then Adjuchas and Vasto Lorde. */
    public static final int MIN_HOLLOW_TIER = 2;
    /**
     * Mobs that never roll it: Upgrade Arsenal's Domain mobs and guardians ({@code com.upgradearsenal.DomainRun}, paid by
     * the Domain's own rewards), Proving Pit fighters (paid at the gong) and the /test showcase gallery's mobs.
     */
    public static final Set<String> NO_REWARD_TAGS = Set.of("upgradearsenal.domain_mob", "upgradearsenal.domain_guardian",
            ProvingPit.PIT_TAG, "bleachmod.gallery");

    private BossInsight() {
    }

    /** A boss for this drop: an NPC with a boss bar (captains, Espada, Privaron) or a Hollow of tier 2 and up. */
    public static boolean isBoss(LivingEntity e) {
        if (e instanceof NpcEntity npc) return npc.kind().bar != null;
        return e instanceof HollowEntity && ModKeys.tierOf(e.getType()) >= MIN_HOLLOW_TIER;
    }

    /** A boss that may roll it: not from a Domain, a pit run, a summon or a test. */
    public static boolean eligible(LivingEntity e) {
        if (!isBoss(e)) return false;
        for (String tag : NO_REWARD_TAGS) {
            if (e.entityTags().contains(tag)) return false;
        }
        if (e instanceof HollowEntity h) return !h.isSummoned() && !h.isPit() && !h.isShowcase();
        return !(e instanceof NpcEntity n) || !n.showcaseMode;
    }

    /** Death drops of a boss killed by a player (the table checks the player again). */
    static void onDrops(LivingDropsEvent event) {
        LivingEntity e = event.getEntity();
        if (!(e.level() instanceof ServerLevel level) || !event.isRecentlyHit() || !eligible(e)) return;
        if (!level.getGameRules().get(GameRules.MOB_DROPS)) return;
        e.dropFromLootTable(level, event.getSource(), true, TABLE, stack -> {
            ItemEntity item = new ItemEntity(level, e.getX(), e.getY(), e.getZ(), stack);
            item.setDefaultPickUpDelay();
            event.getDrops().add(item);
        });
    }

    /** A captain who yields to a player is beaten as surely as a boss killed: the same roll, at his feet. */
    static void onDuelWon(ServerPlayer player, CaptainEntity captain) {
        if (!(captain.level() instanceof ServerLevel level) || !eligible(captain)) return;
        if (!level.getGameRules().get(GameRules.MOB_DROPS)) return;
        if (captain.getLastHurtByPlayer() == null) captain.setLastHurtByPlayer(player, 100);
        captain.dropFromLootTable(level, player.damageSources().playerAttack(player), true, TABLE);
    }
}
