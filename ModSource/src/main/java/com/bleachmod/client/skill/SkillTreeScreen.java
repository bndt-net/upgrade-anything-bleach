package com.bleachmod.client.skill;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.skill.SkillBranch;
import com.bleachmod.skill.SkillNet;
import com.bleachmod.skill.SkillTree;
import com.bleachmod.skill.SkillTree.Node;
import com.bleachmod.skill.Skills;
import com.bleachmod.skill.Skills.Lock;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import org.joml.Matrix3x2fStack;

/**
 * The skill tree, laid out like Upgrade Arsenal's: a header (title, path and stage, spirit level bar, free points), tabs
 * (the four arts, then one per path), a pannable and zoomable canvas of nodes joined by lines, and a side panel with
 * branch progress, the reset button and the controls. Reads only the synced attachment and SoulData; a click sends a
 * request the server checks ({@link SkillNet}). Opened through {@link SkillScreens#open()} only, which lets in awakened
 * players alone; with no discipline yet the four arts are open and the path tabs stay locked. CLIENT class.
 */
public class SkillTreeScreen extends Screen {
    static final int GX = 56, GY = 54;
    private static final float MIN_ZOOM = 0.45f, MAX_ZOOM = 1.6f;
    private static final int M = 6, HEADER = 34, TAB_H = 14, SIDE = 124;
    private static final int HALF = 11, KEY_HALF = 14, SEAL_HALF = 10;
    private static final long CONFIRM_MS = 3000, FLASH_MS = 700;
    private static final String[] TAB_KEYS = {"skill.bleachmod.tab.arts", "skill.bleachmod.branch.hollow",
            "skill.bleachmod.branch.quincy", "skill.bleachmod.branch.fullbring"};

    // remembered while the game runs
    private static int tab = -1;
    private static final float[] CAM_X = new float[SkillBranch.TABS], CAM_Y = new float[SkillBranch.TABS], ZOOM = new float[SkillBranch.TABS];

    private int cx0, cy0, cx1, cy1;
    private boolean pressed, dragged;
    private double pressX, pressY;
    private long respecArmed;
    private final Map<String, Integer> seen = new HashMap<>();
    private final Map<String, Long> flash = new HashMap<>();

    public SkillTreeScreen() {
        super(Component.translatable("screen.bleachmod.skill_tree"));
    }

    private static LocalPlayer player() {
        return Minecraft.getInstance().player;
    }

    @Override
    protected void init() {
        LocalPlayer p = player();
        if (tab < 0) {
            tab = 0;
        }
        if (p != null) {
            for (Node n : SkillTree.all()) {
                seen.put(n.id(), Skills.rank(p, n.id()));
            }
        }
        layout();
    }

    private void layout() {
        cx0 = M;
        cy0 = HEADER + TAB_H + 4;
        cx1 = Math.max(cx0 + 80, width - SIDE - M * 2);
        cy1 = height - M;
    }

    private float canvasCx() {
        return (cx0 + cx1) / 2f;
    }

    private float canvasCy() {
        return (cy0 + cy1) / 2f;
    }

    /** Frames the whole tab (first visit). */
    private void fit(int t) {
        int minX = Integer.MAX_VALUE, maxX = Integer.MIN_VALUE, maxY = 0;
        for (Node n : SkillTree.onTab(t)) {
            minX = Math.min(minX, n.x());
            maxX = Math.max(maxX, n.x());
            maxY = Math.max(maxY, n.y());
        }
        if (minX == Integer.MAX_VALUE) {
            minX = maxX = 0;
        }
        float w = (maxX - minX) * GX + 70f, h = (maxY + 1) * GY + 80f;
        ZOOM[t] = Mth.clamp(Math.min((cx1 - cx0) / w, (cy1 - cy0) / h), MIN_ZOOM, 1f);
        CAM_X[t] = (minX + maxX) / 2f * GX;
        CAM_Y[t] = (maxY - 1) / 2f * GY + 8f;
    }

    private float zoom() {
        if (ZOOM[tab] <= 0f) {
            fit(tab);
        }
        return ZOOM[tab];
    }

