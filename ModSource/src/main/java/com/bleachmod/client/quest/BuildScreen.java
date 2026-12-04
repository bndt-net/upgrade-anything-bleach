package com.bleachmod.client.quest;

import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.client.QuestClient;
import com.bleachmod.quest.MultiblockGuide;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;

/**
 * The full view of a multiblock build: the {@link BuildScene} across the whole screen with each step's text on a
 * pointer, the progress bar along the bottom, and arrows to the other builds. Opened from the handbook's Index page
 * of a structure, or by holding the forward key over an item that belongs to one (see {@link BuildPreview}).
 *
 * <p>Keys: Space pauses, Left and Right step, R starts again, Up and Down change build, drag turns, the wheel zooms,
 * Escape goes back to where it was opened from.
 */
public class BuildScreen extends Screen {
    private static final float SMALL = 0.75f;
    private static final float HEADER = 28f, FOOTER = 40f, BTN = 14f, BAR_MARGIN = 36f;

    private final @Nullable Screen parent;
    private final List<MultiblockGuide> guides;
    private final BuildScene[] scenes;
    private int index;

    public BuildScreen(@Nullable Screen parent, List<MultiblockGuide> guides, int index) {
        super(Component.translatable("screen.bleachmod.build"));
        this.parent = parent;
        this.guides = guides;
        this.scenes = new BuildScene[guides.size()];
        this.index = Math.clamp(index, 0, Math.max(0, guides.size() - 1));
    }

    /** The scene being shown (for pictures and tests). */
    public BuildScene scene() {
        if (this.scenes[this.index] == null) {
            this.scenes[this.index] = new BuildScene(this.guides.get(this.index));
        }
        return this.scenes[this.index];
    }

    private float prevX() {
        return this.width - 10f - 3 * BTN - 46f;
    }

    private float nextX() {
        return this.width - 10f - 2 * BTN - 4f;
    }

    private float closeX() {
        return this.width - 10f - BTN;
    }

    private float barY() {
        return this.height - FOOTER + 6f;
    }

    private boolean over(float mx, float my, float x, float y, float w, float h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        if (this.guides.isEmpty()) {
            return;
        }
        MultiblockGuide guide = this.guides.get(this.index);
        BuildScene scene = scene();
        QuestDraw.rect(g, 0, 0, this.width, this.height, 0xE00C0B0F);

        // The scene first: it fills the middle and its pointers may run under nothing else.
        scene.draw(g, this.font, 0, HEADER, this.width, this.height - HEADER - FOOTER, mouseX, mouseY, true, true);

        // Header: what is being built, and the way to the other builds.
        QuestDraw.rect(g, 0, 0, this.width, HEADER, QuestDraw.INK);
        ItemStack icon = QuestClient.stack(guide.icon(), 1);
        float tx = 10f;
        if (!icon.isEmpty()) {
            g.item(icon, 8, 6);
            tx = 30f;
        }
        QuestDraw.text(g, this.font, Component.translatable(guide.key("name")).getString(), tx, 6, QuestDraw.PAPER, 1f);
        QuestDraw.text(g, this.font, QuestClient.trGuide("build_how"), tx, 17, QuestDraw.withAlpha(QuestDraw.RED, 0.95f), SMALL);
        QuestDraw.rect(g, 6, HEADER - 2, this.width - 12, 1, QuestDraw.RED);
        QuestDraw.rect(g, 6, HEADER - 1, this.width - 12, 1, QuestDraw.RED_DARK);
        boolean many = this.guides.size() > 1;
        if (many) {
            button(g, "<", prevX(), 7, mouseX, mouseY);
            QuestDraw.textCentered(g, this.font, (this.index + 1) + " / " + this.guides.size(), (prevX() + BTN + nextX()) / 2f, 11,
                    QuestDraw.PAPER_DIM, SMALL);
            button(g, ">", nextX(), 7, mouseX, mouseY);
        }
        button(g, "x", closeX(), 7, mouseX, mouseY);

        // Footer: the progress bar, which step this is, and the keys.
        float fy = this.height - FOOTER;
        QuestDraw.rect(g, 0, fy, this.width, FOOTER, QuestDraw.INK);
        QuestDraw.rect(g, 6, fy, this.width - 12, 1, QuestDraw.withAlpha(QuestDraw.PAPER, 0.2f));
        scene.drawControls(g, BAR_MARGIN, barY(), this.width - 2 * BAR_MARGIN, mouseX, mouseY);
        int now = scene.step();
        QuestDraw.textCentered(g, this.font, QuestClient.trGuide("step", now + 1, scene.stepCount()), this.width / 2f, barY() + 15,
                scene.stepColor(now), SMALL);
        QuestDraw.textCentered(g, this.font, QuestDraw.fit(this.font, QuestClient.trGuide("build_keys"), this.width - 20, 0.6f), this.width / 2f,
                barY() + 24, QuestDraw.FAINT, 0.6f);
    }

    private void button(GuiGraphicsExtractor g, String label, float x, float y, float mx, float my) {
        boolean hover = over(mx, my, x, y, BTN, BTN);
        QuestDraw.rect(g, x, y, BTN, BTN, hover ? QuestDraw.INK_HOVER : QuestDraw.INK_DEEP);
        QuestDraw.frame(g, x, y, BTN, BTN, hover ? QuestDraw.RED : QuestDraw.withAlpha(QuestDraw.PAPER, 0.3f));
        QuestDraw.textCentered(g, this.font, label, x + BTN / 2f + 0.5f, y + 3, QuestDraw.PAPER, 1f);
    }

    private void show(int to) {
        int next = Math.floorMod(to, this.guides.size());
        if (next != this.index) {
            this.index = next;
            scene().restart();
            click();
        }
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        if (event.button() != com.mojang.blaze3d.platform.InputConstants.MOUSE_BUTTON_LEFT || this.guides.isEmpty()) {
            return super.mouseClicked(event, doubleClick);
        }
        float mx = (float) event.x(), my = (float) event.y();
        if (over(mx, my, closeX(), 7, BTN, BTN)) {
            click();
            onClose();
            return true;
        }
        if (this.guides.size() > 1 && over(mx, my, prevX(), 7, BTN, BTN)) {
            show(this.index - 1);
            return true;
        }
        if (this.guides.size() > 1 && over(mx, my, nextX(), 7, BTN, BTN)) {
            show(this.index + 1);
            return true;
        }
        if (my >= HEADER && scene().press(mx, my)) {
            return true;
        }
        return super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double dx, double dy) {
        if (!this.guides.isEmpty() && scene().drag((float) event.x(), (float) event.y(), (float) dx, (float) dy)) {
            return true;
        }
        return super.mouseDragged(event, dx, dy);
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        if (!this.guides.isEmpty() && scene().release()) {
            return true;
        }
        return super.mouseReleased(event);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double scrollX, double scrollY) {
        if (!this.guides.isEmpty() && scene().scroll((float) x, (float) y, (float) scrollY)) {
            return true;
        }
        return super.mouseScrolled(x, y, scrollX, scrollY);
    }

    @Override
    public boolean keyPressed(KeyEvent event) {
        if (!this.guides.isEmpty()) {
            if (event.isUp()) {
                show(this.index - 1);
                return true;
            }
            if (event.isDown()) {
                show(this.index + 1);
                return true;
            }
            if (scene().key(event)) {
                return true;
            }
        }
        return super.keyPressed(event);
    }

    private void click() {
        this.minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1f));
    }

    @Override
    public void onClose() {
        this.minecraft.gui.setScreen(this.parent);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public boolean isInGameUi() {
        return true;
    }
}
