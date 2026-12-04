package com.bleachmod.client.vfx;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ExtractLevelRenderStateEvent;
import net.neoforged.neoforge.client.event.SubmitCustomGeometryEvent;

/**
 * Real geometry for the effects particles cannot do: ribbon trails, beams, ground shockwave rings, swept slash arcs and
 * ground decals. Every primitive lives in a fixed pool (no allocation while playing); the client tick ages them, the
 * level-render extract event records the camera and partial tick, and {@link SubmitCustomGeometryEvent} submits two
 * batches (glowing parts, alpha-blended parts) built straight into the vertex buffer in camera-relative coordinates
 * (the event's pose stack is the identity: LevelRenderer.submitFeatures creates a fresh PoseStack).
 * <p>Texture: the mesh sheet ({@link VfxRender#MESH_SHEET}), 256 x 256 in 32-px bands that tile along U.
 */
final class VfxMesh {
    // ------------------------------------------------------------------------------------------------ sheet layout
    static final int BAND_SOFT = 0;
    static final int BAND_NOISE = 1;
    static final int BAND_EDGE = 2;
    static final int BAND_FLAME = 3;
    static final int BAND_ELECTRIC = 4;
    static final int BAND_ARC = 7;
    static final int DECAL_SCORCH = 0;
    static final int DECAL_FROST = 1;
    static final int DECAL_CRACK = 2;
    static final int DECAL_SIGIL = 3;

    private static float bandV0(int band) {
        return (band * 32 + 2) / 256f;
    }

    private static float bandV1(int band) {
        return (band * 32 + 30) / 256f;
    }

    private static final int LIGHT = LightCoordsUtil.FULL_BRIGHT;
    /** Primitives farther than this from the camera are not drawn. */
    private static final double DRAW_DISTANCE = 64;

    // ------------------------------------------------------------------------------------------------ primitives

    /** A ribbon: a strip through recent points, tapering to nothing at the tail. Attached (to an entity or fed by
     * code) while it grows; then it fades out as its points expire. */
    static final class Ribbon {
        static final int MAX_POINTS = 40;
        boolean live;
        final double[] px = new double[MAX_POINTS];
        final double[] py = new double[MAX_POINTS];
        final double[] pz = new double[MAX_POINTS];
        final float[] pt = new float[MAX_POINTS];
        int count;
        /** Half width in blocks at the head. */
        float width;
        /** Ticks each point lives. */
        float pointLife;
        int mid, core, rim;
        float alpha;
        int band;
        float scroll;
        /** A fixed side vector (a sheet that does not turn to the camera), or all zero for camera-facing. */
        float sx, sy, sz;
        Entity follow;
        double ox, oy, oz;
        /** Points are all shown at once and revealed from the first along {@link #reveal} ticks (whips, static lines). */
        boolean fixed;
        int reveal;
        int age;
        int life;
        boolean feeding;
        /** Who feeds it (an instance or a swing); a pooled ribbon may be reused by another owner after it dies. */
        Object owner;

        void push(double x, double y, double z, float time) {
            if (count == MAX_POINTS) {
                System.arraycopy(px, 1, px, 0, MAX_POINTS - 1);
                System.arraycopy(py, 1, py, 0, MAX_POINTS - 1);
                System.arraycopy(pz, 1, pz, 0, MAX_POINTS - 1);
                System.arraycopy(pt, 1, pt, 0, MAX_POINTS - 1);
                count--;
            }
            px[count] = x;
            py[count] = y;
            pz[count] = z;
            pt[count] = time;
            count++;
        }

        /** Stops feeding: the ribbon fades as its points expire, then frees itself. */
        void release() {
            feeding = false;
            follow = null;
        }
    }

    static final class Beam {
        boolean live;
        double x, y, z, ex, ey, ez;
        float width;
        int age, life, grow;
        int mid, core, rim;
        float alpha;
        int band;
        float scroll;
    }

    static final class Ring {
        boolean live;
        double x, y, z;
        /** Plane normal (unit). Ground rings: (0, 1, 0). */
        float nx, ny = 1, nz;
        float r0, r1, width;
        int ease;
        int age, life;
        int lead, trail;
        float alpha;
    }

    static final class Arc {
        boolean live;
        double x, y, z;
        /** Unit vectors spanning the arc's plane: the arc starts along U and sweeps toward V. */
        float ux, uy, uz, vx, vy, vz;
        float radius, width, span;
        int sweep, age, life;
        int mid, core, rim;
        float alpha;
    }

    static final class Decal {
        boolean live;
        double x, y, z;
        float size, rot;
        int kind, color;
        float alpha;
        boolean glow;
        int age, life;
    }

