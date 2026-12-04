package com.bleachmod.client.vfx;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

import com.bleachmod.combat.BleachProjectile;
import com.bleachmod.combat.CombatItems;
import com.bleachmod.combat.PathStats;
import com.bleachmod.combat.ProjectileKind;
import com.bleachmod.combat.ReishiBowItem;
import com.bleachmod.vfx.VfxParticles;

import net.minecraft.client.Camera;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3fc;

/**
 * The Quincy bow's charge (Kojaku, Ginrei Kojaku), client only, read from each player's synced use state: no server
 * change. While a bow is drawn Reishi motes stream in to the bow, a glow grows on it, and from about half draw to full
 * draw the world around the archer is lit blue-white ({@link VfxBowLight}, or a flat light pool of particles where that
 * pass cannot run); the local archer's picture lifts and cools. Holding at full draw keeps a steady pulse. On release:
 * a short flash, a ring and sparks, and the arrow (once the server's projectile arrives) carries a ribbon trail that is
 * wider, longer and brighter the fuller the draw was. Ginrei Kojaku's charge is bigger in every respect.
 * <p>Options: screen-effects scales the grade (0 off, 1 half); reduced motion drops the release flash and the pulse;
 * fancy glow off draws the glow particles translucent (their own switch); big moments off or a shader pack: the
 * particle light pool and a flat screen tint replace the pass.
 */
public final class VfxBowCharge {
    // ---------------------------------------------------------------------------------------------- tuning (Design/VFX.md)
    /** Reishi colours: the mod's Reishi blue-white and white-hot. */
    static final int REISHI = 0xBFE8FF;
    static final int REISHI_DEEP = 0x5AA8F0;
    static final int WHITE = 0xF4FBFF;
    /** Archers farther than this from the camera are ignored. */
    private static final double RANGE = 48;
    /** Ticks of draw for a full bow (vanilla BowItem: power 1 at 20 ticks). */
    private static final float FULL_DRAW_TICKS = 20f;
    /** The light starts at this share of the draw and is full at full draw. */
    private static final float LIGHT_FROM = 0.4f;
    /** Light radius (blocks) at no light and at full light; Ginrei Kojaku multiplies by {@link #GINREI}. */
    private static final float RADIUS_MIN = 3.5f, RADIUS_FULL = 9f;
    /** Ginrei Kojaku's charge against Kojaku's: light, radius, motes, rings. */
    private static final float GINREI = 1.45f;
    /** Full-draw pulse: depth and speed (radians per tick). */
    private static final float PULSE_DEPTH = 0.14f, PULSE_SPEED = 0.42f;
    /** Release flash: added light at the moment of release (times draw power), and how fast it fades per tick. */
    private static final float FLASH_LIGHT = 1.6f, FLASH_FADE = 0.2f;
    /** Local grade at full light and the extra grade of the flash (before the screen-effects option). */
    private static final float GRADE_FULL = 0.34f, GRADE_FLASH = 0.22f;
    /** Flat screen tint (alpha at grade 1) used when the pass cannot run. */
    private static final float TINT_FALLBACK = 0.26f;

    // ---------------------------------------------------------------------------------------------- state
    static final class Archer {
        final Player player;
        boolean drawing;
        boolean ginrei;
        int ticks;
        float draw;
        float power;
        float light;
        float flash;
        int fullSince = -1;
        int seen;

        Archer(Player player) {
            this.player = player;
        }

        float strength() {
            return light + flash;
        }
    }

    private static final class Release {
        final Player player;
        final float power;
        final boolean ginrei;
        int age;

        Release(Player player, float power, boolean ginrei) {
            this.player = player;
            this.power = power;
            this.ginrei = ginrei;
        }
    }

    private static final class Shot {
        final BleachProjectile projectile;
        final float power;
        final boolean ginrei;
        VfxMesh.Ribbon ribbon;

        Shot(BleachProjectile projectile, float power, boolean ginrei) {
            this.projectile = projectile;
            this.power = power;
            this.ginrei = ginrei;
        }
    }

    private static final Map<Integer, Archer> ARCHERS = new HashMap<>();
    private static final List<Release> PENDING = new ArrayList<>();
    private static final List<Shot> SHOTS = new ArrayList<>();
    private static ClientLevel lastLevel;
    private static int clock;

    // ---------------------------------------------------------------------------------------------- tick

