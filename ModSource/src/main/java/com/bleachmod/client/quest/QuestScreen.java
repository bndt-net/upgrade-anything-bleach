package com.bleachmod.client.quest;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.client.QuestClient;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.PackQuests;
import com.bleachmod.quest.QuestBook;
import com.bleachmod.quest.QuestData;
import com.bleachmod.quest.QuestNet;
import com.bleachmod.quest.QuestRewards;
import com.bleachmod.quest.QuestState;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.CharacterEvent;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.util.StringUtil;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix3x2fStack;

/**
 * The Soul Reaper's Handbook: chapters on the left, the chapter's quests in the middle, the selected quest on the right
 * (story, objectives with progress, rewards, Claim and Pin). Drawn on a 400 x 232 canvas scaled to fit any GUI size.
 * Shows only what the server synced; Claim and Pin are requests the server checks. Two more tabs in the header:
 * Lore (the history books) and Index (structures, beings, dimensions, items, with search), see {@link HandbookPages}.
 *
 * <p>In the pack ({@link PackQuests#active}) the quests are shown and claimed in Upgrade Arsenal's quest screen: the book
 * opens on Lore and its Quests tab opens that screen on top of the book.
 *
 * <p>A player on a path sees the shared quests and that path's own ({@link QuestBook#shows}); chapters with nothing to
 * show are left out and the rest are numbered in order.
 */
public class QuestScreen extends Screen {
    private static final float W = 400f, H = 232f;
    private static final float SMALL = 0.75f;

    private static final float HEADER = 20f;
    private static final float CH_X = 6f, CH_W = 88f, CH_ROW = 22f;
    private static final float LIST_X = 98f, LIST_W = 112f, ROW = 18f;
    private static final float DET_X = 214f, DET_W = W - DET_X - 6f;
    private static final float TOP = HEADER + 6f, BOTTOM = H - 6f;
    private static final float BTN_H = 14f;

    private static final float TAB_W = 42f, TAB_H = 12f, TAB_X = 196f, TAB_Y = 4f;
    /** Backspace as {@code EditBox.keyPressed} reads it ({@code KeyEvent.shortcutKey()}). */
    private static final int KEY_BACKSPACE = 8;
    private static final String[] TABS = {"tab.quests", "tab.lore", "tab.index"};

    // remembered while the game runs
    private static int tab;
    private static int chapter = 1;
    private static String selected = "";

    private float k = 1f, ox, oy, mx, my;
    private float chapterScroll, listScroll, detailScroll, detailContent;
    private final List<ItemHover> hovers = new ArrayList<>();
    private HandbookPages lore, index;

    private record ItemHover(ItemStack stack, float x, float y) {
    }

    public QuestScreen() {
        super(Component.translatable("screen.bleachmod.quests"));
    }

    /** Makes the next handbook opened show the Index tab on one entry, by entry id ({@code build:senkaimon}). */
    public static void showIndex(String entryId) {
        tab = 2;
        HandbookPages.select(HandbookPages.Mode.INDEX, entryId);
    }

    /** The Lore or Index pages, built on first use (they read generated assets and the registries). */
    private HandbookPages pages() {
        if (tab == 0) {
            return null;
        }
        if (lore == null) {
            HandbookData handbook = HandbookData.load();
            lore = new HandbookPages(HandbookPages.Mode.LORE, TOP, BOTTOM, handbook);
            index = new HandbookPages(HandbookPages.Mode.INDEX, TOP, BOTTOM, handbook);
        }
        return tab == 1 ? lore : index;
    }

    @Override
    protected void init() {
        if (PackQuests.active() && tab == 0) {
            tab = 1; // in the pack the quests are in Upgrade Arsenal's screen (the Quests tab opens it): the book opens on Lore
        }
        QuestData data = data();
        int path = path();
        QuestBook.Quest current = QuestBook.get(selected);
        if (data != null && (current == null || !QuestBook.shows(current, path))) {
            QuestBook.Quest q = QuestBook.get(data.pinned());
            if (q == null || !QuestBook.shows(q, path)) {
                q = firstOpen(data, path);
            }
            if (q != null) {
                selected = q.id();
                chapter = q.chapter();
            }
        }
    }

