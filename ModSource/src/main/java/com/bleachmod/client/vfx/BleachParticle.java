package com.bleachmod.client.vfx;

import java.util.Optional;

import org.joml.Quaternionf;
import org.joml.Vector3fc;

import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.renderer.state.level.QuadParticleRenderState;
import net.minecraft.core.particles.ParticleLimit;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/**
 * The one particle class of the VFX lane. Every behaviour is a field set by the spawner right after creation
 * (see {@link VfxSpawn}): motion (velocity, drag, gravity, flame curl, attraction, orbit, entity follow), size, alpha
 * and colour over life with the shared easings, sprite animation, facing mode and full-bright light.
 * No allocation per tick or per frame: one scratch quaternion is shared (ticking and extraction are single threaded).
 */
public class BleachParticle extends SingleQuadParticle {
    /** How the quad is turned. */
    public static final int FACE_CAMERA = 0;
    /** Billboard around the world Y axis only (columns, figures). */
    public static final int FACE_AXIS_Y = 1;
    /** Lying flat on the ground, seen from whichever side the camera is on. */
    public static final int FACE_FLAT = 2;
    /** Faces the camera, rolled so the sprite's "up" points along {@link #dirX}.. (or the velocity) on screen. */
    public static final int FACE_TOWARD_DIR = 3;
    /** A vertical plane whose normal is the horizontal {@link #dirX}/{@link #dirZ}, seen from either side. */
    public static final int FACE_PLANE = 4;
    /** Like {@link #FACE_TOWARD_DIR} with the velocity as the direction. */
    public static final int FACE_VEL = 5;
    /** A vertical plane turned with the followed body: yaw = body yaw + {@link #dirX} degrees (wings). */
    public static final int FACE_BODY = 6;

    /** Live VFX particles (for the stats line). Ticking and removal run on the client thread only. */
    static int live;

    public static final int ANIM_FIXED = 0;
    /** Frames run once over the whole life. */
    public static final int ANIM_AGE = 1;
    /** Frames loop every {@link #animTicks} ticks per frame. */
    public static final int ANIM_LOOP = 2;
    /** Frames run once over the first {@link #animTicks} ticks, then hold the last. */
    public static final int ANIM_OPEN = 3;

    private static final Quaternionf SCRATCH = new Quaternionf();

    /**
     * Global cap on live VFX particles, counted by the vanilla particle engine itself (it decrements on death,
     * rejection and clears, so the count can never drift).
     */
    private static final Optional<ParticleLimit> LIMIT = Optional.of(new ParticleLimit(VfxTune.GLOBAL_PARTICLE_CAP));

    private final SpriteSet sprites;

    // sprite
    int anim = ANIM_FIXED;
    int frame;
    int frames = 1;
    int animTicks = 4;
    int animOffset;
    // motion
    float drag = 1f;
    float fall;
    float curl;
    float curlPhase;
    /** Push from the shared wind ({@link VfxField#windX} ...) a tick. */
    float wind;
    boolean attract;
    double attractX, attractY, attractZ;
    float attractK;
    boolean orbit;
    double orbitX, orbitZ;
    float orbitRadius, orbitRadiusVel, orbitAngle, orbitSpeed, orbitRise;
    Entity follow;
    double followX, followY, followZ;
    /** Followed with attraction and orbit kept in the entity's frame ({@link #carriedBy}). */
    boolean carried;
    // look
    float sizeFrom = 0.2f, sizeTo = 0.2f;
    int sizeEase = VfxTune.LINEAR;
    float alphaPeak = 1f;
    float fadeIn = 0.1f;
    float fadeOut = 0.4f;
    float r0 = 1f, g0 = 1f, b0 = 1f, r1 = 1f, g1 = 1f, b1 = 1f;
    boolean fullBright;
    int facing = FACE_CAMERA;
    float dirX, dirY = 1f, dirZ;
    boolean alignVelocity;
    float spin;
    /** Drawn with additive blending on {@link VfxRender#GLOW_LAYER} (when fancyGlow is on). */
    boolean glow;
    /** Sprite mirrored left-right (left wings from a right-wing sprite). */
    boolean flipU;
    /** The follow offset is in the body's frame (x right, y up, z back), turned with its body yaw every tick. */
    boolean bodyLocal;
    double bodyX, bodyY, bodyZ;
    /** The caster's own first-person view ({@link VfxOwnView}): faded near the eye, never larger than its distance allows. */
    boolean nearFade;
    /** This frame's largest half size (set in {@link #extract} for a near-faded particle). */
    private float sizeCap = Float.MAX_VALUE;

