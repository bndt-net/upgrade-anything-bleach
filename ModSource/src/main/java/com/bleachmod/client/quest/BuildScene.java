package com.bleachmod.client.quest;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import org.joml.Matrix3x2fStack;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import com.bleachmod.client.QuestClient;
import com.bleachmod.client.quest.BuildSceneRenderer.Piece;
import com.bleachmod.quest.MultiblockGuide;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.util.Util;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A {@link MultiblockGuide} played as a small 3D scene: the build stands on a floor plate seen at an angle and goes up
 * step by step, each step's blocks arriving one after another, with the step's blocks outlined and its text shown.
 * The scene can be paused, scrubbed along its progress bar, stepped, turned by dragging and (where allowed) zoomed.
 *
 * <p>Everything shown is a function of the play time, so scrubbing backwards works like playing. The blocks are drawn
 * by {@link BuildSceneRenderer}; outlines, pointers and controls are drawn here on top, flat, in handbook ink.
 * Client-side drawing only: the layout is the guide's, which its lane has run through its own server check.
 */
public final class BuildScene {
    // ---- tuning: seconds, blocks, degrees ----
    /** How long one block takes to arrive. */
    private static final float ARRIVE = 0.42f;
    /** Gap between the blocks of one step, and the longest all of a step's blocks take to set off. */
    private static final float STAGGER = 0.06f, STAGGER_SPREAD = 0.8f;
    /** How far out a block starts. */
    private static final float SLIDE = 0.85f;
    /** Reading time of a step: base, per character of its text, and limits. */
    private static final float READ_BASE = 1.5f, READ_PER_CHAR = 0.04f, READ_MIN = 2.2f, READ_MAX = 7f;
    /** An outcome (the opened gate) waits this long after its step starts, then cross-fades this long. */
    private static final float USE_LEAD = 0.9f, SWAP = 0.6f;
    /** A step with nothing to place takes this long before its reading time. */
    private static final float EMPTY_ENTER = 0.4f;
    /** A looping scene rests this long at the end. */
    private static final float END_REST = 3.5f;
    private static final float YAW0 = -35f, PITCH0 = 26f, PITCH_MIN = 6f, PITCH_MAX = 80f;
    private static final float ZOOM_MIN = 0.6f, ZOOM_MAX = 3f;
    private static final float DRAG_YAW = 0.6f, DRAG_PITCH = 0.45f;
    /** Height of the control strip, in the caller's units. */
    public static final float CONTROLS_H = 12f;
    private static final String[] PLATE = {"minecraft:smooth_stone", "minecraft:polished_andesite"};
    private static final int MIN_PLATE = 5;

    private static final class Part {
        BlockState state;
        ItemStack stack;
        Component name;
        int x, y, z, step;
        float delay;
        /** The step whose outcome replaces this block, or -1. */
        int gone = -1;
        Direction from;
        boolean outcome;
        AABB box;
    }

    private record Mark(MultiblockGuide.Key key, int x, int y, int z, int step) {
    }

    private record Box(float x0, float y0, float z0, float x1, float y1, float z1) {
    }

    private final MultiblockGuide guide;
    private final List<Part> parts = new ArrayList<>();
    private final List<Mark> marks = new ArrayList<>();
    private final List<Piece> plate = new ArrayList<>();
    private final List<List<Box>> focus = new ArrayList<>();
    private final float[] start, length;
    private final String[] text;
    private final float total;
    private final float cx, cy, cz, radius;
    /** The scene's bounds in blocks, plate included. */
    private final Box bounds;

    // playback
    private float time;
    private boolean playing = true;
    private boolean loop;
    private long last = -1L;
    private float yaw = YAW0, pitch = PITCH0, zoom = 1f;

    // the last layout, in the caller's units
    private float sx, sy, sw, sh, ox, oy, k = 1f;
    private float bx, by, bw;
    private Matrix4f view = new Matrix4f();
    private boolean zoomable;
    private int drag;
    private static final int DRAG_TURN = 1, DRAG_SCRUB = 2;