    private static QuestBook.Quest firstOpen(QuestData data, int path) {
        for (QuestBook.Quest q : QuestBook.all()) {
            QuestState s = data.state(q);
            if (QuestBook.shows(q, path) && (s == QuestState.ACTIVE || s == QuestState.COMPLETE)) {
                return q;
            }
        }
        return QuestBook.all().getFirst();
    }

    /** The reader's path (SoulData.PATH_*), from the synced soul data; PATH_NONE before one is taken. */
    private static int path() {
        Minecraft mc = Minecraft.getInstance();
        return mc.player == null ? 0 : Progression.path(mc.player);
    }

    private QuestData data() {
        Minecraft mc = Minecraft.getInstance();
        return mc.player == null ? null : QuestData.get(mc.player);
    }

    private void layout() {
        float fit = Math.min(this.width / W, this.height / H);
        // Whole or half steps above 1 keep the text crisp; below 1 shrink freely so the book always fits.
        k = fit >= 1f ? Math.max(1f, (float) Math.floor(fit * 2f) / 2f) : Math.max(0.3f, fit);
        ox = (this.width / k - W) / 2f;
        oy = (this.height / k - H) / 2f;
    }

    private boolean inside(float x, float y, float w, float h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    // ------------------------------------------------------------------ drawing

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        layout();
        mx = mouseX / k - ox;
        my = mouseY / k - oy;
        hovers.clear();
        QuestData data = data();
        if (data == null) {
            return;
        }
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.scale(k, k);
        pose.translate(ox, oy);

        QuestDraw.panel(g, 0, 0, W, H);
        drawHeader(g, data);
        HandbookPages pages = pages();
        if (pages == null) {
            drawChapters(g, data);
            drawList(g, data);
            drawDetail(g, data);
        } else {
            pages.draw(g, font, mx, my);
            for (HandbookPages.Hover h : pages.hovers()) {
                if (!h.stack().isEmpty() && mx >= h.x() && mx < h.x() + h.size() && my >= h.y() && my < h.y() + h.size()) {
                    hovers.add(new ItemHover(h.stack(), h.x(), h.y()));
                }
            }
        }

        pose.popMatrix();

        for (ItemHover h : hovers) {
            if (inside(h.x, h.y, 16, 16)) {
                g.setTooltipForNextFrame(this.font, h.stack, mouseX, mouseY);
                break;
            }
        }
    }

    private void drawHeader(GuiGraphicsExtractor g, QuestData data) {
        QuestDraw.text(g, font, this.title.getString(), 8, 6, QuestDraw.PAPER, 1f);
        int claimed = 0, shown = 0;
        int path = path();
        for (QuestBook.Quest q : QuestBook.all()) {
            if (!QuestBook.shows(q, path)) {
                continue;
            }
            shown++;
            if (data.isClaimed(q.id())) {
                claimed++;
            }
        }
        String honour = honour(data);
        if (!honour.isEmpty()) {
            float hx = 12 + font.width(this.title.getString());
            QuestDraw.text(g, font, QuestDraw.fit(font, QuestClient.tr("honour", honour), TAB_X - 4 - hx, SMALL), hx, 7, QuestDraw.GOLD, SMALL);
        }
        for (int i = 0; i < TABS.length; i++) {
            float tx = TAB_X + i * (TAB_W + 2);
            boolean sel = i == tab;
            boolean hover = inside(tx, TAB_Y, TAB_W, TAB_H);
            QuestDraw.rect(g, tx, TAB_Y, TAB_W, TAB_H, sel ? QuestDraw.INK_HOVER : hover ? QuestDraw.INK_LIGHT : QuestDraw.INK_DEEP);
            QuestDraw.frame(g, tx, TAB_Y, TAB_W, TAB_H, sel ? QuestDraw.RED : QuestDraw.withAlpha(QuestDraw.PAPER, 0.25f));
            QuestDraw.textCentered(g, font, QuestDraw.fit(font, QuestClient.trGuide(TABS[i]), TAB_W - 4, SMALL), tx + TAB_W / 2f, TAB_Y + 3.5f,
                    sel ? QuestDraw.PAPER : QuestDraw.PAPER_DIM, SMALL);
        }
        String count = claimed + " / " + shown;
        QuestDraw.textRight(g, font, count, W - 8, 7, QuestDraw.PAPER_DIM, SMALL);
        // A seal mark and a brush line under the title.
        QuestDraw.rect(g, W - 16 - font.width(count) * SMALL, 5, 6, 8, QuestDraw.RED);
        QuestDraw.rect(g, 6, HEADER - 2, W - 12, 1, QuestDraw.RED);
        QuestDraw.rect(g, 6, HEADER - 1, W - 12, 1, QuestDraw.RED_DARK);
    }

