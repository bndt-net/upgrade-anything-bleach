package com.bleachmod.client.vfx;

import static com.bleachmod.client.vfx.VfxSpawn.RAND;
import static com.bleachmod.client.vfx.VfxSpawn.range;

import java.util.function.Supplier;

import com.bleachmod.vfx.VfxParticles;

import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;

/**
 * The effect graph: every effect is data (an {@link Effect} of particle layers {@link P} and mesh layers {@link M}),
 * written once in {@code tools/vfx/vfx_defs.py} and generated into {@link VfxGraphData}. The same definitions drive the
 * offline previewer ({@code tools/vfx/preview_vfx.py}), which implements the same rules; keep the two in step.
 * <p>Local frame of an instance: F = its direction (or +Z), S = horizontal side (-F.z, 0, F.x) normalised, U = world up,
 * U2 = S x F (up relative to F). Offsets {@code at(x, y, z)} are x along S, y along U, z along F. Positions, radii, sizes
 * and speeds are multiplied by the instance scale; ticks are not.
 */
final class VfxGraph {
    // ------------------------------------------------------------------------------------------------ vocabulary
    static final int POINT = 0, SPHERE = 1, RING = 2, DISC = 3, LINE = 4, CONE = 5, PRING = 6, BOX = 7;
    static final int FIX = 0, RANDF = 1, AGE = 2, LOOP = 3, OPEN = 4;
    /** Colour codes: >= 0 literal 0xRRGGBB; these are resolved against the instance colour (or the effect's). */
    static final int NONE = -1, C = -2, C_DARK = -3, C_LIGHT = -4, C_DEEP = -5, C_CORE = -6;
    static final int MRING = 0, MBEAM = 1, MARC = 2, MDECAL = 3, MLASH = 4, MRIBBON = 5, MFLASH = 6, MPRESS = 7;
    // pass 4: a world-space crescent blade, a spiral ribbon, a rim-lit dome, and the beat layers (screen treatment,
    // sound, camera shake, FOV punch, big-moment shape) that let an effect place its punctuation on any tick
    static final int MBLADE = 8, MHELIX = 9, MDOME = 10, MSCREEN = 11, MSOUND = 12, MSHAKE = 13, MFOV = 14, MBIG = 15;

    @SuppressWarnings("unchecked")
    static final Supplier<SimpleParticleType>[] SPRITES = new Supplier[] {VfxParticles.WISP, VfxParticles.MOTE, VfxParticles.CRESCENT,
            VfxParticles.RING, VfxParticles.SHARD, VfxParticles.EMBER, VfxParticles.SPARK, VfxParticles.DUST, VfxParticles.STREAK,
            VfxParticles.BUTTERFLY, VfxParticles.RIFT, VfxParticles.GLOW, VfxParticles.SHOJI, VfxParticles.SWORD, VfxParticles.SILHOUETTE,
            VfxParticles.PETAL, VfxParticles.FLAKE, VfxParticles.FLAME, VfxParticles.BOLT, VfxParticles.BURST, VfxParticles.WING,
            VfxParticles.CREST, VfxParticles.PAPER, VfxParticles.VEIN, VfxParticles.STITCH, VfxParticles.ICEWING,
            VfxParticles.PETAL2, VfxParticles.BLADE, VfxParticles.SEGMENT, VfxParticles.HITMARK,
            VfxParticles.HOLLOWMARK};

    // ------------------------------------------------------------------------------------------------ data

    /** One effect: length in ticks, particle budget, default colour, layers, camera moments. */
    static final class Effect {
        final String id;
        int length;
        int budget;
        int color;
        /** Restarts at age 0 while kept alive (continuous effects). */
        boolean loop;
        /** Without a followed entity, the origin travels along its direction by the direction's length each tick. */
        boolean moving;
        float shake, shakeRadius;
        int shakeTicks;
        boolean shakeSelf;
        float fov;
        int fovTicks;
        boolean fovSelf;
        /**
         * A charge's release tick: the wind-up is ticks 0 to this, the release beat is this tick. Played through
         * {@link VfxTimeline#playCharge} with a wind-up of another length, ticks 0 to this are stretched to fit. 0 = none.
         */
        int charge;
        P[] p = new P[0];
        M[] m = new M[0];

        Effect(String id, int length, int budget, int color) {
            this.id = id;
            this.length = length;
            this.budget = budget;
            this.color = color;
        }

        Effect loop() {
            loop = true;
            return this;
        }

        Effect moving() {
            moving = true;
            return this;
        }

        Effect charge(int releaseTick) {
            charge = releaseTick;
            return this;
        }

        Effect shake(float degrees, float radius, int ticks, boolean self) {
            shake = degrees;
            shakeRadius = radius;
            shakeTicks = ticks;
            shakeSelf = self;
            return this;
        }