    public BuildScene(MultiblockGuide guide) {
        this.guide = guide;
        List<MultiblockGuide.Step> steps = guide.steps();
        int n = steps.size();
        this.start = new float[n];
        this.length = new float[n];
        this.text = new String[n];
        int minX = Integer.MAX_VALUE, minY = Integer.MAX_VALUE, minZ = Integer.MAX_VALUE;
        int maxX = Integer.MIN_VALUE, maxY = Integer.MIN_VALUE, maxZ = Integer.MIN_VALUE;
        Map<BlockPos, Part> standing = new HashMap<>();
        float clock = 0f;
        for (int i = 0; i < n; i++) {
            MultiblockGuide.Step step = steps.get(i);
            List<MultiblockGuide.Cell> cells = new ArrayList<>(step.cells());
            cells.sort(Comparator.comparingInt(MultiblockGuide.Cell::y).thenComparingInt(c -> c.x() + c.z())
                    .thenComparingInt(MultiblockGuide.Cell::x));
            int blocks = 0;
            for (MultiblockGuide.Cell cell : cells) {
                blocks += cell.blockState().isAir() ? 0 : 1;
            }
            float gap = Math.min(STAGGER, STAGGER_SPREAD / Math.max(1, blocks));
            int placed = 0;
            for (MultiblockGuide.Cell cell : cells) {
                minX = Math.min(minX, cell.x());
                minY = Math.min(minY, cell.y());
                minZ = Math.min(minZ, cell.z());
                maxX = Math.max(maxX, cell.x());
                maxY = Math.max(maxY, cell.y() + (cell.key().equals(MultiblockGuide.STAND_HERE) ? 1 : 0));
                maxZ = Math.max(maxZ, cell.z());
                BlockState state = cell.blockState();
                if (state.isAir()) {
                    if (!cell.key().label().isEmpty()) {
                        this.marks.add(new Mark(cell.key(), cell.x(), cell.y(), cell.z(), i));
                    }
                    continue;
                }
                Part part = new Part();
                part.state = state;
                part.stack = cell.key().isPart() ? QuestClient.stack(cell.key().item(), 1) : ItemStack.EMPTY;
                part.name = part.stack.isEmpty() ? state.getBlock().getName() : part.stack.getHoverName();
                part.x = cell.x();
                part.y = cell.y();
                part.z = cell.z();
                part.step = i;
                part.outcome = step.result();
                part.delay = step.result() ? USE_LEAD : placed * gap;
                part.from = step.from();
                part.box = shapeOf(state);
                placed++;
                Part before = standing.put(cell.pos(), part);
                if (before != null) {
                    before.gone = i;
                }
                this.parts.add(part);
            }
            float enter = blocks == 0 ? EMPTY_ENTER : step.result() ? USE_LEAD + SWAP : (blocks - 1) * gap + ARRIVE;
            this.text[i] = wording(step);
            float read = Mth.clamp(READ_BASE + READ_PER_CHAR * this.text[i].length(), READ_MIN, READ_MAX);
            this.start[i] = clock;
            this.length[i] = enter + read;
            clock += this.length[i];
            this.focus.add(clusters(step.focus()));
        }
        this.total = Math.max(0.1f, clock);
        if (minX > maxX) {
            minX = minY = minZ = 0;
            maxX = maxY = maxZ = 0;
        }
        // The floor plate: one block under the build, one block wider all round, at least MIN_PLATE across.
        int px0 = minX - 1, px1 = maxX + 1, pz0 = minZ - 1, pz1 = maxZ + 1;
        while (px1 - px0 + 1 < MIN_PLATE) {
            px0--;
            if (px1 - px0 + 1 < MIN_PLATE) {
                px1++;
            }
        }
        while (pz1 - pz0 + 1 < MIN_PLATE) {
            pz0--;
            if (pz1 - pz0 + 1 < MIN_PLATE) {
                pz1++;
            }
        }
        BlockState[] tiles = new BlockState[PLATE.length];
        for (int i = 0; i < PLATE.length; i++) {
            tiles[i] = new MultiblockGuide.Cell(0, 0, 0, MultiblockGuide.block(PLATE[i])).blockState();
            if (tiles[i].isAir()) {
                tiles[i] = Blocks.STONE.defaultBlockState();
            }
        }
        for (int x = px0; x <= px1; x++) {
            for (int z = pz0; z <= pz1; z++) {
                this.plate.add(new Piece(tiles[Math.floorMod(x + z, tiles.length)], x, minY - 1, z, 1f));
            }
        }
        this.cx = (px0 + px1 + 1) / 2f;
        this.cz = (pz0 + pz1 + 1) / 2f;
        this.cy = (minY - 0.5f + maxY + 1) / 2f;
        float dx = (px1 - px0 + 1) / 2f, dz = (pz1 - pz0 + 1) / 2f, dy = (maxY + 1 - (minY - 0.5f)) / 2f;
        this.radius = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
        this.bounds = new Box(px0, minY - 1, pz0, px1 + 1, maxY + 1, pz1 + 1);
    }