    /** The title of the last quest in book order that grants one and is complete, or "". */
    private static String honour(QuestData data) {
        String out = "";
        for (QuestBook.Quest q : QuestBook.all()) {
            if (q.honour() && data.isCompleted(q.id())) {
                out = Component.translatable(q.key("honour")).getString();
            }
        }
        return out;
    }

    private void drawChapters(GuiGraphicsExtractor g, QuestData data) {
        float h = listHeight();
        int path = path();
        List<Integer> chapters = QuestBook.chapters(path);
        float content = chapters.size() * CH_ROW;
        chapterScroll = Mth.clamp(chapterScroll, 0f, Math.max(0f, content - h));
        g.enableScissor(Math.round(CH_X), Math.round(TOP), Math.round(CH_X + CH_W), Math.round(TOP + h));
        for (int row = 0; row < chapters.size(); row++) {
            int c = chapters.get(row);
            float y = TOP + row * CH_ROW - chapterScroll;
            if (y + CH_ROW < TOP || y > TOP + h) {
                continue;
            }
            boolean sel = c == chapter;
            boolean hover = inside(CH_X, y, CH_W, CH_ROW - 3) && my >= TOP && my < TOP + h;
            QuestDraw.rect(g, CH_X, y, CH_W, CH_ROW - 3, sel ? QuestDraw.INK_HOVER : hover ? QuestDraw.INK_LIGHT : QuestDraw.INK_DEEP);
            if (sel) {
                QuestDraw.rect(g, CH_X, y, 2, CH_ROW - 3, QuestDraw.RED);
            }
            List<QuestBook.Quest> quests = QuestBook.chapter(c, path);
            int done = 0;
            boolean ready = false, unlocked = false;
            for (QuestBook.Quest q : quests) {
                QuestState s = data.state(q);
                if (s == QuestState.CLAIMED) {
                    done++;
                }
                if (s == QuestState.COMPLETE) {
                    ready = true;
                }
                if (s != QuestState.LOCKED) {
                    unlocked = true;
                }
            }
            int nameColor = unlocked ? (sel ? QuestDraw.PAPER : QuestDraw.PAPER_DIM) : QuestDraw.FAINT;
            String number = (row + 1) + ".";
            QuestDraw.text(g, font, number, CH_X + 5, y + 3, QuestDraw.withAlpha(QuestDraw.RED, 0.9f), SMALL);
            float nameX = CH_X + 6 + font.width(number) * SMALL + 2;
            QuestDraw.text(g, font, QuestDraw.fit(font, Component.translatable(QuestBook.chapterKey(c)).getString(), CH_X + CH_W - 9 - nameX, SMALL),
                    nameX, y + 3, nameColor, SMALL);
            QuestDraw.bar(g, CH_X + 5, y + 13, CH_W - 24, 3, quests.isEmpty() ? 0f : done / (float) quests.size(), QuestDraw.RED);
            QuestDraw.textRight(g, font, done + "/" + quests.size(), CH_X + CH_W - 3, y + 12, QuestDraw.PAPER_DIM, 0.5f);
            if (ready) {
                QuestDraw.rect(g, CH_X + CH_W - 6, y + 3, 4, 4, QuestDraw.withAlpha(QuestDraw.GOLD, 0.6f + 0.4f * QuestDraw.pulse(1.5f)));
            }
        }
        g.disableScissor();
        scrollbar(g, CH_X + CH_W - 2, TOP, h, content, chapterScroll);
    }

    /** A 16 x 16 item drawn at the given scale with its top-left corner at (x, y). */
    private static void icon(GuiGraphicsExtractor g, ItemStack stack, float x, float y, float scale) {
        if (stack.isEmpty()) {
            return;
        }
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(scale, scale);
        g.item(stack, 0, 0);
        pose.popMatrix();
    }

    private float listHeight() {
        return BOTTOM - TOP;
    }

