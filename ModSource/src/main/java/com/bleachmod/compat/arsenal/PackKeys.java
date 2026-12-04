package com.bleachmod.compat.arsenal;

import java.util.function.IntPredicate;

import com.bleachmod.BleachMod;
import com.upgradearsenal.ClientUiKeys;
import com.upgradearsenal.ClientUiState;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.registries.BuiltInRegistries;

/**
 * Key glue for the pack, where this mod lists no keys of its own (owner ruling 2026-12-04, {@code client.hud.AbilityKeys}).
 * One job: the pack's power keys when Upgrade Arsenal does not hand them over.
 *
 * <p>Upgrade Arsenal gives its power keys to this mod ({@code AwakenPaths.keys}) only for a player whose one path is
 * Reiatsu. Two kinds of player are left out:
 * <ul>
 * <li><b>No path at all</b> (in practice a Creative player who never awakened, where every sword answers to anyone):
 * every power key goes to this mod, whatever is in the hand. Upgrade Arsenal offers those presses itself
 * ({@code AwakenPaths.spare}, linked in {@link #tick}); with a build from before that hook, {@link #tick} watches the
 * four moves and "use selected move" instead.</li>
 * <li><b>A path of Upgrade Arsenal's own</b> (cursed energy, a pact, Nen: Creative again, or a world from before the
 * one-path rule): the four moves and "use selected move" go to this mod as well, but only while an item of this mod is
 * in the main hand. Upgrade Arsenal still casts its own move on that press: this mod cannot take the key away from it.
 * The strikes, guard and sight keys stay that power's own.</li>
 * </ul>
 * <p>The handler ({@code AbilityKeys.packKey}) then applies the usual client gate (awakened, or Creative) and the server
 * decides the rest.
 *
 * <p><b>This mod never changes a key binding</b>, its own or another mod's, and writes nothing to the options (owner
 * ruling 2026-12-04: a one-time move of other mods' keys off the power keys was built and taken out again). Keys of
 * other mods that share a key with a power key are the pack's business: its default key table for fresh installs
 * ({@code config/defaultoptions/keybindings.txt}, Default Options), and the player's own Key Binds screen.
 *
 * <p>CLIENT class. Loads Upgrade Arsenal's client classes: referenced only from {@code AbilityKeys}, and only where
 * {@code AwakenPaths.keys} exists.
 */
public final class PackKeys {
    /** The pack's ability keys in the order {@code AwakenPaths.keys} numbers them: moves 1 to 4, then cast selected (-1). */
    private static final int SLOTS = 5;
    private static final boolean[] WAS_DOWN = new boolean[SLOTS];
    private static boolean wasClear;

    private static boolean started;
    /** True once Upgrade Arsenal offers this mod the power keys of a player with no path ({@code AwakenPaths.spare}). */
    private static boolean spareLinked;

    private PackKeys() {
    }

    /**
     * Every client tick, from {@code AbilityKeys.tick}. {@code press} gets a power key's number (0..3 move 1..4, -1 use
     * selected move, -2 sight, -3 strikes, -4 guard) and tells whether it sent anything.
     */
    public static void tick(IntPredicate press) {
        Minecraft mc = Minecraft.getInstance();
        if (!started) {
            started = true;
            linkSpare(press);
        }
        LocalPlayer player = mc.player;
        boolean clear = player != null && mc.gui.screen() == null;
        for (int i = 0; i < SLOTS; i++) {
            KeyMapping key = i < ClientUiKeys.MOVES.length ? ClientUiKeys.MOVES[i] : i == SLOTS - 1 ? ClientUiKeys.CAST : null;
            boolean down = clear && key != null && key.isDown();
            // A fresh press with no screen open before or after it (a key still held when a screen closes is not one).
            if (down && !WAS_DOWN[i] && wasClear && ours(player)) {
                BleachMod.LOGGER.debug("Pack keys: Upgrade Arsenal does not hand this press over (its path \"{}\"), taken here",
                        ClientUiState.path());
                press.test(i == SLOTS - 1 ? -1 : i);
            }
            WAS_DOWN[i] = down;
        }
        wasClear = clear;
    }

    /** True when this press is not handed over by Upgrade Arsenal and belongs to this mod all the same. */
    private static boolean ours(LocalPlayer player) {
        String path = ClientUiState.path();
        if (path.isEmpty()) {
            // Upgrade Arsenal hands the key over itself: to the Reiatsu path's handler when it knows the player holds
            // it (ClientUiKeys.cast), and to the spare handler when the player holds no path at all.
            return !spareLinked && !PathBridge.ID.equals(ClientUiState.extValue("outside_path", ""));
        }
        return BleachMod.MODID.equals(BuiltInRegistries.ITEM.getKey(player.getMainHandItem().getItem()).getNamespace());
    }

    /** By name: an Upgrade Arsenal from before the hook only lacks it ({@link #ours} then watches the keys). */
    private static void linkSpare(IntPredicate press) {
        try {
            Class.forName("com.upgradearsenal.AwakenPaths").getMethod("spare", IntPredicate.class).invoke(null, press);
            spareLinked = true;
        } catch (ReflectiveOperationException | LinkageError e) {
            spareLinked = false;
        }
    }
}
