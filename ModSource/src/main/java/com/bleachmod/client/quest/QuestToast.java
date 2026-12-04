package com.bleachmod.client.quest;

import com.bleachmod.client.QuestClient;
import com.bleachmod.quest.QuestBook;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.toasts.Toast;
import net.minecraft.client.gui.components.toasts.ToastManager;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** "Quest complete" for four seconds: ink slip, red seal edge, the first reward's icon (or the handbook). */
public final class QuestToast implements Toast {
    private static final long SHOW_MS = 4000L;

    private final QuestBook.Quest quest;
    private final ItemStack icon;
    private Toast.Visibility wanted = Toast.Visibility.SHOW;

    public QuestToast(QuestBook.Quest quest) {
        this.quest = quest;
        ItemStack first = quest.items().isEmpty() ? ItemStack.EMPTY : QuestClient.stack(quest.items().getFirst().item(), 1);
        this.icon = first.isEmpty() ? QuestClient.stack("bleachmod:soul_handbook", 1) : first;
    }

    @Override
    public Toast.Visibility getWantedVisibility() {
        return wanted;
    }

    @Override
    public void update(ToastManager manager, long fullyVisibleForMs) {
        wanted = fullyVisibleForMs >= SHOW_MS * manager.getNotificationDisplayTimeMultiplier() ? Toast.Visibility.HIDE : Toast.Visibility.SHOW;
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, Font font, long fullyVisibleForMs) {
        int w = width(), h = height();
        g.fill(0, 0, w, h, QuestDraw.INK);
        g.outline(0, 0, w, h, QuestDraw.withAlpha(QuestDraw.PAPER, 0.55f));
        g.fill(2, 3, 4, h - 3, QuestDraw.RED);
        g.fill(7, 7, 25, 25, QuestDraw.INK_LIGHT);
        if (!icon.isEmpty()) {
            g.item(icon, 8, 8);
        }
        g.text(font, QuestClient.tr("toast"), 30, 7, QuestDraw.GOLD, false);
        String title = Component.translatable(quest.key("title")).getString();
        g.text(font, QuestDraw.fit(font, title, w - 36, 1f), 30, 18, QuestDraw.PAPER, false);
    }
}