    private void drawList(GuiGraphicsExtractor g, QuestData data) {
        float h = listHeight();
        QuestDraw.rect(g, LIST_X, TOP, LIST_W, h, QuestDraw.INK_DEEP);
        List<QuestBook.Quest> quests = QuestBook.chapter(chapter, path());
        float content = quests.size() * ROW;
        listScroll = Mth.clamp(listScroll, 0f, Math.max(0f, content - h));
        g.enableScissor(Math.round(LIST_X), Math.round(TOP), Math.round(LIST_X + LIST_W), Math.round(TOP + h));
        float pulse = QuestDraw.pulse(1.5f);
        for (int i = 0; i < quests.size(); i++) {
            QuestBook.Quest q = quests.get(i);
            float y = TOP + i * ROW - listScroll;
            if (y + ROW < TOP || y > TOP + h) {
                continue;
            }
            QuestState s = data.state(q);
            boolean sel = q.id().equals(selected);
            boolean hover = inside(LIST_X, Math.max(y, TOP), LIST_W, Math.min(ROW, TOP + h - y)) && my >= TOP && my < TOP + h;
            if (sel || hover) {
                QuestDraw.rect(g, LIST_X + 1, y + 1, LIST_W - 2, ROW - 2, sel ? QuestDraw.INK_HOVER : QuestDraw.INK_LIGHT);
            }
            if (sel) {
                QuestDraw.rect(g, LIST_X + 1, y + 1, 2, ROW - 2, QuestDraw.RED);
            }
            QuestDraw.stateIcon(g, LIST_X + 5, y + 5, s, pulse);
            if (s != QuestState.LOCKED) {
                icon(g, QuestClient.stack(q.icon(), 1), LIST_X + 15, y + 3, 0.75f);
            }
            String name = s == QuestState.LOCKED ? QuestClient.tr("locked_name")
                    : Component.translatable(q.key("title")).getString();
            QuestDraw.text(g, font, QuestDraw.fit(font, name, LIST_W - 36, SMALL), LIST_X + 30, y + 6, QuestDraw.stateColor(s), SMALL);
            if (q.id().equals(data.pinned()) && s != QuestState.CLAIMED) {
                QuestDraw.rect(g, LIST_X + LIST_W - 5, y + 4, 2, 10, QuestDraw.RED);
            }
        }
        g.disableScissor();
        scrollbar(g, LIST_X + LIST_W - 2, TOP, h, content, listScroll);
        QuestDraw.frame(g, LIST_X, TOP, LIST_W, h, QuestDraw.withAlpha(QuestDraw.PAPER, 0.15f));
    }

    private void scrollbar(GuiGraphicsExtractor g, float x, float y, float h, float content, float scroll) {
        if (content <= h) {
            return;
        }
        float thumb = Math.max(10f, h * h / content);
        float ty = y + (h - thumb) * (scroll / (content - h));
        QuestDraw.rect(g, x, y, 2, h, QuestDraw.withAlpha(QuestDraw.PAPER, 0.08f));
        QuestDraw.rect(g, x, ty, 2, thumb, QuestDraw.withAlpha(QuestDraw.PAPER, 0.5f));
    }

    private float detailTop() {
        return TOP + 22f;
    }

    private float detailBottom() {
        return BOTTOM - BTN_H - 6f;
    }

