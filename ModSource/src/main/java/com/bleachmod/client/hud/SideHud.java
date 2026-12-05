package com.bleachmod.client.hud;

import static com.bleachmod.client.hud.HudStyle.*;

import com.bleachmod.combat.KeySlots;
import com.bleachmod.combat.ZanpakutoItem;
import com.bleachmod.combat.ZanpakutoSpirit;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.goods.GoodsHooks;
import com.bleachmod.net.Ability;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

import org.joml.Matrix3x2fStack;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Util;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * The small icons beside the Reiatsu bar.
 *
 * <p>Right of the bar: one pip per technique key (release, special, second technique, Shunpo, mask). A dark shade
 * drains from the box while the server says it is cooling down, with the seconds left under it; when ready, the bound
 * key's name is shown under it (a dim "-" when the key is unset).
 *
 * <p>Left of the bar: spiritual pressure. A down arrow while a stronger being presses on the player, an up arrow while
 * the player presses on weaker ones, each with 1 to 3 band dots (gaps 15 / 30 / 50); a grey seal instead of both while
 * Sekkiseki suppresses the player. The felt band and the suppression come from the server ({@code PressureState},
 * synced to the owner). The pressing band is a display-only client mirror of the server scan, using the same public
 * rating rules ({@link SpiritPressure#rating}, {@link SpiritPressure#band}); it decides nothing.
 */
public final class SideHud {
    private static final String[] G_RELEASE = {"....X", "...X.", "X.X..", ".X...", "X.X.."};
    private static final String[] G_SPECIAL = {".XXX.", "X....", "X....", "X....", ".XXX."};
    private static final String[] G_SECOND = {".XX..", "X....", "X..XX", "X....", ".XX.."};
    private static final String[] G_SHUNPO = {"X.X..", ".X.X.", "..X.X", ".X.X.", "X.X.."};
    private static final String[] G_MASK = {".XXX.", "X.X.X", "XXXXX", "XX.XX", ".X.X."};
    private static final String[] G_FELT = {"..X..", "..X..", "X.X.X", ".XXX.", "..X.."};
    private static final String[] G_PRESSING = {"..X..", ".XXX.", "X.X.X", "..X..", "..X.."};
    private static final String[] G_SEALED = {"X...X", ".X.X.", "..X..", ".X.X.", "X...X"};

    private static final int SLOTS = 5;
    private static final int[] LAST_LEFT = new int[SLOTS];
    private static final long[] READY_AT = new long[SLOTS];

    private static int pressing;
    private static int scanClock;

    // ------------------------------------------------------------------ pressing mirror

    /** Client tick: every second, how hard the local player presses on the weakest-relative being in reach. */
    public static void tick() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.level == null) {
            pressing = 0;
            return;
        }
        if (++scanClock < PRESSING_SCAN_TICKS) {
            return;
        }
        scanClock = 0;
        SoulData data = Progression.get(player);
        if (!data.isAwakened() || player.isSpectator() || player.isShiftKeyDown() || GoodsHooks.hidesPressure(player)) {
            pressing = 0;
            return;
        }
        int mine = SpiritPressure.rating(player);
        double reach = data.release() > 0 || data.masked() ? SpiritPressure.REACH_RELEASED : SpiritPressure.REACH;
        int best = 0;
        for (LivingEntity other : mc.level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(reach),
                e -> e != player && e.isAlive() && !(e instanceof Player))) {
            if (player.distanceToSqr(other) <= reach * reach && !SpiritPressure.isBoss(other)) {
                best = Math.max(best, SpiritPressure.band(mine, SpiritPressure.rating(other)));
            }
        }
        pressing = best;
    }

    /** Logging in or out. */
    public static void clear() {
        pressing = 0;
        scanClock = 0;
        java.util.Arrays.fill(LAST_LEFT, 0);
        java.util.Arrays.fill(READY_AT, 0L);
    }

    // ------------------------------------------------------------------ drawing

    /**
     * Draws both icon rows around a bar block whose left edge is {@code barLeft}, right edge {@code barRight} and top
     * {@code top} (GUI units). {@code s} is the small-text scale the bar uses. {@code pips} false leaves out the
     * technique pips (the pack's HUD cluster shows those moves, see {@link PackHud}); the pressure icons always show.
     */
    static void render(GuiGraphicsExtractor g, Font font, LocalPlayer player, SoulData data, int barLeft, int barRight, int top, float s,
            boolean pips) {
        int gs = Math.max(1, Minecraft.getInstance().getWindow().getGuiScale());
        renderPressure(g, font, player, barLeft - PRESSURE_OFFSET_X, top + PRESSURE_OFFSET_Y, s, gs);
        if (pips) {
            renderPips(g, font, player, data, barRight + PIPS_OFFSET_X, top + PIPS_OFFSET_Y, s, gs);
        }
    }

    private static void renderPressure(GuiGraphicsExtractor g, Font font, Player player, int right, int top, float s, int gs) {
        int x = right - ICON;
        if (SpiritPressure.suppressed(player)) {
            box(g, x, top, SUPPRESSED_FRAME_ARGB);
            glyph(g, G_SEALED, x, top, argb(1f, SUPPRESSED));
            dots(g, x, top, 0, SUPPRESSED);
            return;
        }
        int felt = Math.clamp(SpiritPressure.pressedLevel(player), 0, SpiritPressure.MAX_BAND);
        if (felt > 0) {
            int color = FELT[felt - 1];
            int frame = FRAME_ARGB;
            if (felt >= SpiritPressure.MAX_BAND) {
                float breath = 0.5f + 0.5f * (float) Math.sin(Util.getMillis() / 1000.0 * 6.0);
                frame = argb(0.9f, HudStyle.lerpRgb(0x050608, color, 0.25f + 0.4f * breath));
            }
            box(g, x, top, frame);
            glyph(g, G_FELT, x, top, argb(1f, color));
            dots(g, x, top, felt, color);
            x -= ICON + ICON_GAP;
        }
        int press = Math.clamp(pressing, 0, SpiritPressure.MAX_BAND);
        if (press > 0) {
            box(g, x, top, FRAME_ARGB);
            glyph(g, G_PRESSING, x, top, argb(1f, PRESSING));
            dots(g, x, top, press, PRESSING);
        }
    }

    private static void renderPips(GuiGraphicsExtractor g, Font font, LocalPlayer player, SoulData data, int left, int top, float s, int gs) {
        if (data.isUndecided() && !player.isCreative()) {
            return; // no discipline yet: the ability keys do nothing, so there is nothing to show
        }
        // Every key does something for every role at every stage (combat/KeySlots): four pips, each with the cooldown of
        // the move the key would fire now (by the ability set toggle), plus the other set's special on its own pip.
        // Only a Soul Reaper's keys have a second set (KeySlots.twoSets); the other paths show their four moves and no mark.
        boolean twoSets = KeySlots.twoSets(player);
        boolean sneaking = KeySlots.second(player); // the second ability set (a toggle)
        int x = left;
        x = keyPip(g, font, player, 0, 0, G_RELEASE, AbilityKeys.RELEASE, sneaking, x, top, s, gs);
        x = keyPip(g, font, player, 1, 1, G_SPECIAL, AbilityKeys.SPECIAL, sneaking, x, top, s, gs);
        if (twoSets) {
            x = keyPip(g, font, player, 1, 2, G_SECOND, AbilityKeys.SPECIAL, !sneaking, x, top, s, gs);
        }
        x = keyPip(g, font, player, 2, 3, G_SHUNPO, AbilityKeys.SHUNPO, sneaking, x, top, s, gs);
        x = keyPip(g, font, player, 3, 4, G_MASK, AbilityKeys.MASK, sneaking, x, top, s, gs);
        if (twoSets) {
            // Which ability set the keys are on.
            ReiatsuHud.text(g, font, sneaking ? "II" : "I", x, top + (ICON - font.lineHeight * s) / 2f, argb(1f, sneaking ? KEY_TEXT : TEXT_DIM), s);
        }
    }

    /** The pip of key {@code index} (0 Z, 1 V, 2 B, 3 N) as {@code sneak} routes it: the longer of the key's and the move's cooldown. */
    private static int keyPip(GuiGraphicsExtractor g, Font font, Player player, int index, int slot, String[] glyph, KeyMapping key,
            boolean sneak, int x, int top, float s, int gs) {
        KeySlots.Slot move = KeySlots.resolve(player, index, sneak);
        if (move == null) {
            return x;
        }
        int left = Cooldowns.ability(move.ability());
        int total = Cooldowns.abilityTotal(move.ability());
        if (move.path() != null && Cooldowns.path(move.path()) > left) {
            left = Cooldowns.path(move.path());
            total = Cooldowns.pathTotal(move.path());
        }
        if (move.technique() != null && Cooldowns.technique(move.technique()) > left) {
            left = Cooldowns.technique(move.technique());
            total = Cooldowns.techniqueTotal(move.technique());
        }
        return pip(g, font, slot, glyph, key, left, total, x, top, s, gs);
    }

    /** The released form of the sword in the main hand, if it matches the player's current release. */
    static ZanpakutoSpirit.Form heldForm(Player player, SoulData data) {
        ItemStack held = player.getMainHandItem();
        int form = ZanpakutoItem.formOf(held);
        if (form <= ZanpakutoItem.SEALED || form != data.release()) {
            return null;
        }
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(held);
        return spirit == null ? null : spirit.form(form);
    }

    /** One pip; returns the x of the next one. */
    private static int pip(GuiGraphicsExtractor g, Font font, int slot, String[] glyph, KeyMapping key, int left, int total,
            int x, int top, float s, int gs) {
        long now = Util.getMillis();
        if (left <= 0 && LAST_LEFT[slot] > 0) {
            READY_AT[slot] = now;
        }
        LAST_LEFT[slot] = left;
        float flash = left > 0 ? 0f : 1f - Math.clamp((now - READY_AT[slot]) / (READY_FLASH * 1000f), 0f, 1f);
        int frame = flash > 0.01f ? argb(0.9f, HudStyle.lerpRgb(0x050608, 0xFFFFFF, flash)) : FRAME_ARGB;
        box(g, x, top, frame);
        glyph(g, glyph, x, top, argb(1f, left > 0 ? ICON_COOLING : ICON_READY));
        if (left > 0) {
            // Shade covering the part still to wait, drawn in real pixels so it drains smoothly.
            float frac = Math.clamp(left / (float) Math.max(left, Math.max(1, total)), 0f, 1f);
            Matrix3x2fStack pose = g.pose();
            pose.pushMatrix();
            pose.scale(1f / gs, 1f / gs);
            int ix = (x + 1) * gs;
            int iy = (top + 1) * gs;
            int iw = (ICON - 2) * gs;
            int ih = (ICON - 2) * gs;
            int sh = Math.round(ih * frac);
            g.fill(ix, iy + ih - sh, ix + iw, iy + ih, COOL_SHADE_ARGB);
            pose.popMatrix();
            int secs = (left + 19) / 20;
            label(g, font, secs >= 60 ? (secs + 59) / 60 + "m" : Integer.toString(secs), x, top, argb(1f, ICON_READY), s);
        } else {
            String name = AbilityKeys.shortLabel(key);
            if (name == null) {
                label(g, font, "-", x, top, argb(0.7f, TEXT_DIM), s);
            } else {
                label(g, font, name, x, top, argb(1f, KEY_TEXT), s);
            }
        }
        return x + ICON + ICON_GAP;
    }

    private static void box(GuiGraphicsExtractor g, int x, int top, int frame) {
        ReiatsuHud.chamfer(g, x, top, x + ICON, top + ICON, frame);
        g.fill(x + 1, top + 1, x + ICON - 1, top + ICON - 1, TRACK_ARGB);
    }

    /** A 5 x 5 pattern centred in the box, one GUI unit per cell. */
    private static void glyph(GuiGraphicsExtractor g, String[] rows, int x, int top, int argb) {
        int gx = x + (ICON - 5) / 2;
        int gy = top + (ICON - 5) / 2;
        for (int r = 0; r < rows.length; r++) {
            String row = rows[r];
            for (int c = 0; c < row.length(); c++) {
                if (row.charAt(c) == 'X') {
                    g.fill(gx + c, gy + r, gx + c + 1, gy + r + 1, argb);
                }
            }
        }
    }

    /** Three band dots under a box, the first {@code band} lit. */
    private static void dots(GuiGraphicsExtractor g, int x, int top, int band, int color) {
        int y = top + ICON + 1;
        int dx = x + (ICON - 5) / 2;
        for (int i = 0; i < SpiritPressure.MAX_BAND; i++) {
            g.fill(dx + i * 2, y, dx + i * 2 + 1, y + 1, i < band ? argb(1f, color) : argb(0.45f, TEXT_DIM));
        }
    }

    private static void label(GuiGraphicsExtractor g, Font font, String str, int x, int top, int argb, float s) {
        float w = font.width(str) * s;
        ReiatsuHud.text(g, font, str, x + ICON / 2f - w / 2f, top + ICON + 1, argb, s);
    }

    private SideHud() {
    }
}