        Effect fov(float fraction, int ticks, boolean self) {
            fov = fraction;
            fovTicks = ticks;
            fovSelf = self;
            return this;
        }

        Effect layers(P... layers) {
            p = layers;
            return this;
        }

        Effect meshes(M... layers) {
            m = layers;
            return this;
        }
    }

    /** A particle emitter layer. */
    static final class P {
        int t0, t1 = 1, every = 1;
        float n = 1f, rate;
        boolean primary = true, reduced, noFirst, onlyFirst, fixedSize, follow, body, end, ground, face, flip, glow, bright, rollRand;
        /** A looping flipbook starts on a random frame, so a flock of petals does not tumble in step. */
        boolean phase;
        /** Looping effects: {@code once} plays only in the first cycle (an opening), {@code later} only after it. */
        boolean once, later;
        /** {@code attract} pulls toward the far end of the direction (its length) instead of the emission point. */
        boolean home;
        /**
         * A charge's orb: the size is picked at emission from how far the wind-up has run ({@code size0} at tick 0 to
         * {@code size1} at the release, eased), and held for the particle's short life; emitted every tick it swells.
         */
        boolean swell;
        int sprite = 11, fmode = FIX, fidx, fcount = 1, fticks = 4;
        int shape = POINT;
        float r0, r1, h0, h1, l0, l1, cone, twist = -1f;
        boolean even;
        float ax, ay, az;
        float v0, v1, vu0, vu1, vf0, vf1, vt0, vt1, vj;
        float drag = 1f, grav, curl, attract, orbit, orbitR, orbitRise;
        int life0 = 10, life1 = 10;
        float size0 = 0.2f, size1 = 0.2f;
        int ease = VfxTune.LINEAR;
        int colA = VfxTune.WHITE, colB = Integer.MIN_VALUE;
        float alpha = 1f, fin = 0.1f, fout = 0.4f;
        int facing = BleachParticle.FACE_CAMERA;
        float yaw, spin, roll;

        P t(int a, int b) { t0 = a; t1 = b; return this; }
        P every(int k) { every = Math.max(1, k); return this; }
        P n(float k) { n = k; return this; }
        P rate(float k) { rate = k; return this; }
        P sec() { primary = false; return this; }
        P reduced() { reduced = true; return this; }
        P noFirst() { noFirst = true; return this; }
        P onlyFirst() { onlyFirst = true; return this; }
        P once() { once = true; return this; }
        P later() { later = true; return this; }
        P home() { home = true; return this; }
        P swell() { swell = true; return this; }
        /** Sizes are not multiplied by the instance scale (when scale means a radius, e.g. the petal storm). */
        P fixedSize() { fixedSize = true; return this; }
        P spr(int s, int mode, int idx, int count, int ticks) { sprite = s; fmode = mode; fidx = idx; fcount = count; fticks = ticks; return this; }
        P shape(int s, float a, float b) { shape = s; r0 = a; r1 = b; return this; }
        P h(float a, float b) { h0 = a; h1 = b; return this; }
        P l(float a, float b) { l0 = a; l1 = b; return this; }
        P cone(float degrees) { cone = degrees * Mth.DEG_TO_RAD; return this; }
        P even(float twistDegrees) { even = true; twist = twistDegrees * Mth.DEG_TO_RAD; return this; }
        P at(float x, float y, float z) { ax = x; ay = y; az = z; return this; }
        P ground() { ground = true; return this; }
        P face() { face = true; return this; }
        P end() { end = true; return this; }
        P v(float a, float b) { v0 = a; v1 = b; return this; }
        P vu(float a, float b) { vu0 = a; vu1 = b; return this; }
        P vf(float a, float b) { vf0 = a; vf1 = b; return this; }
        P vt(float a, float b) { vt0 = a; vt1 = b; return this; }
        P vj(float j) { vj = j; return this; }
        P drag(float d) { drag = d; return this; }
        P grav(float g) { grav = g; return this; }
        P curl(float c) { curl = c; return this; }
        P attract(float k) { attract = k; return this; }
        P orbit(float speed, float radiusVel, float rise) { orbit = speed; orbitR = radiusVel; orbitRise = rise; return this; }
        P follow() { follow = true; return this; }
        /** Follow the body in its own frame and face with it ({@link BleachParticle#FACE_BODY}); {@code yaw} turns the plane. */
        P body(float yawDegrees) { follow = true; body = true; facing = BleachParticle.FACE_BODY; yaw = yawDegrees; return this; }
        P flip() { flip = true; return this; }
        P phase() { phase = true; return this; }
        P life(int a, int b) { life0 = a; life1 = b; return this; }
        P size(float a, float b, int e) { size0 = a; size1 = b; ease = e; return this; }
        P col(int a, int b) { colA = a; colB = b; return this; }
        P a(float peak, float in, float out) { alpha = peak; fin = in; fout = out; return this; }
        P glow() { glow = true; return this; }
        P bright() { bright = true; return this; }
        P facing(int f) { facing = f; return this; }
        P roll(boolean random, float start, float spinPerTick) { rollRand = random; roll = start * Mth.DEG_TO_RAD; spin = spinPerTick; return this; }
    }

