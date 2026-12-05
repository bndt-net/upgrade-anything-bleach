package com.bleachmod.client.vfx;

import com.bleachmod.BleachMod;
import com.bleachmod.client.VfxClient;
import com.bleachmod.combat.CombatStats;
import com.bleachmod.vfx.VfxKind;
import com.mojang.blaze3d.platform.NativeImage;
import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.EnumSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.atomic.AtomicInteger;
import net.minecraft.client.CameraType;
import net.minecraft.client.InactivityFpsLimit;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.LevelLoadingScreen;
import net.minecraft.client.tutorial.TutorialSteps;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Util;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.storage.LevelStorageSource;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.common.NeoForge;

/**
 * The scripted screenshot run: plays every effect of this lane in the real client and saves pictures of it, with nobody
 * at the keyboard. It is a development aid only. {@link VfxClientHooks#armShotsIfAsked()} loads this class when, in a
 * development run started with {@code -Dbleachmod.vfxshots=true} (through {@code JAVA_TOOL_OPTIONS}), the file
 * {@code <game folder>/vfxshots/script.txt} exists; otherwise the class is never touched.
 *
 * <p>What it does, all from the client tick:
 * <ol>
 * <li>waits for the title screen, reads the script, then deletes and recreates the flat creative world
 * {@value #WORLD};</li>
 * <li>stops time and weather, clears the mobs, and puts an armour stand down as the marker and stand-in wielder;</li>
 * <li>for every {@link VfxKind} (the list is the enum itself, nothing is kept by hand): plays it through
 * {@link VfxClient#preview(VfxKind, Entity, Vec3, float, float)} and saves three pictures (start, peak, tail) from a
 * fixed camera with the HUD and chat hidden; then, if asked, one picture of each peak at midnight;</li>
 * <li>a first-person pass (HUD shown): each kind that touches the screen, played on the player, and each
 * {@link VfxScreen} treatment and pressure level on its own, to check the middle of the screen stays clear;</li>
 * <li>writes one line per job to {@code out/report.txt}, a totals line and {@code VFXSHOTS DONE}, then quits.</li>
 * </ol>
 *
 * <p>Script lines (blank lines and lines starting with {@code #} are ignored; an empty script means: noon pass, self
 * pass and screen pass):
 * <pre>
 * window &lt;w&gt; &lt;h&gt;        size of the game window (pictures have this size)
 * time noon|midnight|none a world pass at that time; noon saves three pictures per kind, midnight the peak only;
 *                         none: no world pass
 * self on|off             the first-person pass of the kinds (default on)
 * screen on|off           the screen-treatment pass (default on)
 * only KIND,KIND          only these kinds (for a quick second look)
 * shot KIND a b c         the effect ages (ticks) to photograph for that kind, instead of the ones worked out
 * selfshot KIND a b c     the same for the first-person pass (a sequence: wind-up, hit, aftermath ...)
 * compare on              every job twice: first without the big-moment director (file suffix _before), then with it
 * camera KIND dx dy dz yaw pitch   one more noon job for that kind from this camera (blocks from the stand, which looks
 *                         along +X; yaw and pitch as the player's), saved as {@code <kind>_cam_1.png ..}
 * floor &lt;block id&gt;        replaces the grass under the stage, e.g. minecraft:gray_concrete
 * weather NAME            that Bankai's weather (daiguren, hakka, kageyoshi, zanka, tensa) on the camera player in every job;
 *                         {@code weather NAME KIND} for that kind's jobs only
 * keep                    leave the game open at the end
 * selfhold KIND scale color fire SHOT shotScale a b c
 *                         a first-person job played as the server plays a held charge (a Cero, Gran Rey Cero): KIND held
 *                         on the camera player at that scale and colour (hex, or -1), fired at tick {@code fire}, when the
 *                         shot's trail SHOT ({@code -} for none) leaves the eyes along the look at Cero speed, drawn at
 *                         shotScale and owned by the player; pictures at ages a b c, saved as {@code <kind>_hold_1.png ..}
 * ownview on|off|both     the caster's own first-person rules ({@link VfxOwnView}); both: every first-person job twice,
 *                         first with them off (file suffix {@code _before}), then on
 * pressure R R ..         per rating R, a job that stands in for the server's Reikaku / goggles pass: the plain
 *                         {@code AURA} call sent every {@code SENSE_INTERVAL} ticks at the stand, at the scale and colour
 *                         {@code Stances.render} gives a spirit of that rating, through {@link VfxClient#serverPlay};
 *                         saved as {@code pressure_<R>_1.png ..} from the pressure camera
 * </pre>
 *
 * <p>Files, all in {@code <game folder>/vfxshots/out/}: {@code <kind>_1.png .. _3.png}, {@code <kind>_night_1.png},
 * {@code <kind>_self_1.png}, {@code <kind>_self_2.png}, {@code screen_<treatment>_1.png .. _3.png},
 * {@code screen_pressure_<level>_1.png} and {@code report.txt}.
 *
 * <p>Report columns: {@code peakParticles}, {@code peakEffects} and {@code peakMeshes} are the counters of
 * {@code /bleachvfx stats}, highest value seen while the job ran. {@code worstFrameMs} is the most work one frame took
 * while the job ran: the client ticks of that frame plus its draw call, without the wait for vsync or the frame limiter
 * (so it is comparable from machine to machine and with the baseline line at the top). {@code sounds} lists the sound
 * ids the effect cues; one that is not registered is marked {@code (MISSING)}.
 *
 * <p>One effect failing does not end the run: a failure in this lane's tick or draw hooks comes back through
 * {@link VfxClientHooks#guard}, is written on that job's line, and the run carries on with the next job. (A failure
 * inside the game's own particle ticking or drawing cannot be caught here.)
 */
