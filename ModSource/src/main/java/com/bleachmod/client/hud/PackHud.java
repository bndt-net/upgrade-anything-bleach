package com.bleachmod.client.hud;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatStats;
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