    static final int MAX_RIBBONS = 64;
    static final int MAX_BEAMS = 24;
    static final int MAX_RINGS = 48;
    static final int MAX_ARCS = 48;
    static final int MAX_DECALS = 64;

    private static final Ribbon[] RIBBONS = new Ribbon[MAX_RIBBONS];
    private static final Beam[] BEAMS = new Beam[MAX_BEAMS];
    private static final Ring[] RINGS = new Ring[MAX_RINGS];
    private static final Arc[] ARCS = new Arc[MAX_ARCS];
    private static final Decal[] DECALS = new Decal[MAX_DECALS];

    static {
        for (int i = 0; i < MAX_RIBBONS; i++) {
            RIBBONS[i] = new Ribbon();
        }
        for (int i = 0; i < MAX_BEAMS; i++) {
            BEAMS[i] = new Beam();
        }
        for (int i = 0; i < MAX_RINGS; i++) {
            RINGS[i] = new Ring();
        }
        for (int i = 0; i < MAX_ARCS; i++) {
            ARCS[i] = new Arc();
        }
        for (int i = 0; i < MAX_DECALS; i++) {
            DECALS[i] = new Decal();
        }
    }

    private static int clock;
    // frame state, written by extract and read by the geometry callbacks of the same frame
    private static double camX, camY, camZ;
    private static float partial;

    // ------------------------------------------------------------------------------------------------ spawning

    /** A ribbon to feed with {@link Ribbon#push} (or attach with {@link Ribbon#follow}); null when the pool is full. */
    static Ribbon ribbon(float halfWidth, float pointLife, int mid, int core, int rim, float alpha, int band) {
        for (Ribbon r : RIBBONS) {
            if (!r.live) {
                r.live = true;
                r.count = 0;
                r.width = halfWidth;
                r.pointLife = Math.max(1f, pointLife);
                r.mid = mid;
                r.core = core;
                r.rim = rim;
                r.alpha = alpha;
                r.band = band;
                r.scroll = 0.15f;
                r.sx = r.sy = r.sz = 0f;
                r.follow = null;
                r.ox = r.oy = r.oz = 0;
                r.fixed = false;
                r.reveal = 0;
                r.age = 0;
                r.life = 20 * 60;
                r.feeding = true;
                r.owner = null;
                return r;
            }
        }
        return null;
    }

    static Beam beam(double x, double y, double z, double ex, double ey, double ez, float halfWidth, int life, int grow,
                     int mid, int core, int rim, float alpha, int band) {
        for (Beam b : BEAMS) {
            if (!b.live) {
                b.live = true;
                b.x = x;
                b.y = y;
                b.z = z;
                b.ex = ex;
                b.ey = ey;
                b.ez = ez;
                b.width = halfWidth;
                b.life = Math.max(1, life);
                b.grow = Math.max(1, grow);
                b.age = 0;
                b.mid = mid;
                b.core = core;
                b.rim = rim;
                b.alpha = alpha;
                b.band = band;
                b.scroll = 0.6f;
                return b;
            }
        }
        return null;
    }

    static Ring ring(double x, double y, double z, float nx, float ny, float nz, float r0, float r1, float width, int ease, int life,
                     int lead, int trail, float alpha) {
        for (Ring r : RINGS) {
            if (!r.live) {
                r.live = true;
                r.x = x;
                r.y = y;
                r.z = z;
                float len = Mth.sqrt(nx * nx + ny * ny + nz * nz);
                if (len < 1.0e-4f) {
                    r.nx = 0;
                    r.ny = 1;
                    r.nz = 0;
                } else {
                    r.nx = nx / len;
                    r.ny = ny / len;
                    r.nz = nz / len;
                }
                r.r0 = r0;
                r.r1 = r1;
                r.width = width;
                r.ease = ease;
                r.life = Math.max(1, life);
                r.age = 0;
                r.lead = lead;
                r.trail = trail;
                r.alpha = alpha;
                return r;
            }
        }
        return null;
    }

    /**
     * A swept arc centred on (x, y, z): starts along {@code u}, sweeps {@code span} radians toward {@code v} over
     * {@code sweep} ticks, then fades by {@code life}. {@code u} and {@code v} must be unit and at right angles.
     */
    static Arc arc(double x, double y, double z, float ux, float uy, float uz, float vx, float vy, float vz, float radius, float width,
                   float span, int sweep, int life, int mid, int core, int rim, float alpha) {
        for (Arc a : ARCS) {
            if (!a.live) {
                a.live = true;
                a.x = x;
                a.y = y;
                a.z = z;
                a.ux = ux;
                a.uy = uy;
                a.uz = uz;
                a.vx = vx;
                a.vy = vy;
                a.vz = vz;
                a.radius = radius;
                a.width = width;
                a.span = span;
                a.sweep = Math.max(1, sweep);
                a.life = Math.max(a.sweep + 1, life);
                a.age = 0;
                a.mid = mid;
                a.core = core;
                a.rim = rim;
                a.alpha = alpha;
                return a;
            }
        }
        return null;
    }

