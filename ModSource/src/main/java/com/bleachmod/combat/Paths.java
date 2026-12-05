package com.bleachmod.combat;

import java.util.function.Predicate;

import com.bleachmod.charm.Charms;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * Shared rules of the three paths (Design/Paths.md, "Shared rules"): binding a first item, one path per player, the
 * path-specific stage names, and stage advancement for the Quincy and Fullbringer ladders.
 */
public final class Paths {
    /** Stage names per path: lang {@code stage.bleachmod.<path>.<stage>}. */
    private static final String[] PATH_KEYS = {"soul_reaper", "soul_reaper", "quincy", "fullbringer", "hollow"};

    /**
     * Binds a first item: true if the player may take {@code path} now (a Human with no path yet, or a player whose
     * Reiatsu is awake with no discipline taken yet). Otherwise tells them why not. Does not change anything.
     */
    static boolean mayChoose(ServerPlayer player, int path) {
        SoulData data = Progression.get(player);
        if (data.isUndecided()) {
            return true;
        }
        if (data.isAwakened() || (data.path() != SoulData.PATH_NONE && data.path() != path)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.path_taken"));
            return false;
        }
        return true;
    }

    /** True if {@link #mayChoose} would refuse {@code path} (another path is taken), without telling the player. */
    static boolean taken(SoulData data, int path) {
        return !data.isUndecided() && (data.isAwakened() || data.path() != SoulData.PATH_NONE && data.path() != path);
    }

    /**
     * Makes a Human awakened on {@code path} with a full Reiatsu bar, or gives an awakened player with no discipline
     * this one (the Systems lane's rule). Returns false when it was refused (another path, or the pack's awakening gate,
     * which has already told the player why): the caller must then change nothing.
     */
    static boolean choosePath(ServerPlayer player, int path) {
        return Progression.choosePath(player, path);
    }

    /** How many of {@code item} the player carries in the main inventory, armour and offhand. */
    static int count(Player player, Item item) {
        Inventory inventory = player.getInventory();
        int have = 0;
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (stack.is(item)) {
                have += stack.getCount();
            }
        }
        return have;
    }

    /**
     * Reiatsu per second the Combat lane takes on top of Progression's own upkeep, so that a path form held in
     * {@code SoulData.release} costs what Design/Paths.md says: {@code formDrain} per second, with normal regeneration
     * still running if {@code keepsRegen}. Can be negative (gives back what Progression over-charges). 0 with no form.
     */
    static float extraDrain(Player player, SoulData data, float formDrain, boolean keepsRegen) {
        if (data.release() == 0) {
            return 0f;
        }
        SoulData bare = data.withMasked(false);
        // The gear-aware rates: the same numbers Progression's own tick uses for this player.
        float regen = Progression.reiatsuPerSecond(player, bare.withRelease(0));
        float wanted = (keepsRegen ? regen : 0f) - formDrain;
        return Progression.reiatsuPerSecond(player, bare) - wanted;
    }

    /** Takes {@code perSecond} Reiatsu (a negative amount gives it back, up to the maximum). Returns the new data. */
    static SoulData drain(ServerPlayer player, SoulData data, float perSecond) {
        if (perSecond == 0f || Unbound.free(player)) {
            return data;
        }
        SoulData next = data.withReiatsu(Math.clamp(data.reiatsu() - perSecond, 0f, Math.max(data.reiatsu(), Progression.maxReiatsu(player))));
        Progression.set(player, next);
        return next;
    }

    /** Lang key of a stage's name on a path, e.g. {@code stage.bleachmod.quincy.2} (Ginrei Kojaku). */
    public static String stageKey(int path, int stage) {
        return "stage.bleachmod." + PATH_KEYS[Math.clamp(path, 0, PATH_KEYS.length - 1)] + "." + stage;
    }

    /**
     * Moves a Quincy or Fullbringer up one stage if {@code requirement} says the next stage is earned. Called every
     * second by the path ticks. Never touches Soul Reapers (their ladder is the Systems lane's).
     */
    static void advance(ServerPlayer player, Predicate<Integer> requirement) {
        SoulData data = Progression.get(player);
        int next = data.stage() + 1;
        if (data.isSoulReaper() || next > Progression.maxStage(data) || data.level() < Stage.LEVEL_REQUIRED[next] || !requirement.test(next)) {
            return;
        }
        data = data.withStage(next);
        Progression.set(player, data.withReiatsu(Math.max(data.reiatsu(), Progression.maxReiatsu(player, data))));
        announce(player, data.path(), next);
    }

    private static void announce(ServerPlayer player, int path, int stage) {
        player.sendSystemMessage(Component.translatable("message.bleachmod.stage_reached", Component.translatable(stageKey(path, stage)))
                .withStyle(ChatFormatting.AQUA));
        player.level().playSound(null, player.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, player.getSoundSource(), 0.7f, 1f);
    }

    /**
     * True if the item is anywhere in the player's inventory (hotbar, main, armour, off hand) or in a charm slot
     * (Design/Expansion.md section 1: the Quincy Cross, Fullbring Focus and Hogyoku count as carried there).
     */
    static boolean carries(Player player, Item item) {
        if (Charms.has(player, item)) {
            return true;
        }
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (inventory.getItem(slot).is(item)) {
                return true;
            }
        }
        return false;
    }

    /** Removes {@code count} of {@code item} from the inventory if there are that many; false (nothing taken) otherwise. */
    static boolean take(Player player, Item item, int count) {
        if (count(player, item) < count) {
            return false;
        }
        Inventory inventory = player.getInventory();
        int left = count;
        for (int slot = 0; slot < inventory.getContainerSize() && left > 0; slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (stack.is(item)) {
                int taken = Math.min(left, stack.getCount());
                stack.shrink(taken);
                left -= taken;
            }
        }
        inventory.setChanged();
        return true;
    }

    private Paths() {
    }
}