    /** A mesh layer, fired once at tick {@link #t0}. */
    static final class M {
        final int type;
        int t0, life = 20, ease = VfxTune.OUT_CUBIC, grow = 2, sweep = 4, decal, band = VfxMesh.BAND_NOISE, reveal = 3;
        float r0, r1 = 1f, w = 0.3f, len, span = 150f, roll, alpha = 1f, scroll = 0.6f, pointLife = 6f;
        int colA = C, colB = VfxTune.WHITE, colC = NONE;
        float ax, ay, az;
        float rollJitter;
        boolean primary = true, reduced, ground, normalDir, vertical, glow = true, follow;
        /** Blade: the arc's centre (not its apex) sits on the origin. Shake / FOV: only for the player the effect is on. */
        boolean pivot, self;
        /** Held and looping effects restart at age 0 again and again: fire only the first time (launch sounds, screen beats). */
        boolean once;
        /** Not drawn for the wielder's own first-person view (a pillar or sheet the camera would stand inside). */
        boolean noFirst;
        /** Helix: whole turns over its length. */
        float turns = 1f;
        /** Screen treatment ({@link VfxScreen}) or big-moment shape ({@link VfxBigMoment}); big-moment flags. */
        int fxKind, flags;
        /** Sound: the mod's own ({@code bleachmod:technique.*}) or a vanilla sound event id, volume and pitch. */
        String snd;
        float vol = 1f, pitch = 1f;

        M(int type) { this.type = type; }

        M once() { once = true; return this; }
        M noFirst() { noFirst = true; return this; }
        M pivot() { pivot = true; return this; }
        M self() { self = true; return this; }
        M turns(float k) { turns = k; return this; }
        M fx(int kind) { fxKind = kind; return this; }
        M flags(int f) { flags = f; return this; }
        M snd(String id, float volume, float pitchMul) { snd = id; vol = volume; pitch = pitchMul; return this; }

        M t(int a) { t0 = a; return this; }
        M life(int l) { life = l; return this; }
        M r(float a, float b) { r0 = a; r1 = b; return this; }
        M ease(int e) { ease = e; return this; }
        M w(float k) { w = k; return this; }
        M len(float k) { len = k; return this; }
        M col(int a, int b, int c) { colA = a; colB = b; colC = c; return this; }
        M alpha(float k) { alpha = k; return this; }
        M at(float x, float y, float z) { ax = x; ay = y; az = z; return this; }
        M ground() { ground = true; return this; }
        M normalDir() { normalDir = true; return this; }
        M span(float degrees) { span = degrees; return this; }
        M sweep(int ticks) { sweep = ticks; return this; }
        M roll(float degrees, float jitter) { roll = degrees; rollJitter = jitter; return this; }
        /** Beams and arcs point straight up instead of along the direction. */
        M vertical() { vertical = true; return this; }
        M grow(int ticks) { grow = ticks; return this; }
        M band(int b) { band = b; return this; }
        M scroll(float s) { scroll = s; return this; }
        M decal(int kind) { decal = kind; return this; }
        M blend() { glow = false; return this; }
        M reveal(int ticks) { reveal = ticks; return this; }
        M points(float ticks) { pointLife = ticks; return this; }
        M follow() { follow = true; return this; }
        M sec() { primary = false; return this; }
        M reduced() { reduced = true; return this; }
    }

    static Effect fx(String id, int length, int budget, int color) {
        return new Effect(id, length, budget, color);
    }

    static P p() {
        return new P();
    }

    static M m(int type) {
        return new M(type);
    }

    // ------------------------------------------------------------------------------------------------ running

    // local frame scratch (single client thread)
    private static float fx, fy, fz, sx, sz, u2x, u2y, u2z;

    private static void frame(VfxInstance e) {
        if (e.hasDir()) {
            fx = e.dx;
            fy = e.dy;
            fz = e.dz;
        } else if (e.follow != null) {
            float yaw = e.follow.getYRot() * Mth.DEG_TO_RAD;
            fx = -Mth.sin(yaw);
            fy = 0f;
            fz = Mth.cos(yaw);
        } else {
            fx = 0f;
            fy = 0f;
            fz = 1f;
        }
        float h = Mth.sqrt(fx * fx + fz * fz);
        if (h < 1.0e-4f) {
            sx = 1f;
            sz = 0f;
        } else {
            sx = -fz / h;
            sz = fx / h;
        }
        // U2 = S x F
        u2x = -sz * fy;
        u2y = sz * fx - sx * fz;
        u2z = sx * fy;
    }