    /** Once per client tick (after the VFX lane's own tick). */
    public static void tick() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != lastLevel) {
            lastLevel = mc.level;
            clear();
        }
        if (mc.level == null || mc.isPaused()) {
            return;
        }
        clock++;
        Vec3 cam = mc.gameRenderer.mainCamera().position();
        for (Player p : mc.level.players()) {
            if (p.distanceToSqr(cam) > RANGE * RANGE) {
                continue;
            }
            ItemStack use = p.isUsingItem() ? p.getUseItem() : ItemStack.EMPTY;
            boolean drawing = use.getItem() instanceof ReishiBowItem;
            Archer a = ARCHERS.get(p.getId());
            if (a == null || a.player != p) {
                if (!drawing) {
                    continue;
                }
                a = new Archer(p);
                ARCHERS.put(p.getId(), a);
            }
            a.seen = clock;
            if (drawing) {
                a.ginrei = use.is(CombatItems.GINREI_KOJAKU.get());
                a.ticks = p.getTicksUsingItem();
                a.draw = Math.min(1f, a.ticks / FULL_DRAW_TICKS);
                a.power = BowItem.getPowerForTime(a.ticks);
                a.drawing = true;
                if (a.draw >= 1f && a.fullSince < 0) {
                    a.fullSince = clock;
                }
                charge(mc, a);
            } else if (a.drawing) {
                a.drawing = false;
                a.fullSince = -1;
                if (a.power >= PathStats.MIN_DRAW_POWER) {
                    release(mc, a);
                }
                a.draw = 0f;
                a.ticks = 0;
            }
            float target = a.drawing ? smooth(LIGHT_FROM, 1f, a.draw) * pulse(a) : 0f;
            a.light += (target - a.light) * (target > a.light ? 0.55f : 0.3f);
            a.flash = Math.max(0f, a.flash - FLASH_FADE);
        }
        for (Iterator<Archer> it = ARCHERS.values().iterator(); it.hasNext(); ) {
            Archer a = it.next();
            if (a.seen != clock || a.player.isRemoved() || (!a.drawing && a.strength() < 0.01f)) {
                it.remove();
            }
        }
        claimArrows(mc);
        feedTrails(mc);
    }

    /** 1 below full draw; at full draw a slow steady swell (still under reduced motion: no swell). */
    private static float pulse(Archer a) {
        if (a.fullSince < 0 || VfxConfig.reducedMotion()) {
            return 1f;
        }
        return 1f - PULSE_DEPTH * 0.5f + PULSE_DEPTH * 0.5f * Mth.sin((clock - a.fullSince) * PULSE_SPEED);
    }

    private static float smooth(float from, float to, float x) {
        float t = Math.clamp((x - from) / (to - from), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    // ---------------------------------------------------------------------------------------------- while drawn

    private static void charge(Minecraft mc, Archer a) {
        Player p = a.player;
        boolean fp = firstPerson(mc, p);
        Vec3 bow = bowPos(mc, p, 1f);
        float g = a.ginrei ? GINREI : 1f;
        float density = VfxSpawn.density();
        // motes drawn in from all round to the bow, carried with the archer; more and from farther as the draw grows
        float want = (1.2f + 3.2f * a.draw) * g * density;
        int n = (int) want + (VfxSpawn.RAND.nextFloat() < want - (int) want ? 1 : 0);
        for (int i = 0; i < n; i++) {
            float r = VfxSpawn.range(1.4f, 2.6f) * g * (fp ? 1.2f : 1f);
            float u = VfxSpawn.RAND.nextFloat() * 2f - 1f;
            float t = VfxSpawn.RAND.nextFloat() * Mth.TWO_PI;
            float s = Mth.sqrt(1f - u * u);
            double sx = bow.x + s * Mth.cos(t) * r, sy = bow.y + u * r * 0.7f, sz = bow.z + s * Mth.sin(t) * r;
            int life = VfxSpawn.range(8, 13);
            BleachParticle m = VfxSpawn.at(null, VfxParticles.MOTE, sx, sy, sz);
            if (m == null) {
                break;
            }
            m.pickFrame(VfxSpawn.RAND.nextInt(3), 3);
            m.life(life).size(fp ? 0.035f : 0.06f, 0.015f, VfxTune.IN_CUBIC).colors(REISHI, WHITE).alpha(0.95f, 0.25f, 0.2f)
                    .vel((bow.x - sx) / life, (bow.y - sy) / life, (bow.z - sz) / life).drag(1f).glow();
            m.follow(p);
        }
        // the glow on the bow (and on the nocked arrow), growing with the draw
        float light = a.light;
        BleachParticle glow = VfxSpawn.at(null, VfxParticles.GLOW, bow.x, bow.y, bow.z);
        if (glow != null) {
            float size = (0.16f + 0.42f * light) * g * (fp ? 0.35f : 1f);
            glow.pickFrame(0, 2);
            glow.life(2).size(size, size, VfxTune.LINEAR).color(a.draw >= 1f ? WHITE : REISHI)
                    .alpha(0.35f + 0.5f * light, 0f, 0.5f).glow();
            glow.follow(p);
        }
        // where the screen pass cannot run: a flat pool of light on the ground under the archer
        if (!VfxBowLight.available() && light > 0.05f && p.onGround()) {
            BleachParticle pool = VfxSpawn.at(null, VfxParticles.GLOW, p.getX(), p.getY() + 0.03, p.getZ());
            if (pool != null) {
                float size = (1.2f + 2.4f * light) * g;
                pool.pickFrame(0, 2);
                pool.life(2).size(size, size, VfxTune.LINEAR).color(REISHI).alpha(0.4f * light, 0f, 0.5f)
                        .face(BleachParticle.FACE_FLAT).glow();
                pool.follow(p);
            }
        }
        // the full-draw pulse: a faint ring breathing out round the bow (not in first person: it would fill the view)
        if (a.fullSince >= 0 && !fp && !VfxConfig.reducedMotion() && (clock - a.fullSince) % 12 == 0) {
            Vec3 look = p.getViewVector(1f);
            VfxMesh.ring(bow.x, bow.y, bow.z, (float) look.x, (float) look.y, (float) look.z, 0.2f * g, 0.75f * g, 0.07f,
                    VfxTune.OUT_CUBIC, 12, REISHI, -1, 0.55f);
        }
    }

    // ---------------------------------------------------------------------------------------------- release

    private static void release(Minecraft mc, Archer a) {
        Player p = a.player;
        boolean fp = firstPerson(mc, p);
        float power = a.power;
        float g = a.ginrei ? GINREI : 1f;
        a.flash = FLASH_LIGHT * power * (a.ginrei ? 1.25f : 1f);
        Vec3 look = p.getViewVector(1f);
        // the ring: in front of the bow (first person: farther out, so it frames the shot instead of covering it)
        Vec3 at = fp ? p.getEyePosition(1f).add(look.scale(2.2)) : bowPos(mc, p, 1f).add(look.scale(0.6));
        VfxMesh.ring(at.x, at.y, at.z, (float) look.x, (float) look.y, (float) look.z, 0.15f, (0.8f + 0.9f * power) * g * (fp ? 1.4f : 1f),
                0.16f * g, VfxTune.OUT_CUBIC, 9, WHITE, REISHI_DEEP, 0.95f);
        // sparks thrown forward in a cone
        int sparks = (int) ((8 + 14 * power) * g * VfxSpawn.density());
        for (int i = 0; i < sparks; i++) {
            BleachParticle s = VfxSpawn.at(null, VfxParticles.SPARK, at.x, at.y, at.z);
            if (s == null) {
                break;
            }
            float sp = VfxSpawn.range(0.12f, 0.45f) * (0.6f + power);
            s.pickFrame(VfxSpawn.RAND.nextInt(2), 2);
            s.life(VfxSpawn.range(5, 9)).size(0.07f, 0.01f, VfxTune.OUT_CUBIC).colors(WHITE, REISHI).alpha(1f, 0f, 0.4f)
                    .vel(look.x * sp + VfxSpawn.signed() * 0.12f, look.y * sp + VfxSpawn.signed() * 0.12f,
                            look.z * sp + VfxSpawn.signed() * 0.12f)
                    .drag(0.82f).alignVelocity().glow();
        }
        if (p == mc.player) {
            // a short white pulse on the archer's own screen (VfxScreen drops it under reduced motion or screen effects 0)
            VfxScreen.flash(WHITE, 0.16f + 0.2f * power * (a.ginrei ? 1.2f : 1f), 3);
        }
        PENDING.add(new Release(p, power, a.ginrei));
    }

    /** Finds the arrow each release fired (it arrives from the server a tick or two later) and gives it a trail. */
    private static void claimArrows(Minecraft mc) {
        for (Iterator<Release> it = PENDING.iterator(); it.hasNext(); ) {
            Release r = it.next();
            if (++r.age > 10 || r.player.isRemoved()) {
                it.remove();
                continue;
            }
            AABB box = r.player.getBoundingBox().inflate(6 + 5 * r.age);
            List<BleachProjectile> found = mc.level.getEntitiesOfClass(BleachProjectile.class, box, e -> e.tickCount <= 12
                    && e.getOwner() == r.player && (e.kind() == ProjectileKind.HEILIG_PFEIL || e.kind() == ProjectileKind.SEELE_SCHNEIDER)
                    && !tracked(e));
            if (!found.isEmpty()) {
                SHOTS.add(new Shot(found.get(0), r.power, r.ginrei));
                it.remove();
            }
        }
    }

    private static boolean tracked(BleachProjectile e) {
        for (Shot s : SHOTS) {
            if (s.projectile == e) {
                return true;
            }
        }
        return false;
    }

    private static void feedTrails(Minecraft mc) {
        for (Iterator<Shot> it = SHOTS.iterator(); it.hasNext(); ) {
            Shot s = it.next();
            BleachProjectile p = s.projectile;
            if (p.isRemoved() || p.level() != mc.level) {
                if (s.ribbon != null && s.ribbon.owner == s) {
                    s.ribbon.release();
                }
                it.remove();
                continue;
            }
            float k = s.power * (s.ginrei ? 1.25f : 1f);
            if (s.ribbon == null || !s.ribbon.live || s.ribbon.owner != s) {
                s.ribbon = VfxMesh.ribbon(0.05f + 0.13f * k, 5f + 10f * k, REISHI, WHITE, -1, 0.35f + 0.6f * Math.min(1f, k),
                        VfxMesh.BAND_SOFT);
                if (s.ribbon != null) {
                    s.ribbon.owner = s;
                    s.ribbon.follow = p;
                    s.ribbon.oy = p.getBbHeight() * 0.5;
                }
            }
            // a few sparkles shed along the way, more for a fuller draw
            float want = 1.6f * k * VfxSpawn.density();
            int n = (int) want + (VfxSpawn.RAND.nextFloat() < want - (int) want ? 1 : 0);
            for (int i = 0; i < n; i++) {
                double f = VfxSpawn.RAND.nextFloat();
                Vec3 v = p.getDeltaMovement();
                BleachParticle m = VfxSpawn.at(null, VfxParticles.MOTE, p.getX() - v.x * f, p.getY() + p.getBbHeight() * 0.5 - v.y * f,
                        p.getZ() - v.z * f);
                if (m == null) {
                    break;
                }
                m.pickFrame(VfxSpawn.RAND.nextInt(3), 3);
                m.life(VfxSpawn.range(6, 11)).size(0.07f * (0.6f + k), 0.01f, VfxTune.IN_CUBIC).colors(WHITE, REISHI)
                        .alpha(0.9f, 0f, 0.5f).vel(VfxSpawn.signed() * 0.02f, VfxSpawn.signed() * 0.02f, VfxSpawn.signed() * 0.02f)
                        .drag(0.9f).glow();
            }
        }
    }

    // ---------------------------------------------------------------------------------------------- frame

    /** Any light to draw (the pass skips itself otherwise). */
    static boolean anyLight() {
        for (Archer a : ARCHERS.values()) {
            if (a.strength() > 0.01f) {
                return true;
            }
        }
        return false;
    }

    /**
     * Fills {@link VfxBowLight}'s slots with this frame's lights, nearest archers first, camera-relative; returns how
     * many.
     */
    static int lights(double cx, double cy, double cz, float partial) {
        Minecraft mc = Minecraft.getInstance();
        int n = 0;
        // at most four: the strongest first (simple selection, the map is tiny)
        boolean[] used = new boolean[ARCHERS.size()];
        Archer[] all = ARCHERS.values().toArray(new Archer[0]);
        while (n < VfxBowLight.SLOTS) {
            int best = -1;
            double bestScore = 0;
            for (int i = 0; i < all.length; i++) {
                if (used[i] || all[i].strength() <= 0.01f) {
                    continue;
                }
                double d = all[i].player.distanceToSqr(cx, cy, cz);
                double score = all[i].strength() / (1.0 + d * 0.01);
                if (score > bestScore) {
                    bestScore = score;
                    best = i;
                }
            }
            if (best < 0) {
                break;
            }
            used[best] = true;
            Archer a = all[best];
            Vec3 bow = bowPos(mc, a.player, partial);
            float g = a.ginrei ? GINREI : 1f;
            float s = a.light * g + a.flash;
            boolean fp = firstPerson(mc, a.player);
            VfxBowLight.X[n] = (float) (bow.x - cx);
            VfxBowLight.Y[n] = (float) (bow.y - cy);
            VfxBowLight.Z[n] = (float) (bow.z - cz);
            VfxBowLight.RADIUS[n] = (RADIUS_MIN + (RADIUS_FULL - RADIUS_MIN) * Math.min(1f, a.light + a.flash * 0.5f)) * g;
            VfxBowLight.POWER[n] = Math.min(2.2f, s * 0.9f);
            VfxBowLight.COLOR[n] = a.flash > a.light ? WHITE : REISHI;
            // the halo sits on the bow; in first person the bow is a hand's breadth from the eye, so it stays small
            VfxBowLight.HALO[n] = (0.22f + 0.3f * a.light) * g * (fp ? 0.3f : 1f);
            VfxBowLight.HALO_POWER[n] = Math.min(1.2f, s * (fp ? 0.35f : 0.6f));
            n++;
        }
        for (int i = n; i < VfxBowLight.SLOTS; i++) {
            VfxBowLight.POWER[i] = 0f;
            VfxBowLight.HALO_POWER[i] = 0f;
        }
        return n;
    }

    /** The local archer's grade (0..1, already scaled by the screen-effects option; the flash part off under reduced motion). */
    static float localGrade() {
        Minecraft mc = Minecraft.getInstance();
        int option = VfxConfig.screenEffects();
        if (mc.player == null || option == 0) {
            return 0f;
        }
        Archer a = ARCHERS.get(mc.player.getId());
        if (a == null || a.player != mc.player) {
            return 0f;
        }
        float g = a.ginrei ? 1.2f : 1f;
        float grade = GRADE_FULL * a.light * g + (VfxConfig.reducedMotion() ? 0f : GRADE_FLASH * Math.min(1f, a.flash));
        return grade * (option == 1 ? VfxTune.SCREEN_SUBTLE : 1f);
    }

    /** GUI layer: the flat lift-and-cool tint, only where the pass cannot draw the grade itself. */
    public static void renderScreen(GuiGraphicsExtractor g, DeltaTracker delta) {
        if (VfxBowLight.available()) {
            return;
        }
        float grade = localGrade();
        if (grade <= 0.005f) {
            return;
        }
        int alpha = (int) (Math.min(1f, grade * TINT_FALLBACK) * 255f);
        g.fill(0, 0, g.guiWidth(), g.guiHeight(), (alpha << 24) | REISHI);
    }

    // ---------------------------------------------------------------------------------------------- helpers

    private static boolean firstPerson(Minecraft mc, Player p) {
        return p == mc.player && mc.options.getCameraType().isFirstPerson();
    }

    /**
     * Where the bow is. Third person: in the right fist, the arm held straight out along the look (vanilla's
     * BOW_AND_ARROW pose: shoulder 5 px right of the body's middle and a little under the eye, the fist 10 px out).
     * The local player in first person: where the first-person bow is drawn, lower right in front of the eye.
     */
    static Vec3 bowPos(Minecraft mc, Player p, float partial) {
        if (firstPerson(mc, p)) {
            Camera c = mc.gameRenderer.mainCamera();
            Vector3fc f = c.forwardVector(), u = c.upVector(), l = c.leftVector();
            Vec3 o = c.position();
            return new Vec3(o.x + f.x() * 0.62 - l.x() * 0.24 - u.x() * 0.26,
                    o.y + f.y() * 0.62 - l.y() * 0.24 - u.y() * 0.26,
                    o.z + f.z() * 0.62 - l.z() * 0.24 - u.z() * 0.26);
        }
        Vec3 eye = p.getEyePosition(partial);
        Vec3 look = p.getViewVector(partial);
        float yaw = p.getViewYRot(partial) * Mth.DEG_TO_RAD;
        double rx = -Mth.cos(yaw), rz = -Mth.sin(yaw);
        double side = 0.29 * p.getScale();
        return new Vec3(eye.x + rx * side + look.x * 0.62, eye.y - 0.22 + look.y * 0.62, eye.z + rz * side + look.z * 0.62);
    }

    static void clear() {
        ARCHERS.clear();
        PENDING.clear();
        SHOTS.clear();
    }

    private VfxBowCharge() {
    }
}
