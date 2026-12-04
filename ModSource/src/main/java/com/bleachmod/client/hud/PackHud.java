package com.bleachmod.client.hud;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatAttachments;
import com.bleachmod.combat.CombatItems;
import com.bleachmod.combat.CombatStats;
import com.bleachmod.combat.PathStats;
import com.bleachmod.combat.Technique;
import com.bleachmod.combat.ZanpakutoItem;
import com.bleachmod.combat.ZanpakutoSpirit;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.net.Ability;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.Util;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * Reiatsu in the pack's HUD cluster. With the patched Upgrade Arsenal ({@code AwakenPaths.hud}), a player whose power
 * is Reiatsu sees it in that mod's bottom-right cluster, drawn like the other powers: the energy bar in Reiatsu's
 * colour and the four move slots on the pack's move keys (1 release, 2 special, 3 Shunpo / Hirenkyaku / Bringer Light,
 * 4 Hollow Mask / Blut Vene). While that cluster is drawing it, {@link ReiatsuHud} leaves out its own bar and pips.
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
        if (Util.getMillis() - polledAt < POLL_GRACE_MS) {
            showing = true;
        } else {
            Screen screen = Minecraft.getInstance().gui.screen();
            if (screen == null || screen instanceof ChatScreen) {
                showing = false;
            }
        }
        return showing;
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
            name = I18n.get("path.bleachmod.quincy");
        } else if (data.isFullbringer()) {
            name = I18n.get("path.bleachmod.fullbringer");
        } else if (data.isHollow()) {
            // the stage on the Hollow ladder: Hollow, Adjuchas, Arrancar, Resurrección
            name = resurreccion(data) ? I18n.get("hud.bleachmod.form.resurreccion") : I18n.get(Progression.stageKey(data));
            if (data.stage() <= Stage.SOUL_REAPER) {
                name += " " + I18n.get("hud.bleachmod.pack.devoured", CombatAttachments.devoured(player), PathStats.HOLLOW_STAGE2_DEVOURED);
            }
        } else {
            name = I18n.get("hud.bleachmod.pack.reiatsu");
        }
        return name + "\t" + I18n.get("hud.bleachmod.pack.level", data.level());
    }

    /** {name, icon item id} of pack move {@code i}, or null when the player has nothing on it (yet). */
    private static String[] slot(int i) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return null;
        }
        SoulData data = Progression.get(player);
        if (!data.isAwakened() || data.isUndecided() && !player.isCreative()) {
            return null; // no discipline yet: the keys do nothing, so the bar shows alone
        }
        if (data.isQuincy()) {
            return switch (i) {
                case 0 -> named("bow", "bleachmod:quincy_cross");
                case 1 -> named("heilig_pfeil", "bleachmod:heilig_pfeil");
                case 2 -> named("hirenkyaku", "bleachmod:reishi_dust");
                case 3 -> named("blut_vene", "bleachmod:quincy_mantle");
                default -> null;
            };
        }
        if (data.isFullbringer()) {
            return switch (i) {
                case 0 -> named("fullbring", "bleachmod:fullbring_focus");
                case 1 -> named("bringer", data.stage() >= Stage.SHIKAI ? "bleachmod:bringer_blade" : "bleachmod:bringer_blast");
                case 2 -> named("bringer_light", "bleachmod:memento");
                default -> null; // the mask key does nothing for a Fullbringer
            };
        }
        if (data.isHollow()) {
            return hollowSlot(player, data, i);
        }
        return switch (i) {
            case 0 -> Progression.canRelease(data, ZanpakutoItem.SHIKAI) ? named("release", heldSwordId(player)) : null;
            case 1 -> data.masked() ? named("cero", "bleachmod:cero") : named("technique", "bleachmod:getsuga_tensho");
            case 2 -> named("shunpo", "bleachmod:shihakusho_waraji");
            case 3 -> data.stage() >= Stage.VISORED ? named("hollow_mask", "bleachmod:hollow_mask") : null;
            default -> null;
        };
    }

    /** {cooldown fraction left, usable now 1/0, seconds left} of pack move {@code i}, as this client knows them. */
    private static float[] slotState(int i) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || i < 0 || i > 3) {
            return null;
        }
        SoulData data = Progression.get(player);
        int left;
        int total;
        if (i == 1 && data.isSoulReaper() && !data.masked()) {
            // the special key's own cooldown, or the held sword's technique while that one runs longer (as the pips do)
            left = Cooldowns.ability(Ability.SPECIAL);
            total = Cooldowns.abilityTotal(Ability.SPECIAL);
            ZanpakutoSpirit.Form form = SideHud.heldForm(player, data);
            if (form != null) {
                Technique first = form.technique(false);
                if (Cooldowns.technique(first) > left) {
                    left = Cooldowns.technique(first);
                    total = Cooldowns.techniqueTotal(first);
                }
            }
        } else {
            Ability ability = ABILITIES[i];
            left = Cooldowns.ability(ability);
            total = Cooldowns.abilityTotal(ability);
        }
        float frac = left <= 0 ? 0f : Math.clamp(left / (float) Math.max(left, Math.max(1, total)), 0f, 1f);
        boolean usable = left <= 0 && usable(player, data, i);
        return new float[] {frac, usable ? 1f : 0f, left / 20f};
    }

    private static final Ability[] ABILITIES = {Ability.RELEASE, Ability.SPECIAL, Ability.SHUNPO, Ability.MASK};

    /** What this client can tell about whether the key would do something now; the server still decides. */
    private static boolean usable(LocalPlayer player, SoulData data, int i) {
        if (SpiritPressure.suppressed(player)) {
            return false;
        }
        float reiatsu = data.reiatsu();
        if (data.isQuincy()) {
            return i != 1 || data.stage() >= Stage.SHIKAI;
        }
        if (data.isFullbringer()) {
            return i != 0 || data.release() != 0 || data.stage() >= Stage.SHIKAI;
        }
        if (data.isHollow()) {
            return hollowUsable(player, data, i);
        }
        return switch (i) {
            case 0 -> ZanpakutoItem.formOf(player.getMainHandItem()) >= 0;
            case 1 -> data.masked() ? reiatsu >= CombatStats.COST_CERO : SideHud.heldForm(player, data) != null;
            case 2 -> reiatsu >= CombatStats.COST_SHUNPO;
            case 3 -> data.masked() || reiatsu >= CombatStats.MASK_MIN_REIATSU;
            default -> false;
        };
    }

    private static String[] named(String key, String icon) {
        return new String[] {I18n.get("hud.bleachmod.pack.move." + key), icon};
    }

    // ------------------------------------------------------------------ the Hollow's keys (as combat/Hollow.key maps them)

    /** In Resurrección: a Hollow's own release 2. */
    private static boolean resurreccion(SoulData data) {
        return data.isHollow() && data.release() == RESURRECCION_RELEASE;
    }

    /**
     * The stage the Hollow's keys follow (combat/Hollow.stage): the saved stage, the top of the ladder in Creative, and
     * the stage-2 set in Creative with the Bound Mask held in the main hand.
     */
    private static int hollowStage(LocalPlayer player, SoulData data) {
        if (!player.isCreative()) {
            return data.stage();
        }
        return player.getMainHandItem().is(CombatItems.BOUND_MASK.get()) ? Stage.SHIKAI : Stage.VISORED;
    }

    /** What each pack move does for a Hollow now; the sneak variants follow the sneak key as it is held. */
    private static String[] hollowSlot(LocalPlayer player, SoulData data, int i) {
        int stage = hollowStage(player, data);
        boolean form = resurreccion(data);
        boolean sneak = player.isShiftKeyDown();
        return switch (i) {
            case 0 -> form || sneak && stage >= Stage.VISORED ? technique("resurreccion", "bleachmod:bound_mask")
                    : stage >= Stage.BANKAI ? new String[] {I18n.get("item.bleachmod.arrancar_zanpakuto"), "bleachmod:arrancar_zanpakuto"}
                    : null;
            case 1 -> form ? (sneak ? technique("bala", "bleachmod:bala") : technique("gran_rey_cero", "bleachmod:gran_rey_cero"))
                    : stage < Stage.SHIKAI ? technique("rend", "bleachmod:adjuchas_claws")
                    : stage == Stage.SHIKAI ? (sneak ? technique("rend", "bleachmod:adjuchas_claws") : technique("cero", "bleachmod:cero"))
                    : sneak ? technique("bala", "bleachmod:bala") : technique("cero", "bleachmod:cero");
            case 2 -> stage < Stage.BANKAI ? technique("hollow_lunge", "bleachmod:adjuchas_fang")
                    : sneak ? technique("descorrer", "bleachmod:garganta_shard") : technique("sonido", "bleachmod:arrancar_hakama");
            case 3 -> stage >= Stage.BANKAI ? technique("hierro", "bleachmod:hierro_cuirass") : null;
            default -> null;
        };
    }

    /** {name, icon} of a path technique, named by the Combat lane's {@code technique.bleachmod.<key>}. */
    private static String[] technique(String key, String icon) {
        return new String[] {I18n.get("technique.bleachmod." + key), icon};
    }

    /** What this client can tell: the Bound Mask carried, the stage gate and the Reiatsu cost (free in Creative). */
    private static boolean hollowUsable(LocalPlayer player, SoulData data, int i) {
        boolean creative = player.isCreative();
        if (!creative && !carriesMask(player)) {
            return false;
        }
        int stage = hollowStage(player, data);
        boolean form = resurreccion(data);
        boolean sneak = player.isShiftKeyDown();
        float cost = switch (i) {
            case 0 -> form ? 0f : sneak && stage >= Stage.VISORED ? PathStats.COST_RESURRECCION : 0f;
            case 1 -> form ? (sneak ? PathStats.COST_BALA : PathStats.COST_GRAN_REY_CERO)
                    : stage < Stage.SHIKAI || stage == Stage.SHIKAI && sneak ? PathStats.COST_REND
                    : stage > Stage.SHIKAI && sneak ? PathStats.COST_BALA : PathStats.COST_HOLLOW_CERO;
            case 2 -> stage < Stage.BANKAI ? PathStats.COST_LUNGE : sneak ? PathStats.COST_DESCORRER : PathStats.COST_SONIDO;
            default -> 0f;
        };
        if (!creative && data.reiatsu() < cost) {
            return false;
        }
        return switch (i) {
            case 0 -> form || stage >= Stage.BANKAI;
            case 3 -> stage >= Stage.BANKAI;
            default -> true;
        };
    }

    /** The Bound Mask anywhere in the inventory or a charm slot (combat/Paths.carries). */
    private static boolean carriesMask(LocalPlayer player) {
        Item mask = CombatItems.BOUND_MASK.get();
        if (Charms.has(player, mask)) {
            return true;
        }
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (inventory.getItem(slot).is(mask)) {
                return true;
            }
        }
        return false;
    }

    /** The Zanpakuto in the main hand (its own look), else the sealed blade. */
    private static String heldSwordId(LocalPlayer player) {
        ItemStack held = player.getMainHandItem();
        if (!held.isEmpty() && ZanpakutoItem.formOf(held) >= 0) {
            return BuiltInRegistries.ITEM.getKey(held.getItem()).toString();
        }
        return "bleachmod:zanpakuto_sealed";
    }

    private PackHud() {
    }
}
