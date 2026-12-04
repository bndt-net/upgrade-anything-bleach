package com.bleachmod.client.quest;

import java.util.List;

import com.bleachmod.client.QuestClient;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.PackQuests;
import com.bleachmod.quest.QuestBook;
import com.bleachmod.quest.QuestData;
import com.bleachmod.quest.QuestState;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import org.joml.Matrix3x2fStack;

/**
 * The pinned quest in the top left corner: title and each objective with its count, or "ready to claim".
 * Nothing is drawn when no quest is pinned, a screen is open, the HUD is hidden (F1, F3), or the pack's quest screen has
 * taken the quests over ({@link PackQuests#active}).
 */
public final class QuestHud {
    private static final float W = 124f, S = 0.75f, LINE = 8f;

    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        if (PackQuests.active()) {
            return; // one tracker in the pack: Upgrade Arsenal's, which follows the handbook's path too
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.player.isSpectator() || mc.gui.screen() != null || mc.gui.hud.isHidden()
                || mc.gui.hud.getDebugOverlay().showDebugScreen()) {
            return;
        }
        QuestData data = QuestData.get(mc.player);
        QuestBook.Quest q = QuestBook.get(data.pinned());
        if (q == null || !QuestBook.shows(q, Progression.path(mc.player))) {
            return;
        }
        QuestState s = data.state(q);
        if (s == QuestState.LOCKED || s == QuestState.CLAIMED) {
            return;
        }
        Font font = mc.font;
        boolean ready = s == QuestState.COMPLETE;

        // Measure first so the backing fits.
        List<List<FormattedCharSequence>> lines = new java.util.ArrayList<>();
        float rows = 0f;
        if (ready) {
            rows = LINE;
        } else {
            for (int i = 0; i < q.objectives().size(); i++) {
                String count = data.progress(q.id(), i) + "/" + q.objectives().get(i).count();
                List<FormattedCharSequence> l = QuestDraw.wrap(font, Component.translatable(q.key("obj" + i)).getString(),
                        W - 14 - font.width(count) * S, S);
                lines.add(l);
                rows += LINE * l.size();
            }
        }
        float h = 13f + rows + 3f;

        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(4f, 4f);
        QuestDraw.rect(g, 0, 0, W, h, QuestDraw.withAlpha(QuestDraw.INK_DEEP, 0.6f));
        QuestDraw.rect(g, 0, 0, 2, h, ready ? QuestDraw.GOLD : QuestDraw.RED);
        QuestDraw.text(g, font, QuestDraw.fit(font, Component.translatable(q.key("title")).getString(), W - 8, 0.85f), 5, 3,
                ready ? QuestDraw.GOLD : QuestDraw.PAPER, 0.85f);
        float y = 13f;
        if (ready) {
            QuestDraw.text(g, font, QuestClient.tr("tracker.ready"), 5, y, QuestDraw.withAlpha(QuestDraw.GOLD, 0.7f + 0.3f * QuestDraw.pulse(1.5f)), S);
        } else {
            for (int i = 0; i < q.objectives().size(); i++) {
                int have = data.progress(q.id(), i), need = q.objectives().get(i).count();
                boolean met = have >= need;
                QuestDraw.rect(g, 5, y + 2, 2, 2, met ? QuestDraw.GOOD : QuestDraw.PAPER_DIM);
                QuestDraw.textRight(g, font, have + "/" + need, W - 3, y, met ? QuestDraw.GOOD : QuestDraw.GOLD, S);
                for (FormattedCharSequence line : lines.get(i)) {
                    QuestDraw.text(g, font, line, 10, y, met ? QuestDraw.GOOD : QuestDraw.PAPER, S);
                    y += LINE;
                }
            }
        }
        pose.popMatrix();
    }

    private QuestHud() {
    }
}