    private static AABB shapeOf(BlockState state) {
        try {
            VoxelShape shape = state.getShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
            if (!shape.isEmpty()) {
                return shape.bounds();
            }
        } catch (RuntimeException ignored) {
            // a shape that needs a real level: fall back to the whole cell
        }
        return new AABB(0, 0, 0, 1, 1, 1);
    }

    /** A step's text: its own lang entry, or for a step without one "Place 4 x Spirit Lantern" / the marker's label. */
    private String wording(MultiblockGuide.Step step) {
        if (!step.name().isEmpty()) {
            return Component.translatable(this.guide.stepKey(step)).getString();
        }
        if (step.cells().isEmpty()) {
            return "";
        }
        MultiblockGuide.Key key = step.cells().getFirst().key();
        if (!key.isPart()) {
            return key.label().isEmpty() ? "" : Component.translatable(key.label()).getString();
        }
        ItemStack stack = QuestClient.stack(key.item(), 1);
        String name = stack.isEmpty() ? key.item() : stack.getHoverName().getString();
        return QuestClient.trGuide("step_place", step.cells().size(), name);
    }

    /** Groups cells that touch into boxes, so two pillars get two outlines and a floor gets one. */
    private static List<Box> clusters(List<MultiblockGuide.Cell> cells) {
        List<Box> out = new ArrayList<>();
        Set<BlockPos> open = new HashSet<>();
        for (MultiblockGuide.Cell cell : cells) {
            if (cell.key().equals(MultiblockGuide.STAND_HERE)) {
                out.add(person(cell.x(), cell.y(), cell.z()));
            } else {
                open.add(cell.pos());
            }
        }
        while (!open.isEmpty()) {
            BlockPos seed = open.iterator().next();
            open.remove(seed);
            ArrayDeque<BlockPos> queue = new ArrayDeque<>();
            queue.add(seed);
            int x0 = seed.getX(), y0 = seed.getY(), z0 = seed.getZ(), x1 = x0, y1 = y0, z1 = z0;
            while (!queue.isEmpty()) {
                BlockPos pos = queue.poll();
                x0 = Math.min(x0, pos.getX());
                y0 = Math.min(y0, pos.getY());
                z0 = Math.min(z0, pos.getZ());
                x1 = Math.max(x1, pos.getX());
                y1 = Math.max(y1, pos.getY());
                z1 = Math.max(z1, pos.getZ());
                for (Direction dir : Direction.values()) {
                    BlockPos next = pos.relative(dir);
                    if (open.remove(next)) {
                        queue.add(next);
                    }
                }
            }
            out.add(new Box(x0, y0, z0, x1 + 1, y1 + 1, z1 + 1));
        }
        return out;
    }

    private static Box person(int x, int y, int z) {
        return new Box(x + 0.2f, y, z + 0.2f, x + 0.8f, y + 1.8f, z + 0.8f);
    }

    // ------------------------------------------------------------------ playback

    public MultiblockGuide guide() {
        return this.guide;
    }

    public int stepCount() {
        return this.start.length;
    }

    /** The step the play time is in. */
    public int step() {
        float t = shownTime();
        int at = 0;
        for (int i = 0; i < this.start.length; i++) {
            if (t >= this.start[i]) {
                at = i;
            }
        }
        return at;
    }

    public String stepText(int step) {
        return step >= 0 && step < this.text.length ? this.text[step] : "";
    }

    /** The item the player uses in this step, or empty. */
    public ItemStack stepItem(int step) {
        if (step < 0 || step >= this.start.length) {
            return ItemStack.EMPTY;
        }
        return QuestClient.stack(this.guide.steps().get(step).item(), 1);
    }

    /** Gold for a step that places blocks, seal red for one where the player does something. */
    public int stepColor(int step) {
        return step >= 0 && step < this.start.length && this.guide.steps().get(step).result() ? QuestDraw.RED : QuestDraw.GOLD;
    }

    public boolean playing() {
        return this.playing;
    }

    public boolean ended() {
        return this.time >= this.total;
    }

    /** A looping scene starts again by itself after a rest at the end (the handbook page); otherwise it stops there. */
    public void setLoop(boolean loop) {
        this.loop = loop;
    }

    public void restart() {
        this.time = 0f;
        this.playing = true;
    }

    public void togglePlay() {
        if (ended()) {
            restart();
        } else {
            this.playing = !this.playing;
        }
    }