    static int resolve(VfxInstance e, int code) {
        int c = e.color >= 0 ? e.color & 0xFFFFFF : e.effectColor;
        // Black energy (Bankai Getsuga, Cero Oscuras) is drawn as a dark body with a crimson glowing edge: glowing
        // layers take the edge colour, dark layers the colour itself, and the white-hot core goes dark.
        boolean dark = ((c >> 16) & 255) + ((c >> 8) & 255) + (c & 255) < 90;
        return switch (code) {
            case C -> dark ? VfxTune.DARK_EDGE : c;
            case C_DARK -> dark ? c : mix(c, 0x000000, 0.72f);
            case C_LIGHT -> dark ? mix(VfxTune.DARK_EDGE, 0xFFFFFF, 0.3f) : mix(c, 0xFFFFFF, 0.6f);
            case C_DEEP -> dark ? mix(VfxTune.DARK_EDGE, 0x000000, 0.4f) : mix(c, 0x000000, 0.35f);
            case C_CORE -> dark ? 0x000000 : VfxTune.WHITE;
            default -> code;
        };
    }

    static int mix(int a, int b, float t) {
        int r = (int) Mth.lerp(t, (a >> 16) & 255, (b >> 16) & 255);
        int g = (int) Mth.lerp(t, (a >> 8) & 255, (b >> 8) & 255);
        int bl = (int) Mth.lerp(t, a & 255, b & 255);
        return (r << 16) | (g << 8) | bl;
    }

    /** Runs every layer due at the instance's current age. */
    static void step(VfxInstance e) {
        Effect fxd = e.graph;
        frame(e);
        int age = e.age;
        for (M m : fxd.m) {
            if (m.t0 == age && (m.primary || e.secondary) && !(m.reduced && VfxConfig.reducedMotion()) && !(m.once && e.cycle > 0)
                    && !(m.noFirst && e.firstPerson)) {
                mesh(e, m);
            }
        }
        for (P p : fxd.p) {
            if (age < p.t0 || age >= p.t1 || ((age - p.t0) % p.every) != 0 || (!p.primary && !e.secondary)) {
                continue;
            }
            if ((p.reduced && VfxConfig.reducedMotion()) || (p.noFirst && e.firstPerson) || (p.onlyFirst && !e.firstPerson)
                    || (p.once && e.cycle > 0) || (p.later && e.cycle == 0)) {
                continue;
            }
            int k = p.rate > 0f ? e.take(p.rate * p.every) : e.n(p.n);
            if (p.rate <= 0f && p.n < 1f && RAND.nextFloat() >= p.n * e.density) {
                k = 0;
            }
            int emission = (age - p.t0) / p.every;
            for (int i = 0; i < k; i++) {
                if (!emit(e, p, i, k, emission)) {
                    return;
                }
            }
        }
    }

    // origin scratch
    private static double ox, oy, oz;

    private static void origin(VfxInstance e, float atx, float aty, float atz, boolean face, boolean end, boolean ground) {
        float s = e.scale;
        ox = e.x + (sx * atx + fx * atz) * s;
        oy = e.y + (aty + fy * atz) * s;
        oz = e.z + (sz * atx + fz * atz) * s;
        if (face) {
            oy += e.faceY() - e.y;
        }
        if (end) {
            float len = e.beamLength();
            ox += fx * len;
            oy += fy * len;
            oz += fz * len;
        }
        if (ground) {
            oy = groundBelow(ox, oy + 0.5, oz, 4) + 0.06;
        }
    }

