package com.bleachmod.client.hud;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatAttachments;
import com.bleachmod.combat.CombatItems;
import com.bleachmod.combat.KeySlots;
import com.bleachmod.combat.PathStats;
import com.bleachmod.combat.ZanpakutoItem;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.util.Util;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;

/**
 * Reiatsu in the pack's HUD cluster. With the patched Upgrade Arsenal ({@code AwakenPaths.hud}), a player whose power
 * is Reiatsu sees it in that mod's bottom-right cluster, drawn like the other powers: the energy bar in Reiatsu's
 * colour and the four move slots on the pack's move keys (1 release / Counter Stance, with Sneak the Hollow Mask from
 * stage 4; 2 special; 3 Shunpo / Hirenkyaku / Bringer Light / Sonido; 4 Kido / Blut Vene / El Directo / Hierro and
 * their sneak variants). While that cluster is drawing it, {@link ReiatsuHud} leaves out its own bar and pips.
 *
 * <p>Registered by name, so nothing of Upgrade Arsenal is loaded when it is absent, and an older build without the
 * hook is left alone (this mod's own HUD then draws as before). Display only: every value is what this client already
 * knows ({@link Progression} client data, {@link Cooldowns}); the server decides everything.
 */
public final class PackHud {
    /** Reiatsu's colour in the pack cluster (sealed / no release; Quincy and Fullbringer too). */
    static final int COLOR = 0x8FD3FF;
    static final int COLOR_SHIKAI = 0xB4E4FF;
    static final int COLOR_MASKED = 0xE6DED6;
    /** A Hollow's bar: mask bone, and Cero red in Resurrección (the Combat lane's Hollow palette). */
    static final int COLOR_HOLLOW = 0xEDE6D6;
    static final int COLOR_RESURRECCION = 0xE0162B;
    /** A Hollow's {@code SoulData.release} while in Resurrección (combat/Hollow). */
    private static final int RESURRECCION_RELEASE = 2;
    /** The other roles' forms as SoulData.release holds them (combat.Quincy, combat.Fullbring; package-private there). */
    private static final int QUINCY_VOLLSTANDIG = 2;
    private static final int FULLBRING_CLAD = 1;
    private static final int FULLBRING_COMPLETED = 2;
    /** Bar colours while one of those forms is on: Vollstandig's white-blue, the Fullbring's green. */
    static final int COLOR_VOLLSTANDIG = 0xBFE8FF;
    static final int COLOR_FULLBRING = 0x4CFF7A;
    /** The cluster counts as drawing Reiatsu for this long after it last read the bar. */
    private static final long POLL_GRACE_MS = 500L;

    private static boolean linked;
    private static volatile long polledAt = -100_000L;
    private static boolean showing;

    /** Registers the feed with Upgrade Arsenal, if it has the hook. Called once, with the key mappings. */
    static void link() {
        try {
            Class.forName("com.upgradearsenal.AwakenPaths")
                    .getMethod("hud", String.class, java.util.function.Supplier.class, java.util.function.IntSupplier.class,
                            java.util.function.Supplier.class, java.util.function.IntFunction.class, java.util.function.IntFunction.class)
                    .invoke(null, "reiatsu",
                            (java.util.function.Supplier<float[]>) PackHud::bar,
                            (java.util.function.IntSupplier) PackHud::color,
                            (java.util.function.Supplier<String>) PackHud::label,
                            (java.util.function.IntFunction<String[]>) PackHud::slot,
                            (java.util.function.IntFunction<float[]>) PackHud::slotState);
            linked = true;
            BleachMod.LOGGER.info("Upgrade Arsenal HUD: Reiatsu is drawn in the pack's HUD cluster");
        } catch (ReflectiveOperationException | LinkageError e) {
            linked = false;
        }
        linkStances();
    }

    /**
     * Two later hooks of the same class, each optional: "use selected move" starts on move 2, the special (it was the
     * special before the pack let a Reiatsu holder pick), and the tags under the crosshair for strikes, guard and
     * Reikaku are drawn by the pack next to its own ({@link StanceTags}).
     */
    private static void linkStances() {
        try {
            Class<?> paths = Class.forName("com.upgradearsenal.AwakenPaths");
            paths.getMethod("selected", String.class, int.class).invoke(null, "reiatsu", 1);
            paths.getMethod("tags", String.class, java.util.function.Supplier.class)
                    .invoke(null, "reiatsu", (java.util.function.Supplier<String[]>) StanceTags::packTags);
            stancesLinked = true;
        } catch (ReflectiveOperationException | LinkageError e) {
            // an Upgrade Arsenal from before those hooks: this mod draws the tags itself
            stancesLinked = false;
        }
    }

    private static boolean stancesLinked;

    /** For the start-up log line (AbilityKeys): which of this class's hooks linked. */
    static String links() {
        return "hud " + (linked ? "yes" : "NO") + ", selected+tags " + (stancesLinked ? "yes" : "NO");
    }