    protected BleachParticle(ClientLevel level, double x, double y, double z, SpriteSet sprites) {
        super(level, x, y, z, sprites.first());
        this.sprites = sprites;
        this.hasPhysics = false;
        this.friction = 1f;
        this.lifetime = 20;
        this.xd = 0;
        this.yd = 0;
        this.zd = 0;
        live++;
    }

    @Override
    public void remove() {
        if (!this.removed) {
            live--;
        }
        super.remove();
    }

    @Override
    public Optional<ParticleLimit> getParticleLimit() {
        return LIMIT;
    }

    // ------------------------------------------------------------------------------------------------ tick

    @Override
    public void tick() {
        if (VfxMoment.frozen()) {
            return;      // a big moment's hit-stop: hold this exact frame (drawn at partial 1, see extract)
        }
        xo = x;
        yo = y;
        zo = z;
        oRoll = roll;
        if (age++ >= lifetime) {
            remove();
            return;
        }
        if (follow != null) {
            if (follow.isRemoved()) {
                follow = null;
            } else {
                // motion happens in the entity's frame: velocity moves the offset, the entity carries the rest
                yd -= fall;
                if (bodyLocal && follow instanceof net.minecraft.world.entity.LivingEntity body) {
                    float yaw = body.yBodyRot * Mth.DEG_TO_RAD;
                    float c = Mth.cos(yaw), sn = Mth.sin(yaw);
                    // body frame: right = (-cos, 0, -sin), back = (sin, 0, -cos)
                    followX = -c * bodyX + sn * bodyZ;
                    followY = bodyY;
                    followZ = -sn * bodyX - c * bodyZ;
                }
                if (carried && attract) {
                    xd += (attractX - followX) * attractK;
                    yd += (attractY - followY) * attractK;
                    zd += (attractZ - followZ) * attractK;
                }
                if (carried && orbit) {
                    orbitAngle += orbitSpeed;
                    orbitRadius = Math.max(0f, orbitRadius + orbitRadiusVel);
                    followX = orbitX + Mth.cos(orbitAngle) * orbitRadius;
                    followY += orbitRise;
                    followZ = orbitZ + Mth.sin(orbitAngle) * orbitRadius;
                } else {
                    followX += xd;
                    followY += yd;
                    followZ += zd;
                }
                xd *= drag;
                yd *= drag;
                zd *= drag;
                setPos(follow.getX() + followX, follow.getY() + followY, follow.getZ() + followZ);
                roll += spin;
                updateSprite();
                return;
            }
        }
        if (orbit) {
            orbitAngle += orbitSpeed;
            orbitRadius = Math.max(0f, orbitRadius + orbitRadiusVel);
            double ny = y + orbitRise + (curl != 0 ? Mth.sin(age * 0.5f + curlPhase) * curl * 0.02f : 0);
            setPos(orbitX + Mth.cos(orbitAngle) * orbitRadius, ny, orbitZ + Mth.sin(orbitAngle) * orbitRadius);
        } else {
            if (attract) {
                xd += (attractX - x) * attractK;
                yd += (attractY - y) * attractK;
                zd += (attractZ - z) * attractK;
            }
            yd -= fall;
            if (wind != 0f) {
                // the shared gusting wind (VfxField): a whole field drifts and turns together
                xd += VfxField.windX * wind;
                yd += VfxField.windY * wind;
                zd += VfxField.windZ * wind;
            }
            if (curl != 0f) {
                // flame curl: a steady lift plus a slow sideways lick
                yd += curl * 0.006f;
                float w = age * 0.33f + curlPhase;
                xd += Mth.sin(w) * curl * 0.004f;
                zd += Mth.cos(w * 0.8f) * curl * 0.004f;
            }
            move(xd, yd, zd);
            xd *= drag;
            yd *= drag;
            zd *= drag;
            if (onGround) {
                xd *= 0.6;
                zd *= 0.6;
            }
        }
        roll += spin;
        updateSprite();
    }

