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
 *
 * <p>The same holds for the other paths' keys (owner request 2026-12-04, "in Creative I should have access to every
 * attack"): holding a Quincy item or the Fullbring Focus in Creative gives that path's key set ({@link #keys}) with every
 * stage gate open ({@link #stage}) and nothing to pay. A player not on that path borrows its forms in memory
 * ({@link #pathForm}); {@link #settle} drops them when the item leaves the hand or Creative ends.
 */
public final class Unbound {
    /** Borrowed release of players who are not Soul Reapers, by player. Absent means sealed. */
    private static final Map<UUID, Integer> BORROWED = new HashMap<>();

    /** The one rule: in Creative every sword gate is open. Safe to call on either side. */
    public static boolean active(Player player) {
        return player.isCreative();
    }

    /**
     * In Creative and holding a grown Zanpakuto: the keys act as a Soul Reaper's for that sword. Only for a player with
     * no class of their own or a Soul Reaper: holding a sword never changes a Quincy's, Fullbringer's or Hollow's
     * abilities (owner, 2026-12-05).
     */
    public static boolean wields(Player player) {
        return active(player) && ZanpakutoItem.formOf(player.getMainHandItem()) >= 0
                && mayBorrow(Progression.get(player), SoulData.PATH_SOUL_REAPER);
    }

    /** A player may borrow {@code path}'s keys only with no class of their own, or when it is their own class. */
    static boolean mayBorrow(SoulData data, int path) {
        return !data.hasDiscipline() || owns(data, path);
    }

    /**
     * True if nothing costs this player Reiatsu: in Creative with no awakened soul, so no Reiatsu bar to pay from. A
     * Creative player who has a bar pays from it like anyone, and their forms end when it is empty (owner report
     * 2026-12-05: "when the bar runs out I'm still able to use my abilities"); only the gates stay open ({@link #active}).
     */
    public static boolean free(Player player) {
        return active(player) && !Progression.get(player).isAwakened();
    }

    /** Pays for an ability or technique: {@link Progression#spend}, or nothing for a Creative player with no Reiatsu bar ({@link #free}). */
    static boolean pay(ServerPlayer player, float cost) {
        return free(player) || Progression.spend(player, cost);
    }

    /** The stage every stage gate on the key paths asks: the top of the ladder in Creative, else the saved stage. */
    static int stage(Player player) {
        return active(player) ? Stage.VISORED : Progression.get(player).stage();
    }

    // ------------------------------------------------------------------ other paths' keys (Quincy, Fullbring)

    /** A path's forms borrowed in Creative by a player not on that path: the path and its form (0 none). */
    private record Lent(int path, int form) {
    }

    /** Borrowed path keys of players in Creative, by player. Absent means nothing borrowed. */
    private static final Map<UUID, Lent> LENT = new HashMap<>();

    /**
     * In Creative, the path whose keys the item in the main hand lends: a Quincy Cross, a Reishi bow or a Seele
     * Schneider lend the Quincy's, the Fullbring Focus the Fullbringer's. {@code PATH_NONE} outside Creative or for
     * any other item (a Zanpakuto is {@link #wields}).
     */
    static int lends(Player player) {
        if (!active(player)) {
            return SoulData.PATH_NONE;
        }
        ItemStack held = player.getMainHandItem();
        if (held.is(CombatItems.QUINCY_CROSS.get()) || held.getItem() instanceof ReishiBowItem || held.is(CombatItems.SEELE_SCHNEIDER.get())) {
            return own(player, SoulData.PATH_QUINCY);
        }
        if (held.is(CombatItems.FULLBRING_FOCUS.get())) {
            return own(player, SoulData.PATH_FULLBRINGER);
        }
        if (held.is(CombatItems.BOUND_MASK.get()) || held.getItem() instanceof SealedBladeItem) {
            return own(player, SoulData.PATH_HOLLOW);
        }
        return SoulData.PATH_NONE;
    }

    /** {@code path} if the player may borrow it ({@link #mayBorrow}); a player with another class keeps their own keys. */
    private static int own(Player player, int path) {
        return mayBorrow(Progression.get(player), path) ? path : SoulData.PATH_NONE;
    }

    /** Which key set the ability keys use: a held sword in Creative, then a lending item in Creative, then the player's own path. */
    static int keys(Player player) {
        if (wields(player)) {
            return SoulData.PATH_SOUL_REAPER;
        }
        int lent = lends(player);
        if (lent != SoulData.PATH_NONE) {
            return lent;
        }
        SoulData data = Progression.get(player);
        return data.isQuincy() ? SoulData.PATH_QUINCY : data.isFullbringer() ? SoulData.PATH_FULLBRINGER
                : data.isHollow() ? SoulData.PATH_HOLLOW : SoulData.PATH_SOUL_REAPER;
    }

    /** True if the player is on {@code path} for real (saved in {@code SoulData}). */
    static boolean owns(SoulData data, int path) {
        return path == SoulData.PATH_QUINCY ? data.isQuincy() : path == SoulData.PATH_FULLBRINGER ? data.isFullbringer()
                : path == SoulData.PATH_HOLLOW ? data.isHollow() : path == SoulData.PATH_SOUL_REAPER && data.isSoulReaper();
    }

    /** True while a Creative player borrows {@code path}'s keys from the held item without being on that path. */
    static boolean borrows(Player player, int path) {
        return lends(player) == path && !owns(Progression.get(player), path);
    }

    /**
     * The form of a Quincy or Fullbringer (Vollständig 2; Clad 1, Completed 2; 0 none): {@code SoulData.release} for a
     * player on that path, the borrowed one for a Creative player holding that path's item, else 0.
     */
    static int pathForm(Player player, int path) {
        SoulData data = Progression.get(player);
        if (owns(data, path)) {
            return data.release();
        }
        Lent lent = LENT.get(player.getUUID());
        return lent != null && lent.path() == path && borrows(player, path) ? lent.form() : 0;
    }

    /** Enters or leaves a path form: in {@code SoulData} for a player on that path, borrowed in memory for anyone else. */
    static void setPathForm(ServerPlayer player, int path, int form) {
        SoulData data = Progression.get(player);
        if (owns(data, path)) {
            Progression.set(player, data.withRelease(form));
            return;
        }
        LENT.put(player.getUUID(), new Lent(path, form));
        // The client draws path forms by watching SoulData.release, which a borrowed form leaves alone: a burst here.
        if (form != 0) {
            VfxKind kind = path == SoulData.PATH_QUINCY ? VfxKind.REL_VOLLSTANDIG
                    : path == SoulData.PATH_HOLLOW ? VfxKind.REL_RESURRECCION
                    : form == Fullbring.COMPLETED ? VfxKind.REL_FULLBRING_COMPLETE : VfxKind.REL_FULLBRING;
            Vfx.play(player.level(), player.position(), kind);
        }
    }

    /** True if the player is in any released form now: their own, a borrowed sword release or a borrowed path form. */
    public static boolean released(Player player) {
        if (Progression.get(player).release() > 0 || BORROWED.containsKey(player.getUUID())) {
            return true;
        }
        Lent lent = LENT.get(player.getUUID());
        return lent != null && lent.form() > 0 && borrows(player, lent.path());
    }

    /** The Fullbring form that counts for the skill tree's Clad armour: own or borrowed, 0 for none. */
    public static int fullbringForm(Player player) {
        return pathForm(player, SoulData.PATH_FULLBRINGER);
    }

    /** True if firing {@code technique} counts for quests: outside Creative always, in Creative only if earned on the player's own path. */
    static boolean earned(Player player, PathTechnique technique) {
        if (!active(player)) {
            return true;
        }
        SoulData data = Progression.get(player);
        return owns(data, technique.path()) && data.stage() >= technique.stage() && data.level() >= technique.minLevel();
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
        // An empty Reiatsu bar ends what Creative lent as well: the borrowed release and the borrowed path form.
        boolean dry = creative && data.isAwakened() && data.reiatsu() <= 0f;
        if (dry) {
            BORROWED.remove(player.getUUID());
            Lent lent = LENT.get(player.getUUID());
            if (lent != null && lent.form() != 0) {
                LENT.put(player.getUUID(), new Lent(lent.path(), 0));
                player.sendOverlayMessage(Component.translatable("message.bleachmod.exhausted"));
            }
        }
        if (creative && !dry && held >= 0 && held != release(player)) {
            // A Shikai or Bankai taken from the creative tab stays in that form: the release follows the sword.
            setRelease(player, held);
            data = Progression.get(player);
        }
        if (!creative && data.isSoulReaper() && data.release() != ZanpakutoItem.SEALED
                && (data.release() > earnedRelease(data) || !Imprint.mayUse(player.getMainHandItem(), player))) {
            data = data.withRelease(ZanpakutoItem.SEALED);
            Progression.set(player, data);
        }
        // A mask borrowed in Creative: off when Creative ends (unless earned), or once the mask key belongs to a Quincy
        // or Fullbring key set (their own path without a sword, or a lending item in hand), which could not take it off.
        if (data.masked() && (creative ? keys(player) != SoulData.PATH_SOUL_REAPER : !earnedMask(data))) {
            Progression.set(player, data.withMasked(false));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.mask_off"));
        }
        settlePaths(player, creative);
    }

    /**
     * Borrowed Quincy and Fullbring keys end when the lending item leaves the hand or Creative ends: the borrowed form,
     * Blut Vene, Sklaverei and the Fullbring attribute modifiers go at once. Out of Creative, a Quincy's or
     * Fullbringer's own form that only Creative's open stage gates allowed is dropped as well.
     */
    private static void settlePaths(ServerPlayer player, boolean creative) {
        UUID id = player.getUUID();
        int lent = lends(player);
        if (lent != SoulData.PATH_NONE && owns(Progression.get(player), lent)) {
            lent = SoulData.PATH_NONE;
        }
        Lent was = LENT.get(id);
        if (was != null && was.path() != lent) {
            LENT.remove(id);
            SoulData data = Progression.get(player);
            if (was.path() == SoulData.PATH_QUINCY && !data.isQuincy()) {
                Quincy.forget(player);
            } else if (was.path() == SoulData.PATH_FULLBRINGER && !data.isFullbringer()) {
                Fullbring.clear(player);
                Fullbring.forget(player);
            } else if (was.path() == SoulData.PATH_HOLLOW && !data.isHollow()) {
                Hollow.clear(player);
                Hollow.forgetPath(player);
            }
            if (was.form() != 0) {
                player.sendOverlayMessage(Component.translatable(was.path() == SoulData.PATH_QUINCY ? "message.bleachmod.quincy.vollstandig_off"
                        : was.path() == SoulData.PATH_HOLLOW ? "message.bleachmod.hollow.resurreccion_off" : "message.bleachmod.fullbring.form_off"));
            }
        }
        if (lent != SoulData.PATH_NONE && !LENT.containsKey(id)) {
            LENT.put(id, new Lent(lent, 0));
        }
        if (!creative) {
            Quincy.dropUnearned(player);
            Fullbring.dropUnearned(player);
            Hollow.dropUnearned(player);
        }
    }

    static void forget(Player player) {
        BORROWED.remove(player.getUUID());
        LENT.remove(player.getUUID());
    }

    static void clear() {
        BORROWED.clear();
        LENT.clear();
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