    /** Jumps to the start of the step before ({@code -1}) or after ({@code +1}) the current one. */
    public void stepBy(int by) {
        int at = step();
        if (by < 0 && shownTime() - this.start[at] > 0.6f) {
            by = 0;
        }
        int to = Mth.clamp(at + by, 0, this.start.length - 1);
        if (by > 0 && at == this.start.length - 1) {
            this.time = this.total;
            return;
        }
        this.time = this.start[to];
    }

    /** Sets the play time as a share of the whole (for pictures and tests). */
    public void seek(float share) {
        this.time = Mth.clamp(share, 0f, 1f) * this.total;
    }

    /** Sets the play time to a share of the way through one step. */
    public void seekStep(int step, float share) {
        int i = Mth.clamp(step, 0, this.start.length - 1);
        this.time = this.start[i] + Mth.clamp(share, 0f, 1f) * this.length[i];
    }

    public void pause() {
        this.playing = false;
    }

    public void resetView() {
        this.yaw = YAW0;
        this.pitch = PITCH0;
        this.zoom = 1f;
    }

    private float shownTime() {
        return Mth.clamp(this.time, 0f, this.total);
    }

    private void advance() {
        long now = Util.getNanos();
        float dt = this.last < 0 ? 0f : Math.min(0.1f, (now - this.last) / 1.0e9f);
        this.last = now;
        if (!this.playing || this.drag == DRAG_SCRUB) {
            return;
        }
        this.time += dt;
        if (this.time >= this.total) {
            if (!this.loop) {
                this.time = this.total;
                this.playing = false;
            } else if (this.time >= this.total + END_REST) {
                this.time = 0f;
            }
        }
    }

    private static float clamp01(float v) {
        return Mth.clamp(v, 0f, 1f);
    }

    private static float easeOut(float a) {
        float b = 1f - a;
        return 1f - b * b * b;
    }

    /** How much of a part shows at time {@code t} (0..1), and through {@code slide} how far it still is from its place. */
    private float alpha(Part part, float t, float[] slide) {
        float local = t - this.start[part.step] - part.delay;
        slide[0] = 0f;
        if (local <= 0f) {
            return 0f;
        }
        float alpha;
        if (part.outcome) {
            alpha = clamp01(local / SWAP);
        } else {
            float a = clamp01(local / ARRIVE);
            alpha = Math.min(1f, a * 1.7f);
            slide[0] = (1f - easeOut(a)) * SLIDE;
        }
        if (part.gone >= 0) {
            float lead = this.guide.steps().get(part.gone).result() ? USE_LEAD : 0f;
            alpha *= 1f - clamp01((t - this.start[part.gone] - lead) / SWAP);
        }
        return alpha;
    }

    /** How strongly a step's outlines and pointer show at time {@code t}: in after its blocks set off, out before the next. */
    private float emphasis(int step, float t) {
        float local = t - this.start[step];
        if (local < 0f || (local > this.length[step] && step < this.start.length - 1)) {
            return 0f;
        }
        float in = clamp01((local - 0.15f) / 0.3f);
        float out = step == this.start.length - 1 ? 1f : clamp01((this.length[step] - local) / 0.35f);
        return in * out;
    }

    // ------------------------------------------------------------------ drawing

    private Vector3f project(float wx, float wy, float wz) {
        Vector3f v = this.view.transformPosition(new Vector3f(wx, wy, wz));
        v.x = this.ox + v.x / this.k;
        v.y = this.oy + v.y / this.k;
        return v;
    }