    static Decal decal(double x, double y, double z, float size, float rot, int kind, int color, float alpha, boolean glow, int life) {
        Decal oldest = null;
        for (Decal d : DECALS) {
            if (!d.live) {
                oldest = d;
                break;
            }
            if (oldest == null || d.age > oldest.age) {
                oldest = d;
            }
        }
        // decals are cheap and long: when full, the oldest gives way
        Decal d = oldest;
        d.live = true;
        d.x = x;
        d.y = y;
        d.z = z;
        d.size = size;
        d.rot = rot;
        d.kind = kind;
        d.color = color;
        d.alpha = alpha;
        d.glow = glow;
        d.life = Math.max(2, life);
        d.age = 0;
        return d;
    }

    // ------------------------------------------------------------------------------------------------ tick

    static void tick() {
        clock++;
        for (Ribbon r : RIBBONS) {
            if (!r.live) {
                continue;
            }
            r.age++;
            if (r.follow != null) {
                if (r.follow.isRemoved()) {
                    r.release();
                } else {
                    r.push(r.follow.getX() + r.ox, r.follow.getY() + r.oy, r.follow.getZ() + r.oz, clock);
                }
            }
            if (r.fixed) {
                if (r.age >= r.life) {
                    r.live = false;
                }
                continue;
            }
            // drop expired points from the tail
            int drop = 0;
            while (drop < r.count && clock - r.pt[drop] > r.pointLife) {
                drop++;
            }
            if (drop > 0) {
                int keep = r.count - drop;
                System.arraycopy(r.px, drop, r.px, 0, keep);
                System.arraycopy(r.py, drop, r.py, 0, keep);
                System.arraycopy(r.pz, drop, r.pz, 0, keep);
                System.arraycopy(r.pt, drop, r.pt, 0, keep);
                r.count = keep;
            }
            if ((!r.feeding && r.count == 0) || r.age > r.life) {
                r.live = false;
            }
        }
        for (Beam b : BEAMS) {
            if (b.live && ++b.age >= b.life) {
                b.live = false;
            }
        }
        for (Ring r : RINGS) {
            if (r.live && ++r.age >= r.life) {
                r.live = false;
            }
        }
        for (Arc a : ARCS) {
            if (a.live && ++a.age >= a.life) {
                a.live = false;
            }
        }
        for (Decal d : DECALS) {
            if (d.live && ++d.age >= d.life) {
                d.live = false;
            }
        }
    }

    static int clock() {
        return clock;
    }

    /** Partial tick of the frame being drawn (set by the extract event). */
    static float partial() {
        return partial;
    }

    static void clear() {
        for (Ribbon r : RIBBONS) {
            r.live = false;
            r.follow = null;
        }
        for (Beam b : BEAMS) {
            b.live = false;
        }
        for (Ring r : RINGS) {
            r.live = false;
        }
        for (Arc a : ARCS) {
            a.live = false;
        }
        for (Decal d : DECALS) {
            d.live = false;
        }
    }

    /** Live counts for the stats line: ribbons, beams, rings, arcs, decals. */
    static int[] counts(int[] out) {
        out[0] = live(RIBBONS);
        int b = 0, r = 0, a = 0, d = 0;
        for (Beam x : BEAMS) {
            b += x.live ? 1 : 0;
        }
        for (Ring x : RINGS) {
            r += x.live ? 1 : 0;
        }
        for (Arc x : ARCS) {
            a += x.live ? 1 : 0;
        }
        for (Decal x : DECALS) {
            d += x.live ? 1 : 0;
        }
        out[1] = b;
        out[2] = r;
        out[3] = a;
        out[4] = d;
        return out;
    }

    private static int live(Ribbon[] rs) {
        int n = 0;
        for (Ribbon r : rs) {
            n += r.live ? 1 : 0;
        }
        return n;
    }

