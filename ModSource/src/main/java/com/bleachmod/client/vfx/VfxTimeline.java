package com.bleachmod.client.vfx;

import java.util.ArrayList;

import com.bleachmod.vfx.VfxKind;

import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * The client-side scheduler: each running effect is a {@link VfxInstance} stepping through its graph once per client
 * tick. Distance culling, the particle setting and the instance cap are applied here when an effect starts.
 */
public final class VfxTimeline {
    private static final ArrayList<VfxInstance> LIVE = new ArrayList<>();
    /** True while the client tick runs after {@link #tick()}: effects started then must not be skipped next tick. */
    static boolean afterTick;
    /**
     * Dev only: the next started effect is a shot fired by this entity (the screenshot run plays a Cero's trail with no
     * projectile to ride); used once.
     */
    static Entity nextShooter;
    private static int clock;

    /**
     * Starts an effect. Runs its tick-0 layers immediately ("input instant").
     *
     * @param follow entity the effect stays attached to (releases, mask), or null
     * @return the running instance, or null when culled
     */
    public static VfxInstance play(VfxKind kind, double x, double y, double z, float dx, float dy, float dz, float scale, int color,
                                   Entity follow) {
        if (kind == null) {
            return null;
        }
        VfxIce.onPlay(kind, x, y, z, dx, dy, dz, scale, color, follow);
        return play(kind, graphFor(kind, (float) Math.sqrt(dx * dx + dy * dy + dz * dz)), x, y, z, dx, dy, dz, scale, color, follow);
    }

    /**
     * The graph a kind plays with a direction of this length. {@link VfxKind#EMPOWERED_HIT} carries its role there
     * ({@code VfxKind.HIT_*}); every other kind has one graph.
     */
    static VfxGraph.Effect graphFor(VfxKind kind, float dirLen) {
        if (kind == VfxKind.EMPOWERED_HIT) {
            return switch (VfxKind.hitRole(dirLen)) {
                case VfxKind.HIT_SOUL_REAPER_MASKED -> VfxGraphData.EMPOWERED_HIT_MASKED;
                case VfxKind.HIT_QUINCY -> VfxGraphData.EMPOWERED_HIT_QUINCY;
                case VfxKind.HIT_FULLBRINGER -> VfxGraphData.EMPOWERED_HIT_BRINGER;
                case VfxKind.HIT_HOLLOW -> VfxGraphData.EMPOWERED_HIT_HOLLOW;
                default -> VfxGraphData.forKind(kind);
            };
        }
        if (kind == VfxKind.ENCROACHMENT) {
            // the trial's progress (0 to 1) rides in the direction's length; ENCROACHMENT_FAILED and up = it failed
            return dirLen >= VfxKind.ENCROACHMENT_FAILED * 0.75f ?VfxGraphData.ENCROACHMENT_FAIL
                    : dirLen >= VfxTune.ENCROACH_LATE ? VfxGraphData.ENCROACHMENT_LATE
                    : dirLen >= VfxTune.ENCROACH_MID ? VfxGraphData.ENCROACHMENT_MID
                    : VfxGraphData.forKind(kind);
        }
        return VfxGraphData.forKind(kind);
    }

    /** As {@link #play(VfxKind, double, double, double, float, float, float, float, int, Entity)} with an explicit graph (variants). */
    static VfxInstance play(VfxKind kind, VfxGraph.Effect graph, double x, double y, double z, float dx, float dy, float dz, float scale,
                            int color, Entity follow) {
        return play(kind, graph, x, y, z, dx, dy, dz, scale, color, follow, 0);
    }

    /**
     * A charge ({@link com.bleachmod.vfx.Vfx#charge}): {@code kind}'s graph attached to {@code caster}'s eyes and look
     * (null: played in place along the direction), its wind-up ({@link VfxGraph.Effect#charge}) stretched over
     * {@code ticks} client ticks so its release beat lands then. A graph with no wind-up plays at its own pace.
     */
    public static VfxInstance playCharge(VfxKind kind, Entity caster, double x, double y, double z, float dx, float dy, float dz,
                                         float scale, int color, int ticks) {
        if (kind == null) {
            return null;
        }
        return play(kind, VfxGraphData.forKind(kind), x, y, z, dx, dy, dz, scale, color, caster, Math.max(0, ticks));
    }