    private void drawDetail(GuiGraphicsExtractor g, QuestData data) {
        QuestBook.Quest q = QuestBook.get(selected);
        if (q == null || q.chapter() != chapter) {
            QuestDraw.textCentered(g, font, QuestClient.tr("pick"), DET_X + DET_W / 2f, TOP + 60, QuestDraw.FAINT, SMALL);
            return;
        }
        QuestState s = data.state(q);
        boolean locked = s == QuestState.LOCKED;

        // Title and state line.
        String title = locked ? QuestClient.tr("locked_name") : Component.translatable(q.key("title")).getString();
        float titleX = DET_X + 2;
        if (!locked) {
            ItemStack iconStack = QuestClient.stack(q.icon(), 1);
            if (!iconStack.isEmpty()) {
                icon(g, iconStack, DET_X + 1, TOP + 1, 1f);
                titleX = DET_X + 20;
            }
        }
        QuestDraw.text(g, font, QuestDraw.fit(font, title, DET_X + DET_W - 2 - titleX, 1f), titleX, TOP + 1, QuestDraw.stateColor(s), 1f);
        QuestDraw.text(g, font, QuestClient.tr("state." + s.name().toLowerCase(java.util.Locale.ROOT)), titleX, TOP + 12,
                QuestDraw.withAlpha(s == QuestState.COMPLETE ? QuestDraw.GOLD : QuestDraw.RED, 0.9f), SMALL);
        QuestDraw.rect(g, DET_X, TOP + 19, DET_W, 1, QuestDraw.withAlpha(QuestDraw.PAPER, 0.2f));

        // Scrolling body.
        float top = detailTop(), bottom = detailBottom(), h = bottom - top;
        detailScroll = Mth.clamp(detailScroll, 0f, Math.max(0f, detailContent - h));
        g.enableScissor(Math.round(DET_X), Math.round(top), Math.round(DET_X + DET_W), Math.round(bottom));
        float y0 = top + 2 - detailScroll;
        float y = y0;
        float textW = DET_W - 8;
        if (locked) {
            y = paragraph(g, needsText(q), DET_X + 2, y, textW, QuestDraw.PAPER_DIM);
        } else {
            y = paragraph(g, Component.translatable(q.key("desc")).getString(), DET_X + 2, y, textW, QuestDraw.PAPER);
        }
        y += 6;

        // Objectives.
        QuestDraw.text(g, font, QuestClient.tr("objectives"), DET_X + 2, y, QuestDraw.RED, SMALL);
        y += 9;
        for (int i = 0; i < q.objectives().size(); i++) {
            QuestBook.Objective o = q.objectives().get(i);
            int have = s == QuestState.COMPLETE || s == QuestState.CLAIMED ? o.count() : data.progress(q.id(), i);
            boolean met = have >= o.count();
            String line = Component.translatable(q.key("obj" + i)).getString();
            String count = have + "/" + o.count();
            QuestDraw.rect(g, DET_X + 3, y + 2, 3, 3, met ? QuestDraw.GOOD : QuestDraw.PAPER_DIM);
            QuestDraw.textRight(g, font, count, DET_X + DET_W - 6, y, met ? QuestDraw.GOOD : QuestDraw.GOLD, SMALL);
            float lineW = textW - 10 - font.width(count) * SMALL;
            for (FormattedCharSequence part : QuestDraw.wrap(font, line, lineW, SMALL)) {
                QuestDraw.text(g, font, part, DET_X + 9, y, met ? QuestDraw.GOOD : QuestDraw.PAPER, SMALL);
                y += 8;
            }
            QuestDraw.bar(g, DET_X + 9, y, textW - 9, 4, have / (float) Math.max(1, o.count()), met ? QuestDraw.GOOD : QuestDraw.RED);
            y += 8;
        }
        y += 3;

        // Rewards.
        QuestDraw.text(g, font, QuestClient.tr("rewards"), DET_X + 2, y, QuestDraw.RED, SMALL);
        y += 9;
        float x = DET_X + 3;
        // What this player's path gets (QuestRewards): a Quincy sees the Quincy Uniform where a Soul Reaper sees the shihakusho.
        int rewardPath = path(); // the client knows the Bleach path only; another mod's path reads the table as written
        List<QuestBook.Reward> rewards = QuestRewards.items(q, rewardPath);
        int xp = QuestRewards.xp(q, rewardPath);
        for (QuestBook.Reward r : rewards) {
            ItemStack stack = QuestClient.stack(r.item(), r.count());
            if (x + 18 > DET_X + DET_W - 4) {
                x = DET_X + 3;
                y += 19;
            }
            QuestDraw.rect(g, x - 1, y - 1, 18, 18, QuestDraw.INK_LIGHT);
            QuestDraw.frame(g, x - 1, y - 1, 18, 18, QuestDraw.withAlpha(QuestDraw.PAPER, 0.25f));
            if (stack.isEmpty()) {
                QuestDraw.textCentered(g, font, "?", x + 8, y + 4, QuestDraw.FAINT, 1f);
            } else {
                g.item(stack, Math.round(x), Math.round(y));
                g.itemDecorations(font, stack, Math.round(x), Math.round(y));
                if (my >= top && my < bottom) {
                    hovers.add(new ItemHover(stack, x, y));
                }
            }
            x += 20;
        }
        if (!rewards.isEmpty()) {
            y += 20;
        }
        if (xp > 0) {
            QuestDraw.text(g, font, QuestClient.tr("xp", xp), DET_X + 3, y, QuestDraw.GOLD, SMALL);
            y += 9;
        }
        if (q.kan() > 0) {
            QuestDraw.text(g, font, QuestClient.tr("kan", q.kan()), DET_X + 3, y, QuestDraw.GOLD, SMALL);
            y += 9;
        }
        if (QuestRewards.insight(q) > 0) { // a boss quest's skill points (BossLine)
            QuestDraw.text(g, font, QuestClient.tr("insight", QuestRewards.insight(q)), DET_X + 3, y, QuestDraw.GOLD, SMALL);
            y += 9;
        }
        if (q.honour()) {
            QuestDraw.text(g, font, QuestClient.tr("honour_reward", Component.translatable(q.key("honour")).getString()), DET_X + 3, y, QuestDraw.GOLD, SMALL);
            y += 9;
        }
        detailContent = y - y0 + 2;
        g.disableScissor();
        scrollbar(g, DET_X + DET_W - 2, top, h, detailContent, detailScroll);

        drawButtons(g, data, q, s);
    }