final class VfxShots {
    // ---- the run's numbers, in one place ----
    static final String WORLD = "bleach_vfxshots";
    private static final long SEED = 20261204L;
    /** Ticks: title screen settle, world settle, between setup commands, after a teleport, after a time change. */
    private static final int MENU_SETTLE = 20, WORLD_SETTLE = 40, COMMAND_GAP = 3, CAMERA_SETTLE = 12, TIME_SETTLE = 20;
    /** Ticks: empty scene before each job, frames measured for the baseline, after a job's last picture. */
    private static final int JOB_SETTLE = 6, BASELINE_TICKS = 40, TAIL_TICKS = 2;
    /** Ticks after which a job, or a phase that is not the run itself, is given up. */
    private static final int JOB_TIMEOUT = 20 * 30, PHASE_TIMEOUT = 20 * 180;
    /** Frames left out of the frame-time figure after a picture is taken (the read-back is the harness's own cost). */
    private static final int SKIP_FRAMES_AFTER_SHOT = 2;
    /** The stand-in wielder looks along +X; the cameras look along +Z, so what it casts crosses the picture. */
    private static final float STAND_YAW = -90f, STAND_PITCH = 0f;
    /**
     * Camera spots as {block dx, dy, dz from the stand, yaw, pitch}. Far: the big effects, the stand near the middle.
     * Near: small and medium effects. Reach: what flies or stretches away from the stand, which then sits at the right
     * of the picture. Self: on the ground, eye level, for the first-person passes.
     */
    private static final float[] CAM_FAR = {1f, 3f, -13f, 0f, 6f};
    private static final float[] CAM_NEAR = {2f, 3f, -7f, 0f, 20f};
    private static final float[] CAM_REACH = {7f, 3f, -16f, 0f, 6f};
    private static final float[] CAM_SELF = {2f, 0f, -13f, 0f, 0f};
    /** Script {@code pressure}: close enough to read the aura, far enough for the tallest column and its ground ring. */
    private static final float[] CAM_PRESSURE = {1f, 2f, -8f, 0f, 8f};
    /** Script {@code pressure}: the ages photographed (a few re-sends in, as a viewer would see it standing there). */
    private static final int[] AGES_PRESSURE = {10, 30, 55};
    /** The camera spots by index: the four above, then one per {@code camera} script line. */
    private static final List<float[]> CAMS = new ArrayList<>(List.of(CAM_FAR, CAM_NEAR, CAM_REACH, CAM_SELF));
    private static final int FAR = 0, NEAR = 1, REACH = 2, SELF = 3;
    /** Half the size of the floor patch that {@code floor} replaces, in blocks. */
    private static final int FLOOR_HALF = 26;
    /** Ages photographed when an effect has no clear beat: looping effects, flying ones, screen treatments. */
    private static final int[] AGES_LOOP = {2, 12, 30}, AGES_MOVING = {2, 8, 16}, AGES_SCREEN = {0, 14, 40};
    private static final int SCREEN_DEMO_TICKS = 50, PRESSURE_AGE = 10;
    /** First-person pass: just after the beat and a little later. */
    private static final int SELF_AFTER_BEAT_A = 1, SELF_AFTER_BEAT_B = 8;
    /** Effects that reach or sit a long way from the stand (with every flying one): they get the reach camera. */
    private static final Set<VfxKind> REACH_KINDS = EnumSet.of(VfxKind.SHUNPO, VfxKind.HIRENKYAKU, VfxKind.BRINGER_LIGHT,
            VfxKind.FLASH_STING, VfxKind.ZABIMARU_LASH, VfxKind.SHINSO_EXTEND, VfxKind.KAMISHINI_EXTEND,
            VfxKind.HIKOTSU_TAIHO_BEAM, VfxKind.KOTOTSU_APPROACH, VfxKind.RAIKOBEN_EXPLOSION, VfxKind.GARGANTA_OPEN,
            VfxKind.GARGANTA_DRIFT, VfxKind.SENKAIMON_OPEN);
    /**
     * The one table of picture moments: effect ages in ticks (start, peak, tail) per kind. Filled for every kind from
     * its own graph by {@link #agesFor}; an entry put here by hand, or a {@code shot} line in the script, replaces that.
     */
    private static final EnumMap<VfxKind, int[]> AGES = new EnumMap<>(VfxKind.class);

    static {
        // the fireball is at its widest a few ticks after the first flash, long before a third of its length
        AGES.put(VfxKind.RAIKOBEN_EXPLOSION, new int[] {2, 8, 30});
        // the Shikai releases and attacks (VFX pass 10): the big-moment shape forming, at its height, fading
        AGES.put(VfxKind.REL_ZANGETSU, new int[] {14, 18, 28});
        AGES.put(VfxKind.REL_SENBONZAKURA, new int[] {15, 22, 33});
        AGES.put(VfxKind.REL_HYORINMARU, new int[] {17, 24, 34});
        AGES.put(VfxKind.REL_SHIRAYUKI, new int[] {9, 16, 26});
        AGES.put(VfxKind.REL_ZABIMARU, new int[] {14, 18, 22});
        AGES.put(VfxKind.REL_RYUJIN_JAKKA, new int[] {12, 15, 26});
        AGES.put(VfxKind.REL_SHINSO, new int[] {6, 8, 11});
        AGES.put(VfxKind.REL_BENIHIME, new int[] {15, 20, 30});
        AGES.put(VfxKind.REL_SUZUMEBACHI, new int[] {7, 9, 13});
        AGES.put(VfxKind.GETSUGA_IMPACT, new int[] {1, 4, 9});
        AGES.put(VfxKind.PETAL_CONE, new int[] {3, 8, 16});
        AGES.put(VfxKind.ICE_IMPACT, new int[] {1, 4, 10});
        AGES.put(VfxKind.TSUKISHIRO, new int[] {5, 12, 20});
        AGES.put(VfxKind.ZABIMARU_LASH, new int[] {1, 3, 7});
        AGES.put(VfxKind.FLAME_IMPACT, new int[] {2, 5, 12});
        AGES.put(VfxKind.SHINSO_EXTEND, new int[] {1, 3, 6});
        AGES.put(VfxKind.NAKE_IMPACT, new int[] {1, 4, 9});
        AGES.put(VfxKind.FLASH_STING, new int[] {1, 3, 7});
    }

    private enum Phase { WAIT_MENU, WAIT_WORLD, SETUP, BASELINE, RUN, FINISH, DONE }

    private enum Stage { PREPARE, PLAY, WATCH }

    /** One thing to play and photograph, and what was measured while it played. */
    private static final class Job {
        String name, pass, file, time = "noon";
        VfxKind kind;
        /** Screen jobs: the treatment (or -1), and the pressure level (or 0). */
        int treatment = -1, pressure;
        int cam;
        int[] ages;
        /** Played with {@link VfxMoment} switched off (the compare run's "before"). */
        boolean noMoment;
        /** Script {@code pressure}: the spiritual-pressure rating whose server aura is stood in for, or -1. */
        int rating = -1;
        /** Script {@code selfhold}: the held charge, its scale and colour, the tick it fires, its shot and the shot's scale. */
        boolean hold;
        float holdScale = 1f, shotScale = 1f;
        int holdColor = -1, fire;
        VfxKind shot;
        /** Played with the own-view rules off (script {@code ownview off}, or the "before" of {@code ownview both}). */
        boolean noOwn;
        int peakParticles, peakEffects, peakMeshes, shots;
        long worstNs;
        String error;
    }

    private static Path scriptFile, outDir, report;
    private static Phase phase = Phase.WAIT_MENU;
    private static Stage stage = Stage.PREPARE;
    private static int phaseTicks, totalTicks, wait, settle;

