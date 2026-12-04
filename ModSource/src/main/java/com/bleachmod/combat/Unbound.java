package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

/**
 * Creative mode: every Zanpakuto answers to anyone (owner request 2026-12-03; Design/Progression.md "Creative mode").
 * Each sword gate on the way from an ability key to its effect asks {@link #active}. Nothing here writes a stage, level,
 * flag, Imprint, owner, XP or quest progress; quest triggers fire only for what the player has also earned
 * ({@link #earnedRelease}).
 *
 * <p>A Soul Reaper's release lives in {@code SoulData.release} as always. Anyone else's (a Human, a Quincy or a
 * Fullbringer holding a sword in Creative) is borrowed and kept only in memory here, because Quincy and Fullbringer
 * use {@code SoulData.release} for their own forms. {@link #settle} runs every tick and drops whatever the player is
 * no longer allowed, so leaving Creative ends sealed with nothing left over.
 */
public final class Unbound {
    /** Borrowed release of players who are not Soul Reapers, by player. Absent means sealed. */
    private static final Map<UUID, Integer> BORROWED = new HashMap<>();

    /** The one rule: in Creative every sword gate is open. Safe to call on either side. */
    public static boolean active(Player player) {
        return player.isCreative();
    }

    /** In Creative and holding a grown Zanpakuto: the keys act as a Soul Reaper's for that sword, whatever the path. */
    public static boolean wields(Player player) {
        return active(player) && ZanpakutoItem.formOf(player.getMainHandItem()) >= 0;
    }

    /** Pays for a sword ability: free in Creative (also for a player who is not awakened), else {@link Progression#spend}. */
    static boolean pay(ServerPlayer player, float cost) {
        return active(player) || Progression.spend(player, cost);
    }

    // ------------------------------------------------------------------ release

    /** The release the held sword follows: {@code SoulData} for a Soul Reaper, the borrowed one for anyone else. */
    static int release(Player player) {
        SoulData data = Progression.get(player);
        return data.isSoulReaper() ? data.release() : BORROWED.getOrDefault(player.getUUID(), ZanpakutoItem.SEALED);
    }

    static void setRelease(ServerPlayer player, int form) {
        SoulData data = Progression.get(player);
        if (data.isSoulReaper()) {
            Progression.set(player, data.withRelease(form));
            return;
        }
        if (form == ZanpakutoItem.SEALED) {
            BORROWED.remove(player.getUUID());
        } else {
            BORROWED.put(player.getUUID(), form);
        }
        // The client draws the release burst by watching SoulData.release, which a borrowed release leaves alone.
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(player.getMainHandItem());
        VfxKind kind = form == ZanpakutoItem.SEALED ? VfxKind.RELEASE_SEAL
                : VfxKind.forRelease(spirit != null ? spirit.id() : null, form == ZanpakutoItem.BANKAI);
        Vfx.play(player.level(), player.position(), kind, player.getLookAngle(), 1f, spirit != null ? spirit.color() : Vfx.DEFAULT_COLOR);
    }

    /** The highest form the player may release now: Bankai in Creative, else what progression has earned. */
    static int maxRelease(Player player) {
        return active(player) ? ZanpakutoItem.BANKAI : earnedRelease(Progression.get(player));
    }

    /** The highest form progression has earned. Stage alone is not enough: after a Ritual of Surrender the unlocks are earned again. */
    static int earnedRelease(SoulData data) {
        if (!data.isSoulReaper()) {
            return ZanpakutoItem.SEALED;
        }
        return Progression.canRelease(data, ZanpakutoItem.BANKAI) ? ZanpakutoItem.BANKAI
                : Progression.canRelease(data, ZanpakutoItem.SHIKAI) ? ZanpakutoItem.SHIKAI : ZanpakutoItem.SEALED;
    }

    /** True if using {@code form} of {@code held} counts for quests: the player could do it outside Creative too. */
    static boolean earned(Player player, ItemStack held, int form) {
        return Imprint.mayUseOutsideCreative(held, player) && form <= earnedRelease(Progression.get(player));
    }

    /** True if putting on the mask (and firing its Cero) counts for quests: a Soul Reaper at the Visored stage. */
    static boolean earnedMask(SoulData data) {
        return data.isSoulReaper() && data.stage() >= Stage.VISORED;
    }

    // ------------------------------------------------------------------ re-validation

    /**
     * Every tick, from {@link CombatEvents#onPlayerTick} (where the release is already re-validated): in Creative the
     * release follows the form of the held sword; otherwise drops a release or mask the player is no longer allowed. Attribute modifiers and form effects follow by themselves, because
     * {@link FormEffects#tick} recomputes them from the release every tick.
     */
    static void settle(ServerPlayer player) {
        SoulData data = Progression.get(player);
        boolean creative = active(player);
        int held = ZanpakutoItem.formOf(player.getMainHandItem());
        if (BORROWED.containsKey(player.getUUID()) && (!creative || data.isSoulReaper() || held < 0)) {
            BORROWED.remove(player.getUUID());
        }
        if (creative && held >= 0 && held != release(player)) {
            // A Shikai or Bankai taken from the creative tab stays in that form: the release follows the sword.
            setRelease(player, held);
            data = Progression.get(player);
        }
        if (!creative && data.isSoulReaper() && data.release() != ZanpakutoItem.SEALED
                && (data.release() > earnedRelease(data) || !Imprint.mayUse(player.getMainHandItem(), player))) {
            data = data.withRelease(ZanpakutoItem.SEALED);
            Progression.set(player, data);
        }
        // A mask borrowed in Creative: off when Creative ends (unless earned), or for a Quincy or Fullbringer once the
        // sword leaves the hand (their mask key is their own again and could not take it off).
        boolean ownKeys = data.isQuincy() || data.isFullbringer();
        if (data.masked() && (creative ? ownKeys && !wields(player) : !earnedMask(data))) {
            Progression.set(player, data.withMasked(false));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.mask_off"));
        }
    }

    static void forget(Player player) {
        BORROWED.remove(player.getUUID());
    }

    static void clear() {
        BORROWED.clear();
    }

    // ------------------------------------------------------------------ tooltip

    /** Client only: a sword nobody owns tells a Creative player that it answers to anyone. */
    static void onTooltip(ItemTooltipEvent event) {
        Player player = event.getEntity();
        ItemStack stack = event.getItemStack();
        if (player != null && active(player) && ZanpakutoItem.formOf(stack) >= 0 && stack.get(CombatComponents.OWNER.get()) == null) {
            event.getToolTip().add(Component.translatable("tooltip.bleachmod.unbound_creative").withStyle(ChatFormatting.LIGHT_PURPLE));
        }
    }

    private Unbound() {
    }
}