    private String needsText(QuestBook.Quest q) {
        List<String> names = new ArrayList<>();
        for (String r : q.requires()) {
            names.add(Component.translatable(QuestBook.get(r).key("title")).getString());
        }
        return QuestClient.tr("needs", String.join(", ", names));
    }

    private float paragraph(GuiGraphicsExtractor g, String s, float x, float y, float width, int color) {
        for (String para : s.split("\n")) {
            for (FormattedCharSequence line : QuestDraw.wrap(font, para, width, SMALL)) {
                QuestDraw.text(g, font, line, x, y, color, SMALL);
                y += 8;
            }
            y += 2;
        }
        return y;
    }

    private float claimX() {
        return DET_X;
    }

    private float claimW() {
        return DET_W - 64;
    }

    private float pinX() {
        return DET_X + DET_W - 60;
    }

    private float buttonY() {
        return BOTTOM - BTN_H;
    }

    private void drawButtons(GuiGraphicsExtractor g, QuestData data, QuestBook.Quest q, QuestState s) {
        float y = buttonY();
        boolean canClaim = s == QuestState.COMPLETE;
        String claimLabel = s == QuestState.CLAIMED ? QuestClient.tr("claimed") : QuestClient.tr("claim");
        button(g, claimLabel, claimX(), y, claimW(), canClaim, canClaim ? QuestDraw.GOLD : QuestDraw.FAINT, canClaim && QuestDraw.pulse(1.5f) > 0.5f);
        boolean canPin = s == QuestState.ACTIVE || s == QuestState.COMPLETE;
        boolean pinned = q.id().equals(data.pinned());
        button(g, QuestClient.tr(pinned ? "unpin" : "pin"), pinX(), y, 60, canPin, pinned ? QuestDraw.RED : QuestDraw.PAPER_DIM, false);
    }

    private void button(GuiGraphicsExtractor g, String label, float x, float y, float w, boolean enabled, int color, boolean glow) {
        boolean hover = enabled && inside(x, y, w, BTN_H);
        QuestDraw.rect(g, x, y, w, BTN_H, hover ? QuestDraw.INK_HOVER : QuestDraw.INK_DEEP);
        if (glow) {
            QuestDraw.rect(g, x + 1, y + 1, w - 2, BTN_H - 2, QuestDraw.withAlpha(QuestDraw.GOLD, 0.12f));
        }
        QuestDraw.frame(g, x, y, w, BTN_H, enabled ? color : QuestDraw.withAlpha(QuestDraw.PAPER, 0.2f));
        QuestDraw.textCentered(g, font, label, x + w / 2f, y + 4, enabled ? (hover ? QuestDraw.PAPER : color) : QuestDraw.FAINT, SMALL);
    }