    // script
    private static final List<String> TIMES = new ArrayList<>();
    private static final Set<String> ONLY = new TreeSet<>();
    private static final EnumMap<VfxKind, int[]> SCRIPT_AGES = new EnumMap<>(VfxKind.class);
    private static final EnumMap<VfxKind, int[]> SELF_AGES = new EnumMap<>(VfxKind.class);
    private static final EnumMap<VfxKind, Integer> SCRIPT_CAMS = new EnumMap<>(VfxKind.class);
    private static boolean selfPass = true, screenPass = true, keepOpen, compare;
    /** Script {@code selfhold}: the held-charge jobs, as parsed. Script {@code ownview}: "on", "off" or "both". */
    private static final List<Job> HOLDS = new ArrayList<>();
    private static String ownView = "on";
    /** Script {@code time none}: no world pass at all (first-person and hold jobs only). */
    private static boolean worldPass = true;
    /** Script {@code weather NAME}: that Bankai's weather on the camera player in every job ({@link VfxWeather#NAMES} index), or -1. */
    private static int forceWeather = -1;
    /** Script {@code weather NAME KIND}: that weather for that kind's jobs only. */
    private static final java.util.EnumMap<VfxKind, Integer> KIND_WEATHER = new java.util.EnumMap<>(VfxKind.class);
    private static int windowW, windowH;
    private static String floorBlock;
    /** Script {@code pressure}: the ratings, and the index of the pressure camera in {@link #CAMS} (-1 until asked). */
    private static final List<Integer> PRESSURE_RATINGS = new ArrayList<>();
    private static int pressureCam = -1;

    // stage
    private static final ArrayDeque<String> SETUP = new ArrayDeque<>();
    private static int baseX, groundY, baseZ;
    private static Vec3 standFeet;
    private static Entity stand;
    private static String curTime = "";
    private static int curCam = -1;

    // jobs
    private static final List<Job> JOBS = new ArrayList<>();
    private static final int[] COUNTS = new int[5];
    private static int nextJob, jobTick, shotIndex;
    private static Job job;

    // frame time
    private static long tickStartNs, tickWorkNs, frameStartNs, worstNs;
    private static int skipFrames;
    private static boolean measuring;

    // totals
    private static final AtomicInteger PENDING_WRITES = new AtomicInteger();
    private static final Set<String> MISSING_SOUNDS = new TreeSet<>();
    private static int shotsTaken, errors, maxParticles;
    private static long maxWorstNs, baselineNs;
    private static String maxParticlesJob = "none", maxWorstJob = "none";
    private static boolean finished;