    private static boolean emit(VfxInstance e, P p, int i, int k, int emission) {
        float s = e.scale;
        origin(e, p.ax, p.ay, p.az, p.face, p.end, p.ground);
        double cx = ox, cy = oy, cz = oz;
        // shape: offset (qx, qy, qz) and radial unit (rx, ry, rz); tangent (tx, tz) for horizontal shapes
        float qx = 0, qy = 0, qz = 0, rx, ry, rz, tx = 0, ty = 0, tz = 0;
        float r = range(p.r0, Math.max(p.r0, p.r1)) * s;
        float a = p.even ? Mth.TWO_PI * i / k + p.twist * emission : RAND.nextFloat() * Mth.TWO_PI;
        switch (p.shape) {
            case SPHERE -> {
                randUnit();
                rx = ux; ry = uy; rz = uz;
                qx = rx * r; qy = ry * r; qz = rz * r;
            }
            case RING, DISC -> {
                if (p.shape == DISC) {
                    r = Math.max(p.r0, p.r1) * s * Mth.sqrt(RAND.nextFloat());
                }
                rx = Mth.cos(a); ry = 0; rz = Mth.sin(a);
                qx = rx * r; qz = rz * r;
                qy = range(p.h0, p.h1) * s;
                tx = -rz; tz = rx;
            }
            case LINE -> {
                float f = p.even && k > 1 ? (float) i / (k - 1) : RAND.nextFloat();
                // a negative far end means "that fraction of the instance's direction length" (beams, lashes)
                float d = p.l1 < 0f ? f * -p.l1 * e.beamLength() : Mth.lerp(f, p.l0, p.l1) * s;
                rx = fx; ry = fy; rz = fz;
                qx = fx * d; qy = fy * d; qz = fz * d;
                randUnit();
                qx += ux * r; qy += uy * r; qz += uz * r;
            }
            case CONE -> {
                float ca = RAND.nextFloat() * Mth.TWO_PI;
                float spread = Mth.sqrt(RAND.nextFloat()) * Mth.sin(p.cone);
                rx = fx + (sx * Mth.cos(ca) + u2x * Mth.sin(ca)) * spread;
                ry = fy + u2y * Mth.sin(ca) * spread;
                rz = fz + (sz * Mth.cos(ca) + u2z * Mth.sin(ca)) * spread;
                float l = Mth.sqrt(rx * rx + ry * ry + rz * rz);
                rx /= l; ry /= l; rz /= l;
                qx = rx * r; qy = ry * r; qz = rz * r;
            }
            case PRING -> {
                float c = Mth.cos(a), sn = Mth.sin(a);
                rx = sx * c + u2x * sn; ry = u2y * sn; rz = sz * c + u2z * sn;
                qx = rx * r; qy = ry * r; qz = rz * r;
                // tangent = F x R
                tx = fy * rz - fz * ry; ty = fz * rx - fx * rz; tz = fx * ry - fy * rx;
            }
            case BOX -> {
                float side = range(p.r0, p.r1) * (RAND.nextBoolean() ? 1 : -1);
                float up = range(p.h0, p.h1);
                float fwd = range(p.l0, p.l1);
                qx = (sx * side + fx * fwd) * s; qy = (up + fy * fwd) * s; qz = (sz * side + fz * fwd) * s;
                rx = sx * Math.signum(side); ry = 0; rz = sz * Math.signum(side);
            }
            default -> {
                randUnit();
                rx = ux; ry = uy; rz = uz;
            }
        }
        double px = cx + qx, py = cy + qy, pz = cz + qz;
        BleachParticle b = VfxSpawn.at(e, SPRITES[p.sprite], px, py, pz);
        if (b == null) {
            return false;
        }
        // velocity
        float v = range(p.v0, p.v1) * s, vu = range(p.vu0, p.vu1) * s, vf = range(p.vf0, p.vf1) * s, vt = range(p.vt0, p.vt1) * s;
        double vx = rx * v + fx * vf + tx * vt, vy = ry * v + vu + fy * vf + ty * vt, vz = rz * v + fz * vf + tz * vt;
        if (p.vj > 0f) {
            vx += VfxSpawn.signed() * p.vj * s;
            vy += VfxSpawn.signed() * p.vj * s;
            vz += VfxSpawn.signed() * p.vj * s;
        }
        int life = range(p.life0, Math.max(p.life0, p.life1));
        // a stretched wind-up runs the graph at k graph ticks per client tick: the whole particle is re-timed with it
        float tr = e.stretched() ? e.rate : 1f;
        if (tr != 1f) {
            life = Math.max(1, Math.round(life / tr));
            vx *= tr;
            vy *= tr;
            vz *= tr;
        }
        switch (p.fmode) {
            case RANDF -> b.pickFrame(RAND.nextInt(Math.max(1, p.fcount)), p.fcount);
            case AGE -> b.animate(BleachParticle.ANIM_AGE, p.fcount, life);
            case LOOP -> {
                b.animate(BleachParticle.ANIM_LOOP, p.fcount, p.fticks);
                if (p.phase) {
                    b.animPhase(RAND.nextInt(Math.max(1, p.fcount * p.fticks)));
                }
            }
            case OPEN -> b.animate(BleachParticle.ANIM_OPEN, p.fcount, p.fticks);
            default -> b.pickFrame(p.fidx, p.fcount);
        }
        int ca = resolve(e, p.colA);
        int cb = p.colB == Integer.MIN_VALUE ? ca : resolve(e, p.colB);
        float ss = p.fixedSize ? 1f : s;
        if (p.swell) {
            float f = e.graph.charge > 0 ? Math.min(1f, e.age / (float) e.graph.charge) : 1f;
            float sz = Mth.lerp(VfxTune.ease(p.ease, f), p.size0, p.size1) * ss;
            b.life(life).size(sz, sz, VfxTune.LINEAR);
        } else {
            b.life(life).size(p.size0 * ss, p.size1 * ss, p.ease);
        }
        b.colors(ca, cb).alpha(p.alpha, p.fin, p.fout)
                .vel(vx, vy, vz).drag(tr == 1f ? p.drag : (float) Math.pow(p.drag, tr)).gravity(p.grav * s * tr * tr);
        if (p.curl != 0f) {
            b.curl(p.curl, RAND.nextFloat() * Mth.TWO_PI);
        }
        if (p.attract != 0f) {
            if (p.home) {
                // pulled to the far end of the direction (Devour: the remains into the eater's chest)
                origin(e, p.ax, p.ay, p.az, p.face, true, false);
                b.attract(ox, oy, oz, p.attract * tr * tr);
            } else {
                b.attract(cx, cy, cz, p.attract * tr * tr);
            }
        }
        if (p.orbit != 0f) {
            float rad = Mth.sqrt(qx * qx + qz * qz);
            b.orbit(cx, cz, rad, p.orbitR * s * tr, (float) Mth.atan2(qz, qx), p.orbit * tr, p.orbitRise * s * tr);
        }
        if (p.glow) {
            b.glow();
        } else if (p.bright) {
            b.bright();
        }
        b.face(p.facing == BleachParticle.FACE_BODY ? BleachParticle.FACE_BODY : p.facing);
        if (p.facing == BleachParticle.FACE_BODY) {
            b.dir(p.yaw, 0, 0);
        } else {
            b.dir(fx, fy, fz);
        }
        b.roll(p.roll + (p.rollRand ? RAND.nextFloat() * Mth.TWO_PI : 0f), p.spin);
        if (p.flip) {
            b.flipU = true;
        }
        // a charge carries everything it gathers with its caster until the release
        if ((p.follow || (e.aim && e.age < e.graph.charge)) && e.follow != null) {
            if (p.body) {
                // body frame offset: x right, y up, z back (the 'at' z is forward, so negate)
                b.bodyFollow(e.follow, p.ax * s, (py - e.follow.getY()), -p.az * s);
            } else if (!p.follow) {
                b.carriedBy(e.follow);
            } else {
                b.follow(e.follow);
            }
        }
        return true;
    }