    private void updateSprite() {
        switch (anim) {
            case ANIM_AGE -> setSprite(sprites.get(age, lifetime));
            case ANIM_LOOP -> setSprite(sprites.get(((age + animOffset) / Math.max(1, animTicks)) % frames, Math.max(1, frames - 1)));
            case ANIM_OPEN -> setSprite(sprites.get(Math.min(frames - 1, age * frames / Math.max(1, animTicks)), Math.max(1, frames - 1)));
            default -> {
            }
        }
    }

    /** Picks a fixed frame (0..frames-1). */
    void pickFrame(int index, int count) {
        frames = Math.max(1, count);
        frame = Math.clamp(index, 0, frames - 1);
        setSprite(sprites.get(frame, Math.max(1, frames - 1)));
    }

    /** Starts an animated sprite in the given mode. */
    void animate(int mode, int count, int ticks) {
        anim = mode;
        frames = Math.max(1, count);
        animTicks = Math.max(1, ticks);
        setSprite(sprites.get(0, Math.max(1, frames - 1)));
    }

    /** Starts a looping flipbook this many ticks in, so particles spawned together do not turn in step. */
    void animPhase(int ticks) {
        animOffset = Math.max(0, ticks);
        if (anim == ANIM_LOOP) {
            setSprite(sprites.get((animOffset / Math.max(1, animTicks)) % frames, Math.max(1, frames - 1)));
        }
    }

    void setPhysics(boolean on) {
        this.hasPhysics = on;
    }

    // ------------------------------------------------------------------------------------------------ look

    private float life01(float partial) {
        return Math.clamp((age + partial) / Math.max(1, lifetime), 0f, 1f);
    }

    @Override
    public float getQuadSize(float partial) {
        return Math.min(sizeCap, Mth.lerp(VfxTune.ease(sizeEase, life01(partial)), sizeFrom, sizeTo));
    }

    @Override
    protected int getLightCoords(float partial) {
        return fullBright ? LightCoordsUtil.FULL_BRIGHT : super.getLightCoords(partial);
    }

    @Override
    protected SingleQuadParticle.Layer getLayer() {
        return glow ? VfxRender.glowLayer() : SingleQuadParticle.Layer.TRANSLUCENT;
    }

    @Override
    protected float getU0() {
        return flipU ? super.getU1() : super.getU0();
    }

    @Override
    protected float getU1() {
        return flipU ? super.getU0() : super.getU1();
    }

