package com.bleachmod.client.skill;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import org.joml.Matrix3x2fStack;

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

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;

import static com.bleachmod.client.skill.SkillDraw.argb;

/**
 * The skill tree, drawn in the same family as the pack's other awaken trees: translucent bracketed panels over the
 * world; a header (emblem, title, power and path; stage, spirit xp bar and level; skill points in a star badge); boxed
 * tabs; a starry sigil canvas with a glowing root, round medallions (hexagons for nodes that grant an ability, stars for
 * alterations and cross-art nodes), rank pips, "Lv N" tags, padlocks and names, lit links and travelling sparks; a side
 * panel with the Reiatsu emblem, path, stage ribbon, reserve, the disciplines and the reset button; and a framed tooltip.
 *
 * <p>Our content stays ours: four tabs (the four arts with cross-art nodes, then one per path), ranked nodes, the
 * branch colours. The grid positions come from {@link SkillTree}; the screen bends them into a lattice spreading from
 * the root (outer arts one row lower, odd rows leaning outward). Reads only the synced attachment and SoulData; a click
 * sends a request the server checks ({@link SkillNet}). Opened through {@link SkillScreens#open()} only. Everything is
 * laid out on a virtual canvas 240 units tall (at least 427 wide), scaled to the window. CLIENT class.
 */
public class SkillTreeScreen extends Screen {
    private static final float VW = 427f, VH = 240f;
    private static final float S = 2f / 3f;
    /** Grid spacing in canvas units at zoom 1. */
    private static final float GX = 56f, GY = 54f;
    /** The fitted first view may zoom out as far as the wheel can, so a whole tab opens in view (owner report 2026-12-05). */
    private static final float MIN_ZOOM = 0.3f, MAX_ZOOM = 1.6f;
    private static final float SIDE = 124f;
    /** Frame kinds: round medallion, hexagon (grants an ability), star (alteration, cross-art, art seal), the root. */
    private static final int SMALL = 0, TECH = 1, KEY = 2, CORE = 3;
    private static final float[] SIZE = {30f, 36f, 44f, 50f};
    private static final net.minecraft.resources.Identifier[] FRAME = {SkillDraw.ui("node_small"), SkillDraw.ui("node_tech"),
            SkillDraw.ui("node_key"), SkillDraw.ui("node_core")};
    private static final net.minecraft.resources.Identifier[] RIM = {SkillDraw.ui("node_small_ring"), SkillDraw.ui("node_tech_ring"),
            SkillDraw.ui("node_key_ring"), SkillDraw.ui("node_core_ring")};
    private static final double CONFIRM_S = 3.0;

    /**
     * Two trees, as in the pack's own skill screen: the common tree, and the branch of the player's own role (the one
     * they rolled or earned). The other roles' branches are not shown, in Creative as in Survival (owner request
     * 2026-12-04). Only a Creative player with no role at all is shown every branch ({@link #everyBranch}).
     */
    private static boolean shown(LocalPlayer p, int t) {
        if (t == 0 || everyBranch(p)) {
            return true;
        }
        SkillBranch b = SkillBranch.pathBranch(t);
        return b != null && b.openTo(Progression.effectivePath(Progression.get(p)));
    }

    /** Creative, and no role of one's own (Human or undecided): nothing to narrow the tree to, so every branch shows. */
    private static boolean everyBranch(LocalPlayer p) {
        if (!p.isCreative()) {
            return false;
        }
        int path = Progression.effectivePath(Progression.get(p));
        for (SkillBranch b : SkillBranch.values()) {
            if (b.path != SoulData.PATH_NONE && b.path == path) {
                return false;
            }
        }
        return true;
    }

    /**
     * Whether a branch's seal, nodes and discipline row show at all: the Visored branch waits for the Visored stage
     * (owner report 2026-12-05: a plain Soul Reaper has no Hollow power to train). Creative shows everything.
     */
    private static boolean visible(LocalPlayer p, SkillBranch b) {
        return b.shownAt(Progression.get(p).stage(), p.isCreative());
    }

    /** "COMMON TREE 3/26", "QUINCY BRANCH 0/17". */
    private static String tabLabel(LocalPlayer p, int t) {
        SkillBranch b = t == 0 ? null : SkillBranch.pathBranch(t);
        String name = b == null ? tr("skill.bleachmod.tab.common") : tr("skill.bleachmod.tab.branch", tr(Progression.pathKey(b.path)));
        int[] c = ranks(p, t);
        return name.toUpperCase(Locale.ROOT) + "  " + c[0] + "/" + c[1];
    }

    /** The next tree after {@code from} that this player is shown. */
    private static int nextShown(LocalPlayer p, int from) {
        for (int i = 1; i <= SkillBranch.TABS; i++) {
            int t = (from + i) % SkillBranch.TABS;
            if (shown(p, t)) {
                return t;
            }
        }
        return 0;
    }

    /** The n-th tree (from 0) this player is shown, or -1. */
    private static int nthShown(LocalPlayer p, int n) {
        for (int t = 0; t < SkillBranch.TABS; t++) {
            if (shown(p, t) && n-- == 0) {
                return t;
            }
        }
        return -1;
    }

    /** Screenshot harness ({@link SkillShots}): a node id to treat as hovered ("" = the real mouse). */
    static String shotHover = "";

    // remembered while the game runs
    private static int tab;
    private static final float[] PAN_X = new float[SkillBranch.TABS], PAN_Y = new float[SkillBranch.TABS], ZOOM = new float[SkillBranch.TABS];
    private static final boolean[] FITTED = new boolean[SkillBranch.TABS];

    /** One thing on the canvas: a node, an art's seal, or the root. x, y in canvas units. */
    private record G(String id, Node node, SkillBranch seal, float x, float y, int kind) {
        boolean fixed() {
            return node == null;
        }
    }

    private enum State { MAXED, OWNED, OPEN, POOR, LEVEL, REQUIRES, RIVAL, WRONG }

    private final List<G> graph = new ArrayList<>();
    private final List<G[]> links = new ArrayList<>();
    private int builtFor = -1, builtVis = -1;
    private float minX, maxX, minY, maxY;

    private float k = 1f, vw = VW, vh = VH, mx, my;
    private final double openedAt = SkillDraw.now();
    private float cLeft, cTop, cW, cH, cx, cy, ox, oy;
    private String hoverId = "", lastHover = "";
    private int hoverTab = -1;
    private final float[][] tabRects = new float[SkillBranch.TABS][4];
    private float rbX, rbY, rbW, rbH;
    private boolean hoverRespec;
    private double respecArmed = -100;

    private boolean dragging, dragMoved;
    private float dragDist;
    private String pressedId = "";
    private String deniedId = "", pendingId = "";
    private double deniedAt = -10, pendingAt = -10;
    private final Map<String, Integer> seen = new HashMap<>();
    private final Map<String, Double> learnedAt = new HashMap<>();

    public SkillTreeScreen() {
        super(Component.translatable("screen.bleachmod.skill_tree"));
    }

    private static LocalPlayer player() {
        return Minecraft.getInstance().player;
    }

    private static String tr(String key, Object... args) {
        return Component.translatable(key, args).getString();
    }

    @Override
    protected void init() {
        LocalPlayer p = player();
        if (p != null) {
            for (Node n : SkillTree.all()) {
                seen.put(n.id(), Skills.rank(p, n.id()));
            }
        }
    }

    @Override
    public void added() {
        super.added();
        sound(SoundEvents.AMETHYST_BLOCK_CHIME, 0.8f, 0.7f);
    }

    // ------------------------------------------------------------------ the graph of a tab

    /** Rows an art is pushed down on the first tab, so the four arts fan out from the root. */
    private static float arc(SkillBranch b) {
        return b == SkillBranch.HOHO || b == SkillBranch.KIDO ? 1f : 0f;
    }

    /**
     * Where an art's centre column sits on the first tab, in cells: the four arts pulled closer than the table's
     * columns (-6, -2, 2, 6) so the root and all four seals fit the first view.
     */
    private static float artCentre(SkillBranch b) {
        return switch (b) {
            case HOHO -> -4.5f;
            case ZANJUTSU -> -1.6f;
            case HAKUDA -> 1.6f;
            case KIDO -> 4.5f;
            default -> 0f;
        };
    }

    /** True while a path tab shows several of its branches side by side; with one shown, that one is centred. */
    private static boolean twoShown;

    /** A node's column on its tab's canvas, in cells. */
    private static float column(Node n) {
        if (n.tab() != 0) {
            if (SkillBranch.branchesOn(n.tab()) > 1) {
                // the Soul Reaper's sections, each three columns under its own seal: no lean, so they sit close
                return twoShown ? n.x() : n.x() - n.branch().sealX;
            }
            return n.x() + lean(n.x(), n.y());
        }
        return artCentre(n.branch()) + n.x() - n.branch().sealX + lean(n.x(), n.y());
    }

