package com.bleachmod.client.skill;

import com.bleachmod.skill.Skills;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.input.InputWithModifiers;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.client.event.ScreenEvent;

/**
 * The "Skills" icon at the left edge of the inventory, under Upgrade Arsenal's Guide and Quests icons (same size and
 * edge, so the three stack). It glows while points are free. Only an awakened player has it. CLIENT class.
 */
final class SkillButton extends AbstractButton {
    private static final int W = 38, H = 44, EDGE = 5;
    /** Below UA's Guide (h/2 - 22) and Quests (h/2 + 26) icons, 4 px apart. */
    private static final int OFFSET_Y = 74;
    private float hot;

    private SkillButton(int x, int y) {
        super(x, y, W, H, Component.translatable("skill.bleachmod.button"));
        setTooltip(Tooltip.create(Component.translatable("skill.bleachmod.button.tip")));
    }

    /** Adds the button to the inventory of an awakened player; anyone else has no tree, so no button. */
    static void onInit(ScreenEvent.Init.Post event) {
        Screen s = event.getScreen();
        if ((s instanceof InventoryScreen || s instanceof CreativeModeInventoryScreen) && SkillScreens.available()) {
            event.addListener(new SkillButton(EDGE, s.height / 2 + OFFSET_Y));
        }
    }

    @Override
    public void onPress(InputWithModifiers input) {
        SkillScreens.open();
    }

    @Override
    protected void extractContents(GuiGraphicsExtractor g, int mouseX, int mouseY, float partial) {
        hot += ((isHoveredOrFocused() ? 1f : 0f) - hot) * 0.35f;
        int x = getX(), y = getY();
        var player = Minecraft.getInstance().player;
        boolean free = player != null && Skills.pointsFree(player) > 0;
        int rgb = free ? SkillDraw.GOLD : SkillDraw.ACCENT;
        double t = SkillDraw.now();
        if (hot > 0.05f || free) {
            SkillDraw.glow(g, x + W / 2f, y + H / 2f, W * 0.62f, rgb, 0.30f * hot + (free ? 0.18f + 0.12f * SkillDraw.pulse(t, 1.5f) : 0f));
        }
        SkillDraw.nine(g, SkillDraw.PANEL_TIP, x, y, W, H, 6f, 0xFFFFFFFF);
        if (hot > 0.05f) {
            SkillDraw.rectAdd(g, x + 2f, y + 2f, W - 4f, H - 4f, SkillDraw.argb(0.16f * hot, rgb));
        }
        SkillDraw.texC(g, SkillDraw.tex("button"), x + W / 2f, y + 17f, 24f, 24f, 0xFFFFFFFF);
        int color = SkillDraw.lerpRgb(SkillDraw.lerpRgb(rgb, 0xFFFFFF, 0.55f), 0xFFFFFF, hot);
        SkillDraw.textC(g, Minecraft.getInstance().font, getMessage().getString(), x + W / 2f, y + H - 12f, SkillDraw.argb(1f, color), 1f, true);
    }

    @Override
    protected void updateWidgetNarration(NarrationElementOutput out) {
        defaultButtonNarrationText(out);
    }
}