    @Override
    public void extract(QuadParticleRenderState state, Camera camera, float partial) {
        if (VfxMoment.frozen()) {
            partial = 1f;
        }
        float t = life01(partial);
        float a = alphaPeak;
        if (fadeIn > 0f && t < fadeIn) {
            a *= VfxTune.ease(VfxTune.SMOOTH, t / fadeIn);
        }
        if (fadeOut > 0f && t > 1f - fadeOut) {
            a *= VfxTune.ease(VfxTune.SMOOTH, (1f - t) / fadeOut);
        }
        if (nearFade) {
            Vec3 c = camera.position();
            double ex = Mth.lerp(partial, xo, x) - c.x, ey = Mth.lerp(partial, yo, y) - c.y, ez = Mth.lerp(partial, zo, z) - c.z;
            double d = Math.sqrt(ex * ex + ey * ey + ez * ez);
            a *= VfxOwnView.nearAlpha(d);
            sizeCap = VfxOwnView.sizeCap(d);
        }
        if (a <= 0.01f) {
            return;
        }
        this.alpha = a;
        this.rCol = r0 + (r1 - r0) * t;
        this.gCol = g0 + (g1 - g0) * t;
        this.bCol = b0 + (b1 - b0) * t;

        float rollNow = Mth.lerp(partial, oRoll, roll);
        Quaternionf rot = SCRATCH;
        Vec3 cam = camera.position();
        switch (facing) {
            case FACE_AXIS_Y -> {
                Quaternionf c = camera.rotation();
                rot.set(0f, c.y, 0f, c.w).normalize();
                if (rollNow != 0f) {
                    rot.rotateZ(rollNow);
                }
            }
            case FACE_FLAT -> {
                double py = Mth.lerp(partial, yo, y);
                rot.rotationX(cam.y >= py ? -Mth.HALF_PI : Mth.HALF_PI);
                if (rollNow != 0f) {
                    rot.rotateZ(rollNow);
                }
            }
            case FACE_BODY -> {
                float yaw = dirX;
                if (follow instanceof net.minecraft.world.entity.LivingEntity body) {
                    yaw += Mth.rotLerp(partial, body.yBodyRotO, body.yBodyRot);
                }
                rot.rotationY(-yaw * Mth.DEG_TO_RAD);
                if (rollNow != 0f) {
                    rot.rotateZ(rollNow);
                }
            }
            case FACE_TOWARD_DIR, FACE_VEL -> {
                rot.set(camera.rotation());
                float dx = dirX, dy = dirY, dz = dirZ;
                if (alignVelocity || facing == FACE_VEL) {
                    dx = (float) (x - xo);
                    dy = (float) (y - yo);
                    dz = (float) (z - zo);
                }
                Vector3fc up = camera.upVector();
                Vector3fc left = camera.leftVector();
                float sx = -(dx * left.x() + dy * left.y() + dz * left.z());
                float sy = dx * up.x() + dy * up.y() + dz * up.z();
                float screenRoll = sx * sx + sy * sy > 1.0e-6f ? (float) Mth.atan2(-sx, sy) : 0f;
                rot.rotateZ(screenRoll + rollNow);
            }
            case FACE_PLANE -> {
                double px = Mth.lerp(partial, xo, x);
                double pz = Mth.lerp(partial, zo, z);
                float yaw = (float) Mth.atan2(dirX, dirZ);
                // seen from behind: turn it around so the front face (and the sprite's left-right) shows
                if ((cam.x - px) * dirX + (cam.z - pz) * dirZ < 0) {
                    yaw += Mth.PI;
                }
                rot.rotationY(yaw);
                if (rollNow != 0f) {
                    rot.rotateZ(rollNow);
                }
            }
            default -> {
                rot.set(camera.rotation());
                if (rollNow != 0f) {
                    rot.rotateZ(rollNow);
                }
            }
        }
        extractRotatedQuad(state, camera, rot, partial);
    }

    // ------------------------------------------------------------------------------------------------ fluent setup

    BleachParticle life(int ticks) {
        this.lifetime = Math.max(1, ticks);
        return this;
    }

    BleachParticle size(float from, float to, int ease) {
        this.sizeFrom = from;
        this.sizeTo = to;
        this.sizeEase = ease;
        return this;
    }

    BleachParticle color(int rgb) {
        return colors(rgb, rgb);
    }

    /** Colour lerps from {@code from} to {@code to} over life. */
    BleachParticle colors(int from, int to) {
        r0 = ((from >> 16) & 255) / 255f;
        g0 = ((from >> 8) & 255) / 255f;
        b0 = (from & 255) / 255f;
        r1 = ((to >> 16) & 255) / 255f;
        g1 = ((to >> 8) & 255) / 255f;
        b1 = (to & 255) / 255f;
        return this;
    }

    BleachParticle alpha(float peak, float in, float out) {
        this.alphaPeak = peak;
        this.fadeIn = in;
        this.fadeOut = out;
        return this;
    }