    private static boolean anyLive() {
        for (Ribbon x : RIBBONS) {
            if (x.live) {
                return true;
            }
        }
        for (Beam x : BEAMS) {
            if (x.live) {
                return true;
            }
        }
        for (Ring x : RINGS) {
            if (x.live) {
                return true;
            }
        }
        for (Arc x : ARCS) {
            if (x.live) {
                return true;
            }
        }
        for (Decal x : DECALS) {
            if (x.live) {
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------------------------------------ frame

    static void onExtract(ExtractLevelRenderStateEvent event) {
        Vec3 cam = event.getCamera().position();
        camX = cam.x;
        camY = cam.y;
        camZ = cam.z;
        partial = event.getDeltaTracker().getGameTimeDeltaPartialTick(false);
    }

    private static final SubmitNodeCollector.CustomGeometryRenderer GLOW_PASS = (pose, buffer) -> draw(buffer, true);
    private static final SubmitNodeCollector.CustomGeometryRenderer BLEND_PASS = (pose, buffer) -> draw(buffer, false);

    static void onSubmit(SubmitCustomGeometryEvent event) {
        if (!anyLive()) {
            return;
        }
        PoseStack poseStack = event.getPoseStack();
        SubmitNodeCollector collector = event.getSubmitNodeCollector();
        // alpha-blended parts first (dark rims, scorch) so the glow lands on top when the batches are drawn in order
        collector.submitCustomGeometry(poseStack, VfxRender.MESH_BLEND, BLEND_PASS);
        collector.submitCustomGeometry(poseStack, VfxRender.meshGlow(), GLOW_PASS);
    }

    private static void draw(VertexConsumer b, boolean glowPass) {
        float now = clock + partial;
        for (Decal d : DECALS) {
            if (d.live && d.glow == glowPass) {
                drawDecal(b, d, now);
            }
        }
        for (Ring r : RINGS) {
            if (r.live) {
                drawRing(b, r, now, glowPass);
            }
        }
        for (Arc a : ARCS) {
            if (a.live) {
                drawArc(b, a, now, glowPass);
            }
        }
        for (Beam bm : BEAMS) {
            if (bm.live) {
                drawBeam(b, bm, now, glowPass);
            }
        }
        for (Ribbon r : RIBBONS) {
            if (r.live && r.count > 0) {
                drawRibbon(b, r, now, glowPass);
            }
        }
    }

    // ------------------------------------------------------------------------------------------------ drawing helpers

    private static void vtx(VertexConsumer b, double x, double y, double z, float u, float v, int argb) {
        b.addVertex((float) (x - camX), (float) (y - camY), (float) (z - camZ)).setUv(u, v).setColor(argb).setLight(LIGHT);
    }

    private static int argb(int rgb, float a) {
        int ai = (int) (Math.clamp(a, 0f, 1f) * 255f);
        return (ai << 24) | (rgb & 0xFFFFFF);
    }

    private static boolean far(double x, double y, double z) {
        double dx = x - camX, dy = y - camY, dz = z - camZ;
        return dx * dx + dy * dy + dz * dz > DRAW_DISTANCE * DRAW_DISTANCE;
    }

    // scratch for the camera-facing side vector
    private static float sideX, sideY, sideZ;

    /** Unit vector at right angles to the tangent and the view ray at (x, y, z); left in sideX/Y/Z. */
    private static void faceSide(double x, double y, double z, float tx, float ty, float tz) {
        float cx = (float) (camX - x), cy = (float) (camY - y), cz = (float) (camZ - z);
        float sx = ty * cz - tz * cy;
        float sy = tz * cx - tx * cz;
        float sz = tx * cy - ty * cx;
        float len = Mth.sqrt(sx * sx + sy * sy + sz * sz);
        if (len < 1.0e-5f) {
            sideX = 1;
            sideY = 0;
            sideZ = 0;
        } else {
            sideX = sx / len;
            sideY = sy / len;
            sideZ = sz / len;
        }
    }

    // ------------------------------------------------------------------------------------------------ ribbon

    // Catmull-Rom sample scratch
    private static double crX, crY, crZ;

    private static void catmull(Ribbon r, int i, float t) {
        int n = r.count;
        int i0 = Math.max(0, i - 1), i1 = i, i2 = Math.min(n - 1, i + 1), i3 = Math.min(n - 1, i + 2);
        float t2 = t * t, t3 = t2 * t;
        float a0 = -0.5f * t3 + t2 - 0.5f * t;
        float a1 = 1.5f * t3 - 2.5f * t2 + 1f;
        float a2 = -1.5f * t3 + 2f * t2 + 0.5f * t;
        float a3 = 0.5f * t3 - 0.5f * t2;
        crX = a0 * r.px[i0] + a1 * r.px[i1] + a2 * r.px[i2] + a3 * r.px[i3];
        crY = a0 * r.py[i0] + a1 * r.py[i1] + a2 * r.py[i2] + a3 * r.py[i3];
        crZ = a0 * r.pz[i0] + a1 * r.pz[i1] + a2 * r.pz[i2] + a3 * r.pz[i3];
    }

    private static final int SUB = 4;
    private static final int MAX_SAMPLES = Ribbon.MAX_POINTS * SUB + 2;
    private static final double[] SX = new double[MAX_SAMPLES], SY = new double[MAX_SAMPLES], SZ = new double[MAX_SAMPLES];
    private static final float[] SA = new float[MAX_SAMPLES], SW = new float[MAX_SAMPLES], SU = new float[MAX_SAMPLES];

    private static void drawRibbon(VertexConsumer b, Ribbon r, float now, boolean glowPass) {
        if (far(r.px[r.count - 1], r.py[r.count - 1], r.pz[r.count - 1])) {
            return;
        }
        // 1. samples: spline through the points, plus the interpolated head of an attached ribbon
        int n = 0;
        int shown = r.count;
        if (r.fixed && r.reveal > 0) {
            shown = Math.max(2, Math.min(r.count, (int) Math.ceil(r.count * Math.min(1f, (r.age + partial) / r.reveal))));
        }
        for (int i = 0; i < shown - 1 && n < MAX_SAMPLES - 2; i++) {
            for (int s = 0; s < SUB; s++) {
                catmull(r, i, s / (float) SUB);
                SX[n] = crX;
                SY[n] = crY;
                SZ[n] = crZ;
                SA[n] = r.pt[i] + (r.pt[Math.min(r.count - 1, i + 1)] - r.pt[i]) * s / SUB;
                n++;
            }
        }
        SX[n] = r.px[shown - 1];
        SY[n] = r.py[shown - 1];
        SZ[n] = r.pz[shown - 1];
        SA[n] = r.pt[shown - 1];
        n++;
        if (r.follow != null && !r.fixed) {
            Entity e = r.follow;
            SX[n] = Mth.lerp(partial, e.xo, e.getX()) + r.ox;
            SY[n] = Mth.lerp(partial, e.yo, e.getY()) + r.oy;
            SZ[n] = Mth.lerp(partial, e.zo, e.getZ()) + r.oz;
            SA[n] = now;
            n++;
        }
        if (n < 2) {
            return;
        }
        // 2. per-sample alpha (age), width (taper from head to tail) and U (distance along)
        float fade = r.fixed ? 1f - VfxTune.ease(VfxTune.IN_CUBIC, Math.clamp((r.age + partial) / r.life, 0f, 1f)) : 1f;
        float dist = 0f;
        for (int i = n - 1; i >= 0; i--) {
            if (i < n - 1) {
                double dx = SX[i + 1] - SX[i], dy = SY[i + 1] - SY[i], dz = SZ[i + 1] - SZ[i];
                dist += (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
            }
            float life = r.fixed ? 0f : Math.clamp((now - SA[i]) / r.pointLife, 0f, 1f);
            float along = (float) i / (n - 1);       // 0 tail .. 1 head
            SA[i] = (1f - life) * (1f - life) * fade * Math.min(1f, along * 3f + 0.15f);
            SW[i] = r.width * (r.fixed ? 1f - 0.5f * along : (0.25f + 0.75f * along) * (1f - 0.6f * life));
            SU[i] = dist / Math.max(0.3f, r.width * 4f) - now * r.scroll;
        }
        if (glowPass) {
            strip(b, n, 1f, r.mid, r.alpha, r.band, r);
            strip(b, n, 0.38f, r.core, r.alpha, BAND_SOFT, r);
        } else if (r.rim >= 0) {
            strip(b, n, 1.45f, r.rim, r.alpha * 0.8f, BAND_SOFT, r);
        }
    }

    private static void strip(VertexConsumer b, int n, float widthMul, int color, float alpha, int band, Ribbon r) {
        float v0 = bandV0(band), v1 = bandV1(band);
        boolean fixedSide = r.sx != 0f || r.sy != 0f || r.sz != 0f;
        for (int i = 0; i < n - 1; i++) {
            float a0 = SA[i] * alpha, a1 = SA[i + 1] * alpha;
            if (a0 <= 0.01f && a1 <= 0.01f) {
                continue;
            }
            float tx = (float) (SX[i + 1] - SX[i]), ty = (float) (SY[i + 1] - SY[i]), tz = (float) (SZ[i + 1] - SZ[i]);
            float s0x, s0y, s0z;
            if (fixedSide) {
                s0x = r.sx;
                s0y = r.sy;
                s0z = r.sz;
            } else {
                faceSide(SX[i], SY[i], SZ[i], tx, ty, tz);
                s0x = sideX;
                s0y = sideY;
                s0z = sideZ;
            }
            float w0 = SW[i] * widthMul, w1 = SW[i + 1] * widthMul;
            int c0 = argb(color, a0), c1 = argb(color, a1);
            vtx(b, SX[i] - s0x * w0, SY[i] - s0y * w0, SZ[i] - s0z * w0, SU[i], v0, c0);
            vtx(b, SX[i] + s0x * w0, SY[i] + s0y * w0, SZ[i] + s0z * w0, SU[i], v1, c0);
            vtx(b, SX[i + 1] + s0x * w1, SY[i + 1] + s0y * w1, SZ[i + 1] + s0z * w1, SU[i + 1], v1, c1);
            vtx(b, SX[i + 1] - s0x * w1, SY[i + 1] - s0y * w1, SZ[i + 1] - s0z * w1, SU[i + 1], v0, c1);
        }
    }

    // ------------------------------------------------------------------------------------------------ beam

    private static void drawBeam(VertexConsumer b, Beam bm, float now, boolean glowPass) {
        if (far(bm.x, bm.y, bm.z) && far(bm.ex, bm.ey, bm.ez)) {
            return;
        }
        float t = bm.age + partial;
        float grow = VfxTune.ease(VfxTune.OUT_BACK, t / bm.grow);
        float tail = bm.life * 0.7f;
        float shrink = t < tail ? 1f : 1f - VfxTune.ease(VfxTune.IN_CUBIC, (t - tail) / (bm.life - tail));
        float pulse = 1f + 0.08f * Mth.sin(now * 1.9f);
        float w = bm.width * Math.max(0f, grow) * shrink * pulse;
        if (w <= 0.005f) {
            return;
        }
        float fadeA = Math.min(1f, shrink * 1.5f);
        if (glowPass) {
            beamStrip(b, bm, w * 2.4f, bm.mid, bm.alpha * 0.28f * fadeA, BAND_SOFT, 0f, now);        // halo
            beamStrip(b, bm, w, bm.mid, bm.alpha * fadeA, bm.band, bm.scroll, now);                // body
            beamStrip(b, bm, w * 0.42f, bm.core, bm.alpha * fadeA, BAND_SOFT, 0f, now);             // hot core
        } else if (bm.rim >= 0) {
            beamStrip(b, bm, w * 1.35f, bm.rim, bm.alpha * 0.85f * fadeA, BAND_SOFT, 0f, now);
        }
    }

    private static void beamStrip(VertexConsumer b, Beam bm, float w, int color, float alpha, int band, float scroll, float now) {
        double dx = bm.ex - bm.x, dy = bm.ey - bm.y, dz = bm.ez - bm.z;
        double len = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (len < 1.0e-3) {
            return;
        }
        float tx = (float) (dx / len), ty = (float) (dy / len), tz = (float) (dz / len);
        int segs = Math.max(1, Math.min(16, (int) (len / 4)));
        float v0 = bandV0(band), v1 = bandV1(band);
        float uPerBlock = 1f / Math.max(0.5f, w * 6f);
        int c = argb(color, alpha);
        for (int i = 0; i < segs; i++) {
            double f0 = (double) i / segs, f1 = (double) (i + 1) / segs;
            double x0 = bm.x + dx * f0, y0 = bm.y + dy * f0, z0 = bm.z + dz * f0;
            double x1 = bm.x + dx * f1, y1 = bm.y + dy * f1, z1 = bm.z + dz * f1;
            // taper the two ends a little so the beam has a muzzle and a cap rather than square ends
            float e0 = endTaper(f0), e1 = endTaper(f1);
            faceSide(x0, y0, z0, tx, ty, tz);
            float ax = sideX, ay = sideY, az = sideZ;
            faceSide(x1, y1, z1, tx, ty, tz);
            float u0 = (float) (len * f0) * uPerBlock - now * scroll, u1 = (float) (len * f1) * uPerBlock - now * scroll;
            vtx(b, x0 - ax * w * e0, y0 - ay * w * e0, z0 - az * w * e0, u0, v0, c);
            vtx(b, x0 + ax * w * e0, y0 + ay * w * e0, z0 + az * w * e0, u0, v1, c);
            vtx(b, x1 + sideX * w * e1, y1 + sideY * w * e1, z1 + sideZ * w * e1, u1, v1, c);
            vtx(b, x1 - sideX * w * e1, y1 - sideY * w * e1, z1 - sideZ * w * e1, u1, v0, c);
        }
    }

    private static float endTaper(double f) {
        double m = Math.min(f, 1 - f);
        return (float) (0.55 + 0.45 * Math.min(1.0, m * 12));
    }

    // ------------------------------------------------------------------------------------------------ ring

    private static final int RING_SEGMENTS = 40;

    private static void drawRing(VertexConsumer b, Ring r, float now, boolean glowPass) {
        if (far(r.x, r.y, r.z)) {
            return;
        }
        float t = Math.clamp((r.age + partial) / r.life, 0f, 1f);
        float radius = Mth.lerp(VfxTune.ease(r.ease, t), r.r0, r.r1);
        float w = r.width * (1f - 0.55f * t);
        float a = r.alpha * (t < 0.55f ? 1f : 1f - VfxTune.ease(VfxTune.SMOOTH, (t - 0.55f) / 0.45f));
        // plane axes
        float ax, ay, az;
        if (Math.abs(r.ny) > 0.9f) {
            ax = 1;
            ay = 0;
            az = 0;
        } else {
            ax = 0;
            ay = 1;
            az = 0;
        }
        // e1 = normalize(a x n), e2 = n x e1
        float e1x = ay * r.nz - az * r.ny, e1y = az * r.nx - ax * r.nz, e1z = ax * r.ny - ay * r.nx;
        float l1 = Mth.sqrt(e1x * e1x + e1y * e1y + e1z * e1z);
        e1x /= l1;
        e1y /= l1;
        e1z /= l1;
        float e2x = r.ny * e1z - r.nz * e1y, e2y = r.nz * e1x - r.nx * e1z, e2z = r.nx * e1y - r.ny * e1x;
        if (glowPass) {
            annulus(b, r, e1x, e1y, e1z, e2x, e2y, e2z, radius + w * 0.15f, Math.max(0f, radius - w), r.lead, a, BAND_EDGE, now);
        } else if (r.trail >= 0) {
            annulus(b, r, e1x, e1y, e1z, e2x, e2y, e2z, Math.max(0f, radius - w * 0.8f), Math.max(0f, radius - w * 2.4f), r.trail,
                    a * 0.5f, BAND_SOFT, now);
        }
    }

    private static void annulus(VertexConsumer b, Ring r, float e1x, float e1y, float e1z, float e2x, float e2y, float e2z,
                                float outer, float inner, int color, float alpha, int band, float now) {
        if (outer <= inner) {
            return;
        }
        float v0 = bandV0(band), v1 = bandV1(band);
        int c = argb(color, alpha);
        float uScale = Math.max(1f, outer * 0.9f);
        for (int i = 0; i < RING_SEGMENTS; i++) {
            float a0 = Mth.TWO_PI * i / RING_SEGMENTS, a1 = Mth.TWO_PI * (i + 1) / RING_SEGMENTS;
            float c0 = Mth.cos(a0), s0 = Mth.sin(a0), c1 = Mth.cos(a1), s1 = Mth.sin(a1);
            float u0 = (float) i / RING_SEGMENTS * uScale, u1 = (float) (i + 1) / RING_SEGMENTS * uScale;
            double ox0 = (e1x * c0 + e2x * s0), oy0 = (e1y * c0 + e2y * s0), oz0 = (e1z * c0 + e2z * s0);
            double ox1 = (e1x * c1 + e2x * s1), oy1 = (e1y * c1 + e2y * s1), oz1 = (e1z * c1 + e2z * s1);
            vtx(b, r.x + ox0 * outer, r.y + oy0 * outer, r.z + oz0 * outer, u0, v0, c);
            vtx(b, r.x + ox0 * inner, r.y + oy0 * inner, r.z + oz0 * inner, u0, v1, c);
            vtx(b, r.x + ox1 * inner, r.y + oy1 * inner, r.z + oz1 * inner, u1, v1, c);
            vtx(b, r.x + ox1 * outer, r.y + oy1 * outer, r.z + oz1 * outer, u1, v0, c);
        }
    }

    // ------------------------------------------------------------------------------------------------ arc

    private static final int ARC_SEGMENTS = 24;

    private static void drawArc(VertexConsumer b, Arc a, float now, boolean glowPass) {
        if (far(a.x, a.y, a.z)) {
            return;
        }
        float t = a.age + partial;
        float head = a.span * VfxTune.ease(VfxTune.OUT_QUART, t / a.sweep);
        float after = Math.clamp((t - a.sweep) / Math.max(1f, a.life - a.sweep), 0f, 1f);
        float alpha = a.alpha * (1f - VfxTune.ease(VfxTune.IN_CUBIC, after));
        // the trailing end of the arc catches up as it fades: the slash thins from the tail toward the head
        float tailStart = head * VfxTune.ease(VfxTune.SMOOTH, after) * 0.85f;
        if (head - tailStart < 1.0e-3f || alpha <= 0.01f) {
            return;
        }
        if (glowPass) {
            arcBand(b, a, tailStart, head, a.radius + a.width * 0.2f, a.radius - a.width, a.mid, alpha, BAND_ARC);
            arcBand(b, a, tailStart, head, a.radius + a.width * 0.12f, a.radius - a.width * 0.35f, a.core, alpha, BAND_SOFT);
        } else if (a.rim >= 0) {
            arcBand(b, a, tailStart, head, a.radius + a.width * 0.45f, a.radius - a.width * 1.25f, a.rim, alpha * 0.85f, BAND_SOFT);
        }
    }

    private static void arcBand(VertexConsumer b, Arc a, float from, float to, float outer, float inner, int color, float alpha, int band) {
        float v0 = bandV0(band), v1 = bandV1(band);
        inner = Math.max(0f, inner);
        for (int i = 0; i < ARC_SEGMENTS; i++) {
            float f0 = (float) i / ARC_SEGMENTS, f1 = (float) (i + 1) / ARC_SEGMENTS;
            float t0 = from + (to - from) * f0, t1 = from + (to - from) * f1;
            // brightest at the head, tapering in width and alpha toward the tail
            float k0 = 0.15f + 0.85f * f0, k1 = 0.15f + 0.85f * f1;
            float mid0 = (outer + inner) * 0.5f, mid1 = mid0;
            float half0 = (outer - inner) * 0.5f * (0.35f + 0.65f * f0), half1 = (outer - inner) * 0.5f * (0.35f + 0.65f * f1);
            float c0 = Mth.cos(t0), s0 = Mth.sin(t0), c1 = Mth.cos(t1), s1 = Mth.sin(t1);
            float d0x = a.ux * c0 + a.vx * s0, d0y = a.uy * c0 + a.vy * s0, d0z = a.uz * c0 + a.vz * s0;
            float d1x = a.ux * c1 + a.vx * s1, d1y = a.uy * c1 + a.vy * s1, d1z = a.uz * c1 + a.vz * s1;
            int col0 = argb(color, alpha * k0), col1 = argb(color, alpha * k1);
            vtx(b, a.x + d0x * (mid0 + half0), a.y + d0y * (mid0 + half0), a.z + d0z * (mid0 + half0), f0 * 2f, v0, col0);
            vtx(b, a.x + d0x * (mid0 - half0), a.y + d0y * (mid0 - half0), a.z + d0z * (mid0 - half0), f0 * 2f, v1, col0);
            vtx(b, a.x + d1x * (mid1 - half1), a.y + d1y * (mid1 - half1), a.z + d1z * (mid1 - half1), f1 * 2f, v1, col1);
            vtx(b, a.x + d1x * (mid1 + half1), a.y + d1y * (mid1 + half1), a.z + d1z * (mid1 + half1), f1 * 2f, v0, col1);
        }
    }

    // ------------------------------------------------------------------------------------------------ decal

    private static void drawDecal(VertexConsumer b, Decal d, float now) {
        if (far(d.x, d.y, d.z)) {
            return;
        }
        float t = Math.clamp((d.age + partial) / d.life, 0f, 1f);
        float a = d.alpha * Math.min(1f, t * 12f) * (t < 0.5f ? 1f : 1f - VfxTune.ease(VfxTune.SMOOTH, (t - 0.5f) / 0.5f));
        if (a <= 0.01f) {
            return;
        }
        float s = d.size * (0.85f + 0.15f * VfxTune.ease(VfxTune.OUT_CUBIC, t * 4f));
        float c = Mth.cos(d.rot) * s, sn = Mth.sin(d.rot) * s;
        float u0 = (d.kind * 64 + 2) / 256f, u1 = (d.kind * 64 + 62) / 256f, v0 = 162 / 256f, v1 = 222 / 256f;
        int col = argb(d.color, a);
        double y = d.y + 0.015;
        vtx(b, d.x - c + sn, y, d.z - sn - c, u0, v0, col);
        vtx(b, d.x - c - sn, y, d.z - sn + c, u0, v1, col);
        vtx(b, d.x + c - sn, y, d.z + sn + c, u1, v1, col);
        vtx(b, d.x + c + sn, y, d.z + sn - c, u1, v0, col);
    }

    private VfxMesh() {
    }
}
