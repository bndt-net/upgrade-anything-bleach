package com.bleachmod.entity;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/**
 * Captain duels (Design/Factions.md, "Duels" and "Ranks"): challenge, forfeit, the non-lethal ending for both sides,
 * the 5-minute retry, first-win rewards and the ranks they unlock. Server side. Active duels live on the captain;
 * this class keeps the player-to-captain index and each player's saved {@link DuelRecord}.
 */
public final class Duels {
    private static final Map<UUID, CaptainEntity> ACTIVE = new HashMap<>();

    private Duels() {
    }

    public static boolean inDuel(Player player) {
        CaptainEntity c = ACTIVE.get(player.getUUID());
        return c != null && !c.isRemoved();
    }

    static DuelRecord record(ServerPlayer player) {
        return player.getData(EntityInit.DUEL_RECORD);
    }

    private static long now(ServerPlayer player) {
        return ((ServerLevel) player.level()).getServer().overworld().getGameTime();
    }

    // ------------------------------------------------------------------ start

    /** A player used a Zanpakuto on a captain. */
    static void challenge(ServerPlayer player, CaptainEntity captain) {
        NpcKind k = captain.kind();
        checkRank(player); // a player who reached Bankai since the last win may be owed a rank
        if (captain.duelist() != null) {
            player.sendOverlayMessage(Component.translatable(captain.duelist().equals(player.getUUID())
                    ? "message.bleachmod.duel.already" : "message.bleachmod.duel.busy"));
            return;
        }
        if (captain.isResting()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.duel.resting"));
            return;
        }
        if (inDuel(player)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.duel.already"));
            return;
        }
        SoulData data = Progression.get(player);
        if (!Progression.canHoldRank(data) || !data.isAwakened()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.duel.not_soul_reaper"));
            return;
        }
        if (Progression.rank(player) < k.challengeRank) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.duel.need_rank",
                    Component.translatable(Progression.rankKey(k.challengeRank))));
            return;
        }
        if (k == NpcKind.CAPTAIN_YAMAMOTO && data.level() < NpcKind.YAMAMOTO_LEVEL) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.duel.need_level", NpcKind.YAMAMOTO_LEVEL));
            return;
        }
        long wait = record(player).retryAt(k.id) - now(player);
        if (wait > 0) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.duel.retry", (wait + 19) / 20));
            return;
        }
        ACTIVE.put(player.getUUID(), captain);
        captain.startDuel(player);
        player.sendSystemMessage(Component.translatable("message.bleachmod.duel.begin", captain.getDisplayName()).withStyle(ChatFormatting.GOLD));
    }

    // ------------------------------------------------------------------ end

    /** The duel ended without a winner (captain unloaded, removed). */
    static void clear(UUID player) {
        ACTIVE.remove(player);
    }

    /** The captain yielded: the player wins. */
    static void playerWon(ServerPlayer player, CaptainEntity captain) {
        ACTIVE.remove(player.getUUID());
        NpcKind k = captain.kind();
        boolean first = !record(player).beat(k.id);
        player.setData(EntityInit.DUEL_RECORD, record(player).withWin(k.id));
        player.sendSystemMessage(Component.translatable("message.bleachmod.duel.won", captain.getDisplayName()).withStyle(ChatFormatting.GOLD));
        player.level().playSound(null, player.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, player.getSoundSource(), 0.8f, 1f);
        Quests.trigger(player, QuestEvent.KILL_HOLLOW, k.id, 1);
        BossInsight.onDuelWon(player, captain);
        if (first) {
            k.duelRewards().forEach(r -> give(player, r));
            if (k.duelXp() > 0) Progression.awardXp(player, k.duelXp());
        }
        checkRank(player);
    }

    /** The player lost (would have died) or forfeited (left the ring). */
    static void playerLost(ServerPlayer player, CaptainEntity captain, boolean forfeit) {
        ACTIVE.remove(player.getUUID());
        player.setData(EntityInit.DUEL_RECORD, record(player).withRetryAt(captain.kind().id, now(player) + NpcKind.RETRY_TICKS));
        player.sendSystemMessage(Component.translatable(forfeit ? "message.bleachmod.duel.forfeit" : "message.bleachmod.duel.lost",
                captain.getDisplayName()).withStyle(ChatFormatting.GRAY));
        captain.endDuel(true);
    }

    /** Non-lethal duels: neither side dies; the captain yields, the player is thrown out of the ring. */
    static void onLivingDeath(LivingDeathEvent event) {
        if (event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return; // /kill still kills
        if (event.getEntity() instanceof CaptainEntity captain && captain.duelist() != null) {
            event.setCanceled(true);
            captain.setHealth(1f);
            captain.yieldDuel();
        } else if (event.getEntity() instanceof ServerPlayer player && inDuel(player)) {
            CaptainEntity captain = ACTIVE.get(player.getUUID());
            event.setCanceled(true);
            player.setHealth(NpcKind.LOSER_HEALTH);
            player.clearFire();
            throwOut(player, captain);
            player.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, NpcKind.LOSER_WEAKNESS_TICKS, 0));
            playerLost(player, captain, false);
        }
    }

    private static void throwOut(ServerPlayer player, CaptainEntity captain) {
        Vec3 c = Vec3.atBottomCenterOf(captain.getHomePosition());
        Vec3 dir = new Vec3(player.getX() - c.x, 0, player.getZ() - c.z);
        if (dir.lengthSqr() < 1.0e-4) dir = new Vec3(1, 0, 0);
        Vec3 out = c.add(dir.normalize().scale(NpcKind.RING_RADIUS + 3));
        int y = player.level().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(out.x), (int) Math.floor(out.z));
        player.teleportTo(out.x, Math.max(y, c.y), out.z);
        player.fallDistance = 0;
    }

    // ------------------------------------------------------------------ ranks and rewards

    /** Grants every rank the player's duel wins and stage now earn (Design/Factions.md, Ranks). */
    static void checkRank(ServerPlayer player) {
        DuelRecord rec = record(player);
        SoulData data = Progression.get(player);
        if (rec.beat(NpcKind.CAPTAIN_SOI_FON.id)) Progression.setRank(player, 3);
        if (Progression.rank(player) >= 3 && rec.beat(NpcKind.CAPTAIN_BYAKUYA.id) && rec.beat(NpcKind.CAPTAIN_HITSUGAYA.id)
                && data.stage() >= Stage.BANKAI && Progression.setRank(player, 4)) {
            give(player, NpcKind.Reward.of("bleachmod:lieutenants_badge"));
        }
        if (Progression.rank(player) >= 4 && rec.beat(NpcKind.CAPTAIN_KENPACHI.id) && Progression.setRank(player, 5)) {
            give(player, NpcKind.Reward.of("bleachmod:captains_haori"));
        }
        if (Progression.rank(player) >= 5 && rec.beat(NpcKind.CAPTAIN_YAMAMOTO.id) && Progression.setRank(player, 6)) {
            ((ServerLevel) player.level()).getServer().getPlayerList().broadcastSystemMessage(
                    Component.translatable("message.bleachmod.captain_commander", player.getDisplayName()).withStyle(ChatFormatting.GOLD), false);
        }
    }

    /** Gives a reward by id; an item that is not registered (yet) is skipped silently. */
    @SuppressWarnings("unchecked")
    static void give(ServerPlayer player, NpcKind.Reward reward) {
        ItemStack stack = stackOf(reward.item(), reward.count());
        if (stack.isEmpty()) return;
        if (reward.spirit() != null) {
            DataComponentType<?> type = BuiltInRegistries.DATA_COMPONENT_TYPE.getValue(Identifier.parse("bleachmod:spirit"));
            if (type != null) stack.set((DataComponentType<String>) type, reward.spirit());
        }
        if (!player.getInventory().add(stack) && !stack.isEmpty()) {
            ItemEntity drop = new ItemEntity(player.level(), player.getX(), player.getY() + 0.5, player.getZ(), stack);
            drop.setTarget(player.getUUID());
            player.level().addFreshEntity(drop);
        }
    }

    /** A stack of a registered item by id, or empty. */
    static ItemStack stackOf(String id, int count) {
        return BuiltInRegistries.ITEM.getOptional(Identifier.parse(id)).map(item -> new ItemStack(item, count)).orElse(ItemStack.EMPTY);
    }
}