    /** Called once at client start, only when the script file exists in a development run. */
    static void arm(Path script) {
        scriptFile = script;
        outDir = script.getParent().resolve("out");
        report = outDir.resolve("report.txt");
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Pre event) -> tickStartNs = Util.getNanos());
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> onTick());
        NeoForge.EVENT_BUS.addListener((RenderFrameEvent.Pre event) -> frameStartNs = Util.getNanos());
        NeoForge.EVENT_BUS.addListener((RenderFrameEvent.Post event) -> onFrameEnd());
        VfxClientHooks.guard = VfxShots::onEffectFailure;
        BleachMod.LOGGER.info("VFXSHOTS armed by {}", script);
    }

    // ------------------------------------------------------------------------------------------------ frame time

    private static void onFrameEnd() {
        long work = Util.getNanos() - frameStartNs + tickWorkNs;
        tickWorkNs = 0;
        if (skipFrames > 0) {
            skipFrames--;
            return;
        }
        if (measuring && work > worstNs) {
            worstNs = work;
        }
    }

    private static void startMeasuring() {
        worstNs = 0;
        skipFrames = 0;
        measuring = true;
    }

    private static String ms(long ns) {
        return String.format(Locale.ROOT, "%.1f", ns / 1.0e6);
    }

    // ------------------------------------------------------------------------------------------------------ tick

    private static void onTick() {
        // this tick's own cost, measured before the harness does anything
        tickWorkNs += Util.getNanos() - tickStartNs;
        if (phase == Phase.DONE) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        totalTicks++;
        phaseTicks++;
        try {
            switch (phase) {
                case WAIT_MENU -> waitMenu(mc);
                case WAIT_WORLD -> waitWorld(mc);
                case SETUP -> setup(mc);
                case BASELINE -> baseline();
                case RUN -> run(mc);
                case FINISH -> finish(mc);
                default -> { }
            }
        } catch (Throwable t) {
            BleachMod.LOGGER.error("VFXSHOTS failed in phase {}", phase, t);
            if (phase == Phase.RUN && job != null) {
                // one job's trouble: note it and go on with the next
                job.error = describe(t);
                endJob(mc);
            } else {
                abort("failed in phase " + phase + ": " + describe(t));
            }
        }
        if (phase != Phase.DONE && phase != Phase.RUN && phase != Phase.FINISH && phaseTicks > PHASE_TIMEOUT) {
            abort("timed out in phase " + phase + " (screen: " + mc.gui.screen() + ")");
        }
    }

    private static void go(Phase next) {
        phase = next;
        phaseTicks = 0;
        wait = 0;
    }

    /** Gives the run up, but still closes the report and quits. */
    private static void abort(String why) {
        BleachMod.LOGGER.error("VFXSHOTS ABORTED: {}", why);
        if (!finished) {
            finished = true;
            line("VFXSHOTS ABORTED: " + why);
        }
        go(Phase.FINISH);
    }

    private static String describe(Throwable t) {
        String message = t.getMessage();
        String text = t.getClass().getSimpleName() + (message == null ? "" : ": " + message);
        return text.replaceAll("\\s+", " ");
    }

    /** A failure in this lane's tick or draw hooks while a job plays (every effect has been dropped by then). */
    private static void onEffectFailure(Throwable t) {
        BleachMod.LOGGER.error("VFXSHOTS effect failure during {}", job == null ? "(no job)" : job.name + " " + job.pass, t);
        if (job != null && job.error == null) {
            job.error = describe(t);
        }
    }

    // ------------------------------------------------------------------------------------------- menu and world

    /** Title screen reached = resources loaded, no loading overlay, no world. */
    private static void waitMenu(Minecraft mc) {
        if (!mc.isGameLoadFinished() || mc.gui.overlay() != null || mc.level != null) {
            phaseTicks = 0;   // still loading: the watchdog counts only idle time in the menu
            return;
        }
        if (phaseTicks < MENU_SETTLE) {
            return;
        }
        readScript();
        try {
            Files.createDirectories(outDir);
            // last run's pictures would pass for this run's
            try (DirectoryStream<Path> old = Files.newDirectoryStream(outDir, "*.png")) {
                for (Path p : old) {
                    Files.deleteIfExists(p);
                }
            }
            Files.deleteIfExists(report);
        } catch (IOException e) {
            BleachMod.LOGGER.error("VFXSHOTS cannot prepare {}", outDir, e);
        }
        // an unfocused window must not open the pause menu, and a run without input must not be slowed as "away"
        mc.options.pauseOnLostFocus = false;
        mc.options.onboardAccessibility = false;
        mc.options.inactivityFpsLimit().set(InactivityFpsLimit.MINIMIZED);
        if (windowW > 0 && windowH > 0) {
            mc.getWindow().setWindowed(windowW, windowH);
        }

        String world = WORLD;
        LevelStorageSource source = mc.getLevelSource();
        if (source.levelExists(world)) {
            try (LevelStorageSource.LevelStorageAccess access = source.createAccess(world)) {
                access.deleteLevel();
            } catch (IOException e) {
                BleachMod.LOGGER.warn("VFXSHOTS could not delete the old world {}", world, e);
                world = world + "_" + System.currentTimeMillis();
            }
        }
        LevelSettings settings = new LevelSettings(world, GameType.CREATIVE,
                new LevelSettings.DifficultySettings(Difficulty.PEACEFUL, false, false), true, WorldDataConfiguration.DEFAULT);
        WorldOptions options = new WorldOptions(SEED, false, false);
        BleachMod.LOGGER.info("VFXSHOTS creating flat world '{}'", world);
        mc.createWorldOpenFlows().createFreshLevel(world, settings, options,
                registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value()
                        .createWorldDimensions(),
                mc.gui.screen());
        go(Phase.WAIT_WORLD);
    }

    private static void readScript() {
        String text = "";
        try {
            text = Files.readString(scriptFile, StandardCharsets.UTF_8);
        } catch (IOException e) {
            BleachMod.LOGGER.error("VFXSHOTS could not read {}, running the default passes", scriptFile, e);
        }
        for (String raw : text.split("\\R")) {
            String row = raw.strip();
            if (row.isEmpty() || row.startsWith("#")) {
                continue;
            }
            String[] a = row.split("\\s+");
            try {
                switch (a[0].toLowerCase(Locale.ROOT)) {
                    case "window" -> {
                        windowW = Integer.parseInt(a[1]);
                        windowH = Integer.parseInt(a[2]);
                    }
                    case "time" -> {
                        String t = a[1].toLowerCase(Locale.ROOT);
                        if ((t.equals("noon") || t.equals("midnight")) && !TIMES.contains(t)) {
                            TIMES.add(t);
                        }
                        worldPass &= !t.equals("none");
                    }
                    case "self" -> selfPass = a[1].equalsIgnoreCase("on");
                    case "screen" -> screenPass = a[1].equalsIgnoreCase("on");
                    case "only" -> {
                        for (String k : row.substring(4).split("[,\\s]+")) {
                            if (!k.isEmpty()) {
                                ONLY.add(k.toUpperCase(Locale.ROOT));
                            }
                        }
                    }
                    case "shot", "selfshot" -> {
                        VfxKind kind = VfxKind.valueOf(a[1].toUpperCase(Locale.ROOT));
                        int[] ages = new int[a.length - 2];
                        for (int i = 0; i < ages.length; i++) {
                            ages[i] = Integer.parseInt(a[i + 2]);
                        }
                        if (ages.length > 0) {
                            (a[0].equalsIgnoreCase("shot") ? SCRIPT_AGES : SELF_AGES).put(kind, ordered(ages));
                        }
                    }
                    case "camera" -> {
                        VfxKind kind = VfxKind.valueOf(a[1].toUpperCase(Locale.ROOT));
                        float[] c = new float[5];
                        for (int i = 0; i < 5; i++) {
                            c[i] = Float.parseFloat(a[i + 2]);
                        }
                        // listed now, so the stage setup puts a barrier under it like the others
                        CAMS.add(c);
                        SCRIPT_CAMS.put(kind, CAMS.size() - 1);
                    }
                    case "floor" -> {
                        if (a[1].matches("[a-z0-9_.:-]+")) {
                            floorBlock = a[1];
                        }
                    }
                    case "keep" -> keepOpen = true;
                    case "weather" -> {
                        int w = java.util.Arrays.asList(VfxWeather.NAMES).indexOf(a[1].toLowerCase(Locale.ROOT));
                        if (a.length > 2) {
                            KIND_WEATHER.put(VfxKind.valueOf(a[2].toUpperCase(Locale.ROOT)), w);
                        } else {
                            forceWeather = w;
                        }
                    }
                    case "compare" -> compare = a[1].equalsIgnoreCase("on");
                    case "ownview" -> ownView = a[1].toLowerCase(Locale.ROOT);
                    case "selfhold" -> {
                        Job j = new Job();
                        j.kind = VfxKind.valueOf(a[1].toUpperCase(Locale.ROOT));
                        j.hold = true;
                        j.holdScale = Float.parseFloat(a[2]);
                        j.holdColor = a[3].equals("-1") ? -1 : Integer.parseInt(a[3], 16);
                        j.fire = Integer.parseInt(a[4]);
                        j.shot = a[5].equals("-") ? null : VfxKind.valueOf(a[5].toUpperCase(Locale.ROOT));
                        j.shotScale = Float.parseFloat(a[6]);
                        int[] ages = new int[a.length - 7];
                        for (int i = 0; i < ages.length; i++) {
                            ages[i] = Integer.parseInt(a[i + 7]);
                        }
                        j.ages = ordered(ages.length > 0 ? ages : new int[] {j.fire - 1, j.fire + 3});
                        j.name = j.kind.name();
                        j.pass = "hold";
                        j.file = j.kind.name().toLowerCase(Locale.ROOT) + "_hold";
                        j.cam = SELF;
                        HOLDS.add(j);
                    }
                    case "pressure" -> {
                        for (int i = 1; i < a.length; i++) {
                            PRESSURE_RATINGS.add(Math.max(0, Integer.parseInt(a[i])));
                        }
                        if (pressureCam < 0) {
                            CAMS.add(CAM_PRESSURE);   // listed now, so the stage setup puts a barrier under it
                            pressureCam = CAMS.size() - 1;
                        }
                    }
                    default -> BleachMod.LOGGER.warn("VFXSHOTS unknown script line: {}", row);
                }
            } catch (RuntimeException e) {
                BleachMod.LOGGER.warn("VFXSHOTS bad script line: {}", row, e);
            }
        }
        if (TIMES.isEmpty() && worldPass) {
            TIMES.add("noon");
        }
    }

    private static void waitWorld(Minecraft mc) {
        if (mc.level == null || mc.player == null || mc.gui.overlay() != null || mc.gui.screen() instanceof LevelLoadingScreen) {
            return;
        }
        // any other screen here is unexpected (a warning, a first-join screen): close it and carry on
        if (mc.gui.screen() != null && phaseTicks % 20 == 0) {
            mc.gui.setScreen(null);
        }
        if (!mc.levelRenderer.hasRenderedAllSections() && phaseTicks < 20 * 60) {
            return;
        }
        if (!mc.player.onGround() && phaseTicks < 20 * 70) {
            return;
        }
        if (settle++ < WORLD_SETTLE) {
            return;
        }
        settle = 0;
        mc.getTutorial().setStep(TutorialSteps.NONE);
        mc.gui.toastManager().clear();

        baseX = mc.player.blockPosition().getX();
        baseZ = mc.player.blockPosition().getZ();
        groundY = (int) Math.floor(mc.player.getY() + 0.01);
        standFeet = new Vec3(baseX + 0.5, groundY, baseZ + 0.5);

        SETUP.add("gamerule send_command_feedback false");
        SETUP.add("gamerule advance_time false");
        SETUP.add("gamerule advance_weather false");
        SETUP.add("gamerule spawn_mobs false");
        SETUP.add("weather clear");
        SETUP.add("time set noon");
        // twice: the second sweep takes what the first one dropped
        SETUP.add("kill @e[type=!minecraft:player]");
        SETUP.add("kill @e[type=!minecraft:player]");
        if (floorBlock != null) {
            SETUP.add("fill " + (baseX - FLOOR_HALF) + " " + (groundY - 1) + " " + (baseZ - FLOOR_HALF) + " " + (baseX + FLOOR_HALF)
                    + " " + (groundY - 1) + " " + (baseZ + FLOOR_HALF) + " " + floorBlock);
        }
        // the raised cameras stand on a block nobody sees
        for (float[] cam : CAMS) {
            if (cam[1] > 0f) {
                SETUP.add("setblock " + (baseX + (int) cam[0]) + " " + (groundY + (int) cam[1] - 1) + " " + (baseZ + (int) cam[2])
                        + " minecraft:barrier");
            }
        }
        SETUP.add(String.format(Locale.ROOT, "summon minecraft:armor_stand %.1f %d %.1f {Rotation:[%.1ff,%.1ff],NoGravity:1b,"
                + "ShowArms:1b,NoBasePlate:1b,Invulnerable:1b}", standFeet.x, groundY, standFeet.z, STAND_YAW, STAND_PITCH));
        curTime = "noon";
        BleachMod.LOGGER.info("VFXSHOTS world ready after {} ticks; stage at {} {} {}", totalTicks, baseX, groundY, baseZ);
        go(Phase.SETUP);
    }

    private static void setup(Minecraft mc) {
        if (mc.player == null || mc.level == null) {
            abort("lost the world during setup");
            return;
        }
        if (wait > 0) {
            wait--;
            return;
        }
        if (!SETUP.isEmpty()) {
            mc.player.connection.sendCommand(SETUP.poll());
            wait = SETUP.isEmpty() ? CAMERA_SETTLE : COMMAND_GAP;
            return;
        }
        stand = findStand(mc);
        if (stand == null) {
            BleachMod.LOGGER.warn("VFXSHOTS found no armour stand at the stage; effects play at the spot with no wielder");
        }
        plan();
        // the baseline is measured from the far camera with nothing playing
        camera(mc, FAR);
        go(Phase.BASELINE);
        wait = CAMERA_SETTLE;
    }

    private static Entity findStand(Minecraft mc) {
        Entity best = null;
        double bestD = 4.0;
        for (Entity e : mc.level.entitiesForRendering()) {
            if (e instanceof ArmorStand) {
                double d = e.distanceToSqr(standFeet.x, standFeet.y, standFeet.z);
                if (d < bestD) {
                    best = e;
                    bestD = d;
                }
            }
        }
        return best;
    }

    private static void baseline() {
        if (wait > 0) {
            wait--;
            if (wait == 0) {
                startMeasuring();
            }
            return;
        }
        if (phaseTicks < CAMERA_SETTLE + BASELINE_TICKS) {
            return;
        }
        measuring = false;
        baselineNs = worstNs;
        line("# baseline (empty scene, far camera) worstFrameMs=" + ms(baselineNs));
        go(Phase.RUN);
    }

    // ------------------------------------------------------------------------------------------------- the plan

    /** Builds the job list from the kind enum and the screen-treatment names: nothing is listed by hand. */
    private static void plan() {
        List<VfxKind> kinds = new ArrayList<>();
        for (VfxKind kind : VfxKind.values()) {
            if (ONLY.isEmpty() || ONLY.contains(kind.name())) {
                kinds.add(kind);
            }
        }
        for (VfxKind kind : kinds) {
            VfxGraph.Effect g = VfxGraphData.forKind(kind);
            int[] ages = SCRIPT_AGES.containsKey(kind) ? SCRIPT_AGES.get(kind) : AGES.containsKey(kind) ? AGES.get(kind) : agesFor(g);
            AGES.put(kind, ages);
        }
        for (String time : TIMES) {
            boolean night = time.equals("midnight");
            for (VfxKind kind : kinds) {
                VfxGraph.Effect g = VfxGraphData.forKind(kind);
                int[] ages = AGES.get(kind);
                Job j = new Job();
                j.kind = kind;
                j.name = kind.name();
                j.pass = night ? "night" : "noon";
                j.time = time;
                j.file = kind.name().toLowerCase(Locale.ROOT) + (night ? "_night" : "");
                j.cam = g == null ? NEAR : g.moving || REACH_KINDS.contains(kind) ? REACH : g.budget > VfxTune.BUDGET_MEDIUM ? FAR : NEAR;
                // at night only the peak: it is the glow that is being checked
                j.ages = night ? new int[] {ages[Math.min(1, ages.length - 1)]} : ages;
                JOBS.add(j);
                if (!night && SCRIPT_CAMS.containsKey(kind)) {
                    // the same moments again from the script's camera
                    Job c = new Job();
                    c.kind = kind;
                    c.name = kind.name();
                    c.pass = "cam";
                    c.file = kind.name().toLowerCase(Locale.ROOT) + "_cam";
                    c.cam = SCRIPT_CAMS.get(kind);
                    c.ages = ages;
                    JOBS.add(c);
                }
            }
            for (int rating : PRESSURE_RATINGS) {
                Job j = new Job();
                j.kind = VfxKind.AURA;
                j.rating = rating;
                j.name = "PRESSURE_" + rating;
                j.pass = night ? "night" : "noon";
                j.time = time;
                j.file = "pressure_" + rating + (night ? "_night" : "");
                j.cam = pressureCam;
                j.ages = night ? new int[] {AGES_PRESSURE[1]} : AGES_PRESSURE;
                JOBS.add(j);
            }
        }
        if (selfPass) {
            for (VfxKind kind : kinds) {
                VfxGraph.Effect g = VfxGraphData.forKind(kind);
                if (g == null || !touchesScreen(kind, g)) {
                    continue;
                }
                int beat = Math.max(0, beat(g));
                Job j = new Job();
                j.kind = kind;
                j.name = kind.name();
                j.pass = "self";
                j.file = kind.name().toLowerCase(Locale.ROOT) + "_self";
                j.cam = SELF;
                j.ages = SELF_AGES.containsKey(kind) ? SELF_AGES.get(kind) : new int[] {beat + SELF_AFTER_BEAT_A, beat + SELF_AFTER_BEAT_B};
                JOBS.add(j);
            }
        }
        JOBS.addAll(HOLDS);
        if (!ownView.equals("on")) {
            // the first-person jobs with the own-view rules off: alone ("off"), or each as the "before" of its pair ("both")
            List<Job> out = new ArrayList<>();
            for (Job j : JOBS) {
                if (j.cam == SELF && j.kind != null) {
                    if (ownView.equals("both")) {
                        Job b = copy(j);
                        b.noOwn = true;
                        b.pass = j.pass + "-before";
                        b.file = j.file + "_before";
                        out.add(b);
                    } else {
                        j.noOwn = true;
                    }
                }
                out.add(j);
            }
            JOBS.clear();
            JOBS.addAll(out);
        }
        if (screenPass) {
            for (int i = 0; i < VfxScreen.NAMES.length; i++) {
                Job j = new Job();
                j.treatment = i;
                j.name = "screen_" + VfxScreen.NAMES[i];
                j.pass = "screen";
                j.file = j.name;
                j.cam = SELF;
                j.ages = AGES_SCREEN;
                JOBS.add(j);
            }
            for (int level = 1; level <= 3; level++) {
                Job j = new Job();
                j.pressure = level;
                j.name = "screen_pressure_" + level;
                j.pass = "screen";
                j.file = j.name;
                j.cam = SELF;
                j.ages = new int[] {PRESSURE_AGE};
                JOBS.add(j);
            }
        }
        if (compare) {
            List<Job> both = new ArrayList<>();
            for (Job j : JOBS) {
                if (j.kind != null) {
                    Job b = new Job();
                    b.kind = j.kind;
                    b.name = j.name;
                    b.pass = j.pass + "-before";
                    b.time = j.time;
                    b.file = j.file + "_before";
                    b.cam = j.cam;
                    b.ages = j.ages;
                    b.noMoment = true;
                    both.add(b);
                }
                both.add(j);
            }
            JOBS.clear();
            JOBS.addAll(both);
        }
        int expected = 0;
        for (Job j : JOBS) {
            expected += j.ages.length;
        }
        Minecraft mc = Minecraft.getInstance();
        line("# Bleach VFX screenshot run: kinds=" + kinds.size() + " of " + VfxKind.values().length + " treatments="
                + (screenPass ? VfxScreen.NAMES.length : 0) + " jobs=" + JOBS.size() + " expectedShots=" + expected);
        line("# options: screenEffects=" + VfxConfig.screenEffects() + " reducedMotion=" + VfxConfig.reducedMotion() + " fancyGlow="
                + VfxConfig.fancyGlow() + " bigMoments=" + VfxConfig.bigMoments() + " window=" + mc.getWindow().getWidth() + "x"
                + mc.getWindow().getHeight() + " wielder=" + (stand != null ? "armour stand" : "none"));
        line("# columns: kind pass peakParticles peakEffects peakMeshes worstFrameMs shots ages sounds error");
    }

    private static Job copy(Job j) {
        Job c = new Job();
        c.name = j.name;
        c.pass = j.pass;
        c.file = j.file;
        c.time = j.time;
        c.kind = j.kind;
        c.cam = j.cam;
        c.ages = j.ages;
        c.noMoment = j.noMoment;
        c.hold = j.hold;
        c.holdScale = j.holdScale;
        c.shotScale = j.shotScale;
        c.holdColor = j.holdColor;
        c.fire = j.fire;
        c.shot = j.shot;
        return c;
    }

    /** The tick of an effect's hit: its strongest shake, or failing that its first screen beat after the start. */
    private static int beat(VfxGraph.Effect g) {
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
                if ((m.type == VfxGraph.MSCREEN || m.type == VfxGraph.MBIG || m.type == VfxGraph.MFLASH) && m.t0 > 0
                        && (beat < 0 || m.t0 < beat)) {
                    beat = m.t0;
                }
            }
        }
        return beat;
    }

    /** Start, peak and tail of an effect, worked out from its own graph. */
    private static int[] agesFor(VfxGraph.Effect g) {
        if (g == null) {
            return new int[] {1};
        }
        if (g.moving) {
            return AGES_MOVING;
        }
        if (g.loop) {
            return AGES_LOOP;
        }
        int len = Math.max(6, g.length);
        int beat = beat(g);
        int a, b, c;
        if (beat >= 4) {
            // a wind-up, then the hit: half way up, just after the hit, and well into what it leaves behind
            a = Math.max(1, beat / 2);
            b = beat + 2;
            c = Math.min(len - 2, beat + Math.max(12, (len - beat) * 2 / 3));
        } else {
            a = 1;
            b = Math.clamp(len / 3, 3, 12);
            c = Math.clamp(len * 3 / 4, 6, 50);
        }
        return ordered(new int[] {a, b, c});
    }

    /** Makes ages usable: none below zero, each later than the one before. */
    private static int[] ordered(int[] ages) {
        int[] out = ages.clone();
        for (int i = 0; i < out.length; i++) {
            out[i] = Math.max(i == 0 ? 0 : out[i - 1] + 1, out[i]);
        }
        return out;
    }

    /** Whether the wielder's own view is worth a picture: a release, or anything with a screen or big-moment layer. */
    private static boolean touchesScreen(VfxKind kind, VfxGraph.Effect g) {
        if (kind.name().startsWith("REL_") || kind.name().startsWith("RELEASE_")) {
            return true;
        }
        for (VfxGraph.M m : g.m) {
            if (m.type == VfxGraph.MSCREEN || m.type == VfxGraph.MFLASH || m.type == VfxGraph.MPRESS || m.type == VfxGraph.MBIG) {
                return true;
            }
        }
        return false;
    }

    private static String sounds(VfxGraph.Effect g) {
        Set<String> ids = new LinkedHashSet<>();
        if (g != null) {
            for (VfxGraph.M m : g.m) {
                if (m.type == VfxGraph.MSOUND && m.snd != null) {
                    ids.add(m.snd);
                }
            }
        }
        if (ids.isEmpty()) {
            return "none";
        }
        StringBuilder sb = new StringBuilder();
        for (String id : ids) {
            Identifier key = Identifier.tryParse(id);
            boolean known = key != null && BuiltInRegistries.SOUND_EVENT.getOptional(key).isPresent();
            if (!known) {
                MISSING_SOUNDS.add(id);
            }
            sb.append(sb.isEmpty() ? "" : ",").append(id).append(known ? "" : "(MISSING)");
        }
        return sb.toString();
    }

    // -------------------------------------------------------------------------------------------------- the run

    private static void run(Minecraft mc) {
        if (mc.player == null || mc.level == null) {
            abort("lost the world while running");
            return;
        }
        if (mc.gui.screen() != null) {
            mc.gui.setScreen(null);   // a screen would pause the world
        }
        if (wait > 0) {
            wait--;
            return;
        }
        if (job == null) {
            if (nextJob >= JOBS.size()) {
                totals();
                go(Phase.FINISH);
                return;
            }
            job = JOBS.get(nextJob++);
            stage = Stage.PREPARE;
            jobTick = 0;
            shotIndex = 0;
        }
        switch (stage) {
            case PREPARE -> {
                if (prepare(mc)) {
                    stage = Stage.PLAY;
                    wait = JOB_SETTLE;
                }
            }
            case PLAY -> {
                startMeasuring();
                long t0 = Util.getNanos();
                // as the lane's own tick-time starts are: stepped from the next tick on
                VfxTimeline.afterTick = true;
                try {
                    play(mc);
                } catch (Throwable t) {
                    BleachMod.LOGGER.error("VFXSHOTS {} {} failed to start", job.name, job.pass, t);
                    job.error = describe(t);
                } finally {
                    VfxTimeline.afterTick = false;
                }
                tickWorkNs += Util.getNanos() - t0;
                sample();
                stage = Stage.WATCH;
            }
            case WATCH -> {
                jobTick++;
                if (job.rating >= 0 && jobTick % CombatStats.SENSE_INTERVAL == 0) {
                    serverAura(job.rating);   // the server's next pass
                }
                if (job.hold && jobTick == job.fire) {
                    fireHeld(mc);             // the key let go: the server's end message and its shot
                }
                sample();
                if (job.error != null) {
                    endJob(mc);
                    return;
                }
                // the last finished frame shows the effect one tick younger than it is now
                while (shotIndex < job.ages.length && jobTick >= job.ages[shotIndex] + 1) {
                    shotIndex++;
                    shot(mc, job.file + "_" + shotIndex);
                    job.shots++;
                }
                int last = job.ages[job.ages.length - 1] + 1;
                if (shotIndex >= job.ages.length && jobTick >= last + TAIL_TICKS) {
                    endJob(mc);
                } else if (jobTick > Math.max(JOB_TIMEOUT, last + TAIL_TICKS)) {
                    job.error = "timed out";
                    endJob(mc);
                }
            }
        }
    }

    /** Brings time, camera and HUD to what the job needs; false while something still has to settle. */
    private static boolean prepare(Minecraft mc) {
        if (!job.time.equals(curTime)) {
            mc.player.connection.sendCommand("time set " + job.time);
            curTime = job.time;
            wait = TIME_SETTLE;
            return false;
        }
        if (job.cam != curCam) {
            camera(mc, job.cam);
            wait = CAMERA_SETTLE;
            return false;
        }
        look(mc, CAMS.get(job.cam)[3], CAMS.get(job.cam)[4]);
        // world pictures: no HUD, no hand; first-person passes: the HUD as the player has it
        boolean hide = job.cam != SELF;
        if (mc.gui.hud.isHidden() != hide) {
            mc.gui.hud.toggle();
        }
        mc.options.setCameraType(CameraType.FIRST_PERSON);
        clearScene(mc);
        return true;
    }

    private static void camera(Minecraft mc, int cam) {
        float[] c = CAMS.get(cam);
        mc.player.connection.sendCommand(String.format(Locale.ROOT, "tp @s %.1f %.1f %.1f %.1f %.1f", baseX + c[0] + 0.5,
                groundY + c[1], baseZ + c[2] + 0.5, c[3], c[4]));
        curCam = cam;
    }

    private static void look(Minecraft mc, float yaw, float pitch) {
        // the client decides its own rotation; old and new are set alike so nothing is blended
        mc.player.setYRot(yaw);
        mc.player.setXRot(pitch);
        mc.player.setYHeadRot(yaw);
        mc.player.yRotO = yaw;
        mc.player.xRotO = pitch;
    }

    /** Nothing of the last job may show in the next: effects, particles, screen treatments, chat. */
    private static void clearScene(Minecraft mc) {
        VfxClientHooks.dropAll();
        VfxScreen.pressure(0);
        // the engine forgets its particles without telling them, so the live count is put right by hand
        mc.particleEngine.clearParticles();
        BleachParticle.live = 0;
        mc.gui.hud.getChat().clearMessages(false);
        mc.gui.toastManager().clear();
    }

    private static void play(Minecraft mc) {
        VfxMoment.enabled = !job.noMoment;
        VfxOwnView.enabled = !job.noOwn;
        int weather = job.kind != null ? KIND_WEATHER.getOrDefault(job.kind, forceWeather) : forceWeather;
        if (weather >= 0) {
            VfxWeather.force(weather, 1_000_000);
        }
        if (job.rating >= 0) {
            serverAura(job.rating);
        } else if (job.kind != null) {
            if (VfxGraphData.forKind(job.kind) == null) {
                job.error = "no effect graph";
            } else if (job.hold && job.fire <= 0) {
                fireHeld(mc);                 // no charge (a Bala): the shot alone, at once
            } else if (job.hold) {
                // as the server's Vfx.chargeHold: from the eyes along the look, held up to the Cero's longest hold
                Vec3 eye = mc.player.getEyePosition();
                Vec3 look = mc.player.getLookAngle();
                VfxTimeline.playChargeHeld(job.kind, mc.player, eye.x, eye.y, eye.z, (float) look.x, (float) look.y, (float) look.z,
                        job.holdScale, job.holdColor, CombatStats.CERO_HOLD_MAX_TICKS);
            } else if (job.cam == SELF) {
                VfxClient.preview(job.kind);
            } else {
                if (stand != null && stand.isRemoved()) {
                    stand = findStand(mc);
                }
                VfxClient.preview(job.kind, stand, standFeet, STAND_YAW, STAND_PITCH);
            }
        } else if (job.treatment >= 0) {
            int color = job.treatment < VfxScreen.DEMO_COLORS.length ? VfxScreen.DEMO_COLORS[job.treatment] : VfxTune.WHITE;
            VfxScreen.start(job.treatment, color, 1f, SCREEN_DEMO_TICKS);
        } else {
            VfxScreen.pressure(job.pressure);
        }
    }

    /**
     * A held charge let go: the server's end message (fired), then the shot's trail as {@code VfxTrails} would attach it
     * to the projectile, which leaves the eyes (0.1 below, as {@code Projectiles.shoot}) along the look at Cero speed.
     */
    private static void fireHeld(Minecraft mc) {
        if (job.fire > 0) {
            VfxTimeline.endCharge(mc.player.getId(), true);
        }
        if (job.shot == null) {
            return;
        }
        Vec3 look = mc.player.getLookAngle();
        // a moving graph goes its direction's length times its scale a tick
        Vec3 v = look.scale(CombatStats.CERO_SPEED / Math.max(0.1f, job.shotScale));
        VfxTimeline.nextShooter = mc.player;
        VfxClientHooks.playHeld(job.shot, mc.player.getX(), mc.player.getEyeY() - 0.1, mc.player.getZ(), (float) v.x, (float) v.y,
                (float) v.z, job.shotScale, job.holdColor, 200);
    }

    /**
     * Stands in for one server pass of Reikaku / the goggles ({@code Stances.render}) seen by this player: the plain
     * {@code AURA} at the stand's feet, sized as {@code Stances.senseScale} sizes it, in the colour of a spirit of this
     * mod ({@link CombatStats#SENSE_SPIRIT_COLOR}).
     */
    private static void serverAura(int rating) {
        float share = Math.clamp(rating / CombatStats.SENSE_RATING_FULL, 0f, 1f);
        float scale = CombatStats.SENSE_SCALE_MIN
                + (CombatStats.SENSE_SCALE_MAX - CombatStats.SENSE_SCALE_MIN) * (float) Math.pow(share, 0.8);
        VfxClient.serverPlay(VfxKind.AURA, standFeet.x, standFeet.y, standFeet.z, 0f, 0f, 0f, scale, CombatStats.SENSE_SPIRIT_COLOR);
    }

    private static void sample() {
        job.peakParticles = Math.max(job.peakParticles, BleachParticle.live);
        job.peakEffects = Math.max(job.peakEffects, VfxTimeline.count());
        VfxMesh.counts(COUNTS);
        int meshes = 0;
        for (int n : COUNTS) {
            meshes += n;
        }
        job.peakMeshes = Math.max(job.peakMeshes, meshes);
    }

    private static void endJob(Minecraft mc) {
        Job j = job;
        job = null;
        measuring = false;
        VfxMoment.enabled = true;
        VfxOwnView.enabled = true;
        j.worstNs = worstNs;
        StringBuilder ages = new StringBuilder();
        for (int a : j.ages) {
            ages.append(ages.isEmpty() ? "" : ",").append(a);
        }
        line(j.name + " pass=" + j.pass + " peakParticles=" + j.peakParticles + " peakEffects=" + j.peakEffects + " peakMeshes="
                + j.peakMeshes + " worstFrameMs=" + ms(j.worstNs) + " shots=" + j.shots + " ages=" + ages + " sounds="
                + (j.kind != null ? sounds(VfxGraphData.forKind(j.kind)) : "none") + " error=" + (j.error == null ? "none" : j.error));
        if (j.error != null) {
            errors++;
        }
        if (j.peakParticles > maxParticles) {
            maxParticles = j.peakParticles;
            maxParticlesJob = j.name + "/" + j.pass;
        }
        if (j.worstNs > maxWorstNs) {
            maxWorstNs = j.worstNs;
            maxWorstJob = j.name + "/" + j.pass;
        }
        try {
            clearScene(mc);
        } catch (Throwable t) {
            BleachMod.LOGGER.error("VFXSHOTS could not clear the scene after {}", j.name, t);
        }
    }

    /**
     * The game's own screenshot read-back (the function behind F2): the last finished frame, HUD included when it is
     * shown. The PNG is written on the IO pool, so the run does not wait for the disk.
     */
    private static void shot(Minecraft mc, String name) {
        File file = outDir.resolve(name + ".png").toFile();
        PENDING_WRITES.incrementAndGet();
        shotsTaken++;
        skipFrames = SKIP_FRAMES_AFTER_SHOT;
        Screenshot.takeScreenshot(mc.gameRenderer.mainRenderTarget(), (NativeImage image) -> Util.ioPool().execute(() -> {
            try (image) {
                image.writeToFile(file);
            } catch (Exception e) {
                BleachMod.LOGGER.error("VFXSHOTS could not save {}", file, e);
            } finally {
                PENDING_WRITES.decrementAndGet();
            }
        }));
    }

    // ------------------------------------------------------------------------------------------------ the report

    private static void line(String text) {
        BleachMod.LOGGER.info("VFXSHOTS {}", text);
        try {
            Files.createDirectories(outDir);
            Files.writeString(report, text + System.lineSeparator(), StandardCharsets.UTF_8, StandardOpenOption.CREATE,
                    StandardOpenOption.APPEND);
        } catch (IOException e) {
            BleachMod.LOGGER.error("VFXSHOTS cannot write {}", report, e);
        }
    }

    private static void totals() {
        if (finished) {
            return;
        }
        finished = true;
        Set<String> kinds = new TreeSet<>();
        for (Job j : JOBS) {
            if (j.kind != null) {
                kinds.add(j.name);
            }
        }
        line("TOTAL jobs=" + JOBS.size() + " kinds=" + kinds.size() + " shots=" + shotsTaken + " errors=" + errors + " missingSounds="
                + (MISSING_SOUNDS.isEmpty() ? "none" : String.join(",", MISSING_SOUNDS)) + " maxPeakParticles=" + maxParticles + " ("
                + maxParticlesJob + ") maxWorstFrameMs=" + ms(maxWorstNs) + " (" + maxWorstJob + ") baselineWorstFrameMs="
                + ms(baselineNs) + " seconds=" + totalTicks / 20);
        line("VFXSHOTS DONE");
    }

    private static void finish(Minecraft mc) {
        // the PNGs are still being written: give them time, but not for ever
        if (PENDING_WRITES.get() > 0 && phaseTicks < 20 * 60) {
            return;
        }
        if (phaseTicks < 10) {
            return;
        }
        VfxClientHooks.guard = null;
        if (mc.gui.hud.isHidden()) {
            mc.gui.hud.toggle();
        }
        BleachMod.LOGGER.info("VFXSHOTS finished: {} pictures in {}", shotsTaken, outDir.toAbsolutePath());
        phase = Phase.DONE;
        if (!keepOpen) {
            mc.stop();   // the Quit Game button's call: saves and closes the integrated server
        }
    }

    private VfxShots() {
    }
}
