package com.bleachmod.client.hud;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

import com.bleachmod.combat.CombatStats;
import com.bleachmod.combat.Stances;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.util.Util;

/**
 * The small tags under the crosshair for what is switched on ({@code combat.Stances}, synced to the owner): the
 * empowered strikes, the guard and Reikaku, each under its discipline's own name ("BLUT ARTERIE", "BRINGER GUARD").
 *
 * <p>In the pack Upgrade Arsenal draws them with its own tags ({@code AwakenPaths.tags}, linked by {@link PackHud}) and
 * asks {@link #packTags} every frame; while it does, {@link #render} stays out of the way. Standalone, or for a player
 * the pack does not draw for (Creative with no power), this mod's own layer draws them in the same place.
 */
public final class StanceTags {
    private static final float SCALE = 0.75f;
    private static final float LINE = 8f;
    /** Below the crosshair, as Upgrade Arsenal places its tags. */
    private static final float DROP = 9f;
    /** The pack counts as drawing the tags for this long after it last asked. */
    private static final long POLL_GRACE_MS = 500L;
    private static volatile long polledAt = -100_000L;

    /** One tag: its text and colour. */
    private record Tag(String text, int rgb) {
    }

    /** What is on right now for this player, in the order strikes, guard, sense. */
    private static List<Tag> tags(LocalPlayer player) {
        List<Tag> out = new ArrayList<>(3);
        boolean strike = Stances.strike(player), guard = Stances.guard(player), sense = Stances.sense(player);
        if (!strike && !guard && !sense) {
            return out;
        }
        SoulData data = Progression.get(player);
        String discipline = data.isQuincy() ? "quincy" : data.isFullbringer() ? "fullbringer" : data.isHollow() ? "hollow" : "soul_reaper";
        int rgb = data.isQuincy() ? CombatStats.STANCE_QUINCY_COLOR : data.isFullbringer() ? CombatStats.STANCE_BRINGER_COLOR
                : data.isHollow() ? CombatStats.STANCE_HOLLOW_COLOR
                : data.masked() ? CombatStats.STANCE_MASK_COLOR : CombatStats.STANCE_REIATSU_COLOR;
        if (strike) {
            out.add(new Tag(name("strike", discipline), rgb));
        }
        if (guard) {
            out.add(new Tag(name("guard", discipline), rgb));
        }
        if (sense) {
            out.add(new Tag(name("sense", discipline), CombatStats.STANCE_REIATSU_COLOR));
        }
        return out;
    }

    private static String name(String stance, String discipline) {
        return I18n.get("stance.bleachmod." + stance + "." + discipline).toUpperCase(Locale.ROOT);
    }

    /** For Upgrade Arsenal's crosshair tags: each entry is the text, a tab and the colour as six hex digits. */
    static String[] packTags() {
        polledAt = Util.getMillis();
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            return new String[0];
        }
        List<Tag> tags = tags(player);
        String[] out = new String[tags.size()];
        for (int i = 0; i < out.length; i++) {
            out[i] = tags.get(i).text() + "\t" + String.format(Locale.ROOT, "%06X", tags.get(i).rgb() & 0xFFFFFF);
        }
        return out;
    }

    /** This mod's own layer, above the crosshair layer: draws the tags unless the pack is drawing them. */
    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null || mc.gui.hud.isHidden() || player.isSpectator() || mc.gui.screen() != null
                || Util.getMillis() - polledAt < POLL_GRACE_MS) {
            return;
        }
        List<Tag> tags = tags(player);
        if (tags.isEmpty()) {
            return;
        }
        Font font = mc.font;
        float cx = g.guiWidth() / 2f;
        float y = g.guiHeight() / 2f + DROP;
        for (Tag tag : tags) {
            float width = font.width(tag.text()) * SCALE;
            ReiatsuHud.text(g, font, tag.text(), cx - width / 2f, y, HudStyle.argb(0.9f, tag.rgb()), SCALE);
            y += LINE;
        }
    }

    private StanceTags() {
    }
}
