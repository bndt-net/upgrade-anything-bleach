package com.bleachmod.combat;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.Skills;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/** Asauchi growth. Other lanes add to it through {@link #add}; the rules are in Design/Progression.md. */
public final class Imprint {
    /** Where the sword is held, from the eyes: a little down and forward. */
    private static final double HAND_DROP = -0.6;
    private static final double HAND_REACH = 0.4;

    /** Adds Imprint to the Asauchi the player owns and is carrying, if any. Resonance and the 1000 cap apply. */
    public static void add(ServerPlayer player, int amount) {
        int slot = findOwned(player, false);
        if (slot >= 0) {
            addToSlot(player, slot, amount);
        }
    }

    /** Hit-Imprint counted per player and target, so spam-clicking one mob stops paying. Oldest targets are forgotten. */
    private static final Map<UUID, Map<UUID, Integer>> HITS = new HashMap<>();
    private static final int HIT_MEMORY = 64;

    /** True if this hit on {@code target} still earns Imprint ({@link CombatStats#IMPRINT_HITS_PER_TARGET} per target), and counts it. */
    static boolean countHit(ServerPlayer player, LivingEntity target) {
        Map<UUID, Integer> hits = HITS.computeIfAbsent(player.getUUID(), id -> new LinkedHashMap<>(16, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry<UUID, Integer> eldest) {
                return size() > HIT_MEMORY;
            }
        });
        int n = hits.getOrDefault(target.getUUID(), 0);
        if (n >= CombatStats.IMPRINT_HITS_PER_TARGET) {
            return false;
        }
        hits.put(target.getUUID(), n + 1);
        return true;
    }

    static void forget(Player player) {
        HITS.remove(player.getUUID());
    }

    /** Current Imprint of a stack (0 if none). */
    public static int get(ItemStack stack) {
        return stack.getOrDefault(CombatComponents.IMPRINT.get(), 0);
    }

    public static boolean isOwner(ItemStack stack, Player player) {
        UUID owner = stack.get(CombatComponents.OWNER.get());
        return owner != null && owner.equals(player.getUUID());
    }

    /** True if nobody owns the stack, or the player does, or the player is in Creative ({@link Unbound}). */
    static boolean mayUse(ItemStack stack, Player player) {
        return Unbound.active(player) || mayUseOutsideCreative(stack, player);
    }

    /** {@link #mayUse} without the Creative exemption: nobody owns the stack, or the player does. */
    static boolean mayUseOutsideCreative(ItemStack stack, Player player) {
        UUID owner = stack.get(CombatComponents.OWNER.get());
        return owner == null || owner.equals(player.getUUID());
    }

    /**
     * The inventory slot of an Asauchi the player owns: main hand, then off hand, then the rest.
     * With {@code hotbarOnly} only the hotbar and off hand count. Returns -1 if there is none.
     */
    static int findOwned(Player player, boolean hotbarOnly) {
        Inventory inventory = player.getInventory();
        int selected = inventory.getSelectedSlot();
        if (isOwnedAsauchi(inventory.getItem(selected), player)) {
            return selected;
        }
        if (isOwnedAsauchi(inventory.getItem(Inventory.SLOT_OFFHAND), player)) {
            return Inventory.SLOT_OFFHAND;
        }
        int end = hotbarOnly ? Inventory.getSelectionSize() : Inventory.INVENTORY_SIZE;
        for (int slot = 0; slot < end; slot++) {
            if (isOwnedAsauchi(inventory.getItem(slot), player)) {
                return slot;
            }
        }
        return -1;
    }

    private static boolean isOwnedAsauchi(ItemStack stack, Player player) {
        return stack.is(CombatItems.ASAUCHI.get()) && isOwner(stack, player);
    }

    /** Adds Imprint to this exact stack, which must be in the player's inventory. */
    static void addToStack(ServerPlayer player, ItemStack stack, int amount) {
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (inventory.getItem(slot) == stack) {
                addToSlot(player, slot, amount);
                return;
            }
        }
    }

    /** Grows the Asauchi in {@code slot}; at the cap it becomes the sealed Zanpakuto. */
    static void addToSlot(ServerPlayer player, int slot, int amount) {
        Inventory inventory = player.getInventory();
        ItemStack stack = inventory.getItem(slot);
        if (amount <= 0 || !isOwnedAsauchi(stack, player)) {
            return;
        }
        if (player.hasEffect(CombatEffects.RESONANCE)) {
            amount *= CombatStats.RESONANCE_MULTIPLIER;
        }
        if (TrainingGear.weights(player)) {
            // Reiatsu Weights +30%: the fraction is rolled, so small gains still grow on average.
            float scaled = amount * CombatStats.WEIGHTS_IMPRINT_MULTIPLIER;
            amount = (int) scaled + (player.getRandom().nextFloat() < scaled - (int) scaled ? 1 : 0);
        }
        float bond = Skills.bonus(player, SkillStat.IMPRINT_GAIN); // Zanpakuto Bond node, fraction rolled the same way
        if (bond != 1f) {
            float scaled = amount * bond;
            amount = (int) scaled + (player.getRandom().nextFloat() < scaled - (int) scaled ? 1 : 0);
        }
        int max = CombatStats.imprintMax();
        int value = Math.min(max, get(stack) + amount);
        stack.set(CombatComponents.IMPRINT.get(), value);
        if (value >= max) {
            complete(player, slot, stack);
        }
    }

    private static void complete(ServerPlayer player, int slot, ItemStack asauchi) {
        boolean wasUsing = player.isUsingItem() && player.getUseItem() == asauchi;
        ZanpakutoSpirit spirit = SoulAffinity.outcome(asauchi, player); // the owner's rolled spirit (SpiritRoll)
        ItemStack sealed = asauchi.transmuteCopy(CombatItems.sword(spirit, ZanpakutoItem.SEALED));
        sealed.remove(CombatComponents.AFFINITY.get());
        sealed.set(CombatComponents.SPIRIT.get(), spirit.id());
        sealed.set(CombatComponents.JINZEN_SECONDS.get(), 0);
        if (wasUsing) {
            player.stopUsingItem();
        }
        player.getInventory().setItem(slot, sealed);
        player.sendSystemMessage(Component.translatable("message.bleachmod.imprint_complete").withStyle(ChatFormatting.AQUA));
        player.level().playSound(null, player.blockPosition(), SoundEvents.BEACON_ACTIVATE, player.getSoundSource(), 1f, 1.2f);
        Vec3 hand = player.getEyePosition().add(0, HAND_DROP, 0).add(player.getLookAngle().scale(HAND_REACH));
        Vfx.play(player.level(), hand, VfxKind.IMPRINT_COMPLETE, player.getLookAngle(), 1f, spirit.color());
        Quests.trigger(player, QuestEvent.IMPRINT_COMPLETE, "", 1);
    }

    private Imprint() {
    }
}