    // ------------------------------------------------------------------ input

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        if (event.button() != com.mojang.blaze3d.platform.InputConstants.MOUSE_BUTTON_LEFT) {
            return super.mouseClicked(event, doubleClick);
        }
        layout();
        mx = (float) event.x() / k - ox;
        my = (float) event.y() / k - oy;
        QuestData data = data();
        if (data == null) {
            return false;
        }
        for (int i = 0; i < TABS.length; i++) {
            if (inside(TAB_X + i * (TAB_W + 2), TAB_Y, TAB_W, TAB_H)) {
                if (i == 0 && PackQuests.active()) {
                    click();
                    QuestClient.openPackQuests();
                    return true;
                }
                if (tab != i) {
                    tab = i;
                    click();
                }
                return true;
            }
        }
        HandbookPages pages = pages();
        if (pages != null) {
            boolean[] changed = {false};
            boolean used = pages.click(mx, my, changed);
            if (changed[0]) {
                click();
            }
            return used || super.mouseClicked(event, doubleClick);
        }
        int path = path();
        List<Integer> chapters = QuestBook.chapters(path);
        for (int row = 0; row < chapters.size(); row++) {
            int c = chapters.get(row);
            if (my >= TOP && my < TOP + listHeight() && inside(CH_X, TOP + row * CH_ROW - chapterScroll, CH_W, CH_ROW - 3)) {
                if (chapter != c) {
                    chapter = c;
                    listScroll = 0;
                    detailScroll = 0;
                    List<QuestBook.Quest> quests = QuestBook.chapter(c, path);
                    selected = quests.isEmpty() ? "" : quests.getFirst().id();
                    for (QuestBook.Quest q : quests) {
                        QuestState s = data.state(q);
                        if (s == QuestState.ACTIVE || s == QuestState.COMPLETE) {
                            selected = q.id();
                            break;
                        }
                    }
                    click();
                }
                return true;
            }
        }
        float h = listHeight();
        if (inside(LIST_X, TOP, LIST_W, h)) {
            int i = (int) ((my - TOP + listScroll) / ROW);
            List<QuestBook.Quest> quests = QuestBook.chapter(chapter, path);
            if (i >= 0 && i < quests.size() && !quests.get(i).id().equals(selected)) {
                selected = quests.get(i).id();
                detailScroll = 0;
                click();
            }
            return true;
        }
        QuestBook.Quest q = QuestBook.get(selected);
        if (q != null && q.chapter() == chapter) {
            QuestState s = data.state(q);
            if (inside(claimX(), buttonY(), claimW(), BTN_H) && s == QuestState.COMPLETE) {
                QuestClient.send(new QuestNet.Claim(q.id()));
                click();
                return true;
            }
            if (inside(pinX(), buttonY(), 60, BTN_H) && (s == QuestState.ACTIVE || s == QuestState.COMPLETE)) {
                QuestClient.send(new QuestNet.Pin(q.id().equals(data.pinned()) ? "" : q.id()));
                click();
                return true;
            }
        }
        return super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double dx, double dy) {
        HandbookPages pages = pages();
        if (pages != null && event.button() == com.mojang.blaze3d.platform.InputConstants.MOUSE_BUTTON_LEFT) {
            layout();
            if (pages.drag((float) event.x() / k - ox, (float) event.y() / k - oy, (float) dx / k, (float) dy / k)) {
                return true;
            }
        }
        return super.mouseDragged(event, dx, dy);
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        HandbookPages pages = pages();
        if (pages != null && pages.release()) {
            return true;
        }
        return super.mouseReleased(event);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double scrollX, double scrollY) {
        layout();
        mx = (float) x / k - ox;
        my = (float) y / k - oy;
        float step = (float) -scrollY * 12f;
        HandbookPages pages = pages();
        if (pages != null) {
            return pages.scroll(mx, my, step) || super.mouseScrolled(x, y, scrollX, scrollY);
        }
        if (inside(CH_X, TOP, CH_W, listHeight())) {
            chapterScroll += step;
            return true;
        }
        if (inside(LIST_X, TOP, LIST_W, listHeight())) {
            listScroll += step;
            return true;
        }
        if (inside(DET_X, detailTop(), DET_W, detailBottom() - detailTop())) {
            detailScroll += step;
            return true;
        }
        return super.mouseScrolled(x, y, scrollX, scrollY);
    }

    @Override
    public boolean keyPressed(KeyEvent event) {
        HandbookPages pages = pages();
        if (pages != null && event.shortcutKey() == KEY_BACKSPACE && pages.backspace()) {
            return true;
        }
        if (pages != null && pages.key(event)) {
            return true;
        }
        return super.keyPressed(event);
    }

    @Override
    public boolean charTyped(CharacterEvent event) {
        HandbookPages pages = pages();
        if (pages != null && StringUtil.isAllowedChatCharacter(event.codepoint()) && pages.type(event.codepointAsString())) {
            return true;
        }
        return super.charTyped(event);
    }

    private void click() {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1f));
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