    /**
     * True while the pack cluster is drawing this player's Reiatsu, so the mod's own bar and pips stay hidden. Kept
     * while a screen hides the cluster (no flash of the old bar under an inventory); dropped as soon as the cluster
     * stops asking with no screen open (the player took one of that mod's own paths, or its server side is absent).
     */
    static boolean showing() {
        if (!linked) {
            return false;
        }
        Minecraft mc = Minecraft.getInstance();
        Screen screen = mc.gui.screen();
        long now = Util.getMillis();
        if (now - lastAsked > RESUME_GAP_MS) {
            hiddenAt = now; // not asked for a while (the HUD layer was skipped, F1): the cluster was not drawing either
        }
        lastAsked = now;
        if (screen != null && !(screen instanceof ChatScreen) || mc.gui.hud.isHidden()) {
            // the cluster is hidden and stops asking: keep the last answer, and restart the grace once it shows again
            hiddenAt = now;
            return showing;
        }
        if (now - polledAt < POLL_GRACE_MS) {
            showing = true;
        } else if (now - hiddenAt >= POLL_GRACE_MS) {
            // only after a full grace with the cluster on screen and not asking: right after a screen closes (or F1),
            // this layer can draw before the cluster's first poll, and must not flash the old bar in between
            showing = false;
        }
        return showing;
    }

    private static long hiddenAt = -100_000L;
    private static long lastAsked = -100_000L;
    /** A gap this long between two calls of {@link #showing} means the HUD was not being drawn. */
    private static final long RESUME_GAP_MS = 150L;

    // ------------------------------------------------------------------ the pack's own crosshair tags

    private static boolean tagsProbed;
    private static java.lang.reflect.Method[] packTagTests;

    /**
     * How many of Upgrade Arsenal's own tag rows show under the crosshair ("REINFORCED", "PVP"; {@code ClientPunch};
     * empowered strikes have no tag since 2026-12-05), read by name so nothing of it loads when it is absent. Our own stance tags, which it
     * draws among them, are counted by {@link StanceTags#rows}. With the pack present but its tests not found, one row
     * is kept free (the PvP tag is the one that stays).
     */
    static int packTagRows() {
        if (!tagsProbed) {
            tagsProbed = true;
            if (net.neoforged.fml.ModList.get().isLoaded("upgradearsenal")) {
                try {
                    Class<?> punch = Class.forName("com.upgradearsenal.ClientPunch");
                    java.lang.reflect.Method[] tests = {punch.getDeclaredMethod("reinforced"), punch.getDeclaredMethod("pvp")};
                    for (java.lang.reflect.Method m : tests) {
                        m.setAccessible(true);
                    }
                    packTagTests = tests;
                } catch (ReflectiveOperationException | LinkageError | RuntimeException e) {
                    packTagTests = new java.lang.reflect.Method[0];
                }
            }
        }
        if (packTagTests == null) {
            return 0; // standalone
        }
        if (packTagTests.length == 0) {
            return 1;
        }
        int rows = 0;
        try {
            for (java.lang.reflect.Method m : packTagTests) {
                if (Boolean.TRUE.equals(m.invoke(null))) {
                    rows++;
                }
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            packTagTests = new java.lang.reflect.Method[0];
            return 1;
        }
        return rows;
    }

    // ------------------------------------------------------------------ the feed (called by Upgrade Arsenal every frame)

    private static float[] bar() {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return null;
        }
        SoulData data = Progression.get(player);
        if (!data.isAwakened()) {
            return null;
        }
        polledAt = Util.getMillis();
        float max = Math.max(1f, Progression.maxReiatsu(player, data));
        return new float[] {Math.clamp(data.reiatsu(), 0f, max), max};
    }