    private static float ux, uy, uz;

    private static void randUnit() {
        float z = RAND.nextFloat() * 2f - 1f;
        float t = RAND.nextFloat() * Mth.TWO_PI;
        float rr = Mth.sqrt(1f - z * z);
        ux = rr * Mth.cos(t);
        uy = z;
        uz = rr * Mth.sin(t);
    }

    /** Graph ticks per client tick for the layer being run (a stretched charge's wind-up; else 1). */
    private static float tk = 1f;

    /** A duration in graph ticks as client ticks (re-timed in a stretched wind-up). */
    private static int L(int ticks) {
        return tk == 1f ? ticks : Math.max(1, Math.round(ticks / tk));
    }

    private static void mesh(VfxInstance e, M m) {
        tk = e.stretched() ? e.rate : 1f;
        float s = e.scale;
        origin(e, m.ax, m.ay, m.az, false, false, m.ground);
        if (m.vertical) {
            float ofx = fx, ofy = fy, ofz = fz;
            fx = 0f;
            fy = 1f;
            fz = 0f;
            u2x = -sz;
            u2y = 0f;
            u2z = sx;
            mesh2(e, m, s);
            fx = ofx;
            fy = ofy;
            fz = ofz;
            u2x = -sz * fy;
            u2y = sz * fx - sx * fz;
            u2z = sx * fy;
            return;
        }
        mesh2(e, m, s);
    }

