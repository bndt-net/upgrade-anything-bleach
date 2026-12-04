package com.bleachmod.combat;

import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerDestroyItemEvent;

/**
 * A sword that refuses to die (Design/Expansion.md section 12.3). Any ordinary sword ({@code #minecraft:swords} or
 * the Bokken; never an Asauchi or Zanpakuto) keeps a Bond count in {@link CombatComponents#BOND}: +1 per kill, +3 per
 * Hollow kill, +1 per 20 hits. When it breaks in the hand of a player with awakened spirit sense who owns no sword of
 * the soul, it may come back as an Asauchi. Bond is a data component, so the anvil (which copies the left stack) and
 * the grindstone (which copies the first stack) keep it.
 */
final class Bond {
    /** True for a stack that can carry Bond. */
    static boolean bonds(ItemStack stack) {
        return !stack.isEmpty() && (stack.is(ItemTags.SWORDS) || stack.is(CombatItems.BOKKEN.get()))
                && !stack.is(ModKeys.ZANPAKUTO) && !(stack.getItem() instanceof BladeItem);
    }

    static int get(ItemStack stack) {
        return stack.getOrDefault(CombatComponents.BOND.get(), 0);
    }

    private static void add(ItemStack stack, int amount) {
        if (amount > 0) {
            stack.set(CombatComponents.BOND.get(), get(stack) + amount);
        }
    }

    /** {@code count} hits landed with {@code stack}: every 20 make a point of Bond. */
    static void addHits(ItemStack stack, int count) {
        if (!bonds(stack) || count <= 0) {
            return;
        }
        int hits = stack.getOrDefault(CombatComponents.BOND_HITS.get(), 0) + count;
        add(stack, hits / CombatStats.BOND_HITS_PER_POINT);
        stack.set(CombatComponents.BOND_HITS.get(), hits % CombatStats.BOND_HITS_PER_POINT);
    }

    /** Hits counted from the damage that went through: melee only (the player is the direct attacker), not techniques. */
    static void onDamaged(LivingDamageEvent.Post event) {
        DamageSource source = event.getSource();
        if (Techniques.dealing || !(source.getEntity() instanceof ServerPlayer player) || source.getDirectEntity() != player
                || event.getEntity() == player) {
            return;
        }
        ItemStack held = player.getMainHandItem();
        LivingEntity victim = event.getEntity();
        boolean bokkenTraining = held.is(CombatItems.BOKKEN.get()) && victim instanceof Player;
        addHits(held, bokkenTraining ? CombatStats.BOKKEN_TRAINING_MULTIPLIER : 1);
        if (bokkenTraining && Imprint.countHit(player, victim)) {
            // Bokken sparring with players: Imprint at double rate, into the Asauchi the player carries.
            Imprint.add(player, CombatStats.IMPRINT_HIT * CombatStats.BOKKEN_TRAINING_MULTIPLIER);
        }
    }

    /** Kills with the sword in the main hand: +1, +3 for a Hollow. */
    static void onDeath(LivingDeathEvent event) {
        DamageSource source = event.getSource();
        if (!(source.getEntity() instanceof ServerPlayer player) || source.getDirectEntity() != player) {
            return;
        }
        ItemStack held = player.getMainHandItem();
        if (bonds(held)) {
            add(held, event.getEntity().is(ModKeys.HOLLOWS) ? CombatStats.BOND_HOLLOW_KILL : CombatStats.BOND_KILL);
        }
    }

    /**
     * The sword breaks. Vanilla clears the hand only after this event (Player#attack), so the Asauchi is put in at the
     * end of the tick.
     */
    static void onBroken(PlayerDestroyItemEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        ItemStack broken = event.getOriginal();
        int bond = get(broken);
        if (!bonds(broken) || bond <= 0 || !SpiritPressure.noticeable(player) || OneSword.count(player) > 0) {
            return;
        }
        int percent = Math.min(CombatStats.BOND_CHANCE_MAX_PERCENT, bond / CombatStats.BOND_CHANCE_DIVISOR);
        if (player.getRandom().nextInt(100) >= percent) {
            return;
        }
        InteractionHand hand = event.getHand() == null ? InteractionHand.MAIN_HAND : event.getHand();
        int slot = hand == InteractionHand.MAIN_HAND ? player.getInventory().getSelectedSlot() : Inventory.SLOT_OFFHAND;
        int imprint = Math.min(CombatStats.BOND_IMPRINT_CAP, bond / CombatStats.BOND_IMPRINT_DIVISOR);
        Delayed.after(0, () -> awaken(player, slot, imprint));
    }

    private static void awaken(ServerPlayer player, int slot, int imprint) {
        if (player.isRemoved() || OneSword.count(player) > 0) {
            return;
        }
        ItemStack asauchi = new ItemStack(CombatItems.ASAUCHI.get());
        asauchi.set(CombatComponents.IMPRINT.get(), imprint);
        Inventory inventory = player.getInventory();
        if (inventory.getItem(slot).isEmpty()) {
            inventory.setItem(slot, asauchi);
        } else if (!inventory.add(asauchi)) {
            player.spawnAtLocation(player.level(), asauchi);
        }
        Vec3 hand = player.getEyePosition().add(0, -0.6, 0).add(player.getLookAngle().scale(0.4));
        Vfx.play(player.level(), hand, VfxKind.IMPRINT_COMPLETE, player.getLookAngle(), 1f, Vfx.DEFAULT_COLOR);
        player.level().playSound(null, player.blockPosition(), SoundEvents.BEACON_ACTIVATE, player.getSoundSource(), 1f, 1.5f);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.sword_awakened").withStyle(ChatFormatting.AQUA));
        Quests.trigger(player, QuestEvent.ABILITY, "sword_awakened", 1);
    }

    /** Client tooltip: at Bond 150 the sword "feels heavier than steel". */
    static void onTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (bonds(stack) && get(stack) >= CombatStats.BOND_TOOLTIP) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.bond_heavy").withStyle(ChatFormatting.DARK_AQUA, ChatFormatting.ITALIC));
        }
    }

    private Bond() {
    }
}