    private static int color() {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return COLOR;
        }
        SoulData data = Progression.get(player);
        if (data.isHollow()) {
            return resurreccion(data) ? COLOR_RESURRECCION : COLOR_HOLLOW;
        }
        if (data.isQuincy() && data.release() == QUINCY_VOLLSTANDIG) {
            return COLOR_VOLLSTANDIG;
        }
        if (data.isFullbringer() && data.release() != 0) {
            return COLOR_FULLBRING;
        }
        if (!data.isSoulReaper()) {
            return COLOR;
        }
        if (data.masked()) {
            return COLOR_MASKED;
        }
        return switch (data.release()) {
            case ZanpakutoItem.SHIKAI -> COLOR_SHIKAI;
            case ZanpakutoItem.BANKAI -> HudStyle.BANKAI_EDGE;
            default -> COLOR;
        };
    }

    /** "Shikai + Masked" / "Quincy" / "Fullbringer" / "Reiatsu", a tab, then the level (gold in the cluster). */
    private static String label() {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return "";
        }
        SoulData data = Progression.get(player);
        String name;
        if (data.isSoulReaper()) {
            name = I18n.get(switch (data.release()) {
                case ZanpakutoItem.SHIKAI -> "hud.bleachmod.form.shikai";
                case ZanpakutoItem.BANKAI -> "hud.bleachmod.form.bankai";
                default -> "hud.bleachmod.form.sealed";
            });
            if (data.masked()) {
                name += " " + I18n.get("hud.bleachmod.form.masked");
            }
        } else if (data.isQuincy()) {
            // the form while one is on (2 = Vollstandig, combat.Quincy.VOLLSTANDIG_RELEASE), else the role
            name = I18n.get(data.release() == QUINCY_VOLLSTANDIG ? "technique.bleachmod.vollstandig" : "path.bleachmod.quincy");
        } else if (data.isFullbringer()) {
            // 1 = Clad, 2 = Completed (combat.Fullbring.CLAD / COMPLETED), True Fullbring at stage 4; out of a form the
            // player's own Fullbring (combat.FullbringKind)
            name = I18n.get(switch (data.release()) {
                case FULLBRING_CLAD -> "technique.bleachmod.clad_fullbring";
                case FULLBRING_COMPLETED -> data.stage() >= Stage.VISORED ? "stage.bleachmod.fullbringer.4" : "technique.bleachmod.completed_fullbring";
                default -> com.bleachmod.combat.FullbringKind.of(player).nameKey();
            });
        } else if (data.isHollow()) {
            // the stage on the Hollow ladder: Hollow, Adjuchas, Arrancar, Resurrección
            name = resurreccion(data) ? I18n.get("hud.bleachmod.form.resurreccion") : I18n.get(Progression.stageKey(data));
            if (data.stage() <= Stage.SOUL_REAPER) {
                name += " " + I18n.get("hud.bleachmod.pack.devoured", CombatAttachments.devoured(player), PathStats.HOLLOW_STAGE2_DEVOURED);
            }
        } else {
            name = I18n.get("hud.bleachmod.pack.reiatsu");
        }
        if (KeySlots.second(player)) {
            name += " " + I18n.get("hud.bleachmod.set.mark"); // a Soul Reaper's second ability set is on (a toggle)
        }
        return name + "\t" + I18n.get("hud.bleachmod.pack.level", data.level());
    }

    /**
     * {name, icon item id} of pack move {@code i}, or null before a discipline is chosen. Every key of every role does
     * something at every stage and form, and the second-set variants follow the ability set toggle ({@link KeySlots},
     * which asks the same routing the server's key handlers use).
     */
    private static String[] slot(int i) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return null;
        }
        SoulData data = Progression.get(player);
        if (!data.isAwakened() || data.isUndecided() && !player.isCreative()) {
            return null; // no discipline yet: the keys do nothing, so the bar shows alone
        }
        KeySlots.Slot slot = KeySlots.resolve(player, i, KeySlots.second(player));
        return slot == null ? null : new String[] {I18n.get(slot.nameKey()), slot.icon()};
    }

    /** {cooldown fraction left, usable now 1/0, seconds left, Reiatsu cost} of pack move {@code i}, as this client knows them. */
    private static float[] slotState(int i) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || i < 0 || i > 3) {
            return null;
        }
        KeySlots.Slot slot = KeySlots.resolve(player, i, KeySlots.second(player));
        if (slot == null) {
            return null;
        }
        // The key's own cooldown, or the move's (path or sword technique) while that one runs longer.
        int left = Cooldowns.ability(slot.ability());
        int total = Cooldowns.abilityTotal(slot.ability());
        if (slot.path() != null && Cooldowns.path(slot.path()) > left) {
            left = Cooldowns.path(slot.path());
            total = Cooldowns.pathTotal(slot.path());
        }
        if (slot.technique() != null && Cooldowns.technique(slot.technique()) > left) {
            left = Cooldowns.technique(slot.technique());
            total = Cooldowns.techniqueTotal(slot.technique());
        }
        float frac = left <= 0 ? 0f : Math.clamp(left / (float) Math.max(left, Math.max(1, total)), 0f, 1f);
        boolean usable = left <= 0 && usable(player, Progression.get(player), slot);
        return new float[] {frac, usable ? 1f : 0f, left / 20f, com.bleachmod.combat.Unbound.free(player) ? 0f : slot.cost()};
    }

    /** What this client can tell: not suppressed, the path's item carried, and the Reiatsu asked (free only in Creative with no Reiatsu bar). */
    private static boolean usable(LocalPlayer player, SoulData data, KeySlots.Slot slot) {
        if (SpiritPressure.suppressed(player)) {
            return false;
        }
        if (com.bleachmod.combat.Unbound.free(player)) {
            return true; // Creative with no Reiatsu bar: nothing to pay
        }
        if (player.isCreative()) {
            return data.reiatsu() >= slot.cost(); // Creative: the held item lends the keys, the bar still pays
        }
        if (data.isFullbringer() && !carries(player, CombatItems.FULLBRING_FOCUS.get())) { // a Hollow needs no item
            return false;
        }
        return data.reiatsu() >= slot.cost();
    }

    // ------------------------------------------------------------------ the Hollow's form

    /** In Resurrección: a Hollow's own release 2. */
    private static boolean resurreccion(SoulData data) {
        return data.isHollow() && data.release() == RESURRECCION_RELEASE;
    }

    /** The item anywhere in the inventory or a charm slot (combat/Paths.carries). */
    private static boolean carries(LocalPlayer player, Item item) {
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

    private PackHud() {
    }
}