    /**
     * Draws the scene into the rectangle (x, y, w, h) of the current pose, mouse in the same units.
     *
     * @param pointers true to hang each step's text on a pointer in the scene (the full view); false leaves the text
     *                 to the caller ({@link #stepText})
     * @param zoomable whether the wheel zooms
     */
    public void draw(GuiGraphicsExtractor g, Font font, float x, float y, float w, float h, float mx, float my, boolean pointers,
            boolean zoomable) {
        advance();
        this.zoomable = zoomable;
        this.sx = x;
        this.sy = y;
        this.sw = w;
        this.sh = h;
        Matrix3x2fStack pose = g.pose();
        this.k = Math.max(0.01f, pose.m00());
        float tx = pose.m20(), ty = pose.m21();
        int ax0 = (int) Math.floor(x * this.k + tx), ay0 = (int) Math.floor(y * this.k + ty);
        int ax1 = (int) Math.ceil((x + w) * this.k + tx), ay1 = (int) Math.ceil((y + h) * this.k + ty);
        if (ax1 - ax0 < 8 || ay1 - ay0 < 8) {
            return;
        }
        this.ox = ((ax0 + ax1) / 2f - tx) / this.k;
        this.oy = ((ay0 + ay1) / 2f - ty) / this.k;
        float perBlock = Math.min(w, h) / (2f * this.radius * 0.86f) * this.zoom * this.k;
        // The picture's depth range is 1000 real pixels either way: keep the scene inside it.
        int guiScale = Math.max(1, Minecraft.getInstance().getWindow().getGuiScale());
        perBlock = Math.min(perBlock, 900f / (guiScale * (this.radius + 2f)));
        this.view = new Matrix4f().scale(perBlock)
                .rotateX((float) Math.PI + this.pitch * Mth.DEG_TO_RAD)
                .rotateY(this.yaw * Mth.DEG_TO_RAD)
                .translate(-this.cx, -this.cy, -this.cz);

        float t = shownTime();
        List<Piece> pieces = new ArrayList<>(this.plate.size() + this.parts.size());
        pieces.addAll(this.plate);
        float[] slide = new float[1];
        for (Part part : this.parts) {
            float a = alpha(part, t, slide);
            if (a > 0.01f) {
                pieces.add(new Piece(part.state, part.x + part.from.getStepX() * slide[0], part.y + part.from.getStepY() * slide[0],
                        part.z + part.from.getStepZ() * slide[0], a));
            }
        }
        g.submitPictureInPictureRenderState(new BuildSceneRenderer.Shot(pieces, this.view, ax0, ay0, ax1, ay1, g.peekScissorStack()));

        g.enableScissor(Math.round(x), Math.round(y), Math.round(x + w), Math.round(y + h));
        for (Mark mark : this.marks) {
            float a = clamp01((t - this.start[mark.step]) / 0.3f);
            if (a > 0f) {
                drawMark(g, font, mark, a);
            }
        }
        int now = step();
        float strength = emphasis(now, t);
        int color = stepColor(now);
        if (strength > 0.02f) {
            for (Box box : this.focus.get(now)) {
                outline(g, box, 0.04f, QuestDraw.withAlpha(color, strength), 1.2f);
            }
        }
        Part hovered = this.drag == 0 && inScene(mx, my) ? pick(mx, my, t) : null;
        if (hovered != null) {
            outline(g, new Box(hovered.x + (float) hovered.box.minX, hovered.y + (float) hovered.box.minY, hovered.z + (float) hovered.box.minZ,
                    hovered.x + (float) hovered.box.maxX, hovered.y + (float) hovered.box.maxY, hovered.z + (float) hovered.box.maxZ), 0.02f,
                    QuestDraw.withAlpha(QuestDraw.PAPER, 0.9f), 1f);
        }
        if (pointers && strength > 0.02f && !this.text[now].isEmpty()) {
            pointer(g, font, now, strength, color);
        }
        g.disableScissor();
        if (hovered != null) {
            int hx = Math.round(mx * this.k + tx), hy = Math.round(my * this.k + ty);
            if (hovered.stack.isEmpty()) {
                g.setTooltipForNextFrame(font, hovered.name, hx, hy);
            } else {
                g.setTooltipForNextFrame(font, hovered.stack, hx, hy);
            }
        }
    }

    /** The twelve edges of a box, the three behind it fainter. {@code grow} pads the box so it clears the blocks. */
    private void outline(GuiGraphicsExtractor g, Box box, float grow, int argb, float thickness) {
        Vector3f[] corners = new Vector3f[8];
        int far = 0;
        for (int i = 0; i < 8; i++) {
            corners[i] = project((i & 1) == 0 ? box.x0 - grow : box.x1 + grow, (i & 2) == 0 ? box.y0 - grow : box.y1 + grow,
                    (i & 4) == 0 ? box.z0 - grow : box.z1 + grow);
            if (corners[i].z > corners[far].z) {
                far = i;
            }
        }
        int faint = QuestDraw.withAlpha(argb, (argb >>> 24) / 255f * 0.3f);
        for (int i = 0; i < 8; i++) {
            for (int bit = 1; bit <= 4; bit <<= 1) {
                int j = i | bit;
                if (j != i) {
                    boolean hidden = i == far || j == far;
                    line(g, corners[i].x, corners[i].y, corners[j].x, corners[j].y, thickness, hidden ? faint : argb);
                }
            }
        }
    }