    private float worldX(double mx) {
        return (float) ((mx - canvasCx()) / zoom() + CAM_X[tab]);
    }

    private float worldY(double my) {
        return (float) ((my - canvasCy()) / zoom() + CAM_Y[tab]);
    }

    private boolean inCanvas(double mx, double my) {
        return mx >= cx0 && mx < cx1 && my >= cy0 && my < cy1;
    }

    private static int half(Node n) {
        return n.keystone() ? KEY_HALF : HALF;
    }

    private Node nodeAt(double mx, double my) {
        if (!inCanvas(mx, my)) {
            return null;
        }
        float wx = worldX(mx), wy = worldY(my);
        for (Node n : SkillTree.onTab(tab)) {
            int h = half(n) + 2;
            if (Math.abs(wx - n.x() * GX) <= h && Math.abs(wy - n.y() * GY) <= h) {
                return n;
            }
        }
        return null;
    }

    // ------------------------------------------------------------------ node state

    private enum State { MAXED, OWNED, OPEN, POOR, LEVEL, REQUIRES, RIVAL, WRONG }

    private static State state(LocalPlayer p, Node n) {
        int r = Skills.rank(p, n.id());
        Lock lock = Skills.lock(p, n);
        if (r >= n.maxRank()) {
            return State.MAXED;
        }
        if (lock == Lock.WRONG_PATH || lock == Lock.NOT_AWAKENED) {
            return State.WRONG;
        }
        if (r > 0) {
            return State.OWNED;
        }
        return switch (lock) {
            case NONE -> State.OPEN;
            case POINTS -> State.POOR;
            case LEVEL -> State.LEVEL;
            case REQUIRES -> State.REQUIRES;
            case RIVAL -> State.RIVAL;
            default -> State.WRONG;
        };
    }