    /** Odd rows lean half a cell outward: the diamond lattice. */
    private static float lean(int x, int y) {
        if ((y & 1) == 0 || x == 0) {
            return 0f;
        }
        return x < 0 ? -0.5f : 0.5f;
    }

    private static int kindOf(Node n) {
        if (!n.group().isEmpty()) {
            return KEY;
        }
        return n.keystone() ? TECH : SMALL;
    }

    private void build(LocalPlayer p) {
        int vis = 0;
        for (SkillBranch b : SkillBranch.values()) {
            vis = vis * 2 + (visible(p, b) ? 1 : 0);
        }
        if (builtFor == tab && builtVis == vis) {
            return;
        }
        if (builtVis != vis && builtVis != -1) {
            java.util.Arrays.fill(FITTED, false); // a branch appeared (the Visored stage was reached): frame it again
        }
        builtFor = tab;
        builtVis = vis;
        graph.clear();
        links.clear();
        Map<SkillBranch, G> seals = new HashMap<>();
        G root;
        if (tab == 0) {
            root = new G("root", null, null, 0f, -2.8f * GY, CORE);
            graph.add(root);
            for (SkillBranch b : SkillBranch.values()) {
                if (b.tab == 0) {
                    G s = new G("seal_" + b.id, null, b, artCentre(b) * GX, (-1f + arc(b)) * GY, KEY);
                    seals.put(b, s);
                    graph.add(s);
                    links.add(new G[] {root, s});
                }
            }
        } else {
            List<SkillBranch> shownHere = new ArrayList<>();
            for (SkillBranch b : SkillBranch.values()) {
                if (b.tab == tab && visible(p, b)) {
                    shownHere.add(b);
                }
            }
            twoShown = shownHere.size() > 1;
            if (twoShown) {
                // several branches (the Soul Reaper's Zanpakuto line and, from the Visored stage, Visored): one seal each
                float mid = 0f; // the root sits over the middle of the seals shown
                for (SkillBranch b : shownHere) {
                    mid += b.sealX;
                }
                root = new G("root", null, null, mid / shownHere.size() * GX, -2.2f * GY, CORE);
                graph.add(root);
                for (SkillBranch b : shownHere) {
                    G s = new G("seal_" + b.id, null, b, b.sealX * GX, -GY, KEY);
                    seals.put(b, s);
                    graph.add(s);
                    links.add(new G[] {root, s});
                }
            } else {
                SkillBranch b = shownHere.isEmpty() ? SkillBranch.pathBranch(tab) : shownHere.getFirst();
                root = new G("root", null, b, 0f, -GY, CORE);
                graph.add(root);
            }
        }
        Map<String, G> byId = new HashMap<>();
        for (Node n : SkillTree.onTab(tab)) {
            if (!visible(p, n.branch())) {
                continue;
            }
            float x = column(n);
            float y = n.y() + (tab == 0 ? arc(n.branch()) : 0f);
            G gn = new G(n.id(), n, null, x * GX, y * GY, kindOf(n));
            graph.add(gn);
            byId.put(n.id(), gn);
        }
        for (G gn : graph) {
            if (gn.fixed()) {
                continue;
            }
            Node n = gn.node();
            if (n.requires().isEmpty()) {
                G from = seals.getOrDefault(n.branch(), root);
                if (from != null) {
                    links.add(new G[] {from, gn});
                }
            }
            for (String req : n.requires()) {
                G from = byId.get(req);
                if (from != null) {
                    links.add(new G[] {from, gn});
                }
            }
        }
        minX = maxX = 0;
        minY = maxY = root.y();
        for (G gn : graph) {
            minX = Math.min(minX, gn.x());
            maxX = Math.max(maxX, gn.x());
            minY = Math.min(minY, gn.y());
            maxY = Math.max(maxY, gn.y());
        }
    }

    private G byId(String id) {
        for (G gn : graph) {
            if (gn.id().equals(id)) {
                return gn;
            }
        }
        return null;
    }

    /** Frames the graph the first time a tab is shown: the whole of it if it fits, else from the top. */
    private void fit(float iw, float ih) {
        if (FITTED[tab]) {
            return;
        }
        FITTED[tab] = true;
        float w = maxX - minX + GX * 1.3f, h = maxY - minY + GY * 2.0f; // room for the lowest row's labels
        float z = Mth.clamp(Math.min(iw / w, (ih - 34f) / h), MIN_ZOOM, 1f); // under the tab buttons, over the hint line
        ZOOM[tab] = z;
        PAN_X[tab] = -(minX + maxX) / 2f * z;
        PAN_Y[tab] = -(minY + maxY) / 2f * z + 4f;
        if (h * z > ih - 34f) {
            // taller than the canvas: the root just under the tabs; scroll or drag for the rest
            float rootFromTop = 4f + 16f + SIZE[CORE] * 0.5f * z + 4f;
            PAN_Y[tab] = rootFromTop - (ih + 8f) / 2f - minY * z;
        }
    }

    private float zoom() {
        return ZOOM[tab] <= 0f ? 1f : ZOOM[tab];
    }

