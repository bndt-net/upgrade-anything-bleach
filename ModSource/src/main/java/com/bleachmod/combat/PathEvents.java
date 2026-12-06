package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.item.ItemTossEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerContainerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Game events of the Quincy, Fullbringer and Hollow paths: the per-tick path logic, keeping the Reishi bow and the
 * Sealed Blade from ever being stored or duplicated, keeping the Fullbring Focus and the Bound Mask soul-bound, Blut
 * Vene, Hierro, Wolke cushions, the Hollow-kill rules, devouring and the Encroachment.
 */
final class PathEvents {
    private static final int SECOND = 20;
    /** The Horned Hollow: killing it is the Letzt Stil requirement for a Quincy too. */
    private static final String HORNED_HOLLOW = BleachMod.id("vasto_horned").toString();

    private record Cushion(ResourceKey<Level> dimension, Vec3 centre, double radius, long until) {
    }

    private static final List<Cushion> CUSHIONS = new ArrayList<>();

    // ------------------------------------------------------------------ ticks

    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        guardItems(player, player.containerMenu);
        SoulData data = Progression.get(player);
        // A Creative player borrowing a path's keys (Unbound) runs that path's forms too, without its ladder.
        boolean quincy = data.isQuincy() || Unbound.borrows(player, SoulData.PATH_QUINCY);
        boolean fullbring = data.isFullbringer() || Unbound.borrows(player, SoulData.PATH_FULLBRINGER);
        boolean hollow = data.isHollow() || Unbound.borrows(player, SoulData.PATH_HOLLOW);
        Hollow.tickEncroachment(player);
        if (hollow) {
            Hollow.tick(player, data, data.isHollow());
        }
        if (quincy) {
            Quincy.tick(player, data, data.isQuincy());
        }
        if (fullbring) {
            Fullbring.tick(player, data, data.isFullbringer());
        }
        if (player.tickCount % SECOND == 0) {
            if (!fullbring) {
                Fullbring.clear(player);
                Fullbring.forget(player);
            }
            if (!quincy) {
                Quincy.forget(player);
            }
            if (!hollow) {
                Hollow.clear(player);
                Hollow.forgetPath(player);
            }
        }
    }

    // ------------------------------------------------------------------ Reishi bow and Focus: never stored, never duplicated

    /** Drawn weapons that exist only in the hand: the Reishi bows and the Sealed Blade. */
    private static boolean isBow(ItemStack stack) {
        return stack.getItem() instanceof ReishiBowItem || stack.getItem() instanceof SealedBladeItem;
    }

    /** Soul-bound path items: the Fullbring Focus and the Bound Mask (kept on death, never stored away from the owner). */
    private static boolean isFocus(ItemStack stack) {
        return stack.is(CombatItems.FULLBRING_FOCUS.get()) || stack.is(CombatItems.BOUND_MASK.get());
    }

    /**
     * Any Reishi bow outside the main hand vanishes (container slots, crafting grid, cursor, off hand). A Focus found in
     * a slot that is not the player's own inventory goes back into the inventory.
     */
    static void guardItems(ServerPlayer player, AbstractContainerMenu menu) {
        Inventory inventory = player.getInventory();
        for (Slot slot : menu.slots) {
            if (slot.container == inventory) {
                continue;
            }
            ItemStack stack = slot.getItem();
            if (isBow(stack) && !Unbound.active(player)) { // in Creative the Sealed Blade comes from the tab and may be stored
                slot.set(ItemStack.EMPTY);
            } else if (isFocus(stack) && !inCharmSlot(player, stack) && inventory.add(stack.copy())) {
                slot.set(ItemStack.EMPTY);
            }
        }
        if (isBow(menu.getCarried())) {
            menu.setCarried(ItemStack.EMPTY);
        }
        if (isBow(inventory.getItem(Inventory.SLOT_OFFHAND))) {
            inventory.setItem(Inventory.SLOT_OFFHAND, ItemStack.EMPTY);
        }
    }

    /** The Focus may sit in the player's own charm slot (Design/Expansion.md section 1): the very stack, not a copy. */
    private static boolean inCharmSlot(Player player, ItemStack stack) {
        for (ItemStack charm : Charms.equipped(player)) {
            if (charm == stack) {
                return true;
            }
        }
        return false;
    }

    /** Closing a container in the same tick as a move must not leave a bow or Focus inside it. */
    static void onContainerClose(PlayerContainerEvent.Close event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            guardItems(player, event.getContainer());
        }
    }

    /** Throwing: a bow is simply gone; a Focus stays with its owner. */
    static void onToss(ItemTossEvent event) {
        ItemStack stack = event.getEntity().getItem();
        if (isBow(stack)) {
            event.setCanceled(true);
        } else if (isFocus(stack)) {
            event.setCanceled(true);
            if (!event.getPlayer().getInventory().add(stack.copy())) {
                // Nowhere to put it: let it fall rather than lose it.
                event.setCanceled(false);
            }
        }
    }

    /** No bow ever lies on the ground, however it got there. */
    static void onJoin(EntityJoinLevelEvent event) {
        if (!event.getLevel().isClientSide() && event.getEntity() instanceof ItemEntity item && isBow(item.getItem())) {
            event.setCanceled(true);
        }
    }

    /** Bows and Foci cannot be handed to item frames, armour stands or allays. */
    static void onEntityInteract(PlayerInteractEvent.EntityInteract event) {
        ItemStack held = event.getItemStack();
        if (isBow(held) || isFocus(held)) {
            event.setCanceled(true);
            return;
        }
        // A Hollow eats a Plus soul with an empty hand (Design/Paths.md, "Devouring").
        if (event.getEntity() instanceof ServerPlayer eater && event.getHand() == InteractionHand.MAIN_HAND
                && event.getTarget().getType().builtInRegistryHolder().is(ModKeys.PLUS_SOULS) && Hollow.devourPlus(eater, event.getTarget())) {
            event.setCanceled(true);
            event.setCancellationResult(InteractionResult.SUCCESS_SERVER);
            return;
        }
        // Konso is the Soul Reaper's rite: a Quincy destroys, a Fullbringer cannot send souls on, a Hollow eats.
        if (event.getEntity() instanceof ServerPlayer player && held.is(ModKeys.ZANPAKUTO)
                && event.getTarget().getType().builtInRegistryHolder().is(ModKeys.PLUS_SOULS)) {
            SoulData data = Progression.get(player);
            if (data.isQuincy() || data.isFullbringer() || data.isHollow()) {
                event.setCanceled(true);
                player.sendOverlayMessage(Component.translatable("message.bleachmod.not_soul_reaper"));
            }
        }
    }

    /**
     * In the pack only ({@code Progression.keepPowerOnDeath}): the player's own bound Zanpakuto and the Quincy Cross are
     * kept on death too, as the pack's own powers are.
     */
    private static boolean keptInPack(ServerPlayer player, ItemStack stack) {
        return Progression.keepPowerOnDeath && (stack.is(CombatItems.QUINCY_CROSS.get())
                || stack.is(ModKeys.ZANPAKUTO) && Imprint.isOwner(stack, player));
    }

    /** Death: bows vanish from the drops; the Focus is kept for the respawn (in the pack also the bound sword and Cross). */
    static void onDrops(LivingDropsEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        for (Iterator<ItemEntity> it = event.getDrops().iterator(); it.hasNext(); ) {
            ItemStack stack = it.next().getItem();
            if (isBow(stack)) {
                it.remove();
            } else if (isFocus(stack) || keptInPack(player, stack)) {
                List<ItemStack> kept = new ArrayList<>(player.getData(CombatAttachments.KEPT_FOCUS));
                kept.add(stack.copy());
                player.setData(CombatAttachments.KEPT_FOCUS, List.copyOf(kept));
                it.remove();
            }
        }
    }

    static void onClone(PlayerEvent.Clone event) {
        if (!event.isWasDeath()) {
            return;
        }
        List<ItemStack> kept = event.getOriginal().getExistingDataOrNull(CombatAttachments.KEPT_FOCUS);
        if (kept == null) {
            return;
        }
        Player player = event.getEntity();
        for (ItemStack focus : kept) {
            if (!focus.isEmpty() && !Paths.carries(player, focus.getItem())) {
                player.getInventory().add(focus.copy());
            }
        }
    }

    // ------------------------------------------------------------------ damage

    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (event.getEntity() instanceof ServerPlayer victim) {
            SoulData data = Progression.get(victim);
            if (data.isQuincy() || Unbound.borrows(victim, SoulData.PATH_QUINCY)) {
                event.setAmount(Quincy.onHurt(victim, event.getAmount()));
            }
            if (data.isFullbringer() || Unbound.borrows(victim, SoulData.PATH_FULLBRINGER)) {
                event.setAmount(Fullbring.onHurt(victim, event.getAmount()));
            }
            if (Hollow.hierroActive(victim)) {
                event.setAmount(Hollow.onHurt(victim, event.getSource(), event.getAmount()));
            }
        }
        // True Fullbring takes Reiatsu from what it hurts (Fullbring.onDealt: techniques, waves and melee blows).
        if (event.getSource().getEntity() instanceof ServerPlayer bringer && event.getEntity() != bringer && event.getAmount() > 0f
                && (Progression.get(bringer).isFullbringer() || Unbound.borrows(bringer, SoulData.PATH_FULLBRINGER))) {
            Fullbring.onDealt(bringer, event.getEntity(), event.getSource().getDirectEntity() == bringer && !Techniques.dealing);
        }
        // Gonzui (Hollow skill keystone): a real claw or Sealed Blade blow just after a meal.
        if (event.getSource().getEntity() instanceof ServerPlayer attacker && event.getSource().getDirectEntity() == attacker
                && event.getEntity() != attacker && !Techniques.dealing) {
            event.setAmount(Hollow.onMelee(attacker, event.getAmount()));
        }
    }

    /** Wolke: no fall damage inside a cushion. */
    static void onFall(LivingFallEvent event) {
        LivingEntity entity = event.getEntity();
        if (CUSHIONS.isEmpty() || entity.level().isClientSide()) {
            return;
        }
        long now = entity.level().getGameTime();
        CUSHIONS.removeIf(c -> c.until() <= now);
        for (Cushion cushion : CUSHIONS) {
            if (cushion.dimension() == entity.level().dimension() && entity.position().distanceTo(cushion.centre()) <= cushion.radius()) {
                event.setCanceled(true);
                return;
            }
        }
    }

    static void addCushion(ServerLevel level, Vec3 centre, double radius, long until) {
        CUSHIONS.add(new Cushion(level.dimension(), centre, radius, until));
    }

    /** A path projectile landed on a living target. */
    static void onProjectileHit(ServerPlayer shooter, ProjectileKind kind, LivingEntity target) {
        if ((kind == ProjectileKind.HEILIG_PFEIL || kind == ProjectileKind.SEELE_SCHNEIDER) && Progression.get(shooter).isQuincy()) {
            Quincy.onArrowLanded(shooter);
        }
    }

    // ------------------------------------------------------------------ Hollow kills

    /**
     * Quincy and Fullbringer Hollow kills: the stage flags (idempotent; the Hollow's own reward may grant them too),
     * and for a Quincy the +25% spirit XP and the balance of souls. Credit goes to the same player the Hollow's own reward does.
     */
    static void onDeath(LivingDeathEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim instanceof ServerPlayer dead) {
            Hollow.onOwnDeath(dead); // Resurrección, Hierro and a running Encroachment end
        }
        int tier = ModKeys.tierOf(victim);
        if (tier <= 0 || victim.level().isClientSide()) {
            return;
        }
        ServerPlayer player = event.getSource().getEntity() instanceof ServerPlayer p ? p
                : victim.getLastHurtByPlayer() instanceof ServerPlayer p ? p : null;
        if (player == null) {
            return;
        }
        // The Encroachment's kill, or a Hollow's meal (Hollow.onHollowKilled decides which).
        Hollow.onHollowKilled(player, victim, tier);
        SoulData data = Progression.get(player);
        if (data.isSoulReaper()) {
            Progression.awardXp(player, Math.round(Progression.xpForTier(tier) * PathStats.SOUL_REAPER_HOLLOW_XP_BONUS));
            return;
        }
        if (!data.isQuincy() && !data.isFullbringer() && !data.isHollow()) {
            return;
        }
        // Espada count as tier 4 too, so this also covers "a Vasto Lorde or an Espada" for Vollständig.
        if (tier >= 4) {
            Progression.grantFlag(player, SoulData.FLAG_VASTO_SLAIN);
        }
        if (HORNED_HOLLOW.equals(victim.getType().builtInRegistryHolder().key().identifier().toString())) {
            Progression.grantFlag(player, SoulData.FLAG_INNER_HOLLOW);
        }
        if (data.isQuincy()) {
            Progression.awardXp(player, Math.round(Progression.xpForTier(tier) * PathStats.QUINCY_HOLLOW_XP_BONUS));
            QuincyBalance.onHollowDestroyed(player);
        }
    }

    static void forget(Player player) {
        Quincy.forget(player);
        Fullbring.forget(player);
        Hollow.forget(player);
        PathTechniques.forget(player);
    }

    private PathEvents() {
    }
}
