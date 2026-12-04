package com.bleachmod.client.charm;

import com.bleachmod.charm.CharmMenu;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Inventory;

/**
 * The charm screen. Background: the vanilla hopper panel (176 x 133, five slots in a row) with the outer two slots
 * painted over in the panel colour, leaving the middle three for the charms. No texture of our own.
 */
public class CharmScreen extends AbstractContainerScreen<CharmMenu> {
    private static final Identifier HOPPER_LOCATION = Identifier.withDefaultNamespace("textures/gui/container/hopper.png");
    private static final int WIDTH = 176;
    private static final int HEIGHT = 133;
    /** Vanilla container panel grey. */
    private static final int PANEL = 0xFFC6C6C6;
    /** The hopper's first and last slot frames (18 x 18), relative to the panel corner. */
    private static final int SLOT_ROW_Y = 19;
    private static final int LEFT_SLOT_X = 43;
    private static final int RIGHT_SLOT_X = 115;

    public CharmScreen(CharmMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title, WIDTH, HEIGHT);
        this.inventoryLabelY = this.imageHeight - 94;
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a) {
        super.extractBackground(graphics, mouseX, mouseY, a);
        int xo = (this.width - this.imageWidth) / 2;
        int yo = (this.height - this.imageHeight) / 2;
        graphics.blit(RenderPipelines.GUI_TEXTURED, HOPPER_LOCATION, xo, yo, 0.0F, 0.0F, this.imageWidth, this.imageHeight, 256, 256);
        graphics.fill(xo + LEFT_SLOT_X, yo + SLOT_ROW_Y, xo + LEFT_SLOT_X + 18, yo + SLOT_ROW_Y + 18, PANEL);
        graphics.fill(xo + RIGHT_SLOT_X, yo + SLOT_ROW_Y, xo + RIGHT_SLOT_X + 18, yo + SLOT_ROW_Y + 18, PANEL);
    }
}