    private void drawMark(GuiGraphicsExtractor g, Font font, Mark mark, float a) {
        if (mark.key.equals(MultiblockGuide.STAND_HERE)) {
            outline(g, person(mark.x, mark.y, mark.z), 0f, QuestDraw.withAlpha(QuestDraw.PAPER, 0.85f * a), 1f);
            Vector3f head = project(mark.x + 0.5f, mark.y + 2.1f, mark.z + 0.5f);
            QuestDraw.rect(g, head.x - 3, head.y - 4, 6, 8, QuestDraw.withAlpha(QuestDraw.RED, a));
            QuestDraw.textCentered(g, font, "!", head.x + 0.5f, head.y - 3, QuestDraw.withAlpha(QuestDraw.PAPER, a), 0.75f);
        } else {
            Box box = new Box(mark.x + 0.12f, mark.y + 0.12f, mark.z + 0.12f, mark.x + 0.88f, mark.y + 0.88f, mark.z + 0.88f);
            outline(g, box, 0f, QuestDraw.withAlpha(QuestDraw.RED, 0.9f * a), 1f);
            Vector3f mid = project(mark.x + 0.5f, mark.y + 0.5f, mark.z + 0.5f);
            QuestDraw.textCentered(g, font, "x", mid.x + 0.5f, mid.y - 3, QuestDraw.withAlpha(QuestDraw.PAPER, a), 0.75f);
        }
    }

    /**
     * The step's text in a small panel beside the build, tied by a line to the top of an outlined box. The panel goes
     * to the side of the build with room for it (the right when both or neither have), clear of the build if it fits.
     */
    private void pointer(GuiGraphicsExtractor g, Font font, int step, float strength, int color) {
        ItemStack item = stepItem(step);
        float scale = 0.75f;
        float textW = Math.min(150f, this.sw * 0.34f);
        float iconW = item.isEmpty() ? 0f : 20f;
        List<FormattedCharSequence> lines = QuestDraw.wrap(font, this.text[step], textW - iconW, scale);
        float boxW = textW + 10f, boxH = Math.max(lines.size() * 8f + 8f, item.isEmpty() ? 0f : 24f);

        float buildLeft = Float.MAX_VALUE, buildRight = -Float.MAX_VALUE;
        for (int i = 0; i < 8; i++) {
            Vector3f corner = project((i & 1) == 0 ? this.bounds.x0 : this.bounds.x1, (i & 2) == 0 ? this.bounds.y0 : this.bounds.y1,
                    (i & 4) == 0 ? this.bounds.z0 : this.bounds.z1);
            buildLeft = Math.min(buildLeft, corner.x);
            buildRight = Math.max(buildRight, corner.x);
        }
        float roomRight = this.sx + this.sw - 4f - buildRight, roomLeft = buildLeft - this.sx - 4f;
        boolean right = roomRight >= boxW + 6f || roomRight >= roomLeft - 20f;

        Vector3f target = null;
        for (Box box : this.focus.get(step)) {
            Vector3f p = project((box.x0 + box.x1) / 2f, box.y1, (box.z0 + box.z1) / 2f);
            // the box nearest the panel keeps the line clear of the build
            if (target == null || (right ? p.x > target.x : p.x < target.x)) {
                target = p;
            }
        }
        if (target == null) {
            target = project(this.cx, this.cy, this.cz);
        }
        float px = right ? Math.min(Math.max(target.x + 30f, buildRight + 6f), this.sx + this.sw - 4f - boxW)
                : Math.max(Math.min(target.x - 30f - boxW, buildLeft - 6f - boxW), this.sx + 4f);
        float py = Mth.clamp(target.y - 26f - boxH / 2f, this.sy + 4f, this.sy + this.sh - 4f - boxH);
        float edge = right ? px : px + boxW;
        float midY = py + boxH / 2f;
        float elbow = right ? Math.min(target.x + 14f, edge) : Math.max(target.x - 14f, edge);
        int ink = QuestDraw.withAlpha(color, strength);
        line(g, target.x, target.y, elbow, midY, 1f, ink);
        line(g, elbow, midY, edge, midY, 1f, ink);
        QuestDraw.rect(g, target.x - 1.5f, target.y - 1.5f, 3, 3, ink);
        QuestDraw.rect(g, px, py, boxW, boxH, QuestDraw.withAlpha(QuestDraw.INK_DEEP, 0.92f * strength));
        QuestDraw.frame(g, px, py, boxW, boxH, QuestDraw.withAlpha(QuestDraw.PAPER, 0.35f * strength));
        QuestDraw.rect(g, right ? px : px + boxW - 2f, py, 2f, boxH, ink);
        if (strength > 0.5f) {
            float textX = px + 6f;
            if (!item.isEmpty()) {
                g.item(item, Math.round(px + 5f), Math.round(py + (boxH - 16f) / 2f));
                textX += iconW;
            }
            float textY = py + (boxH - lines.size() * 8f) / 2f + 0.5f;
            for (FormattedCharSequence seq : lines) {
                QuestDraw.text(g, font, seq, textX, textY, QuestDraw.withAlpha(QuestDraw.PAPER, strength), scale);
                textY += 8f;
            }
        }
    }

