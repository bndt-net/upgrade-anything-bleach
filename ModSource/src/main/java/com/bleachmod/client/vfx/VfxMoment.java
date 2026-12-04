package com.bleachmod.client.vfx;

import com.bleachmod.vfx.VfxKind;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * The director of the big moments: a Shikai or Bankai release, the Hollow mask going on, a Resurreccion, a Cero
 * Oscuras and the few other once-a-fight techniques. The effect's own graph draws the move; this class stages the
 * moment around it, timed against the graph's hit (its strongest shake, see {@link #beat}):
 * <ol>
 * <li><b>Wind-up</b> (start to hit): letterbox bars slide in and the release command types itself in the top bar; the
 * border of the view darkens as if the world held its breath; the FOV tightens; a ring is drawn in along the ground; a
 * rising tone is cued so that it ends on the hit.</li>
 * <li><b>Hit</b>: a short hit-stop (the lane's world effects stand still for a few ticks, client only), the centre
 * pulse and a hard edge flash, a kick of the view and a shake, the FOV punches out, the name slams into the bottom bar,
 * a shock ring rolls out along the ground and a pressure wave through the air, and a layered boom.</li>
 * <li><b>Aftermath</b>: the border keeps the moment's colour and eases back, the bars hold and slide away, a low tail.</li>
 * </ol>
 * The tiers (technique, Shikai, mask, Bankai) use the columns of the {@code MOMENT_*} tables in {@link VfxTune}, so a
 * Bankai is always clearly bigger than a Shikai and both bigger than a technique.
 * <p>Who sees what: the world part (rings, wave, dust) is drawn on every client that plays the effect. The camera and
 * screen part is for the player it happens to; bystanders within {@link VfxTune#MOMENT_RADIUS} get a weaker shake and
 * edge treatment, no FOV and no bars, except for a server-called Bankai-tier release (a boss), whose bars and card
 * everyone near sees. Options: {@code bigMoments} off leaves a plain shake and pulse; {@code reducedMotion} drops the
 * shake, kick, FOV, flashes, dimming and hit-stop (the bars and card stay, fading instead of sliding);
 * {@code screenEffects} 0 drops everything on the screen.
 */
final class VfxMoment {
    static final int TECH = 0, SHIKAI = 1, MASK = 2, BANKAI = 3;
    private static final int SLOTS = 4;

    private static final class Moment {
        boolean live;
        VfxInstance e;
        int tier, beat, color, riseAt = -1, tailAt = -1;
        /** 1 for the player it happens to, falling to 0 at the edge of the radius for a bystander. */
        float near;
        boolean local, cinema, hit;
        /** Own ticks since the start (they keep counting through a hit-stop), and that count at the hit. */
        int age, hitAge;
        double x, y, z;
        float scale;
        /** Translation keys of the card's top line (command or label) and bottom line (the name), or null. */
        String label, name;
        /** The label is said in two halves ("Ban... kai!"): the first half types in the wind-up, the rest on the hit. */
        boolean split;
    }

    /** Dev only: the screenshot run turns the director off to photograph an effect as its graph alone draws it. */
    static boolean enabled = true;
    private static final Moment[] M = new Moment[SLOTS];
    private static Moment cinema;
    private static int freezeLeft;

    static {
        for (int i = 0; i < SLOTS; i++) {
            M[i] = new Moment();
        }
    }

    // ------------------------------------------------------------------------------------------------ which moments

    /** The tier of a kind (-1: not a big moment). A Cero is one only when black (Cero Oscuras). */
    static int tier(VfxInstance e) {
        return switch (e.kind) {
            case RELEASE_SHIKAI, REL_ZANGETSU, REL_SENBONZAKURA, REL_HYORINMARU, REL_SHIRAYUKI, REL_ZABIMARU, REL_RYUJIN_JAKKA,
                 REL_SHINSO, REL_BENIHIME, REL_SUZUMEBACHI, REL_QUINCY, REL_FULLBRING -> SHIKAI;
            case RELEASE_BANKAI, REL_TENSA_ZANGETSU, REL_KAGEYOSHI, REL_DAIGUREN, REL_HAKKA, REL_HIHIO_ZABIMARU, REL_ZANKA,
                 REL_KAMISHINI, REL_BENIHIME_ARATAME, REL_JAKUHO_RAIKOBEN, REL_VOLLSTANDIG, REL_FULLBRING_COMPLETE, RESURRECCION,
                 REL_RESURRECCION -> BANKAI;
            case MASK_ON -> MASK;
            case HAKKA_NO_TOGAME, KYOKUJITSUJIN, RAIKOBEN_EXPLOSION, BOSS_ROAR, GRAN_REY_CERO_IMPACT -> TECH;
            case CERO_IMPACT -> dark(rawColor(e)) ? TECH : -1;
            default -> -1;
        };
    }

    /** The card: {label key, name key}; either may be null. Lang entries in {@code tools/lang/vfx.json}. */
    private static String[] card(VfxKind kind) {
        String c = "bleachmod.vfx.card.";
        return switch (kind) {
            case RELEASE_SHIKAI -> new String[] {c + "shikai", null};
            case REL_ZANGETSU -> new String[] {c + "shikai", c + "name.zangetsu"};
            case REL_SENBONZAKURA -> new String[] {c + "cmd.senbonzakura", c + "name.senbonzakura"};
            case REL_HYORINMARU -> new String[] {c + "cmd.hyorinmaru", c + "name.hyorinmaru"};
            case REL_SHIRAYUKI -> new String[] {c + "cmd.sode_no_shirayuki", c + "name.sode_no_shirayuki"};
            case REL_ZABIMARU -> new String[] {c + "cmd.zabimaru", c + "name.zabimaru"};
            case REL_RYUJIN_JAKKA -> new String[] {c + "cmd.ryujin_jakka", c + "name.ryujin_jakka"};
            case REL_SHINSO -> new String[] {c + "cmd.shinso", c + "name.shinso"};
            case REL_BENIHIME -> new String[] {c + "cmd.benihime", c + "name.benihime"};
            case REL_SUZUMEBACHI -> new String[] {c + "cmd.suzumebachi", c + "name.suzumebachi"};
            case REL_QUINCY -> new String[] {c + "quincy", null};
            case REL_FULLBRING -> new String[] {c + "fullbring", null};
            case RELEASE_BANKAI -> new String[] {c + "bankai", null};
            case REL_TENSA_ZANGETSU -> new String[] {c + "bankai", c + "name.tensa_zangetsu"};
            case REL_KAGEYOSHI -> new String[] {c + "bankai", c + "name.senbonzakura_kageyoshi"};
            case REL_DAIGUREN -> new String[] {c + "bankai", c + "name.daiguren_hyorinmaru"};
            case REL_HAKKA -> new String[] {c + "bankai", c + "name.hakka_no_togame"};
            case REL_HIHIO_ZABIMARU -> new String[] {c + "bankai", c + "name.hihio_zabimaru"};
            case REL_ZANKA -> new String[] {c + "bankai", c + "name.zanka_no_tachi"};
            case REL_KAMISHINI -> new String[] {c + "bankai", c + "name.kamishini_no_yari"};
            case REL_BENIHIME_ARATAME -> new String[] {c + "bankai", c + "name.benihime_aratame"};
            case REL_JAKUHO_RAIKOBEN -> new String[] {c + "bankai", c + "name.jakuho_raikoben"};
            case REL_VOLLSTANDIG -> new String[] {c + "vollstandig", null};
            case REL_FULLBRING_COMPLETE -> new String[] {c + "fullbring", c + "name.fullbring_complete"};
            // a player's Resurreccion has no name of its own: the label alone
            case RESURRECCION, REL_RESURRECCION -> new String[] {c + "resurreccion", null};
            default -> new String[] {null, null};
        };
    }

    /** The tick of an effect's hit: its strongest shake, or failing that its first screen, flash or big beat after the start. */
    static int beat(VfxGraph.Effect g) {
        if (g == null) {
            return 0;
        }
        int beat = -1;
        float best = 0f;
        for (VfxGraph.M m : g.m) {
            if (m.type == VfxGraph.MSHAKE && Math.abs(m.alpha) > best) {
                best = Math.abs(m.alpha);
                beat = m.t0;
            }
        }
        if (beat < 0) {
            for (VfxGraph.M m : g.m) {
                if ((m.type == VfxGraph.MSCREEN || m.type == VfxGraph.MBIG || m.type == VfxGraph.MFLASH || m.type == VfxGraph.MPRESS)
                        && m.t0 > 0 && (beat < 0 || m.t0 < beat)) {
                    beat = m.t0;
                }
            }
        }
        return Math.max(0, beat);
    }

    private static int rawColor(VfxInstance e) {
        return e.color >= 0 ? e.color & 0xFFFFFF : e.effectColor;
    }

    private static boolean dark(int c) {
        return ((c >> 16) & 255) + ((c >> 8) & 255) + (c & 255) < 90;
    }

    // ------------------------------------------------------------------------------------------------ running

    /** Called by {@link VfxTimeline#play} for every started instance (after culling), before its first step. */
    static void start(VfxInstance e) {
        if (e.kind == null || !enabled) {
            return;
        }
        int tier = tier(e);
        if (tier < 0) {
            return;
        }
        Moment m = null;
        for (Moment s : M) {
            if (!s.live) {
                m = s;
                break;
            }
        }
        if (m == null) {
            // all busy: the oldest one gives way
            m = M[0];
            for (Moment s : M) {
                if (s.age > m.age) {
                    m = s;
                }
            }
        }
        Minecraft mc = Minecraft.getInstance();
        m.live = true;
        m.e = e;
        m.tier = tier;
        m.beat = beat(e.graph);
        int c = rawColor(e);
        m.color = tier == MASK ? VfxTune.HOLLOW_RED : dark(c) ? VfxTune.DARK_EDGE : c;
        m.x = e.x;
        m.y = e.y;
        m.z = e.z;
        m.scale = e.scale;
        m.age = 0;
        m.hit = false;
        m.hitAge = 0;
        m.tailAt = -1;
        m.local = e.local;
        float radius = VfxTune.MOMENT_RADIUS[tier] * Math.max(1f, e.scale);
        Vec3 cam = mc.gameRenderer.mainCamera().position();
        double d = Math.sqrt(cam.distanceToSqr(e.x, e.y, e.z));
        m.near = m.local ? 1f : d < radius ? (float) (1.0 - d / radius) : 0f;
        String[] card = card(e.kind);
        m.label = card[0];
        m.name = card[1];
        m.split = tier == BANKAI && card[0] != null && (card[0].endsWith(".bankai") || card[0].endsWith(".resurreccion")
                || card[0].endsWith(".vollstandig"));
        boolean big = VfxConfig.bigMoments();
        // bars and card: the player it happens to; and everyone near a server-called Bankai-tier release (a boss)
        m.cinema = big && VfxTune.MOMENT_BAR[tier] > 0f && (m.local || (e.follow == null && tier == BANKAI && m.near > 0f));
        if (m.cinema) {
            cinema = m;
        }
        m.riseAt = -1;
        if (!big) {
            return;
        }
        // --- the wind-up
        if (m.local && m.beat >= 4) {
            // the breath held: it eases in and lets go on the hit (VfxCamera's punch-in shape)
            VfxCamera.fovKick(VfxTune.MOMENT_FOV_IN[tier], m.beat);
        }
        String rise = VfxTune.MOMENT_SND_RISE[tier];
        if (rise != null && m.beat >= VfxTune.MOMENT_GATHER_MIN) {
            // the rise is 24 ticks long at pitch 1: cue it so that it ends on the hit
            int len = Math.round(VfxTune.MOMENT_RISE_TICKS / VfxTune.MOMENT_SND_RISE_PITCH[tier]);
            m.riseAt = Math.max(0, m.beat - len);
        }
        float gather = VfxTune.MOMENT_GATHER_RING[tier];
        if (gather > 0f && m.beat >= VfxTune.MOMENT_GATHER_MIN) {
            double gy = VfxGraph.groundBelow(e.x, e.y + 0.5, e.z, 4) + 0.05;
            VfxMesh.ring(e.x, gy, e.z, 0, 1, 0, gather * e.scale, 0.3f * e.scale, 0.22f * e.scale, VfxTune.IN_CUBIC, m.beat, m.color,
                    VfxGraph.NONE, 0.8f);
        }
    }

    /** True while a hit-stop holds the lane's world effects (particles, meshes, timelines). */
    static boolean frozen() {
        return freezeLeft > 0;
    }

    /** Once a client tick, after the timelines (which a hit-stop skips). */
    static void tick() {
        if (freezeLeft > 0) {
            freezeLeft--;
        }
        for (Moment m : M) {
            if (!m.live) {
                continue;
            }
            if (m.e != null && !m.e.dead) {
                m.x = m.e.x;
                m.y = m.e.y;
                m.z = m.e.z;
            }
            if (m.age == m.riseAt) {
                VfxSound.play(VfxTune.MOMENT_SND_RISE[m.tier], m.x, m.y + 1, m.z, m.local ? 1f : 0.8f, VfxTune.MOMENT_SND_RISE_PITCH[m.tier]);
            }
            // the graph's own beat layers have just run when its age passes the beat
            if (!m.hit && (m.e == null || m.e.dead || m.e.age > m.beat)) {
                m.hit = true;
                m.hitAge = m.age;
                hit(m);
            }
            if (m.age == m.tailAt) {
                String tail = VfxTune.MOMENT_SND_TAIL[m.tier];
                if (tail != null) {
                    VfxSound.play(tail, m.x, m.y + 1, m.z, 0.7f, VfxTune.MOMENT_SND_TAIL_PITCH[m.tier]);
                }
            }
            m.age++;
            if (m.hit && m.age - m.hitAge > end(m)) {
                m.live = false;
                m.e = null;
                if (cinema == m) {
                    cinema = null;
                }
            }
        }
    }

    /** Ticks after the hit until everything this moment put on the screen is gone. */
    private static int end(Moment m) {
        int t = m.tier;
        return Math.max(Math.max(VfxTune.MOMENT_GRADE_TICKS[t], m.cinema ? VfxTune.MOMENT_HOLD[t] + VfxTune.MOMENT_BAR_OUT_TICKS : 0),
                VfxTune.MOMENT_SND_TAIL_DELAY + 1);
    }

    private static void hit(Moment m) {
        int t = m.tier;
        float s = Math.max(1f, m.scale);
        float radius = VfxTune.MOMENT_RADIUS[t] * s;
        if (!VfxConfig.bigMoments()) {
            // plain: one shake and one pulse, nothing staged
            float k = VfxTune.MOMENT_PLAIN;
            if (m.local) {
                VfxCamera.shakeSelf(VfxTune.MOMENT_SHAKE[t] * k, VfxTune.MOMENT_SHAKE_TICKS[t]);
                VfxScreen.start(VfxScreen.PULSE, m.color, VfxTune.MOMENT_PULSE[t] * k, 6);
            } else {
                VfxCamera.shake(m.x, m.y, m.z, radius, VfxTune.MOMENT_SHAKE[t] * k, VfxTune.MOMENT_SHAKE_TICKS[t]);
            }
            return;
        }
        // --- the camera and the screen: the player it happens to, weaker for bystanders
        if (m.local) {
            VfxCamera.kick(VfxTune.MOMENT_KICK[t], VfxTune.MOMENT_KICK_TICKS[t]);
            VfxCamera.shakeSelf(VfxTune.MOMENT_SHAKE[t], VfxTune.MOMENT_SHAKE_TICKS[t]);
            VfxCamera.fovKick(VfxTune.MOMENT_FOV_OUT[t], VfxTune.MOMENT_FOV_OUT_TICKS[t]);
            VfxScreen.start(VfxScreen.PULSE, m.color, VfxTune.MOMENT_PULSE[t], 8);
        } else if (m.near > 0f) {
            VfxCamera.kick(VfxTune.MOMENT_KICK[t] * m.near * 0.6f, VfxTune.MOMENT_KICK_TICKS[t]);
            VfxCamera.shake(m.x, m.y, m.z, radius, VfxTune.MOMENT_SHAKE[t], VfxTune.MOMENT_SHAKE_TICKS[t]);
            VfxScreen.near(m.x, m.y + 1, m.z, radius, false, VfxScreen.PULSE, m.color, VfxTune.MOMENT_PULSE[t], 8);
        }
        if (!VfxConfig.reducedMotion()) {
            int stop = m.local ? VfxTune.MOMENT_HITSTOP[t]
                    : m.near > 0.5f ? VfxTune.MOMENT_HITSTOP[t] - VfxTune.MOMENT_HITSTOP_BYSTANDER_CUT : 0;
            freezeLeft = Math.max(freezeLeft, stop);
        }
        // --- the world, for everyone who sees the effect
        double gy = VfxGraph.groundBelow(m.x, m.y + 0.5, m.z, 4) + 0.06;
        int trail = t == MASK ? VfxTune.BANKAI_BLACK : VfxGraph.mix(m.color, 0, 0.5f);
        float ring = VfxTune.MOMENT_RING[t] * m.scale;
        VfxMesh.ring(m.x, gy, m.z, 0, 1, 0, 0.6f * m.scale, ring, (0.35f + ring * 0.05f), VfxTune.OUT_QUART, VfxTune.MOMENT_RING_LIFE[t],
                VfxTune.WHITE, m.color, 0.95f);
        if (t >= SHIKAI) {
            VfxMesh.ring(m.x, gy + 0.02, m.z, 0, 1, 0, 0.4f * m.scale, ring * 0.7f, 0.9f * m.scale, VfxTune.OUT_CUBIC,
                    VfxTune.MOMENT_RING_LIFE[t] + 6, m.color, trail, 0.7f);
        }
        float wave = VfxTune.MOMENT_WAVE[t] * m.scale;
        if (wave > 0f) {
            VfxMesh.dome(m.x, gy, m.z, 0.8f * m.scale, wave, VfxTune.OUT_CUBIC, VfxTune.MOMENT_WAVE_LIFE[t], m.color, VfxTune.WHITE, 0.4f,
                    true, true);
        }
        if (t == BANKAI) {
            // the ground answers: terrain shock rings in the big-moment pass, dust rolling out, grit thrown up
            VfxBigMoment.add(m.x, gy, m.z, 0f, 0, m.color, VfxTune.WHITE, 1.8f, ring, 0f, VfxBigMoment.RINGS);
            VfxTimeline.play(VfxKind.TERRAIN_DUST, m.x, gy, m.z, 0f, 0f, 0f, 2.6f * m.scale, VfxTune.DUST, null);
            VfxTimeline.play(VfxKind.TERRAIN_DEBRIS, m.x, gy, m.z, 0f, 1f, 0f, 2.2f * m.scale, VfxTune.DEBRIS, null);
        } else if (t == SHIKAI || t == MASK) {
            VfxTimeline.play(VfxKind.TERRAIN_DUST, m.x, gy, m.z, 0f, 0f, 0f, 1.4f * m.scale, VfxTune.DUST, null);
        }
        // --- the boom: two layers under the effect's own sounds, and a low tail later
        VfxSound.play(VfxTune.MOMENT_SND_HIT[t], m.x, m.y + 1, m.z, 1f, VfxTune.MOMENT_SND_HIT_PITCH[t]);
        if (VfxTune.MOMENT_SND_HIT2[t] != null) {
            VfxSound.play(VfxTune.MOMENT_SND_HIT2[t], m.x, m.y + 1, m.z, 0.7f, VfxTune.MOMENT_SND_HIT2_PITCH[t]);
        }
        m.tailAt = m.age + VfxTune.MOMENT_SND_TAIL_DELAY;
    }

    static void clear() {
        for (Moment m : M) {
            m.live = false;
            m.e = null;
        }
        cinema = null;
        freezeLeft = 0;
    }

    // ------------------------------------------------------------------------------------------------ the screen

    static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        int option = VfxConfig.screenEffects();
        if (option == 0 || !VfxConfig.bigMoments()) {
            return;
        }
        // the screen part keeps moving through a hit-stop (its own clock is never held)
        float partial = delta.getGameTimeDeltaPartialTick(false);
        float strength = option == 1 ? VfxTune.SCREEN_SUBTLE : 1f;
        boolean reduced = VfxConfig.reducedMotion();
        for (Moment m : M) {
            if (!m.live || m.near <= 0f || reduced) {
                continue;
            }
            int t = m.tier;
            float k = m.near * strength;
            float age = m.age + partial;
            if (!m.hit) {
                // wind-up: the border darkens and closes in as the hit comes
                if (m.beat > 0 && VfxTune.MOMENT_DIM[t] > 0f) {
                    float p = Math.min(1f, age / m.beat);
                    float a = VfxTune.MOMENT_DIM[t] * k * VfxTune.ease(VfxTune.SMOOTH, p);
                    VfxScreen.overlay(g, VfxScreen.IRIS, 0, Mth.lerp(p, 1.5f, 1.0f), argb(VfxTune.PRESSURE_VIGNETTE, a));
                }
                continue;
            }
            float since = age - m.hitAge;
            // aftermath: the border holds the moment's colour, opening out and easing back
            int grade = VfxTune.MOMENT_GRADE_TICKS[t];
            if (since < grade) {
                float p = since / grade;
                float a = VfxTune.MOMENT_GRADE[t] * k * (1f - VfxTune.ease(VfxTune.SMOOTH, p));
                VfxScreen.overlay(g, VfxScreen.IRIS, 0, 1f + 0.25f * VfxTune.ease(VfxTune.OUT_CUBIC, p), argb(m.color, a));
            }
            // the hit: a hard flash at the border, gone in a few ticks
            int flash = VfxTune.MOMENT_EDGE_FLASH_TICKS[t];
            if (since < flash) {
                float a = VfxTune.MOMENT_EDGE_FLASH[t] * k * (1f - since / flash);
                VfxScreen.overlay(g, VfxScreen.IRIS, 0, 1f, argb(VfxTune.WHITE, a));
                VfxScreen.overlay(g, VfxScreen.IRIS, 0, 1.12f, argb(VfxTune.WHITE, a));
            }
        }
        Moment c = cinema;
        if (c != null && c.live) {
            bars(g, c, partial, reduced);
        }
    }

    /** The letterbox bars and the name card of the moment that owns the screen. */
    private static void bars(GuiGraphicsExtractor g, Moment m, float partial, boolean reduced) {
        int w = g.guiWidth(), h = g.guiHeight();
        int t = m.tier;
        float age = m.age + partial;
        float in = Math.min(1f, age / VfxTune.MOMENT_BAR_IN);
        float out = 1f;
        float since = m.hit ? age - m.hitAge : -1f;
        if (m.hit && since > VfxTune.MOMENT_HOLD[t]) {
            out = Math.max(0f, 1f - (since - VfxTune.MOMENT_HOLD[t]) / VfxTune.MOMENT_BAR_OUT_TICKS);
        }
        float open = VfxTune.ease(VfxTune.OUT_CUBIC, in) * VfxTune.ease(VfxTune.SMOOTH, out);
        if (open <= 0.005f) {
            return;
        }
        int full = Math.max(2, Math.round(VfxTune.MOMENT_BAR[t] * h));
        // reduced motion: the bars fade in place instead of sliding
        int bar = reduced ? full : Math.round(full * open);
        float alpha = reduced ? open : 1f;
        boolean flash = m.hit && since < 2f && !reduced;
        int fill = flash ? VfxGraph.mix(0x000000, m.color, 0.45f) : 0x000000;
        g.fill(0, 0, w, bar, argb(fill, 0.94f * alpha));
        g.fill(0, h - bar, w, h, argb(fill, 0.94f * alpha));
        // the inner edge: one crisp line in the moment's colour (two on the hit)
        int line = flash ? 2 : 1;
        int edge = t == MASK ? VfxTune.HOLLOW_BONE : m.color;
        g.fill(0, bar, w, bar + line, argb(edge, 0.9f * alpha));
        g.fill(0, h - bar - line, w, h - bar, argb(edge, 0.9f * alpha));
        if (t == MASK) {
            // the mask's bars carry its red: a second thin line just inside
            g.fill(0, bar + line + 1, w, bar + line + 2, argb(VfxTune.HOLLOW_RED, 0.8f * alpha));
            g.fill(0, h - bar - line - 2, w, h - bar - line - 1, argb(VfxTune.HOLLOW_RED, 0.8f * alpha));
        }
        card(g, m, w, h, full, bar, alpha * (reduced ? 1f : Math.min(1f, open * 1.5f)), since, reduced);
    }

    private static void card(GuiGraphicsExtractor g, Moment m, int w, int h, int full, int bar, float alpha, float since,
                             boolean reduced) {
        Font font = Minecraft.getInstance().font;
        int t = m.tier;
        int margin = Math.round(w * 0.04f);
        int edge = m.color;
        if (m.label != null && VfxTune.MOMENT_CARD_LABEL[t] > 0f) {
            String text = I18n.get(m.label);
            int shown = text.length();
            if (!m.hit) {
                // typed during the wind-up; a split label ("BANKAI") says only its first half before the hit
                float p = m.beat <= 0 ? 1f : Math.min(1f, (m.age + 1f) / Math.max(1, Math.min(m.beat, VfxTune.MOMENT_CARD_TYPE_TICKS * 3)));
                shown = Math.round(text.length() * p * (m.split ? 0.5f : 1f));
            }
            if (shown > 0) {
                int scale = textScale(VfxTune.MOMENT_CARD_LABEL[t], h, full);
                int y = bar - full + (full - 9 * scale) / 2 + 1;
                boolean flash = m.hit && since < 3f && !reduced;
                draw(g, font, text.substring(0, Math.min(shown, text.length())), margin, y, scale, 1f, flash ? VfxTune.WHITE : 0xF2F2F2,
                        edge, alpha);
            }
        }
        if (m.name != null && m.hit) {
            String text = I18n.get(m.name);
            int scale = textScale(VfxTune.MOMENT_CARD_NAME[t], h, full);
            float slam = reduced ? 1f
                    : Mth.lerp(VfxTune.ease(VfxTune.OUT_CUBIC, Math.min(1f, since / VfxTune.MOMENT_CARD_SLAM_TICKS)), VfxTune.MOMENT_CARD_SLAM, 1f);
            int tw = font.width(text) * scale;
            int x = w - margin - tw;
            int y = h - bar + (full - 9 * scale) / 2 + 1;
            float a = alpha * (reduced ? 1f : Math.min(1f, 0.35f + since / VfxTune.MOMENT_CARD_SLAM_TICKS));
            draw(g, font, text, x, y, scale, slam, VfxTune.WHITE, edge, a);
        }
    }

    /** Whole font pixels: as near the wanted height as possible, never taller than the bar. */
    private static int textScale(float fraction, int h, int full) {
        int s = Math.max(1, Math.round(fraction * h / 9f));
        while (s > 1 && 9 * s > full) {
            s--;
        }
        return s;
    }

    /**
     * Pixel text at a whole-pixel scale: a block of the moment's colour one font pixel down and right (the hard,
     * printed-card edge), the letters over it. {@code slam} > 1 draws it larger about its own centre (the hit).
     */
    private static void draw(GuiGraphicsExtractor g, Font font, String text, int x, int y, int scale, float slam, int color, int edge,
                             float alpha) {
        if (alpha <= 0.02f) {
            return;
        }
        float tw = font.width(text) * scale, th = 9f * scale;
        g.pose().pushMatrix();
        g.pose().translate(x + tw / 2f, y + th / 2f);
        g.pose().scale(scale * slam, scale * slam);
        float ox = -font.width(text) / 2f, oy = -4.5f;
        g.pose().translate(ox, oy);
        g.text(font, text, 1, 1, argb(edge, alpha), false);
        g.text(font, text, 0, 0, argb(color, alpha), false);
        g.pose().popMatrix();
    }

    private static int argb(int rgb, float a) {
        return ((int) (Mth.clamp(a, 0f, 1f) * 255f) << 24) | (rgb & 0xFFFFFF);
    }

    private VfxMoment() {
    }
}
