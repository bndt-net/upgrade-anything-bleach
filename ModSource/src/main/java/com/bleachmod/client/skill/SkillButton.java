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
        SkillDraw.panel(g, x, y, W, H, SkillDraw.PANEL, SkillDraw.BORDER);
        int rgb = free ? 0xE4B64C : 0x9A7CFF;
        SkillDraw.glow(g, x + W / 2, y + 18, 8, rgb, 0.2f + 0.4f * hot + (free ? 0.3f * SkillDraw.pulse(1.5f) : 0f));
        SkillDraw.icon(g, SkillDraw.tex("button"), x + W / 2 - 12, y + 6, 24, 0xFFFFFFFF);
        int color = 0xFF000000 | SkillDraw.lerpRgb(SkillDraw.TEXT & 0xFFFFFF, 0xE4B64C, free ? 1f : hot);
        SkillDraw.text(g, Minecraft.getInstance().font, getMessage().getString(), x + W / 2f, y + H - 13, 1f, color, true, 0);
    }

    @Override
    protected void updateWidgetNarration(NarrationElementOutput out) {
        defaultButtonNarrationText(out);
    }
}