    private static void line(GuiGraphicsExtractor g, float x1, float y1, float x2, float y2, float thickness, int argb) {
        float dx = x2 - x1, dy = y2 - y1;
        float len = (float) Math.sqrt(dx * dx + dy * dy);
        if (len < 0.05f || (argb >>> 24) == 0) {
            return;
        }
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x1, y1);
        pose.rotate((float) Math.atan2(dy, dx));
        pose.translate(0f, -thickness / 2f);
        pose.scale(len, thickness);
        g.fill(0, 0, 1, 1, argb);
        pose.popMatrix();
    }

    private boolean inScene(float mx, float my) {
        return mx >= this.sx && mx < this.sx + this.sw && my >= this.sy && my < this.sy + this.sh;
    }

    /** The block under the mouse: the first one a line straight into the picture meets. */
    private Part pick(float mx, float my, float t) {
        Matrix4f inverse = new Matrix4f(this.view).invert();
        Vector3f origin = inverse.transformPosition(new Vector3f((mx - this.ox) * this.k, (my - this.oy) * this.k, 0f));
        Vector3f dir = inverse.transformDirection(new Vector3f(0f, 0f, 1f)).normalize();
        Part best = null;
        float bestAt = Float.MAX_VALUE;
        float[] slide = new float[1];
        for (Part part : this.parts) {
            if (alpha(part, t, slide) < 0.6f || slide[0] > 0.05f) {
                continue;
            }
            float near = -Float.MAX_VALUE, far = Float.MAX_VALUE;
            float[] o = {origin.x, origin.y, origin.z}, d = {dir.x, dir.y, dir.z};
            double[] lo = {part.x + part.box.minX, part.y + part.box.minY, part.z + part.box.minZ};
            double[] hi = {part.x + part.box.maxX, part.y + part.box.maxY, part.z + part.box.maxZ};
            boolean hit = true;
            for (int axis = 0; axis < 3 && hit; axis++) {
                if (Math.abs(d[axis]) < 1.0e-6f) {
                    hit = o[axis] >= lo[axis] && o[axis] <= hi[axis];
                } else {
                    float a = (float) ((lo[axis] - o[axis]) / d[axis]), b = (float) ((hi[axis] - o[axis]) / d[axis]);
                    near = Math.max(near, Math.min(a, b));
                    far = Math.min(far, Math.max(a, b));
                    hit = near <= far;
                }
            }
            if (hit && near < bestAt) {
                bestAt = near;
                best = part;
            }
        }
        return best;
    }

    /**
     * The control strip, {@link #CONTROLS_H} tall at (x, y): play or pause, the progress bar with a notch at every
     * step, and back-to-start.
     */
    public void drawControls(GuiGraphicsExtractor g, float x, float y, float w, float mx, float my) {
        float b = CONTROLS_H;
        this.bx = x + b + 3f;
        this.by = y;
        this.bw = w - 2f * (b + 3f);
        boolean overPlay = over(mx, my, x, y, b, b), overBack = over(mx, my, x + w - b, y, b, b);
        button(g, x, y, overPlay);
        if (this.playing && !ended()) {
            QuestDraw.rect(g, x + 3.5f, y + 3f, 2f, b - 6f, QuestDraw.PAPER);
            QuestDraw.rect(g, x + b - 5.5f, y + 3f, 2f, b - 6f, QuestDraw.PAPER);
        } else {
            for (int i = 0; i < 5; i++) {
                QuestDraw.rect(g, x + 4f + i, y + 3f + i * 0.6f, 1f, b - 6f - i * 1.2f, QuestDraw.PAPER);
            }
        }
        button(g, x + w - b, y, overBack);
        float rx = x + w - b;
        QuestDraw.rect(g, rx + 3f, y + 3f, 1f, b - 6f, QuestDraw.PAPER);
        for (int i = 0; i < 4; i++) {
            QuestDraw.rect(g, rx + 8f - i, y + 3f + i * 0.75f, 1f, b - 6f - i * 1.5f, QuestDraw.PAPER);
        }

        float t = shownTime();
        QuestDraw.rect(g, this.bx, y + 2f, this.bw, b - 4f, QuestDraw.INK_DEEP);
        int now = step();
        float s0 = this.bx + this.bw * this.start[now] / this.total;
        float s1 = this.bx + this.bw * Math.min(1f, (this.start[now] + this.length[now]) / this.total);
        QuestDraw.rect(g, s0, y + 2f, s1 - s0, b - 4f, QuestDraw.withAlpha(stepColor(now), 0.18f));
        QuestDraw.rect(g, this.bx, y + 4f, this.bw * t / this.total, b - 8f, QuestDraw.RED);
        for (int i = 1; i < this.start.length; i++) {
            float nx = this.bx + this.bw * this.start[i] / this.total;
            QuestDraw.rect(g, nx, y + 2f, 1f, b - 4f, QuestDraw.withAlpha(QuestDraw.PAPER, i <= now ? 0.9f : 0.4f));
        }
        QuestDraw.frame(g, this.bx, y + 2f, this.bw, b - 4f, QuestDraw.withAlpha(QuestDraw.PAPER, 0.3f));
        float head = this.bx + this.bw * t / this.total;
        QuestDraw.rect(g, head - 1f, y + 1f, 2f, b - 2f, QuestDraw.PAPER);
    }

    private static void button(GuiGraphicsExtractor g, float x, float y, boolean hover) {
        QuestDraw.rect(g, x, y, CONTROLS_H, CONTROLS_H, hover ? QuestDraw.INK_HOVER : QuestDraw.INK_DEEP);
        QuestDraw.frame(g, x, y, CONTROLS_H, CONTROLS_H, hover ? QuestDraw.RED : QuestDraw.withAlpha(QuestDraw.PAPER, 0.3f));
    }

    private static boolean over(float mx, float my, float x, float y, float w, float h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    // ------------------------------------------------------------------ input (same units as draw)

    /** A left press. Returns true if the scene or its controls took it. */
    public boolean press(float mx, float my) {
        float b = CONTROLS_H;
        float left = this.bx - b - 3f, right = this.bx + this.bw + 3f;
        if (over(mx, my, left, this.by, b, b)) {
            togglePlay();
            return true;
        }
        if (over(mx, my, right, this.by, b, b)) {
            restart();
            return true;
        }
        if (over(mx, my, this.bx, this.by, this.bw, b)) {
            this.drag = DRAG_SCRUB;
            scrub(mx);
            return true;
        }
        if (inScene(mx, my)) {
            this.drag = DRAG_TURN;
            return true;
        }
        return false;
    }

    private void scrub(float mx) {
        this.time = clamp01((mx - this.bx) / Math.max(1f, this.bw)) * this.total;
    }

    /** The mouse moved with the button held; {@code dx}, {@code dy} in the same units as the position. */
    public boolean drag(float mx, float my, float dx, float dy) {
        if (this.drag == DRAG_SCRUB) {
            scrub(mx);
            return true;
        }
        if (this.drag == DRAG_TURN) {
            this.yaw += dx * DRAG_YAW;
            this.pitch = Mth.clamp(this.pitch + dy * DRAG_PITCH, PITCH_MIN, PITCH_MAX);
            return true;
        }
        return false;
    }

    public boolean release() {
        boolean was = this.drag != 0;
        this.drag = 0;
        return was;
    }

    public boolean scroll(float mx, float my, float amount) {
        if (!this.zoomable || !inScene(mx, my)) {
            return false;
        }
        this.zoom = Mth.clamp(this.zoom * (float) Math.pow(1.12, amount), ZOOM_MIN, ZOOM_MAX);
        return true;
    }

    /** Space: play or pause. Left, right: a step back or on. R: from the start. */
    public boolean key(KeyEvent event) {
        if (event.key() == InputConstants.KEY_SPACE) {
            togglePlay();
            return true;
        }
        if (event.isLeft()) {
            stepBy(-1);
            return true;
        }
        if (event.isRight()) {
            stepBy(1);
            return true;
        }
        if (event.key() == InputConstants.KEY_R) {
            restart();
            return true;
        }
        return false;
    }
}