    // ------------------------------------------------------------------ node state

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
            case LEVEL, STAGE -> State.LEVEL;
            case REQUIRES -> State.REQUIRES;
            case RIVAL -> State.RIVAL;
            default -> State.WRONG;
        };
    }

    private static boolean has(LocalPlayer p, G gn) {
        return gn.fixed() || Skills.rank(p, gn.id()) > 0;
    }

    private static int colorOf(G gn) {
        if (gn.node() != null) {
            return gn.node().branch().color;
        }
        return gn.seal() != null ? gn.seal().color : SkillDraw.ACCENT;
    }

    // ------------------------------------------------------------------ drawing

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        LocalPlayer p = player();
        if (p == null) {
            return;
        }
        k = Math.max(0.01f, Math.min(this.width / VW, this.height / VH));
        vw = this.width / k;
        vh = this.height / k;
        mx = mouseX / k;
        my = mouseY / k;
        if (!shown(p, tab)) {
            tab = 0; // a branch remembered from another role (a reroll, or leaving Creative)
        }
        build(p);
        double t = SkillDraw.now();
        trackRanks(p, t);

        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.scale(k, k);
        float in = SkillDraw.easeOutCubic((float) (t - openedAt) / 0.25f);
        SkillDraw.rect(g, 0f, 0f, vw, vh, argb(0.55f * in, 0x04040C));

        cLeft = 8f;
        cTop = 34f;
        cW = vw - 16f - SIDE - 6f;
        cH = vh - cTop - 8f;
        cx = cLeft + cW / 2f;
        cy = cTop + cH / 2f + 2f;
        shotFrame();
        fit(cW - 8f, cH - 8f);
        ox =cx + PAN_X[tab];
        oy = cy + PAN_Y[tab];

        pose.pushMatrix();
        pose.translate(0f, (1f - in) * 8f);
        header(g, p, t);
        canvas(g, p, t);
        side(g, p, vw - 8f - SIDE, cTop, SIDE, cH, t);
        pose.popMatrix();

        G hover = byId(hoverId);
        if (hover != null && !hover.fixed()) {
            tooltip(g, p, hover);
        }
        pose.popMatrix();
    }

    /** Notices bought ranks (from the server's sync) so the node can burst. */
    private void trackRanks(LocalPlayer p, double t) {
        boolean any = false;
        for (Node n : SkillTree.all()) {
            int r = Skills.rank(p, n.id());
            Integer before = seen.put(n.id(), r);
            if (before != null && r > before) {
                learnedAt.put(n.id(), t);
                any = true;
                if (n.id().equals(pendingId)) {
                    pendingId = "";
                }
            }
        }
        if (any) {
            sound(SoundEvents.ENCHANTMENT_TABLE_USE, 1.15f, 0.9f);
        }
    }

    private float learnedSince(String id, double t) {
        Double at = learnedAt.get(id);
        return at == null ? 1000f : (float) (t - at);
    }

    private void header(GuiGraphicsExtractor g, LocalPlayer p, double t) {
        SoulData soul = Progression.get(p);
        SkillDraw.panel(g, SkillDraw.PANEL, 8f, 6f, vw - 16f, 25f);
        // left: emblem, title, power and path
        SkillDraw.glow(g, 23f, 18.5f, 11f, SkillDraw.ACCENT, 0.25f + 0.10f * SkillDraw.pulse(t, 3f));
        SkillDraw.emblem(g, 23f, 18.5f, 20f, 0xFFFFFFFF);
        SkillDraw.text(g, font, tr("skill.bleachmod.screen.title").toUpperCase(Locale.ROOT), 36f, 10.5f, argb(1f, SkillDraw.TEXT), 1f, true);
        String path = soul.isUndecided() ? tr("skill.bleachmod.screen.no_path")
                : soul.isAwakened() ? tr(Progression.pathKey(Progression.effectivePath(soul)))
                : p.isCreative() ? tr("skill.bleachmod.screen.creative_open") : tr("skill.bleachmod.state.not_awakened");
        String sub = tr("skill.bleachmod.screen.power") + "  ·  " + path;
        SkillDraw.text(g, font, SkillDraw.fit(font, sub, 140f, S), 36f, 20.5f, argb(1f, SkillDraw.lerpRgb(SkillDraw.ACCENT, 0xFFFFFF, 0.3f)), S, false);

        // centre: stage, spirit xp and the level bar
        float bw = 128f, bx = Math.max(182f, vw / 2f - bw / 2f + 14f);
        String stage = tr(Progression.stageKey(soul)).toUpperCase(Locale.ROOT);
        boolean maxed = soul.level() >= Progression.MAX_LEVEL;
        int need = Math.max(1, Progression.xpToNext(soul.level()));
        String xp = maxed ? tr("skill.bleachmod.screen.xp_max") : tr("skill.bleachmod.screen.xp", soul.xp(), need);
        // the stage name gets the room the xp text leaves; a long name shrinks (down to the small text size) before it
        // is cut, and keeps its baseline so it still lines up with the xp text
        float stageRoom = bw - font.width(xp) * S - 5f;
        float ss = Mth.clamp(stageRoom / Math.max(1, font.width(stage)), S, 1f);
        SkillDraw.text(g, font, SkillDraw.fit(font, stage, stageRoom, ss), bx, 18.5f - 8f * ss, argb(1f, SkillDraw.GOLD), ss, true);
        SkillDraw.textR(g, font, xp, bx + bw, 12.5f, argb(1f, SkillDraw.TEXT_DIM), S, false);
        float frac = maxed ? 1f : Mth.clamp(soul.xp() / (float) need, 0f, 1f);
        SkillDraw.rect(g, bx - 1f, 21f, bw + 2f, 5f, 0xE0060610);
        SkillDraw.rect(g, bx, 22f, bw, 3f, 0xFF20243A);
        SkillDraw.rect(g, bx, 22f, bw * frac, 3f, argb(1f, 0xB07A20));
        SkillDraw.rect(g, bx, 22f, bw * frac, 1f, argb(1f, SkillDraw.GOLD));
        SkillDraw.glow(g, bx + bw * frac, 23.5f, 5f, 0xFFF0B0, 0.8f);
        SkillDraw.rect(g, bx + bw * frac - 0.5f, 21f, 1.5f, 5f, 0xFFFFF4D0);
        // right: points spent and the free points in a star badge
        float px = vw - 30f;
        int free = Skills.pointsFree(p);
        String spent = tr("skill.bleachmod.screen.spent", Skills.pointsSpent(p), Skills.pointsEarned(p));
        // the spent tag has its own slot left of the SKILL / POINTS labels, and is left out when the level text would
        // reach it (narrow windows), so it never sits on the xp text or the bar
        float labelsLeft = px - 15f - Math.max(font.width(tr("skill.bleachmod.screen.points_top")),
                font.width(tr("skill.bleachmod.screen.points_bottom"))) * S;

        // the level text sits right of the bar and stops short of the SKILL / POINTS labels: at the cap the " MAX" goes
        // first (the full bar and the xp text already say it), then the text is cut
        float lvRoom = labelsLeft - 4f - (bx + bw + 6f);
        String lv = "LV " + soul.level() + "/" + Progression.MAX_LEVEL + (maxed ? " MAX" : "");
        if (font.width(lv) * S > lvRoom) {
            lv = "LV " + soul.level() + "/" + Progression.MAX_LEVEL;
        }
        lv = SkillDraw.fit(font, lv, Math.max(4f, lvRoom), S);
        SkillDraw.text(g, font, lv, bx + bw + 6f, 21.2f, argb(1f, SkillDraw.GOLD), S, false);
        float lvEnd = Math.max(bx + bw, bx + bw + 6f + font.width(lv) * S);
        float tw = font.width(spent) * S + 8f;
        float tx = labelsLeft - 6f - tw;
        if (tx > lvEnd + 6f) {
            SkillDraw.nine(g, SkillDraw.PANEL_TIP, tx, 13f, tw, 11f, 4f, 0xFFFFFFFF);
            SkillDraw.textC(g, font, spent, tx + tw / 2f, 15.8f, argb(1f, SkillDraw.TEXT_DIM), S, false);
        }
        boolean any = free > 0;
        if (any) {
            SkillDraw.glow(g, px, 18.5f, 17f, SkillDraw.GOLD, 0.30f + 0.16f * SkillDraw.pulse(t, 1.6f));
        }
        SkillDraw.texC(g, FRAME[KEY], px, 18.5f, 23f, 23f, 0xFFFFFFFF);
        if (any) {
            SkillDraw.addC(g, RIM[KEY], px, 18.5f, 30.6f, 30.6f, argb(0.45f + 0.3f * SkillDraw.pulse(t, 1.6f), SkillDraw.GOLD));
        }
        int numCol = any ? 0xFFF2B0 : free < 0 ? SkillDraw.BAD : SkillDraw.TEXT_FAINT;
        SkillDraw.textC(g, font, String.valueOf(free), px + 0.5f, 14.5f, argb(1f, numCol), 1f, true);
        int lc = any ? SkillDraw.GOLD : SkillDraw.TEXT_DIM;
        SkillDraw.textR(g, font, tr("skill.bleachmod.screen.points_top"), px - 15f, 12f, argb(1f, lc), S, false);
        SkillDraw.textR(g, font, tr("skill.bleachmod.screen.points_bottom"), px - 15f, 19f, argb(1f, lc), S, false);
    }

    private boolean inside(float x, float y, float w, float h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    private void canvas(GuiGraphicsExtractor g, LocalPlayer p, double t) {
        SkillDraw.panel(g, SkillDraw.PANEL, cLeft, cTop, cW, cH);
        float ix = cLeft + 4f, iy = cTop + 4f, iw = cW - 8f, ih = cH - 8f;
        // enableScissor runs its rectangle through the current pose (our scale k and the opening slide), so it takes
        // canvas units; rounded inward so nothing of the graph draws outside the panel's inner rectangle
        g.enableScissor(Mth.ceil(ix), Mth.ceil(iy), Mth.floor(ix + iw), Mth.floor(iy + ih));
        float z = zoom();
        int col = tab == 0 ? SkillDraw.ACCENT : SkillBranch.pathBranch(tab).color;

        // backdrop with a little parallax
        float parX = (mx - cx) * -0.02f + PAN_X[tab] * 0.15f, parY = (my - cy) * -0.02f + PAN_Y[tab] * 0.15f;
        float bw = Math.max(iw + 24f, (ih + 24f) * 1.6f), bh = bw / 1.6f;
        SkillDraw.tex(g, SkillDraw.BG, cx - bw / 2f + parX, cy - bh * 0.5f + parY, bw, bh, argb(0.94f, 0xFFFFFF));
        motes(g, ix, iy, iw, ih, t, col);

        // which node is under the mouse
        String hover = "";
        if (!shotHover.isEmpty() && byId(shotHover) != null) {
            hover = shotHover;
        } else if (inside(ix, iy, iw, ih - 16f) && hoverTab < 0 && !(dragging && dragMoved)) {
            float gx = (mx - ox) / z, gy = (my - oy) / z;
            for (G gn : graph) {
                float r = SIZE[gn.kind()] * 0.46f;
                float dx = gx - gn.x(), dy = gy - gn.y();
                if (!gn.fixed() && dx * dx + dy * dy <= r * r) {
                    hover = gn.id();
                }
            }
        }
        hoverId = hover;

        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(ox, oy);
        pose.scale(z, z);
        G root = graph.getFirst();
        SkillDraw.glow(g, root.x(), root.y(), 120f, col, 0.16f + 0.05f * SkillDraw.pulse(t, 5f));
        SkillDraw.rotated(g, SkillDraw.ADD, SkillDraw.RUNES, root.x(), root.y(), 250f, 250f, (float) (t * 0.05), argb(0.22f, col));
        SkillDraw.rotated(g, SkillDraw.ADD, SkillDraw.RUNES, root.x(), root.y(), 150f, 150f, (float) (-t * 0.08), argb(0.16f, 0xFFFFFF));

        // alteration partners first (faint dotted violet), then links, nodes on top, names last
        for (int i = 0; i < graph.size(); i++) {
            G a = graph.get(i);
            if (a.fixed() || a.node().group().isEmpty()) {
                continue;
            }
            for (int j = i + 1; j < graph.size(); j++) {
                G b = graph.get(j);
                if (!b.fixed() && a.node().group().equals(b.node().group())) {
                    alterationLink(g, a, b, t);
                }
            }
        }
        for (G[] l : links) {
            link(g, p, l[0], l[1], t);
        }
        for (G gn : graph) {
            node(g, p, gn, t);
        }
        for (G gn : graph) {
            label(g, p, gn);
        }
        pose.popMatrix();

        SkillBranch pb = SkillBranch.pathBranch(tab);
        int path = Progression.effectivePath(Progression.get(p));
        if (pb != null && !pb.openTo(path) && !everyBranch(p)) {
            String msg = tr("skill.bleachmod.state.wrong_path", Component.translatable(Progression.pathKey(pb.path)));
            float w = font.width(msg) * S + 14f;
            SkillDraw.nine(g, SkillDraw.PANEL_TIP, cx - w / 2f, cTop + cH - 30f, w, 13f, 4f, 0xFFFFFFFF);
            SkillDraw.textC(g, font, msg, cx, cTop + cH - 26.3f, argb(1f, SkillDraw.BAD), S, false);
        }
        // the hint line, last, on a dark strip stepped in two bands so nodes and names do not show through it
        float stripY = iy + ih - 13f;
        SkillDraw.rect(g, ix, stripY - 3f, iw, 3f, argb(0.45f, 0x05060E));
        SkillDraw.rect(g, ix, stripY, iw, ih - (stripY - iy), argb(0.88f, 0x05060E));
        g.disableScissor();

        tabs(g, p, ix + 2f, iy + 2f, t);
        String close = SkillClient.OPEN.isUnbound() ? tr("skill.bleachmod.screen.close_esc")
                : tr("skill.bleachmod.screen.close", SkillClient.OPEN.getTranslatedKeyMessage());
        float closeW = font.width(close) * S;
        String hint = SkillDraw.fit(font, tr("skill.bleachmod.screen.hint_short"), cW - 18f - closeW - 8f, S);
        SkillDraw.text(g, font, hint, cLeft + 9f, cTop + cH - 10f, argb(0.9f, SkillDraw.TEXT_FAINT), S, false);
        SkillDraw.textR(g, font, close, cLeft + cW - 9f, cTop + cH - 10f, argb(0.9f, SkillDraw.TEXT_FAINT), S, false);
        hoverSound(hoverTab >= 0 ? "tab" + hoverTab : hoverRespec ? "respec" : hoverId);
    }

    private void hoverSound(String key) {
        if (!key.equals(lastHover)) {
            lastHover = key;
            if (!key.isEmpty()) {
                sound(SoundEvents.AMETHYST_BLOCK_HIT, 1.7f, 0.22f);
            }
        }
    }

    /** Ranks owned and ranks there are on a tab. */
    private static int[] ranks(LocalPlayer p, int t) {
        int have = 0, all = 0;
        for (Node n : SkillTree.onTab(t)) {
            if (!visible(p, n.branch())) {
                continue;
            }
            have += Skills.rank(p, n.id());
            all += n.maxRank();
        }
        return new int[] {have, all};
    }

    /** The boxed tabs (two for a player with a role, all five for a Creative player without one) in the canvas's top-left corner, shrunk to fit when the window is narrow. */
    private void tabs(GuiGraphicsExtractor g, LocalPlayer p, float x, float y, double t) {
        hoverTab = -1;
        int path = Progression.effectivePath(Progression.get(p));
        String[] labels = new String[SkillBranch.TABS];
        boolean[] opens = new boolean[SkillBranch.TABS];
        // every tab is text * s + padding (12, plus 6 for a padlock); s is the largest that fits the canvas's inner width
        float textW = 0f, pad = 3f * (SkillBranch.TABS - 1);
        for (int i = 0; i < SkillBranch.TABS; i++) {
            tabRects[i] = new float[4];
            if (!shown(p, i)) {
                continue;
            }
            labels[i] = tabLabel(p, i);
            SkillBranch b = i == 0 ? null : SkillBranch.pathBranch(i);
            opens[i] = b == null || b.openTo(path) || everyBranch(p);
            textW += font.width(labels[i]);
            pad += 12f + (opens[i] ? 0f : 6f);
        }
        float avail = (cLeft + cW - 4f) - x - 2f;   // up to the inner edge of the canvas panel, 2 units clear
        float s = Math.min(S, (avail - pad) / Math.max(1f, textW));
        for (int i = 0; i < SkillBranch.TABS; i++) {
            if (labels[i] == null) {
                continue;
            }
            SkillBranch b = i == 0 ? null : SkillBranch.pathBranch(i);
            boolean open = opens[i];
            int rgb = b == null ? SkillDraw.ACCENT : b.color;
            float w = font.width(labels[i]) * s + 12f + (open ? 0f : 6f), h = 12f;
            boolean on = tab == i;
            boolean hot = inside(x, y, w, h);
            if (hot) {
                hoverTab = i;
            }
            tabRects[i] = new float[] {x, y, w, h};
            SkillDraw.nine(g, SkillDraw.PANEL_TIP, x, y, w, h, 4f, argb(on ? 1f : 0.7f, 0xFFFFFF));
            if (on) {
                SkillDraw.rect(g, x + 3f, y + h - 2.5f, w - 6f, 1f, argb(0.9f, rgb));
            } else if (hot) {
                SkillDraw.rectAdd(g, x + 2f, y + 2f, w - 4f, h - 4f, argb(0.14f, rgb));
            }
            int tc = !open ? SkillDraw.TEXT_FAINT : on ? SkillDraw.lerpRgb(rgb, 0xFFFFFF, 0.5f) : hot ? SkillDraw.TEXT : SkillDraw.TEXT_DIM;
            SkillDraw.text(g, font, labels[i], x + 6f, y + (h - 8f * s) / 2f + 0.4f, argb(1f, tc), s, false);
            if (!open) {
                SkillDraw.texC(g, SkillDraw.LOCK, x + w - 7f, y + h / 2f, 6f, 6f, 0xFFFFFFFF);
            }
            x += w + 3f;
        }
    }

    /** Drifting sparks: positions are a pure function of time, so there is no particle state to keep. */
    private void motes(GuiGraphicsExtractor g, float x, float y, float w, float h, double t, int col) {
        for (int i = 0; i < 26; i++) {
            float seed = i * 12.9898f;
            float speed = 3f + (Mth.sin(seed) * 0.5f + 0.5f) * 6f;
            float px = x + ((Mth.sin(seed * 3.1f) * 0.5f + 0.5f) * w + Mth.sin((float) (t * 0.4 + seed)) * 6f);
            float cycle = (float) ((t * speed + (Mth.sin(seed * 7.7f) * 0.5f + 0.5f) * h) % h);
            float py = y + h - cycle;
            float a = Mth.sin(cycle / h * Mth.PI) * (0.25f + 0.35f * (Mth.sin(seed * 5.3f) * 0.5f + 0.5f));
            float sz = (Mth.sin(seed * 9.1f) > 0.3f) ? 7f : 3.5f;
            SkillDraw.addC(g, SkillDraw.SPARK, px, py, sz, sz, argb(a, i % 3 == 0 ? 0xFFFFFF : col));
        }
    }

    /** A dotted violet line between the members of one alteration group: "pick one of these". */
    private void alterationLink(GuiGraphicsExtractor g, G a, G b, double t) {
        float dx = b.x() - a.x(), dy = b.y() - a.y(), len = Mth.sqrt(dx * dx + dy * dy);
        if (len < 1f) {
            return;
        }
        float ux = dx / len, uy = dy / len;
        float from = SIZE[a.kind()] * 0.52f, to = len - SIZE[b.kind()] * 0.52f;
        float shift = (float) ((t * 6.0) % 6.0);
        for (float d = from + shift; d + 2.5f < to; d += 6f) {
            SkillDraw.line(g, SkillDraw.BLEND, a.x() + ux * d, a.y() + uy * d, a.x() + ux * (d + 2.5f), a.y() + uy * (d + 2.5f), 1.6f,
                    argb(0.55f, SkillDraw.VIOLET));
        }
    }

    private void link(GuiGraphicsExtractor g, LocalPlayer p, G a, G b, double t) {
        float x0 = a.x(), y0 = a.y(), x1 = b.x(), y1 = b.y();
        float dx = x1 - x0, dy = y1 - y0, len = Mth.sqrt(dx * dx + dy * dy);
        if (len < 1f) {
            return;
        }
        float ra = SIZE[a.kind()] * 0.40f, rb = SIZE[b.kind()] * 0.40f;
        x0 += dx / len * ra;
        y0 += dy / len * ra;
        x1 -= dx / len * rb;
        y1 -= dy / len * rb;
        int col = colorOf(b);
        State st = b.fixed() ? State.MAXED : state(p, b.node());
        boolean owned = has(p, b);
        boolean reachable = st == State.OPEN || st == State.POOR || st == State.LEVEL;
        if (owned) {
            SkillDraw.line(g, SkillDraw.ADD, x0, y0, x1, y1, 6f, argb(0.30f, col));
            SkillDraw.line(g, SkillDraw.ADD, x0, y0, x1, y1, 2f, argb(0.85f, SkillDraw.lerpRgb(col, 0xFFFFFF, 0.5f)));
            float learned = b.fixed() ? 1000f : learnedSince(b.id(), t);
            if (learned < 0.7f) {
                float q = learned / 0.7f;
                SkillDraw.glow(g, Mth.lerp(q, x0, x1), Mth.lerp(q, y0, y1), 12f, 0xFFFFFF, 1f - q * 0.5f);
            }
        } else if (reachable && has(p, a)) {
            boolean can = st == State.OPEN;
            SkillDraw.line(g, SkillDraw.BLEND, x0, y0, x1, y1, 2.6f, argb(0.8f, SkillDraw.shade(col, can ? 0.55f : 0.30f)));
            if (can) {
                // a bright spark travelling towards the node that can be learned
                float q = (float) ((t * 0.7 + (b.x() + b.y()) * 0.0002) % 1.0);
                float h0 = Math.max(0f, q - 0.28f);
                SkillDraw.comet(g, Mth.lerp(h0, x0, x1), Mth.lerp(h0, y0, y1), Mth.lerp(q, x0, x1), Mth.lerp(q, y0, y1), 3f,
                        argb(0.9f, SkillDraw.lerpRgb(col, 0xFFFFFF, 0.4f)));
            }
        } else {
            SkillDraw.line(g, SkillDraw.BLEND, x0, y0, x1, y1, 2.2f, argb(st == State.RIVAL || st == State.WRONG ? 0.35f : 0.75f, SkillDraw.LOCKED_LINE));
        }
    }

    private void node(GuiGraphicsExtractor g, LocalPlayer p, G gn, double t) {
        float x = gn.x(), y = gn.y();
        int col = colorOf(gn);
        boolean fixed = gn.fixed();
        Node n = gn.node();
        State st = fixed ? State.MAXED : state(p, n);
        int rank = fixed ? 0 : Skills.rank(p, n.id());
        boolean owned = st == State.MAXED || st == State.OWNED;
        boolean can = !fixed && Skills.lock(p, n) == Lock.NONE;
        boolean near = st == State.POOR;
        boolean crossed = st == State.RIVAL || st == State.WRONG;
        boolean hover = gn.id().equals(hoverId) && !fixed;
        float learned = fixed ? 1000f : learnedSince(gn.id(), t);
        float size = SIZE[gn.kind()] * (fixed && gn.kind() == KEY ? 0.9f : 1f);
        float scale = 1f + (hover ? 0.08f : 0f);
        if (learned < 0.5f) {
            scale *= 0.85f + 0.15f * SkillDraw.easeOutBack(learned / 0.5f) + 0.25f * (1f - learned / 0.5f);
        }
        if (gn.id().equals(deniedId)) {
            float d = (float) (t - deniedAt);
            if (d < 0.3f) {
                x += Mth.sin(d * 60f) * 2f * (1f - d / 0.3f);
            }
        }
        float sz = size * scale;

        // halo
        if (owned) {
            SkillDraw.glow(g, x, y, sz * 0.95f, col, gn.kind() == CORE ? 0.55f : st == State.MAXED ? 0.42f : 0.28f);
        }
        if (can) {
            SkillDraw.glow(g, x, y, sz * (0.80f + 0.10f * SkillDraw.pulse(t, 1.5f)), col, 0.18f + 0.18f * SkillDraw.pulse(t, 1.5f));
        }
        if (hover) {
            SkillDraw.glow(g, x, y, sz * 1.05f, 0xFFFFFF, 0.20f);
        }

        int frameTint = owned || can ? 0xFFFFFFFF : near ? 0xFFB8BCD0 : crossed ? 0x8C6A6E80 : 0xFF8088A0;
        SkillDraw.texC(g, FRAME[gn.kind()], x, y, sz, sz, frameTint);

        // icon: 16 x 16 pixel art, kept near whole multiples of its size
        float is = gn.kind() == CORE ? 30f : 16f;
        int tint = owned || fixed ? 0xFFFFFFFF : can ? 0xFFDDE2F4 : near ? 0xFF7A8098 : crossed ? 0x80464A5E : 0xFF464A5E;
        if (gn.kind() == CORE) {
            if (gn.seal() != null) {
                SkillDraw.texC(g, SkillDraw.tex(SkillTree.icon("seal_" + gn.seal().id)), x, y, 24f, 24f, 0xFFFFFFFF);
            } else {
                SkillDraw.emblem(g, x, y, is, 0xFFFFFFFF);
            }
        } else if (fixed) {
            SkillDraw.texC(g, SkillDraw.tex(SkillTree.icon("seal_" + gn.seal().id)), x, y, is, is, 0xFFFFFFFF);
        } else {
            SkillDraw.texC(g, SkillDraw.tex(SkillTree.icon(n.id())), x, y, is, is, tint);
        }

        // rim: bright when mastered, softer while ranks remain, pulsing when a rank can be bought
        float rs = sz * 4f / 3f;
        if (owned) {
            float a = gn.kind() == CORE ? 0.65f : st == State.MAXED ? 0.85f : 0.5f;
            SkillDraw.addC(g, RIM[gn.kind()], x, y, rs, rs, argb(a, gn.kind() == CORE ? col : SkillDraw.lerpRgb(col, 0xFFFFFF, 0.25f)));
        }
        if (can) {
            SkillDraw.addC(g, RIM[gn.kind()], x, y, rs, rs, argb(0.30f + 0.40f * SkillDraw.pulse(t, 1.5f), col));
        } else if (hover && !owned) {
            SkillDraw.addC(g, RIM[gn.kind()], x, y, rs, rs, argb(0.25f, 0xFFFFFF));
        }
        if (fixed) {
            return;
        }
        if (!n.group().isEmpty()) {
            // alteration marker: a small violet diamond on the rim
            SkillDraw.texC(g, SkillDraw.PIP, x + sz * 0.34f, y - sz * 0.34f, 7f, 7f, argb(owned ? 1f : 0.85f, SkillDraw.VIOLET));
        }
        if (st == State.REQUIRES) {
            SkillDraw.texC(g, SkillDraw.LOCK, x + sz * 0.30f, y + sz * 0.30f, 10f, 10f, 0xFFFFFFFF);
        }
        if (crossed) {
            float c = sz * 0.30f;
            SkillDraw.line(g, SkillDraw.BLEND, x - c, y - c, x + c, y + c, 2.2f, argb(0.85f, SkillDraw.BAD));
            SkillDraw.line(g, SkillDraw.BLEND, x + c, y - c, x - c, y + c, 2.2f, argb(0.85f, SkillDraw.BAD));
        }

        // under the node: the level it waits for, or its rank pips (gold = bought)
        if (st == State.LEVEL) {
            String lv = Skills.lock(p, n) == Lock.STAGE ? tr(Skills.stageKey(n)) : "Lv " + n.minLevel();
            float w = font.width(lv) * S + 6f;
            SkillDraw.nine(g, SkillDraw.PANEL_TIP, x - w / 2f, y + sz * 0.40f, w, 8.5f, 3f, 0xFFFFFFFF);
            SkillDraw.textC(g, font, lv, x, y + sz * 0.40f + 1.8f, argb(1f, SkillDraw.WARN), S, false);
        } else if (!(st == State.MAXED && n.maxRank() == 1) && !crossed) {
            int count = n.maxRank();
            float pw = count * 6f;
            for (int i = 0; i < count; i++) {
                boolean bought = i < rank;
                int pc = bought ? SkillDraw.GOLD : can ? SkillDraw.lerpRgb(SkillDraw.GOLD, 0xFFFFFF, 0.3f) : near ? 0x8A7A4A : 0x4A4A5A;
                SkillDraw.texC(g, bought ? SkillDraw.PIP : SkillDraw.PIP_EMPTY, x - pw / 2f + 3f + i * 6f, y + sz * 0.48f, 7f, 7f, argb(1f, pc));
            }
        }
        if (gn.id().equals(pendingId) && st != State.MAXED) {
            float d = (float) (t - pendingAt);
            if (d < 1.5f) {
                SkillDraw.rotated(g, SkillDraw.ADD, SkillDraw.RAYS, x, y, sz * 1.6f, sz * 1.6f, d * 4f, argb(0.5f * (1f - d / 1.5f), col));
            }
        }

        // the burst when a rank arrives
        if (learned < 1.1f) {
            float q = learned / 1.1f;
            float e = SkillDraw.easeOutCubic(q);
            SkillDraw.rotated(g, SkillDraw.ADD, SkillDraw.RAYS, x, y, sz * (1.6f + 2.2f * e), sz * (1.6f + 2.2f * e), (float) (t * 0.8),
                    argb((1f - q) * 0.95f, SkillDraw.lerpRgb(col, 0xFFFFFF, 0.4f)));
            SkillDraw.addC(g, SkillDraw.RING, x, y, sz * (1.0f + 3.0f * e), sz * (1.0f + 3.0f * e), argb((1f - q) * 0.9f, col));
            SkillDraw.addC(g, SkillDraw.RING, x, y, sz * (0.8f + 1.8f * e), sz * (0.8f + 1.8f * e), argb((1f - q) * 0.7f, 0xFFFFFF));
            if (learned < 0.25f) {
                SkillDraw.glow(g, x, y, sz * 1.4f, 0xFFFFFF, 1f - learned / 0.25f);
            }
            for (int i = 0; i < 10; i++) {
                float a = i * 0.628f + gn.x() * 0.1f;
                float r = sz * (0.5f + 1.5f * e) * (0.8f + 0.4f * Mth.sin(i * 3.7f));
                float ss = 7f * (1f - q);
                SkillDraw.addC(g, SkillDraw.SPARK, x + Mth.cos(a) * r, y + Mth.sin(a) * r + q * q * 10f, ss, ss, argb(1f - q, 0xFFFFFF));
            }
        }
    }

    private void label(GuiGraphicsExtractor g, LocalPlayer p, G gn) {
        if (gn.kind() == CORE) {
            return;
        }
        if (gn.fixed()) {
            // an art's seal: its name above it, in its colour
            String name = tr(gn.seal().nameKey()).toUpperCase(Locale.ROOT);
            SkillDraw.textC(g, font, name, gn.x(), gn.y() - SIZE[KEY] * 0.45f - 8f, argb(1f, SkillDraw.lerpRgb(gn.seal().color, 0xFFFFFF, 0.2f)), S, true);
            return;
        }
        Node n = gn.node();
        State st = state(p, n);
        int col = st == State.MAXED || st == State.OWNED ? 0xF0F4FF : st == State.OPEN ? 0xD4DAF0 : st == State.POOR ? 0xB4BAD4
                : st == State.RIVAL || st == State.WRONG ? 0x5A5068 : 0x6A7090;
        String name = SkillDraw.fit(font, tr(n.key()), GX * 1.15f / S, S);
        boolean pips = st != State.LEVEL && !(st == State.MAXED && n.maxRank() == 1) && st != State.RIVAL && st != State.WRONG;
        float under = st == State.LEVEL ? 8f : pips ? 5f : 1.5f;
        float y = gn.y() + SIZE[gn.kind()] * 0.5f + under;
        SkillDraw.textC(g, font, name, gn.x(), y, argb(1f, col), S, true);
    }

    // ------------------------------------------------------------------ tooltip

    private void tooltip(GuiGraphicsExtractor g, LocalPlayer p, G gn) {
        Node n = gn.node();
        int col = n.branch().color;
        int r = Skills.rank(p, n.id());
        Lock lock = Skills.lock(p, n);
        String name = tr(n.key());
        String kind = tr(n.branch().nameKey()) + (n.keystone() ? "  ·  " + tr("skill.bleachmod.screen.keystone") : "")
                + (!n.group().isEmpty() ? "  ·  " + tr("skill.bleachmod.screen.alteration_tag") : "");
        String desc = Component.translatable(n.key() + ".desc", n.descArgs()).getString();
        float w = Math.max(140f, Math.min(190f, font.width(name) + 24f));
        name = SkillDraw.fit(font, name, w - 16f, 1f);
        int lines = SkillDraw.wrapLines(font, desc, w - 14f, S);
        String rankLine = tr("skill.bleachmod.screen.rank", r, n.maxRank());
        if (!n.valueAt(1).isEmpty()) {
            if (r > 0) {
                rankLine += "   " + tr("skill.bleachmod.screen.now", n.valueAt(r));
            }
            if (r < n.maxRank()) {
                rankLine += "   " + tr("skill.bleachmod.screen.next", n.valueAt(r + 1));
            }
        }
        int rankLines = SkillDraw.wrapLines(font, rankLine, w - 14f, S);
        String meta = n.minStage() > 0 ? tr("skill.bleachmod.screen.cost_stage", n.cost(), tr(Skills.stageKey(n)))
                : tr(n.minLevel() > 0 ? "skill.bleachmod.screen.cost_level" : "skill.bleachmod.screen.cost", n.cost(), n.minLevel());
        String alt = "";
        if (!n.group().isEmpty()) {
            List<Node> alts = SkillTree.alternatives(n);
            alt = tr("skill.bleachmod.screen.alteration", alts.isEmpty() ? Component.literal("?") : Component.translatable(alts.getFirst().key()));
        }
        int altLines = alt.isEmpty() ? 0 : SkillDraw.wrapLines(font, alt, w - 14f, S);
        String state = lock == Lock.NONE ? tr(r > 0 ? "skill.bleachmod.state.upgrade" : "skill.bleachmod.state.open")
                : Skills.lockMessage(p, n, lock).getString();
        boolean creative = p.isCreative() && lock == Lock.NONE;
        float h = 7f + 11f + 8f + lines * 7f + 3f + rankLines * 7f + 1f + 8f + (altLines > 0 ? altLines * 7f + 2f : 0f) + 3f + 7f + 8f
                + (creative ? 7f : 0f) + 4f;
        float z = zoom();
        float nx = ox + gn.x() * z, ny = oy + gn.y() * z;
        float half = SIZE[gn.kind()] * 0.5f * z;
        float x = nx + half + 8f;
        if (x + w > vw - 4f) {
            x = nx - half - 8f - w;
        }
        float y = Mth.clamp(ny - h / 2f, 4f, vh - h - 4f);

        g.nextStratum();
        SkillDraw.rect(g, x + 2f, y + 3f, w, h, 0x60000000);
        SkillDraw.panel(g, SkillDraw.PANEL_TIP, x, y, w, h);
        SkillDraw.rect(g, x + 3f, y + 4f, 2f, h - 8f, argb(0.9f, col));
        float ty = y + 7f;
        SkillDraw.text(g, font, name, x + 9f, ty, argb(1f, SkillDraw.lerpRgb(col, 0xFFFFFF, 0.35f)), 1f, true);
        ty += 11f;
        SkillDraw.text(g, font, SkillDraw.fit(font, kind, w - 14f, S), x + 9f, ty, argb(1f, SkillDraw.TEXT_FAINT), S, false);
        ty += 8f;
        ty = SkillDraw.wrap(g, font, desc, x + 9f, ty, w - 14f, argb(1f, SkillDraw.TEXT), S, 1.5f);
        ty += 3f;
        ty = SkillDraw.wrap(g, font, rankLine, x + 9f, ty, w - 14f, argb(1f, r > 0 ? 0x8FE0FF : SkillDraw.TEXT_DIM), S, 1.5f);
        ty += 1f;
        boolean lvOk = Progression.get(p).level() >= n.minLevel() && Progression.get(p).stage() >= n.minStage();
        SkillDraw.text(g, font, SkillDraw.fit(font, meta, w - 14f, S), x + 9f, ty, argb(1f, lvOk ? SkillDraw.TEXT_DIM : SkillDraw.WARN), S, false);
        ty += 8f;
        if (altLines > 0) {
            ty = SkillDraw.wrap(g, font, alt, x + 9f, ty, w - 14f, argb(1f, SkillDraw.VIOLET), S, 1.5f);
            ty += 2f;
        }
        SkillDraw.tex(g, SkillDraw.DIVIDER, x + 6f, ty, w - 12f, 3f, argb(0.6f, col));
        ty += 6f;
        int sc = switch (lock) {
            case NONE -> SkillDraw.GOLD;
            case MAXED -> SkillDraw.GOOD;
            case LEVEL, STAGE -> SkillDraw.WARN;
            default -> SkillDraw.BAD;
        };
        SkillDraw.text(g, font, SkillDraw.fit(font, state, w - 14f, S), x + 9f, ty, argb(1f, sc), S, false);
        if (creative) {
            ty += 7f;
            SkillDraw.text(g, font, SkillDraw.fit(font, tr("skill.bleachmod.state.creative"), w - 14f, S), x + 9f, ty, argb(1f, SkillDraw.VIOLET), S, false);
        }
    }

    // ------------------------------------------------------------------ side panel

    private static int stageColor(int stage) {
        return switch (stage) {
            case Stage.SHIKAI -> 0x55C8FF;
            case Stage.BANKAI -> 0xFF5A5A;
            case Stage.VISORED -> 0xFFC83A;
            case Stage.SOUL_REAPER -> 0xD8DCEC;
            default -> 0x9AA2C4;
        };
    }

    private void side(GuiGraphicsExtractor g, LocalPlayer p, float x, float y, float w, float h, double t) {
        SoulData soul = Progression.get(p);
        SkillDraw.panel(g, SkillDraw.PANEL, x, y, w, h);
        float mxc = x + w / 2f;
        float ty = y + 8f;
        int col = SkillDraw.ACCENT;

        // emblem
        SkillDraw.glow(g, mxc, ty + 21f, 34f, col, 0.30f + 0.10f * SkillDraw.pulse(t, 3f));
        SkillDraw.rotated(g, SkillDraw.ADD, SkillDraw.RAYS, mxc, ty + 21f, 76f, 76f, (float) (t * 0.12), argb(0.30f, col));
        SkillDraw.texC(g, SkillDraw.ROUNDEL, mxc, ty + 21f, 46f, 46f, 0xFFFFFFFF);
        SkillDraw.addC(g, SkillDraw.ROUNDEL_RING, mxc, ty + 21f, 61.3f, 61.3f, argb(0.5f, col));
        SkillDraw.emblem(g, mxc, ty + 21f, 32f, 0xFFFFFFFF);
        ty += 47f;

        String name = soul.isUndecided() || !soul.hasDiscipline() ? tr("skill.bleachmod.screen.awakened")
                : tr(Progression.pathKey(Progression.effectivePath(soul)));
        float ns = font.width(name) > w - 12f ? S * 1.25f : 1f;
        SkillDraw.textC(g, font, name, mxc, ty, argb(1f, SkillDraw.lerpRgb(col, 0xFFFFFF, 0.3f)), ns, true);
        ty += 11f;
        ribbon(g, tr(Progression.stageKey(soul)), stageColor(soul.stage()), mxc, ty);
        ty += 14f;
        String reserve = tr("skill.bleachmod.screen.reserve", Math.round(Progression.maxReiatsu(p)));
        SkillDraw.textC(g, font, SkillDraw.fit(font, reserve, w - 12f, S), mxc, ty, argb(1f, SkillDraw.RESERVE), S, false);
        ty += 7f;
        String spent = tr("skill.bleachmod.screen.spent_long", Skills.pointsSpent(p), Skills.pointsEarned(p));
        SkillDraw.textC(g, font, SkillDraw.fit(font, spent, w - 12f, S), mxc, ty, argb(1f, SkillDraw.TEXT_DIM), S, false);
        ty += 8f;
        SkillDraw.tex(g, SkillDraw.DIVIDER, x + 8f, ty, w - 16f, 3f, argb(0.6f, col));
        ty += 6f;
        SkillDraw.text(g, font, tr("skill.bleachmod.screen.disciplines").toUpperCase(Locale.ROOT), x + 8f, ty, argb(1f, SkillDraw.TEXT_FAINT), S, false);
        ty += 8f;

        // reset button at the bottom; the discipline rows share the room above it
        rbW = w - 12f;
        rbH = 13f;
        rbX = x + 6f;
        rbY = y + h - 6f - 7f - rbH;
        int path = Progression.effectivePath(soul);
        List<SkillBranch> rows = new ArrayList<>();
        for (SkillBranch b : SkillBranch.values()) {
            if ((b.tab == 0 || b.openTo(path) || everyBranch(p)) && visible(p, b)) {
                rows.add(b);
            }
        }
        // rows share the room above the button; thin single-line rows rather than dropping one (the path's own is last)
        // when one column of thin rows still does not fit (a Creative player with no role sees every branch), the rows
        // go in two columns instead of dropping the last ones
        float room = rbY - 4f - ty;
        int cols = room / Math.max(4, rows.size()) < 8.5f ? 2 : 1;
        int perCol = (rows.size() + cols - 1) / cols;
        float rowH = Mth.clamp(room / Math.max(4, perCol), 8.5f, 17f);
        float colW = (w - 12f - (cols - 1) * 2f) / cols;
        for (int i = 0; i < rows.size(); i++) {
            int c = i / perCol, r = i % perCol;
            if (ty + (r + 1) * rowH > rbY - 3f) {
                continue;
            }
            branchRow(g, p, rows.get(i), x + 6f + c * (colW + 2f), ty + r * rowH, colW, rowH - 1.5f);
        }
        respec(g, p, t);
    }

    /** A rarity-style ribbon with a stage name, tinted by stage. */
    private void ribbon(GuiGraphicsExtractor g, String label, int rgb, float cx, float y) {
        label = label.toUpperCase(Locale.ROOT);
        float w = font.width(label) * S + 22f;
        SkillDraw.glow(g, cx, y + 5f, w * 0.6f, rgb, 0.22f);
        SkillDraw.rect(g, cx - w / 2f + 3f, y, w - 6f, 10.5f, argb(1f, rgb));
        SkillDraw.rect(g, cx - w / 2f + 3f, y, w - 6f, 1f, argb(1f, SkillDraw.lerpRgb(rgb, 0xFFFFFF, 0.5f)));
        SkillDraw.rect(g, cx - w / 2f + 3f, y + 9.5f, w - 6f, 1f, argb(1f, SkillDraw.shade(rgb, 0.6f)));
        // swallow-tail ends
        for (int side = -1; side <= 1; side += 2) {
            float ex = cx + side * (w / 2f - 3f);
            SkillDraw.rect(g, side < 0 ? ex - 3f : ex, y + 1f, 3f, 3f, argb(1f, SkillDraw.shade(rgb, 0.8f)));
            SkillDraw.rect(g, side < 0 ? ex - 3f : ex, y + 6.5f, 3f, 3f, argb(1f, SkillDraw.shade(rgb, 0.8f)));
        }
        SkillDraw.textC(g, font, label, cx, y + 2.8f, argb(1f, 0x14141E), S, false);
    }

    private void branchRow(GuiGraphicsExtractor g, LocalPlayer p, SkillBranch b, float x, float y, float w, float h) {
        int have = 0, all = 0;
        for (Node n : SkillTree.all()) {
            if (n.branch() == b) {
                have += Skills.rank(p, n.id());
                all += n.maxRank();
            }
        }
        boolean open = b.openTo(Progression.effectivePath(Progression.get(p))) || everyBranch(p);
        boolean onTab = b.tab == tab;
        SkillDraw.nine(g, SkillDraw.PANEL_INSET, x, y, w, h, 4f, 0xFFFFFFFF);
        if (onTab) {
            SkillDraw.rectAdd(g, x + 2f, y + 2f, w - 4f, h - 4f, argb(0.10f, b.color));
        }
        float ic = Math.min(h - 3f, 12f);
        float icx = x + 3f + ic / 2f, icy = y + h / 2f;
        if (have > 0) {
            SkillDraw.glow(g, icx, icy, ic * 0.8f, b.color, 0.25f);
        }
        SkillDraw.texC(g, SkillDraw.tex(SkillTree.icon("seal_" + b.id)), icx, icy, ic, ic, open ? 0xFFFFFFFF : 0xFF4A4E62);
        if (!open) {
            SkillDraw.texC(g, SkillDraw.LOCK, icx, icy, 7f, 7f, 0xFFFFFFFF);
        }
        String count = have + "/" + all;
        float kw = SkillDraw.keycapWidth(font, count, S * 0.9f);
        float tx = x + ic + 7f;
        String name = SkillDraw.fit(font, tr(b.nameKey()), x + w - kw - tx - 3f, S);
        boolean twoLines = h >= 12f;
        SkillDraw.text(g, font, name, tx, twoLines ? y + h / 2f - 4.6f : y + h / 2f - 2.6f,
                argb(1f, open ? SkillDraw.TEXT : SkillDraw.TEXT_FAINT), S, false);
        if (twoLines) {
            float bw = x + w - kw - tx - 5f;
            SkillDraw.rect(g, tx, y + h / 2f + 2.3f, bw, 1.5f, 0xFF20243A);
            SkillDraw.rect(g, tx, y + h / 2f + 2.3f, bw * have / Math.max(1f, all), 1.5f, argb(open ? 1f : 0.4f, b.color));
        }
        SkillDraw.keycap(g, font, count, x + w - kw - 2f, y + h / 2f - (9f * S * 0.9f + 2f) / 2f, S * 0.9f,
                have >= all && all > 0 ? SkillDraw.GOLD : open ? 0xF0F4FF : SkillDraw.TEXT_FAINT, open ? 0.9f : 0.45f);
    }

    private void respec(GuiGraphicsExtractor g, LocalPlayer p, double t) {
        boolean any = !Skills.get(p).isEmpty();
        boolean armed = t < respecArmed;
        hoverRespec = any && inside(rbX, rbY, rbW, rbH);
        int rgb = armed ? SkillDraw.BAD : SkillDraw.VIOLET;
        if (hoverRespec || armed) {
            SkillDraw.glow(g, rbX + rbW / 2f, rbY + rbH / 2f, rbW * 0.55f, rgb, 0.30f + 0.12f * SkillDraw.pulse(t, 1.2f));
        }
        SkillDraw.nine(g, SkillDraw.PANEL_TIP, rbX, rbY, rbW, rbH, 5f, argb(any ? 1f : 0.5f, 0xFFFFFF));
        if (hoverRespec || armed) {
            SkillDraw.rectAdd(g, rbX + 2f, rbY + 2f, rbW - 4f, rbH - 4f, argb(0.16f, rgb));
        }
        String label = tr(armed ? "skill.bleachmod.screen.respec_confirm" : "skill.bleachmod.screen.respec");
        int tc = !any ? SkillDraw.TEXT_FAINT : armed ? SkillDraw.BAD : hoverRespec ? 0xFFFFFF : SkillDraw.lerpRgb(rgb, 0xFFFFFF, 0.55f);
        float s = Math.min(1f, (rbW - 8f) / Math.max(1, font.width(label)));
        SkillDraw.textC(g, font, label, rbX + rbW / 2f, rbY + (rbH - 8f * s) / 2f + 0.5f, argb(1f, tc), s, true);
        String cost = p.isCreative() ? tr("skill.bleachmod.screen.respec_free") : tr("skill.bleachmod.screen.respec_cost", SkillTree.RESPEC_LEVELS);
        SkillDraw.textC(g, font, SkillDraw.fit(font, cost, rbW, S), rbX + rbW / 2f, rbY + rbH + 1.5f, argb(1f, SkillDraw.TEXT_FAINT), S, false);
    }

    // ------------------------------------------------------------------ input

    private static void sound(net.minecraft.sounds.SoundEvent e, float pitch, float volume) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(e, pitch, volume));
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        mx = (float) event.x() / k;
        my = (float) event.y() / k;
        if (event.button() == InputConstants.MOUSE_BUTTON_LEFT) {
            for (int i = 0; i < SkillBranch.TABS; i++) {
                float[] r = tabRects[i];
                if (r[2] > 0f && inside(r[0], r[1], r[2], r[3])) {
                    setTab(i);
                    return true;
                }
            }
            if (inside(rbX, rbY, rbW, rbH)) {
                LocalPlayer p = player();
                if (p != null && !Skills.get(p).isEmpty()) {
                    double t = SkillDraw.now();
                    if (t < respecArmed) {
                        respecArmed = -100;
                        SkillScreens.send(SkillNet.Respec.INSTANCE);
                        sound(SoundEvents.BEACON_POWER_SELECT, 1.3f, 0.7f);
                    } else {
                        respecArmed = t + CONFIRM_S;
                        sound(SoundEvents.UI_BUTTON_CLICK.value(), 1.25f, 0.45f);
                    }
                }
                return true;
            }
            if (inside(cLeft, cTop, cW, cH)) {
                dragging = true;
                dragMoved = false;
                dragDist = 0f;
                pressedId = hoverId;
                return true;
            }
        }
        return super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double dx, double dy) {
        if (!dragging) {
            return super.mouseDragged(event, dx, dy);
        }
        dragDist += (float) (Math.abs(dx) + Math.abs(dy)) / k;
        if (dragDist > 3f) {
            dragMoved = true;
        }
        if (dragMoved) {
            PAN_X[tab] += (float) dx / k;
            PAN_Y[tab] += (float) dy / k;
            clampPan();
        }
        return true;
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        if (dragging && event.button() == InputConstants.MOUSE_BUTTON_LEFT) {
            dragging = false;
            if (!dragMoved && !pressedId.isEmpty()) {
                G gn = byId(pressedId);
                if (gn != null && !gn.fixed()) {
                    click(gn);
                }
            }
            pressedId = "";
            return true;
        }
        return super.mouseReleased(event);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        float vx = (float) x / k, vy = (float) y / k;
        if (sy == 0 || !(vx >= cLeft && vx < cLeft + cW && vy >= cTop && vy < cTop + cH)) {
            return super.mouseScrolled(x, y, sx, sy);
        }
        float before = zoom();
        float z = Mth.clamp(before * (float) Math.pow(1.12, sy), MIN_ZOOM, MAX_ZOOM);
        ZOOM[tab] = z;
        // keep the graph point under the mouse where it is
        float gx = (vx - ox) / before, gy = (vy - oy) / before;
        PAN_X[tab] += gx * (before - z);
        PAN_Y[tab] += gy * (before - z);
        clampPan();
        return true;
    }

    /** Keeps part of the graph inside the canvas. */
    private void clampPan() {
        float z = zoom();
        float limX = Math.max(Math.abs(minX), Math.abs(maxX)) * z + cW * 0.35f;
        float limY = Math.max(Math.abs(minY), Math.abs(maxY)) * z + cH * 0.35f;
        PAN_X[tab] = Mth.clamp(PAN_X[tab], -limX, limX);
        PAN_Y[tab] = Mth.clamp(PAN_Y[tab], -limY, limY);
    }

    private void setTab(int which) {
        LocalPlayer p = player();
        if (which < 0 || which >= SkillBranch.TABS || which == tab || p == null || !shown(p, which)) {
            return;
        }
        tab = which;
        sound(SoundEvents.AMETHYST_BLOCK_CHIME, 1.5f, 0.6f);
    }

    private void click(G gn) {
        LocalPlayer p = player();
        if (p == null) {
            return;
        }
        Lock lock = Skills.lock(p, gn.node());
        if (lock == Lock.NONE) {
            SkillScreens.send(new SkillNet.Buy(gn.id()));
            sound(SoundEvents.UI_BUTTON_CLICK.value(), 1.25f, 0.45f);
            pendingId = gn.id();
            pendingAt = SkillDraw.now();
        } else if (lock == Lock.MAXED) {
            sound(SoundEvents.AMETHYST_BLOCK_HIT, 1.7f, 0.22f);
        } else {
            sound(SoundEvents.NOTE_BLOCK_BASS.value(), 0.6f, 0.6f);
            deniedId = gn.id();
            deniedAt = SkillDraw.now();
        }
    }

    @Override
    public boolean keyPressed(KeyEvent event) {
        if (SkillClient.OPEN.matches(event)) {
            onClose();
            return true;
        }
        float step = 24f;
        switch (event.key()) {
            case InputConstants.KEY_TAB -> {
                LocalPlayer p = player();
                if (p != null) {
                    setTab(nextShown(p, tab));
                }
            }
            // one number key per tab this player can be shown
            case InputConstants.KEY_1, InputConstants.KEY_2, InputConstants.KEY_3, InputConstants.KEY_4, InputConstants.KEY_5 -> {
                LocalPlayer p = player();
                if (p != null) {
                    setTab(nthShown(p, event.key() - InputConstants.KEY_1));
                }
            }
            case InputConstants.KEY_LEFT -> PAN_X[tab] += step;
            case InputConstants.KEY_RIGHT -> PAN_X[tab] -= step;
            case InputConstants.KEY_UP -> PAN_Y[tab] += step;
            case InputConstants.KEY_DOWN -> PAN_Y[tab] -= step;
            case InputConstants.KEY_HOME -> FITTED[tab] = false;
            default -> {
                return super.keyPressed(event);
            }
        }
        clampPan();
        return true;
    }

    @Override
    public void resize(int width, int height) {
        super.resize(width, height);
        java.util.Arrays.fill(FITTED, false);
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

    /** Over the world, dimmed by the screen itself (no blur), as the pack's own trees are. */
    @Override
    public boolean isInGameUi() {
        return true;
    }

    /** Screenshot harness: show a tab, at a zoom (0 = fitted) centred on the graph. */
    static void shotTab(int t, float z) {
        tab = Mth.clamp(t, 0, SkillBranch.TABS - 1);
        FITTED[tab] = false;
        shotZoom = z;
    }

    private static float shotZoom;

    /** Screenshot harness: after a zoomed shot was asked for, centre the hovered node at that zoom. */
    private void shotFrame() {
        if (shotZoom <= 0f) {
            return;
        }
        G gn = byId(shotHover);
        FITTED[tab] = true;
        ZOOM[tab] = shotZoom;
        PAN_X[tab] = gn == null ? -(minX + maxX) / 2f * shotZoom : -gn.x() * shotZoom;
        PAN_Y[tab] = gn == null ? -(minY + maxY) / 2f * shotZoom : -gn.y() * shotZoom;
        shotZoom = 0f;
    }
}