    /**
     * A held charge ({@link com.bleachmod.vfx.Vfx#chargeHold}): as {@link #playCharge}, its wind-up stretched over
     * {@code maxTicks}, but it never fires by itself: at full it holds (looping the last {@link VfxTune#CHARGE_HOLD_WINDOW}
     * graph ticks of its wind-up) until {@link #endCharge} fires or cancels it. A caster already holding a charge has
     * that one cancelled first.
     */
    public static VfxInstance playChargeHeld(VfxKind kind, Entity caster, double x, double y, double z, float dx, float dy, float dz,
                                             float scale, int color, int maxTicks) {
        if (kind == null) {
            return null;
        }
        if (caster != null) {
            endCharge(caster.getId(), false);
        }
        VfxGraph.Effect graph = VfxGraphData.forKind(kind);
        int ticks = Math.max(1, maxTicks);
        VfxInstance e = play(kind, graph, x, y, z, dx, dy, dz, scale, color, caster, ticks);
        // a charge whose caster this client cannot see is not held (no end message could find it): it fires at maxTicks
        if (e != null && caster != null && graph != null && graph.charge > 0) {
            e.held = true;
            e.heldTicks = ticks;
        }
        return e;
    }

    /**
     * Ends the held charge of the entity with id {@code casterId}: {@code fired} jumps it to its release beat (the flash
     * and the vortex snapping shut, the shot's own trail takes over); otherwise it stops where it is and its particles and
     * vortex fade. Nothing happens when that entity holds no charge.
     */
    public static void endCharge(int casterId, boolean fired) {
        for (VfxInstance e : LIVE) {
            if (!e.held || e.dead || e.follow == null || e.follow.getId() != casterId || e.age > e.graph.charge) {
                continue;
            }
            e.held = false;
            if (fired) {
                e.vclock = e.graph.charge;
                e.age = e.graph.charge;
            } else {
                e.age = e.graph.length;
            }
        }
    }

