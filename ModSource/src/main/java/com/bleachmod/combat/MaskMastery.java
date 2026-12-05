package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.charm.Charms;
import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/**
 * Mask mastery (Design/Expansion.md section 21.2), server side. Every {@link CombatStats#MASK_MASTERY_KILLS_PER_SECOND}
 * Hollow kills made with the Hollow Mask on in Hueco Mundo add one second to the mask, up to
 * {@link CombatStats#MASK_MASTERY_MAX_SECONDS}. The kill count is saved ({@link CombatAttachments#MASK_KILLS}).
 *
 * <p>How the seconds work: each wearing, the first mastery seconds cost no upkeep (it is given back each second), so the
 * mask lasts that much longer. Seconds spent come back one per second with the mask off, so taking the mask off and on
 * again gains nothing.
 */
final class MaskMastery {
    private static final int SECOND = 20;
    /** Mastery seconds still free this wearing; absent means full. Not saved: a fresh login starts full. */
    private static final Map<UUID, Integer> LEFT = new HashMap<>();

    /** Extra mask seconds this player has earned. */
    static int bonusSeconds(Player player) {
        int kills = player.getData(CombatAttachments.MASK_KILLS);
        return Math.min(CombatStats.MASK_MASTERY_MAX_SECONDS, kills / CombatStats.MASK_MASTERY_KILLS_PER_SECOND);
    }

    /** Called every tick from {@link CombatEvents#onPlayerTick}. */
    static void tick(ServerPlayer player) {
        if (player.tickCount % SECOND != 0) {
            return;
        }
        int bonus = bonusSeconds(player);
        if (bonus <= 0) {
            return;
        }
        SoulData data = Progression.get(player);
        int left = Math.min(bonus, LEFT.getOrDefault(player.getUUID(), bonus));
        if (!data.masked()) {
            left = Math.min(bonus, left + CombatStats.MASK_MASTERY_RECOVER_PER_SECOND);
        } else if (left > 0 && data.reiatsu() > 0f) {
            left--;
            float refund = CombatStats.MASK_MASTERY_REFUND_PER_SECOND;
            if (Charms.has(player, CombatItems.MASK_FRAGMENT_CHARM.get())) {
                refund -= CombatStats.MASK_FRAGMENT_REFUND_PER_SECOND;
            }
            if (!Unbound.free(player) && refund > 0f) {
                float max = Progression.maxReiatsu(player, data);
                Progression.set(player, data.withReiatsu(Math.min(max, data.reiatsu() + refund)));
            }
        }
        if (left >= bonus) {
            LEFT.remove(player.getUUID());
        } else {
            LEFT.put(player.getUUID(), left);
        }
    }

    /** A Hollow killed by a masked player in Hueco Mundo counts toward mastery. */
    static void onDeath(LivingDeathEvent event) {
        if (!(event.getSource().getEntity() instanceof ServerPlayer player)) {
            return;
        }
        LivingEntity victim = event.getEntity();
        if (player.level().dimension() != ModKeys.HUECO_MUNDO || !Progression.get(player).masked()
                || !victim.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS)) {
            return;
        }
        int before = bonusSeconds(player);
        if (before >= CombatStats.MASK_MASTERY_MAX_SECONDS) {
            return;
        }
        player.setData(CombatAttachments.MASK_KILLS, player.getData(CombatAttachments.MASK_KILLS) + 1);
        int after = bonusSeconds(player);
        if (after > before) {
            Quests.trigger(player, QuestEvent.ABILITY, "mask_mastery", 1);
            player.sendSystemMessage(Component.translatable(after >= CombatStats.MASK_MASTERY_MAX_SECONDS
                    ? "message.bleachmod.mask_mastery.max" : "message.bleachmod.mask_mastery.gain", after)
                    .withStyle(ChatFormatting.DARK_RED));
        }
    }

    static void forget(Player player) {
        LEFT.remove(player.getUUID());
    }

    private MaskMastery() {
    }
}