    private static void mesh2(VfxInstance e, M m, float s) {
        int ca = resolve(e, m.colA), cb = m.colB == NONE ? NONE : resolve(e, m.colB), cc = m.colC == NONE ? NONE : resolve(e, m.colC);
        switch (m.type) {
            case MRING -> {
                if (m.normalDir) {
                    VfxMesh.ring(ox, oy, oz, fx, fy, fz, m.r0 * s, m.r1 * s, m.w * s, m.ease, L(m.life), ca, cc, m.alpha);
                } else {
                    VfxMesh.ring(ox, oy, oz, 0, 1, 0, m.r0 * s, m.r1 * s, m.w * s, m.ease, L(m.life), ca, cc, m.alpha);
                }
            }
            case MBEAM -> {
                float len = m.len > 0f ? m.len * s : e.beamLength();
                VfxMesh.Beam b = VfxMesh.beam(ox, oy, oz, ox + fx * len, oy + fy * len, oz + fz * len, m.w * s, L(m.life), L(m.grow), ca,
                        cb == NONE ? VfxTune.WHITE : cb, cc, m.alpha, m.band);
                if (b != null) {
                    b.scroll = m.scroll;
                }
            }
            case MARC -> {
                float roll = (m.roll + VfxSpawn.signed() * m.rollJitter) * Mth.DEG_TO_RAD;
                float cr = Mth.cos(roll), sr = Mth.sin(roll);
                // plane spanned by S' (S rolled about F by `roll`) and F; the arc is centred on F
                float px = sx * cr + u2x * sr, py = u2y * sr, pz = sz * cr + u2z * sr;
                float span = m.span * Mth.DEG_TO_RAD;
                float start = Mth.HALF_PI - span * 0.5f;
                // U = -S' rotated by `start` toward F; V = the direction of increasing angle
                float c0 = Mth.cos(start), s0 = Mth.sin(start);
                float uxx = -px * c0 + fx * s0, uyy = -py * c0 + fy * s0, uzz = -pz * c0 + fz * s0;
                float vxx = px * s0 + fx * c0, vyy = py * s0 + fy * c0, vzz = pz * s0 + fz * c0;
                VfxMesh.arc(ox, oy, oz, uxx, uyy, uzz, vxx, vyy, vzz, m.r1 * s, m.w * s, span, L(m.sweep), L(m.life), ca,
                        cb == NONE ? VfxTune.WHITE : cb, cc, m.alpha);
            }
            case MDECAL -> {
                double gy = groundBelow(ox, oy + 0.5, oz, 4);
                if (Math.abs(gy - (oy + 0.5)) < 1.0e-6 || oy - gy > 3) {
                    return;      // nothing solid under it
                }
                VfxMesh.decal(ox, gy, oz, m.r1 * s, RAND.nextFloat() * Mth.TWO_PI, m.decal, ca, m.alpha, m.glow, L(m.life));
            }
            case MLASH -> {
                float len = m.len > 0f ? m.len * s : e.beamLength();
                VfxMesh.Ribbon rb = VfxMesh.ribbon(m.w * s, L(m.life), ca, cb == NONE ? VfxTune.WHITE : cb, cc, m.alpha, m.band);
                if (rb == null) {
                    return;
                }
                rb.fixed = true;
                rb.owner = e;
                rb.reveal = L(m.reveal);
                rb.life = L(m.life);
                rb.feeding = false;
                int pts = VfxMesh.Ribbon.MAX_POINTS - 4;
                float phase = RAND.nextFloat() * Mth.TWO_PI;
                for (int i = 0; i < pts; i++) {
                    float f = (float) i / (pts - 1);
                    float wave = Mth.sin(f * 9f + phase) * 0.35f * s * Mth.sin(f * Mth.PI) * m.r1;
                    float lift = Mth.sin(f * 4f + phase * 0.5f) * 0.2f * s * Mth.sin(f * Mth.PI) * m.r1;
                    rb.push(ox + fx * len * f + sx * wave + u2x * lift, oy + fy * len * f + u2y * lift,
                            oz + fz * len * f + sz * wave + u2z * lift, VfxMesh.clock());
                }
            }
            case MRIBBON -> {
                if (e.ribbon != null && e.ribbon.live && e.ribbon.owner == e) {
                    return;      // a held or looping instance keeps its one ribbon across restarts
                }
                VfxMesh.Ribbon rb = VfxMesh.ribbon(m.w * s, m.pointLife, ca, cb == NONE ? VfxTune.WHITE : cb, cc, m.alpha, m.band);
                if (rb == null) {
                    return;
                }
                rb.scroll = m.scroll;
                rb.owner = e;
                if (m.normalDir) {
                    // a sheet: the side vector stays the horizontal side, so the trail is a flat swept band
                    rb.sx = sx;
                    rb.sz = sz;
                }
                if (e.follow != null) {
                    rb.follow = e.follow;
                    rb.ox = 0;
                    rb.oy = e.followMid ? e.follow.getBbHeight() * 0.5 : m.ay * s;
                    rb.oz = 0;
                }
                rb.push(ox, oy, oz, VfxMesh.clock());
                if (e.ribbon != null) {
                    e.ribbon.release();
                }
                e.ribbon = rb;
            }
            case MBLADE -> VfxMesh.blade(e, m, ox, oy, oz, fx, fy, fz, m.r0 * s, m.r1 * s, m.w * s, m.span * Mth.DEG_TO_RAD,
                    (m.roll + VfxSpawn.signed() * m.rollJitter) * Mth.DEG_TO_RAD, L(m.life), L(m.grow), m.ease, ca, cb == NONE ? VfxTune.WHITE : cb, cc,
                    m.alpha, m.pivot, m.follow);
            case MHELIX -> {
                VfxMesh.Ribbon rb = VfxMesh.ribbon(m.w * s, L(m.life), ca, cb == NONE ? VfxTune.WHITE : cb, cc, m.alpha, m.band);
                if (rb == null) {
                    return;
                }
                rb.fixed = true;
                rb.owner = e;
                rb.reveal = L(m.reveal);
                rb.life = L(m.life);
                rb.feeding = false;
                rb.scroll = m.scroll;
                int pts = VfxMesh.Ribbon.MAX_POINTS - 4;
                float len = m.len * s;
                float a0 = m.roll * Mth.DEG_TO_RAD;
                // the axis is up, or the direction when normalDir; the circle is spanned by S and (axis x S)
                float axx = m.normalDir ? fx : 0f, axy = m.normalDir ? fy : 1f, axz = m.normalDir ? fz : 0f;
                float bx = axy * sz, by = axz * sx - axx * sz, bz = -axy * sx;
                for (int i = 0; i < pts; i++) {
                    float f = (float) i / (pts - 1);
                    float ang = a0 + m.turns * Mth.TWO_PI * f;
                    float rad = Mth.lerp(f, m.r0, m.r1) * s;
                    float c = Mth.cos(ang) * rad, sn = Mth.sin(ang) * rad;
                    rb.push(ox + axx * len * f + sx * c + bx * sn, oy + axy * len * f + by * sn, oz + axz * len * f + sz * c + bz * sn,
                            VfxMesh.clock());
                }
            }
            case MDOME -> VfxMesh.dome(ox, oy, oz, m.r0 * s, m.r1 * s, m.ease, L(m.life), ca, cc, m.alpha, m.ground, m.glow);
            case MSCREEN -> VfxScreen.near(ox, oy, oz, m.r1 * Math.max(1f, s), e.local, m.fxKind, ca, m.alpha, L(m.life));
            case MSOUND -> {
                // r0 = the smallest effect scale this sound plays at (0 = always): the boom of a crater, not of a chip
                if (s >= m.r0) {
                    VfxSound.play(m.snd, ox, oy, oz, m.vol, m.pitch);
                }
            }
            case MSHAKE -> {
                if (!m.self) {
                    VfxCamera.shake(ox, oy, oz, m.r1 * Math.max(1f, s), m.alpha, L(m.life));
                } else if (e.local) {
                    VfxCamera.shakeSelf(m.alpha, L(m.life));
                }
            }
            case MFOV -> {
                if (m.self ? e.local : VfxScreen.cameraWithin(ox, oy, oz, m.r1 * Math.max(1f, s))) {
                    VfxCamera.fovKick(m.alpha, L(m.life));
                }
            }
            case MBIG -> VfxBigMoment.add(ox, oy, oz, e.hasDir() ? (float) Math.atan2(-e.dx, e.dz) : 0f, m.fxKind, ca,
                    cb == NONE ? VfxTune.WHITE : cb, L(m.life) / 20f, m.r0 * s, m.r1 * s, m.flags);
            case MPRESS -> VfxScreen.pressurePulseNear(ox, oy, oz, m.r1 * s, Math.max(1, (int) m.w), L(m.life));
            case MFLASH -> {
                if (!VfxConfig.reducedMotion()) {
                    VfxScreen.flashNear(ox, oy, oz, m.r1 * s, ca, m.alpha, L(m.life));
                }
            }
            default -> {
            }
        }
    }

    private static final BlockPos.MutableBlockPos SCRATCH_POS = new BlockPos.MutableBlockPos();

    /** Height of the ground at or below (x, y, z) within {@code depth} blocks, or y if there is none. */
    static double groundBelow(double x, double y, double z, int depth) {
        Level level = Minecraft.getInstance().level;
        if (level == null) {
            return y;
        }
        BlockPos.MutableBlockPos pos = SCRATCH_POS;
        int bx = Mth.floor(x);
        int bz = Mth.floor(z);
        int by = Mth.floor(y);
        for (int i = 0; i <= depth; i++) {
            pos.set(bx, by - i, bz);
            if (!level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()) {
                return by - i + level.getBlockState(pos).getCollisionShape(level, pos).max(net.minecraft.core.Direction.Axis.Y);
            }
        }
        return y;
    }

    /** Feeds an instance's own ribbon with its (moving) origin; called once a tick after its layers. */
    static void feedRibbon(VfxInstance e) {
        if (e.ribbon != null && e.ribbon.live && e.ribbon.owner == e && e.ribbon.feeding && e.ribbon.follow == null) {
            e.ribbon.push(e.x, e.y, e.z, VfxMesh.clock());
        }
    }

    private VfxGraph() {
    }
}