    private static VfxInstance play(VfxKind kind, VfxGraph.Effect graph, double x, double y, double z, float dx, float dy, float dz,
                                    float scale, int color, Entity follow, int windup) {
        Entity shooter = nextShooter;
        nextShooter = null;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || graph == null) {
            return null;
        }
        Vec3 cam = mc.gameRenderer.mainCamera().position();
        double ox = x - cam.x;
        double oy = y - cam.y;
        double oz = z - cam.z;
        double dist = Math.sqrt(ox * ox + oy * oy + oz * oz);
        if (dist > VfxTune.CULL_DISTANCE) {
            return null;
        }
        VfxInstance e = new VfxInstance();
        e.kind = kind;
        e.graph = graph;
        e.effectColor = e.graph.color;
        e.x = x;
        e.y = y;
        e.z = z;
        e.x0 = x;
        e.y0 = y;
        e.z0 = z;
        float len = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (graph.flat && Float.isFinite(len) && len > 1.0e-4f) {
            // a move along the ground: the aim laid flat, the reach kept
            float h = (float) Math.sqrt(dx * dx + dz * dz);
            if (h > 1.0e-4f) {
                dx = dx / h * len;
                dz = dz / h * len;
                dy = 0f;
            }
        }
        if (Float.isFinite(len) && len > 1.0e-4f) {
            e.dx = dx / len;
            e.dy = dy / len;
            e.dz = dz / len;
            e.dirLen = len;
        }
        e.scale = Float.isFinite(scale) && scale > 0f ? Math.min(scale, 8f) : 1f;
        e.color = color;
        e.follow = follow;
        // a followed non-living entity is a projectile: ride its middle and turn with its motion
        e.followMid = follow != null && !(follow instanceof LivingEntity);
        e.trackVelocity = e.followMid;
        e.local = follow != null && follow == mc.player;
        e.firstPerson = e.local && mc.options.getCameraType().isFirstPerson();
        e.baseScale = e.scale;
        // whose it is: a shot the screenshot run stands in for names its shooter; a server effect with no one to follow,
        // standing at the camera player's feet (a borrowed release), is that player's own
        e.shooter = shooter;
        if (e.shooter == null && follow == null && !graph.moving) {
            e.shooter = VfxOwnView.atFeet(x, y, z);
        }
        VfxOwnView.update(e);
        e.secondary = dist <= VfxTune.SECONDARY_DISTANCE && !VfxSpawn.minimal();
        e.density = VfxSpawn.density();
        e.budget = e.graph.budget;
        if (windup > 0 && graph.charge > 0) {
            e.aim = follow instanceof LivingEntity;
            e.followMid = false;
            e.trackVelocity = false;
            e.rate = graph.charge / (float) windup;
            aimAt(e, mc);
        }
        e.keepUntil = clock + VfxTune.CONTINUOUS_PREVIEW_LENGTH;
        e.born = VfxMesh.clock();
        camera(e);
        if (LIVE.size() >= VfxTune.MAX_INSTANCES) {
            end(LIVE.remove(0));
        }
        LIVE.add(e);
        VfxBigMoment.start(e);
        VfxMoment.start(e);
        step(e);
        // Started before this tick's tick() (e.g. from a packet): tick() must not step it again this tick.
        e.justAdded = !afterTick;
        return e;
    }

    /** Plays an effect attached to an entity, starting at its feet. */
    public static VfxInstance playAt(VfxKind kind, Entity entity, int color) {
        return play(kind, entity.getX(), entity.getY(), entity.getZ(), 0f, 0f, 0f, 1f, color, entity);
    }

    /** Camera moments from the effect data, run once when the effect starts (after distance culling). */
    private static void camera(VfxInstance e) {
        VfxGraph.Effect g = e.graph;
        if (g.shake > 0f) {
            if (g.shakeSelf) {
                if (e.local) {
                    VfxCamera.shakeSelf(g.shake, g.shakeTicks);
                }
            } else {
                VfxCamera.shake(e.x, e.y, e.z, g.shakeRadius * Math.max(1f, e.scale), g.shake, g.shakeTicks);
            }
        }
        if (g.fov > 0f && (!g.fovSelf || e.local)) {
            VfxCamera.fovKick(g.fov, g.fovTicks);
        }
    }

    /** A charge's origin and direction: an arm's length along the caster's look; in first person, lower and to the right (the hand). */
    private static void aimAt(VfxInstance e, Minecraft mc) {
        if (!e.aim || e.follow == null) {
            return;
        }
        Vec3 eye = e.follow.getEyePosition(1f);
        Vec3 look = e.follow.getViewVector(1f);
        // the charge's point: an arm's length along the look, a little under the eyes (a palm, a blade, a mouth)
        e.x = eye.x + look.x * VfxTune.CHARGE_REACH;
        e.y = eye.y + look.y * VfxTune.CHARGE_REACH - VfxTune.CHARGE_DROP;
        e.z = eye.z + look.z * VfxTune.CHARGE_REACH;
        e.dx = (float) look.x;
        e.dy = (float) look.y;
        e.dz = (float) look.z;
        e.dirLen = 1f;
        e.firstPerson = e.local && mc.options.getCameraType().isFirstPerson();
        e.scale = e.baseScale;
        if (e.own) {
            // the caster's own view: held out at the mouth, under the crosshair at any pitch (down measured square to the
            // look), and drawn smaller, so the charge reads without covering the view
            double ux = -look.x * look.y, uy = 1.0 - look.y * look.y, uz = -look.z * look.y;
            double ul = Math.sqrt(ux * ux + uy * uy + uz * uz);
            if (ul < 1.0e-4) {
                ux = 0;
                uy = 0;
                uz = 0;
            } else {
                ux /= ul;
                uy /= ul;
                uz /= ul;
            }
            e.x = eye.x + look.x * VfxTune.OWN_CHARGE_REACH - ux * VfxTune.OWN_CHARGE_DOWN;
            e.y = eye.y + look.y * VfxTune.OWN_CHARGE_REACH - uy * VfxTune.OWN_CHARGE_DOWN;
            e.z = eye.z + look.z * VfxTune.OWN_CHARGE_REACH - uz * VfxTune.OWN_CHARGE_DOWN;
            e.scale = e.baseScale * VfxTune.OWN_CHARGE_SCALE;
        } else if (e.firstPerson) {
            // keep the orb off the crosshair: a hand's breadth down and to the right (the frame's S is the right side)
            float h = Mth.sqrt(e.dx * e.dx + e.dz * e.dz);
            if (h > 1.0e-4f) {
                e.x += -e.dz / h * VfxTune.CHARGE_FP_RIGHT;
                e.z += e.dx / h * VfxTune.CHARGE_FP_RIGHT;
            }
            e.y -= VfxTune.CHARGE_FP_DOWN;
        }
    }

    private static void step(VfxInstance e) {
        VfxOwnView.update(e);    // the camera may have changed view since the last tick
        if (e.aim) {
            if (e.follow == null || e.follow.isRemoved() || !e.follow.isAlive()) {
                // the caster is gone or dead: the charge is broken, nothing is released
                e.follow = null;
                e.aim = false;
                e.age = e.graph.length;
                return;
            }
            aimAt(e, Minecraft.getInstance());
            if (e.held && VfxMesh.clock() - e.born > e.heldTicks + VfxTune.CHARGE_HOLD_LIMIT) {
                // the end message never came (lost, or the caster went out of range): drop it
                e.held = false;
                e.age = e.graph.length;
                return;
            }
        } else if (e.follow != null) {
            if (e.follow.isRemoved()) {
                e.follow = null;
            } else {
                e.x = e.follow.getX();
                e.y = e.follow.getY() + (e.followMid ? e.follow.getBbHeight() * 0.5 : 0);
                e.z = e.follow.getZ();
                if (e.trackVelocity) {
                    Vec3 v = e.follow.getDeltaMovement();
                    float len = (float) v.length();
                    if (len > 1.0e-3f) {
                        e.dx = (float) v.x / len;
                        e.dy = (float) v.y / len;
                        e.dz = (float) v.z / len;
                        e.dirLen = len;
                    }
                }
            }
        } else if (e.graph.travel > 0 && e.hasDir()) {
            // pass 8: along the whole reach in the graph's own ticks, and back again if it returns
            float f = e.graph.travelAt(e.age);
            float reach = Math.min(e.dirLen, 64f);
            double nx = e.x0 + e.dx * reach * f, ny = e.y0 + e.dy * reach * f, nz = e.z0 + e.dz * reach * f;
            e.tvx = (float) (nx - e.x);
            e.tvy = (float) (ny - e.y);
            e.tvz = (float) (nz - e.z);
            e.x = nx;
            e.y = ny;
            e.z = nz;
        } else if (e.graph.moving && (e.age > 0 || e.cycle > 0) && e.hasDir()) {
            float speed = Mth.clamp(e.dirLen, 0.4f, 3f) * e.scale;
            e.x += e.dx * speed;
            e.y += e.dy * speed;
            e.z += e.dz * speed;
        }
        if (e.rate != 1f && e.age < e.graph.charge) {
            // a stretched wind-up: run as many graph ticks as the stretched clock has passed (0, 1 or several), never past
            // the release, which then plays at its own pace one client tick after the wind-up's last
            e.vclock = Math.min(e.vclock + e.rate, e.graph.charge);
            if (e.held && e.vclock >= e.graph.charge - 1) {
                // a held charge at full: one graph tick per client tick, looping the last few ticks of the wind-up, until
                // it is fired or cancelled (never reaching the release beat by itself)
                if (e.age >= e.graph.charge - 1) {
                    e.age = Math.max(0, e.graph.charge - VfxTune.CHARGE_HOLD_WINDOW);
                }
                e.vclock = Math.min(e.age + 1, e.graph.charge - 1);
            }
            while (e.age < e.vclock) {
                VfxGraph.step(e);
                VfxGraph.feedRibbon(e);
                e.age++;
            }
        } else {
            VfxGraph.step(e);
            VfxGraph.feedRibbon(e);
            e.age++;
        }
        if ((e.graph.loop || e.hold) && e.age >= e.graph.length && clock <= e.keepUntil) {
            e.age = 0;
            e.spawned = 0;
            e.cycle++;
        }
    }

    private static boolean finished(VfxInstance e) {
        if (e.graph.loop || e.hold) {
            return clock > e.keepUntil;
        }
        return e.age >= e.graph.length;
    }

    private static void end(VfxInstance e) {
        e.dead = true;
        if (e.ribbon != null) {
            if (e.ribbon.owner == e) {
                e.ribbon.release();
            }
            e.ribbon = null;
        }
    }

    static void tick() {
        clock++;
        for (int i = LIVE.size() - 1; i >= 0; i--) {
            VfxInstance e = LIVE.get(i);
            if (e.justAdded) {
                e.justAdded = false;   // already stepped this tick when it was added
            } else if (!finished(e)) {
                step(e);
            }
            if (finished(e)) {
                end(e);
                int last = LIVE.size() - 1;
                LIVE.set(i, LIVE.get(last));
                LIVE.remove(last);
            }
        }
    }

    /** Keeps a looping instance alive for {@code ticks} more ticks. */
    static void keep(VfxInstance e, int ticks) {
        e.keepUntil = clock + ticks;
    }

    static boolean running(VfxInstance e) {
        return e != null && !e.dead && !finished(e);
    }

    static void clear() {
        for (VfxInstance e : LIVE) {
            end(e);
        }
        LIVE.clear();
    }

    static int count() {
        return LIVE.size();
    }

    private VfxTimeline() {
    }
}