    // ------------------------------------------------------------------ drawing

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        layout();
        LocalPlayer p = player();
        if (p == null) {
            return;
        }
        g.fill(0, 0, width, height, SkillDraw.BG);
        long now = System.currentTimeMillis();
        for (Node n : SkillTree.all()) {
            int r = Skills.rank(p, n.id());
            Integer before = seen.put(n.id(), r);
            if (before != null && r > before) {
                flash.put(n.id(), now);
            }
        }
        drawHeader(g, p);
        drawTabs(g, p, mouseX, mouseY);
        SkillDraw.panel(g, cx0, cy0, cx1 - cx0, cy1 - cy0, SkillDraw.PANEL, SkillDraw.BORDER);
        g.enableScissor(cx0 + 1, cy0 + 1, cx1 - 1, cy1 - 1);
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(canvasCx(), canvasCy());
        pose.scale(zoom(), zoom());
        pose.translate(-CAM_X[tab], -CAM_Y[tab]);
        Node hover = nodeAt(mouseX, mouseY);
        drawCanvas(g, p, hover, now);
        pose.popMatrix();
        g.disableScissor();
        drawSide(g, p, mouseX, mouseY);
        if (hover != null) {
            g.setTooltipForNextFrame(font, tooltip(p, hover), mouseX, mouseY);
        }
    }

    private void drawHeader(GuiGraphicsExtractor g, LocalPlayer p) {
        SoulData soul = Progression.get(p);
        SkillDraw.panel(g, M, 4, width - M * 2, HEADER - 6, SkillDraw.PANEL, SkillDraw.BORDER);
        SkillDraw.text(g, font, Component.translatable("skill.bleachmod.screen.title").getString().toUpperCase(Locale.ROOT),
                M + 8, 9, 1.25f, SkillDraw.GOLD, true, -1);
        // Awakened with no discipline yet: say so, and how the path tabs open, instead of a path and a stage.
        Component sub = soul.isUndecided() ? Component.translatable("skill.bleachmod.screen.undecided")
                : soul.isAwakened()
                ? Component.translatable(Progression.pathKey(Progression.effectivePath(soul))).append(" · ")
                        .append(Component.translatable(Stage.key(soul.stage())))
                : Component.translatable("skill.bleachmod.state.not_awakened");
        SkillDraw.text(g, font, sub.getString(), M + 8, 22, 0.75f, SkillDraw.DIM, false, -1);

        // spirit level bar
        int bw = Math.min(140, Math.max(60, width / 4));
        int bx = width / 2 - bw / 2, by = 18;
        float frac = soul.level() >= Progression.MAX_LEVEL ? 1f
                : Mth.clamp(soul.xp() / (float) Math.max(1, Progression.xpToNext(soul.level())), 0f, 1f);
        SkillDraw.text(g, font, Component.translatable("skill.bleachmod.screen.level", soul.level()).getString(),
                width / 2f, 8, 0.75f, SkillDraw.TEXT, false, 0);
        g.fill(bx, by, bx + bw, by + 4, 0xFF0A0B12);
        g.fill(bx, by, bx + Math.round(bw * frac), by + 4, 0xFF6FB8FF);
        g.outline(bx - 1, by - 1, bw + 2, 6, SkillDraw.BORDER);

        // free points
        int free = Skills.pointsFree(p);
        String num = Integer.toString(free);
        int rx = width - M - 8;
        if (free > 0) {
            int w = font.width(num) * 2;
            SkillDraw.glow(g, rx - w / 2, 18, Math.max(6, w / 2), 0xE4B64C, 0.4f + 0.5f * SkillDraw.pulse(1.6f));
        }
        SkillDraw.text(g, font, num, rx, 11, 2f, free > 0 ? SkillDraw.GOLD : free < 0 ? SkillDraw.RED : SkillDraw.DIM, true, 1);
        String label = Component.translatable("skill.bleachmod.screen.points").getString().toUpperCase(Locale.ROOT);
        float lx = rx - font.width(num) * 2 - 6;
        SkillDraw.text(g, font, label, lx, 10, 0.75f, SkillDraw.DIM, false, 1);
        SkillDraw.text(g, font, Skills.pointsSpent(p) + " / " + Skills.pointsEarned(p), lx, 20, 0.75f, SkillDraw.TEXT, false, 1);
    }

    private int tabWidth() {
        return Math.min(110, (cx1 - cx0) / SkillBranch.TABS);
    }

    private void drawTabs(GuiGraphicsExtractor g, LocalPlayer p, int mx, int my) {
        int tw = tabWidth();
        int path = Progression.effectivePath(Progression.get(p));
        for (int t = 0; t < SkillBranch.TABS; t++) {
            int x = cx0 + t * tw, y = HEADER + 2;
            boolean sel = t == tab;
            SkillBranch b = t == 0 ? null : SkillBranch.pathBranch(t);
            boolean open = b == null || b.openTo(path) || p.isCreative();
            boolean hot = mx >= x && mx < x + tw - 2 && my >= y && my < y + TAB_H;
            int rgb = b == null ? 0xF2CC5A : b.color;
            g.fill(x, y, x + tw - 2, y + TAB_H, sel ? SkillDraw.PANEL_HI : hot ? 0xEE1A1C2A : SkillDraw.PANEL);
            g.fill(x, y + TAB_H - 2, x + tw - 2, y + TAB_H, sel ? SkillDraw.argb(1f, rgb) : SkillDraw.argb(0.35f, rgb));
            String name = Component.translatable(TAB_KEYS[t]).getString().toUpperCase(Locale.ROOT);
            int[] count = ranks(p, t);
            String s = name + " " + count[0] + "/" + count[1];
            int color = !open ? SkillDraw.LOCKED : sel ? SkillDraw.TEXT : SkillDraw.DIM;
            float scale = Math.min(0.75f, (tw - 8) / (float) Math.max(1, font.width(s)));
            SkillDraw.text(g, font, s, x + (tw - 2) / 2f, y + 4, scale, color, false, 0);
        }
    }

    /** Ranks owned and ranks available on a tab. */
    private static int[] ranks(LocalPlayer p, int t) {
        int have = 0, all = 0;
        for (Node n : SkillTree.onTab(t)) {
            have += Skills.rank(p, n.id());
            all += n.maxRank();
        }
        return new int[] {have, all};
    }

    private void drawCanvas(GuiGraphicsExtractor g, LocalPlayer p, Node hover, long now) {
        List<Node> nodes = SkillTree.onTab(tab);
        float pulse = SkillDraw.pulse(1.4f);
        // seals and their lines to the roots
        for (SkillBranch b : SkillBranch.values()) {
            if (b.tab != tab || b == SkillBranch.CROSS) {
                continue;
            }
            int sx = b.sealX * GX, sy = -GY;
            for (Node n : nodes) {
                if (n.branch() == b && n.requires().isEmpty()) {
                    edge(g, sx, sy, SEAL_HALF, n.x() * GX, n.y() * GY, half(n), SkillDraw.argb(0.55f, SkillDraw.darken(b.color, 0.35f)));
                }
            }
        }
        // requirement lines
        for (Node n : nodes) {
            for (String req : n.requires()) {
                Node from = SkillTree.get(req);
                if (from == null || from.tab() != tab) {
                    continue;
                }
                int color;
                boolean haveFrom = Skills.rank(p, from.id()) > 0;
                State st = state(p, n);
                if (haveFrom && Skills.rank(p, n.id()) > 0) {
                    color = SkillDraw.argb(1f, n.branch().color);
                } else if (haveFrom && st == State.OPEN) {
                    color = SkillDraw.argb(0.4f + 0.5f * pulse, n.branch().color);
                } else {
                    color = SkillDraw.DARK_LINE;
                }
                edge(g, from.x() * GX, from.y() * GY, half(from), n.x() * GX, n.y() * GY, half(n), color);
            }
        }
        // alteration groups: dotted violet line between the members
        for (Node n : nodes) {
            for (Node o : SkillTree.alternatives(n)) {
                if (o.tab() == tab && n.id().compareTo(o.id()) < 0) {
                    float dx = o.x() * GX - n.x() * GX, dy = o.y() * GY - n.y() * GY;
                    float len = (float) Math.sqrt(dx * dx + dy * dy);
                    float ux = dx / len, uy = dy / len;
                    SkillDraw.dotted(g, n.x() * GX + ux * (half(n) + 3), n.y() * GY + uy * (half(n) + 3),
                            o.x() * GX - ux * (half(o) + 3), o.y() * GY - uy * (half(o) + 3), SkillDraw.argb(0.8f, SkillDraw.VIOLET));
                }
            }
        }
        // seals
        for (SkillBranch b : SkillBranch.values()) {
            if (b.tab != tab || b == SkillBranch.CROSS) {
                continue;
            }
            int sx = b.sealX * GX, sy = -GY;
            g.fill(sx - SEAL_HALF, sy - SEAL_HALF, sx + SEAL_HALF, sy + SEAL_HALF, 0xFF10121C);
            g.outline(sx - SEAL_HALF, sy - SEAL_HALF, SEAL_HALF * 2, SEAL_HALF * 2, SkillDraw.argb(1f, b.color));
            SkillDraw.icon(g, SkillDraw.tex("seal_" + b.id), sx - 8, sy - 8, 16, 0xFFFFFFFF);
            String name = Component.translatable(b.nameKey()).getString().toUpperCase(Locale.ROOT);
            SkillDraw.text(g, font, name, sx, sy - SEAL_HALF - 10, 0.75f, SkillDraw.argb(1f, b.color), true, 0);
        }
        // nodes
        for (Node n : nodes) {
            drawNode(g, p, n, n == hover, pulse, now);
        }
    }

    /** A line between two node rims (square nodes: the line stops at the square's edge). */
    private static void edge(GuiGraphicsExtractor g, float x0, float y0, int h0, float x1, float y1, int h1, int color) {
        float dx = x1 - x0, dy = y1 - y0;
        float len = (float) Math.sqrt(dx * dx + dy * dy);
        if (len < 1f) {
            return;
        }
        float ux = dx / len, uy = dy / len;
        float rim = 1f / Math.max(Math.abs(ux), Math.abs(uy));
        float a = (h0 + 2) * rim, b = (h1 + 2) * rim;
        if (a + b >= len) {
            return;
        }
        SkillDraw.line(g, x0 + ux * a, y0 + uy * a, x1 - ux * b, y1 - uy * b, 2f, color);
    }

    private void drawNode(GuiGraphicsExtractor g, LocalPlayer p, Node n, boolean hot, float pulse, long now) {
        int cx = n.x() * GX, cy = n.y() * GY, h = half(n);
        int rgb = n.branch().color;
        int r = Skills.rank(p, n.id());
        State st = state(p, n);
        boolean lit = st == State.MAXED || st == State.OWNED || st == State.OPEN;
        if (st == State.OPEN || st == State.OWNED && Skills.lock(p, n) == Lock.NONE) {
            SkillDraw.glow(g, cx, cy, h, rgb, 0.35f + 0.55f * pulse);
        } else if (st == State.MAXED) {
            SkillDraw.glow(g, cx, cy, h, 0xE4B64C, 0.35f);
        }
        if (hot) {
            SkillDraw.glow(g, cx, cy, h, 0xFFFFFF, 0.3f);
        }
        int fill = r > 0 ? SkillDraw.argb(1f, SkillDraw.darken(rgb, 0.7f)) : 0xFF10121C;
        int border = switch (st) {
            case MAXED -> SkillDraw.GOLD;
            case OWNED -> SkillDraw.argb(1f, rgb);
            case OPEN -> SkillDraw.argb(0.6f + 0.4f * pulse, rgb);
            case POOR -> SkillDraw.argb(0.5f, rgb);
            default -> SkillDraw.LOCKED;
        };
        g.fill(cx - h, cy - h, cx + h, cy + h, fill);
        g.outline(cx - h, cy - h, h * 2, h * 2, border);
        if (n.keystone()) {
            g.outline(cx - h + 2, cy - h + 2, h * 2 - 4, h * 2 - 4, SkillDraw.argb(0.6f, st == State.MAXED ? 0xE4B64C : rgb));
        }
        int size = n.keystone() ? 20 : 16;
        int tint = lit || st == State.POOR ? 0xFFFFFFFF : 0xFF5A5A66;
        SkillDraw.icon(g, SkillDraw.tex(n.id()), cx - size / 2, cy - size / 2, size, tint);

        // alteration marker: a violet diamond on the top-right corner
        if (!n.group().isEmpty()) {
            Matrix3x2fStack pose = g.pose();
            pose.pushMatrix();
            pose.translate(cx + h, cy - h);
            pose.rotate((float) (Math.PI / 4));
            g.fill(-3, -3, 3, 3, SkillDraw.VIOLET);
            g.outline(-3, -3, 6, 6, 0xFF2A1640);
            pose.popMatrix();
        }
        switch (st) {
            case REQUIRES -> SkillDraw.padlock(g, cx + h - 4, cy + h - 6, SkillDraw.DIM);
            case RIVAL, WRONG -> SkillDraw.cross(g, cx, cy, h - 4, SkillDraw.argb(0.85f, 0xE0504A));
            case LEVEL -> {
                String lv = "Lv " + n.minLevel();
                int w = Math.round(font.width(lv) * 0.6f) + 4;
                g.fill(cx - h - 2, cy - h - 5, cx - h - 2 + w, cy - h + 2, 0xFF2A1A12);
                SkillDraw.text(g, font, lv, cx - h, cy - h - 4, 0.6f, SkillDraw.GOLD, false, -1);
            }
            default -> {
            }
        }
        // rank badge on the bottom-right corner, cost pips down the left side (kept off the lines, which run through
        // the top and bottom of the node)
        if (n.maxRank() > 1 || r > 0) {
            String rank = r + "/" + n.maxRank();
            int w = Math.round(font.width(rank) * 0.6f) + 3;
            g.fill(cx + h - w + 3, cy + h - 3, cx + h + 3, cy + h + 4, 0xE0000000);
            SkillDraw.text(g, font, rank, cx + h + 2, cy + h - 2, 0.6f,
                    st == State.MAXED ? SkillDraw.GOLD : r > 0 ? SkillDraw.TEXT : SkillDraw.DIM, false, 1);
        }
        if (st != State.MAXED) {
            int px = cx - h - 4;
            for (int i = 0; i < n.cost(); i++) {
                int py = cy - h + 1 + i * 4;
                g.fill(px, py, px + 2, py + 3, SkillDraw.argb(lit || st == State.POOR ? 0.9f : 0.4f, 0xE4B64C));
            }
        }
        // a ring that grows when a rank was just bought
        Long t = flash.get(n.id());
        if (t != null) {
            float f = (now - t) / (float) FLASH_MS;
            if (f >= 1f) {
                flash.remove(n.id());
            } else {
                int rr = h + Math.round(f * 14f);
                g.outline(cx - rr, cy - rr, rr * 2, rr * 2, SkillDraw.argb(1f - f, rgb));
            }
        }
    }

    private void drawSide(GuiGraphicsExtractor g, LocalPlayer p, int mx, int my) {
        int x = width - SIDE - M, y = HEADER + 2, w = SIDE, h = height - y - M;
        SkillDraw.panel(g, x, y, w, h, SkillDraw.PANEL, SkillDraw.BORDER);
        int ty = y + 6;
        SkillDraw.text(g, font, Component.translatable("skill.bleachmod.screen.progress").getString().toUpperCase(Locale.ROOT),
                x + 6, ty, 0.75f, SkillDraw.GOLD, false, -1);
        ty += 11;
        int path = Progression.effectivePath(Progression.get(p));
        for (SkillBranch b : SkillBranch.values()) {
            if (b.tab != 0 && !b.openTo(path) && !p.isCreative()) {
                continue;
            }
            int have = 0, all = 0;
            for (Node n : SkillTree.all()) {
                if (n.branch() == b) {
                    have += Skills.rank(p, n.id());
                    all += n.maxRank();
                }
            }
            SkillDraw.text(g, font, Component.translatable(b.nameKey()).getString(), x + 6, ty, 0.7f, SkillDraw.argb(1f, b.color), false, -1);
            SkillDraw.text(g, font, have + "/" + all, x + w - 6, ty, 0.7f, SkillDraw.TEXT, false, 1);
            int bw = w - 12;
            g.fill(x + 6, ty + 7, x + 6 + bw, ty + 9, 0xFF0A0B12);
            g.fill(x + 6, ty + 7, x + 6 + Math.round(bw * have / (float) Math.max(1, all)), ty + 9, SkillDraw.argb(1f, b.color));
            ty += 13;
        }

        // reset button
        int by = y + h - 64;
        long now = System.currentTimeMillis();
        boolean armed = now < respecArmed;
        boolean hot = mx >= x + 6 && mx < x + w - 6 && my >= by && my < by + 16;
        boolean any = !Skills.get(p).isEmpty();
        g.fill(x + 6, by, x + w - 6, by + 16, armed ? 0xFF3A1416 : hot && any ? 0xFF262A40 : 0xFF1A1C2A);
        g.outline(x + 6, by, w - 12, 16, armed ? SkillDraw.RED : any ? SkillDraw.VIOLET : SkillDraw.LOCKED);
        String label = armed ? Component.translatable("skill.bleachmod.screen.respec_confirm").getString()
                : Component.translatable("skill.bleachmod.screen.respec").getString();
        SkillDraw.text(g, font, label, x + w / 2f, by + 4, Math.min(0.8f, (w - 16) / (float) Math.max(1, font.width(label))),
                armed ? SkillDraw.RED : any ? SkillDraw.TEXT : SkillDraw.LOCKED, false, 0);
        String cost = p.isCreative() ? Component.translatable("skill.bleachmod.screen.respec_free").getString()
                : Component.translatable("skill.bleachmod.screen.respec_cost", SkillTree.RESPEC_LEVELS).getString();
        SkillDraw.text(g, font, cost, x + w / 2f, by + 18, 0.6f, SkillDraw.DIM, false, 0);

        // controls
        int hy = y + h - 34;
        for (FormattedCharSequence line : font.split(Component.translatable("skill.bleachmod.screen.hint"), Math.round((w - 12) / 0.6f))) {
            Matrix3x2fStack pose = g.pose();
            pose.pushMatrix();
            pose.translate(x + 6, hy);
            pose.scale(0.6f, 0.6f);
            g.text(font, line, 0, 0, SkillDraw.DIM, false);
            pose.popMatrix();
            hy += 6;
        }
        Component close = SkillClient.OPEN.isUnbound() ? Component.translatable("skill.bleachmod.screen.close_esc")
                : Component.translatable("skill.bleachmod.screen.close", SkillClient.OPEN.getTranslatedKeyMessage());
        SkillDraw.text(g, font, close.getString(), x + 6, y + h - 9, 0.6f, SkillDraw.DIM, false, -1);
    }

    private boolean onRespec(int mx, int my) {
        int x = width - SIDE - M, y = HEADER + 2, w = SIDE, h = height - y - M;
        int by = y + h - 64;
        return mx >= x + 6 && mx < x + w - 6 && my >= by && my < by + 16;
    }

    // ------------------------------------------------------------------ tooltip

    private List<FormattedCharSequence> tooltip(LocalPlayer p, Node n) {
        List<Component> lines = new ArrayList<>();
        int r = Skills.rank(p, n.id());
        lines.add(Component.translatable(n.key()).withStyle(s -> s.withColor(n.branch().color).withBold(true)));
        MutableComponent kind = Component.translatable(n.branch().nameKey());
        if (n.keystone()) {
            kind.append(" · ").append(Component.translatable("skill.bleachmod.screen.keystone"));
        }
        lines.add(kind.withStyle(ChatFormatting.DARK_GRAY));
        lines.add(Component.translatable(n.key() + ".desc", n.descArgs()).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("skill.bleachmod.screen.rank", r, n.maxRank()).withStyle(ChatFormatting.WHITE));
        if (!n.valueAt(1).isEmpty()) {
            if (r > 0) {
                lines.add(Component.translatable("skill.bleachmod.screen.now", n.valueAt(r)).withStyle(ChatFormatting.AQUA));
            }
            if (r < n.maxRank()) {
                lines.add(Component.translatable("skill.bleachmod.screen.next", n.valueAt(r + 1)).withStyle(ChatFormatting.GREEN));
            }
        }
        lines.add(Component.translatable(n.minLevel() > 0 ? "skill.bleachmod.screen.cost_level" : "skill.bleachmod.screen.cost",
                n.cost(), n.minLevel()).withStyle(ChatFormatting.GOLD));
        if (!n.group().isEmpty()) {
            List<Node> alts = SkillTree.alternatives(n);
            Component other = alts.isEmpty() ? Component.literal("?") : Component.translatable(alts.getFirst().key());
            lines.add(Component.translatable("skill.bleachmod.screen.alteration", other).withStyle(ChatFormatting.LIGHT_PURPLE));
        }
        lines.add(Component.literal("----------").withStyle(ChatFormatting.DARK_GRAY));
        Lock lock = Skills.lock(p, n);
        ChatFormatting color = switch (lock) {
            case NONE -> ChatFormatting.GREEN;
            case MAXED -> ChatFormatting.GOLD;
            case POINTS, LEVEL -> ChatFormatting.YELLOW;
            default -> ChatFormatting.RED;
        };
        Component state = lock == Lock.NONE
                ? Component.translatable(r > 0 ? "skill.bleachmod.state.upgrade" : "skill.bleachmod.state.open")
                : Skills.lockMessage(p, n, lock);
        lines.add(state.copy().withStyle(color));
        if (p.isCreative() && lock == Lock.NONE) {
            lines.add(Component.translatable("skill.bleachmod.state.creative").withStyle(ChatFormatting.DARK_PURPLE));
        }
        List<FormattedCharSequence> out = new ArrayList<>();
        for (Component c : lines) {
            out.addAll(font.split(c, 200));
        }
        return out;
    }

    // ------------------------------------------------------------------ input

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        double mx = event.x(), my = event.y();
        if (event.button() != InputConstants.MOUSE_BUTTON_LEFT) {
            return super.mouseClicked(event, doubleClick);
        }
        int tw = tabWidth();
        if (my >= HEADER + 2 && my < HEADER + 2 + TAB_H && mx >= cx0 && mx < cx0 + tw * SkillBranch.TABS) {
            setTab((int) ((mx - cx0) / tw));
            return true;
        }
        if (onRespec((int) mx, (int) my)) {
            LocalPlayer p = player();
            if (p != null && !Skills.get(p).isEmpty()) {
                long now = System.currentTimeMillis();
                if (now < respecArmed) {
                    respecArmed = 0;
                    SkillScreens.send(SkillNet.Respec.INSTANCE);
                } else {
                    respecArmed = now + CONFIRM_MS;
                }
                click(0.8f);
            }
            return true;
        }
        if (inCanvas(mx, my)) {
            pressed = true;
            dragged = false;
            pressX = mx;
            pressY = my;
            return true;
        }
        return super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double dx, double dy) {
        if (pressed) {
            if (!dragged && Math.hypot(event.x() - pressX, event.y() - pressY) > 3) {
                dragged = true;
            }
            if (dragged) {
                CAM_X[tab] -= (float) (dx / zoom());
                CAM_Y[tab] -= (float) (dy / zoom());
            }
            return true;
        }
        return super.mouseDragged(event, dx, dy);
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        if (pressed && event.button() == InputConstants.MOUSE_BUTTON_LEFT) {
            pressed = false;
            if (!dragged) {
                buy(nodeAt(event.x(), event.y()));
            }
            return true;
        }
        return super.mouseReleased(event);
    }

    private void buy(Node n) {
        LocalPlayer p = player();
        if (n == null || p == null) {
            return;
        }
        Lock lock = Skills.lock(p, n);
        if (lock == Lock.NONE) {
            SkillScreens.send(new SkillNet.Buy(n.id()));
            click(1.2f);
        } else {
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.NOTE_BLOCK_BASS, 0.6f));
        }
    }

    private static void click(float pitch) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, pitch));
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double scrollX, double scrollY) {
        if (!inCanvas(mx, my) || scrollY == 0) {
            return super.mouseScrolled(mx, my, scrollX, scrollY);
        }
        float wx = worldX(mx), wy = worldY(my);
        float z = Mth.clamp(zoom() * (scrollY > 0 ? 1.12f : 1f / 1.12f), MIN_ZOOM, MAX_ZOOM);
        ZOOM[tab] = z;
        // keep the world point under the cursor where it is
        CAM_X[tab] = (float) (wx - (mx - canvasCx()) / z);
        CAM_Y[tab] = (float) (wy - (my - canvasCy()) / z);
        return true;
    }

    private void setTab(int t) {
        int next = Mth.clamp(t, 0, SkillBranch.TABS - 1);
        if (next != tab) {
            tab = next;
            click(1f);
        }
    }

    @Override
    public boolean keyPressed(KeyEvent event) {
        if (SkillClient.OPEN.matches(event)) {
            onClose();
            return true;
        }
        int key = event.key();
        float step = 24f / zoom();
        switch (key) {
            case InputConstants.KEY_TAB -> setTab((tab + 1) % SkillBranch.TABS);
            case InputConstants.KEY_1 -> setTab(0);
            case InputConstants.KEY_2 -> setTab(1);
            case InputConstants.KEY_3 -> setTab(2);
            case InputConstants.KEY_4 -> setTab(3);
            case InputConstants.KEY_LEFT -> CAM_X[tab] -= step;
            case InputConstants.KEY_RIGHT -> CAM_X[tab] += step;
            case InputConstants.KEY_UP -> CAM_Y[tab] -= step;
            case InputConstants.KEY_DOWN -> CAM_Y[tab] += step;
            case InputConstants.KEY_HOME -> fit(tab);
            default -> {
                return super.keyPressed(event);
            }
        }
        return true;
    }

    @Override
    public void resize(int width, int height) {
        super.resize(width, height);
        java.util.Arrays.fill(ZOOM, 0f);
    }

    /** The tree belongs to an awakened soul: it closes if the player stops being one (left Reiatsu for another power). */
    @Override
    public void tick() {
        if (!SkillScreens.available()) {
            onClose();
        }
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