    BleachParticle vel(double vx, double vy, double vz) {
        this.xd = vx;
        this.yd = vy;
        this.zd = vz;
        return this;
    }

    BleachParticle drag(float d) {
        this.drag = d;
        return this;
    }

    BleachParticle gravity(float g) {
        this.fall = g;
        return this;
    }

    BleachParticle curl(float c, float phase) {
        this.curl = c;
        this.curlPhase = phase;
        return this;
    }

    BleachParticle attract(double tx, double ty, double tz, float k) {
        this.attract = true;
        this.attractX = tx;
        this.attractY = ty;
        this.attractZ = tz;
        this.attractK = k;
        return this;
    }

    /** Circles (cx, cz) starting at angle {@code angle} and radius {@code radius}; position y rises by {@code rise} a tick. */
    BleachParticle orbit(double cx, double cz, float radius, float radiusVel, float angle, float speed, float rise) {
        this.orbit = true;
        this.orbitX = cx;
        this.orbitZ = cz;
        this.orbitRadius = radius;
        this.orbitRadiusVel = radiusVel;
        this.orbitAngle = angle;
        this.orbitSpeed = speed;
        this.orbitRise = rise;
        setPos(cx + Mth.cos(angle) * radius, y, cz + Mth.sin(angle) * radius);
        xo = x;
        yo = y;
        zo = z;
        return this;
    }

    /** Sticks to an entity at a fixed offset from its feet. */
    BleachParticle follow(Entity entity) {
        this.follow = entity;
        this.followX = x - entity.getX();
        this.followY = y - entity.getY();
        this.followZ = z - entity.getZ();
        return this;
    }

    /**
     * As {@link #follow}, and its attraction point and orbit centre move with the entity too (a charge's motes keep
     * converging on the caster's hand while the caster walks).
     */
    BleachParticle carriedBy(Entity entity) {
        follow(entity);
        this.carried = true;
        if (attract) {
            attractX -= entity.getX();
            attractY -= entity.getY();
            attractZ -= entity.getZ();
        }
        if (orbit) {
            orbitX -= entity.getX();
            orbitZ -= entity.getZ();
        }
        return this;
    }

    BleachParticle face(int mode) {
        this.facing = mode;
        return this;
    }

    BleachParticle dir(double dx, double dy, double dz) {
        this.dirX = (float) dx;
        this.dirY = (float) dy;
        this.dirZ = (float) dz;
        return this;
    }

    BleachParticle alignVelocity() {
        this.facing = FACE_TOWARD_DIR;
        this.alignVelocity = true;
        return this;
    }

    BleachParticle bright() {
        this.fullBright = true;
        return this;
    }

    /** Additive glow (and full bright). */
    BleachParticle glow() {
        this.glow = true;
        this.fullBright = true;
        return this;
    }

    /** Sticks to a living body at (right, up, back) in its own frame, turning with it. */
    BleachParticle bodyFollow(Entity entity, double right, double up, double back) {
        follow(entity);
        this.bodyLocal = true;
        this.bodyX = right;
        this.bodyY = up;
        this.bodyZ = back;
        return this;
    }

    BleachParticle roll(float start, float spinPerTick) {
        this.roll = start;
        this.oRoll = start;
        this.spin = spinPerTick;
        return this;
    }

    BleachParticle physics() {
        this.hasPhysics = true;
        return this;
    }

    // ------------------------------------------------------------------------------------------------ provider

    /** Registered for every VFX particle type; the spawner configures the particle after creation. */
    public static final class Provider implements ParticleProvider<SimpleParticleType> {
        private final SpriteSet sprites;

        public Provider(SpriteSet sprites) {
            this.sprites = sprites;
        }

        @Override
        public Particle createParticle(SimpleParticleType options, ClientLevel level, double x, double y, double z,
                                       double xAux, double yAux, double zAux, RandomSource random) {
            BleachParticle p = new BleachParticle(level, x, y, z, sprites);
            p.setParticleSpeed(xAux, yAux, zAux);
            return p;
        }
    }
}
