package com.bleachmod.client.vfx;

import java.util.ArrayList;

import com.bleachmod.vfx.VfxKind;

import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.objects.ObjectIterator;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.player.Player;

/**
 * Pass 7: the weather a Bankai brings, played in addition to the body aura while that Bankai is out. Client only,
 * driven by {@link VfxWatch} from the synced release and the held sword's spirit; no packet and no {@link VfxKind} of
 * its own (the instances run under {@link VfxKind#AURA}). Each field is a looping graph whose layers use the
 * {@link VfxGraph#FIELD} emitter, so it lies wide and uneven around the wielder and trails behind when they run.
 * <ul>
 * <li>Starts {@link VfxTune#AMBIENT_DELAY} ticks after the release (the burst reads first), fades in over
 * {@link VfxTune#AMBIENT_FADE_IN} ticks and thins out over {@link VfxTune#AMBIENT_FADE_OUT} when the form drops; what
 * is already in the air lives out its life where it is.</li>
 * <li>Density = particle setting x fade x distance (full to {@link VfxTune#AMBIENT_FULL_DISTANCE}, then down to
 * {@link VfxTune#AMBIENT_FAR_DENSITY} at the cull distance) x crowd ({@link VfxTune#AMBIENT_SHARE} / fields running)
 * x first person x reduced motion x the {@code bankaiWeather} option. Only the nearest
 * {@link VfxTune#AMBIENT_MAX_SOURCES} run; each spends at most {@link VfxTune#BUDGET_AMBIENT} a second.</li>
 * <li>Pass 7b: each field runs at {@link VfxTune#AMBIENT_BOOST} (density and budget), plus a second, wider instance
 * ({@link VfxTune#AMBIENT_OUTER_SCALE}, {@link VfxTune#AMBIENT_OUTER_DENSITY}) within the secondary distance; and every
 * running field is a source of {@link VfxWeather} (sky, fog, snowfall, dry ground).</li>
 * </ul>
 */
final class VfxAmbient {
    private static final class Field {
        Player player;
        VfxGraph.Effect graph;
        VfxInstance inst;
        /** The second, wider instance of the same field (pass 7b), or null. */
        VfxInstance outer;
        /** {@link VfxWeather} kind of the field, or -1. */
        int kind;
        boolean want;
        boolean self;
        double dist;
        float level;
        int since;
        int stamp;
    }

    private static final Int2ObjectOpenHashMap<Field> FIELDS = new Int2ObjectOpenHashMap<>();
    private static final ArrayList<Field> ORDER = new ArrayList<>();

    /** The {@link VfxWeather} kind of a field, or -1. */
    static int kindOf(VfxGraph.Effect graph) {
        if (graph == VfxGraphData.AMBIENT_DAIGUREN) {
            return VfxWeather.DAIGUREN;
        }
        if (graph == VfxGraphData.AMBIENT_HAKKA) {
            return VfxWeather.HAKKA;
        }
        if (graph == VfxGraphData.AMBIENT_KAGEYOSHI) {
            return VfxWeather.KAGEYOSHI;
        }
        if (graph == VfxGraphData.AMBIENT_ZANKA) {
            return VfxWeather.ZANKA;
        }
        return graph == VfxGraphData.AMBIENT_TENSA ? VfxWeather.TENSA : -1;
    }

    /** The field of a {@link VfxWeather} kind, or null. */
    static VfxGraph.Effect graphOf(int kind) {
        return switch (kind) {
            case VfxWeather.DAIGUREN -> VfxGraphData.AMBIENT_DAIGUREN;
            case VfxWeather.HAKKA -> VfxGraphData.AMBIENT_HAKKA;
            case VfxWeather.KAGEYOSHI -> VfxGraphData.AMBIENT_KAGEYOSHI;
            case VfxWeather.ZANKA -> VfxGraphData.AMBIENT_ZANKA;
            case VfxWeather.TENSA -> VfxGraphData.AMBIENT_TENSA;
            default -> null;
        };
    }

    /** The ambient field of a Bankai by the sword's spirit, or null (that Bankai brings no weather). */
    static VfxGraph.Effect graphFor(String spirit) {
        if (spirit == null) {
            return null;
        }
        return switch (spirit) {
            case "senbonzakura" -> VfxGraphData.AMBIENT_KAGEYOSHI;
            case "hyorinmaru" -> VfxGraphData.AMBIENT_DAIGUREN;
            case "sode_no_shirayuki" -> VfxGraphData.AMBIENT_HAKKA;
            case "ryujin_jakka" -> VfxGraphData.AMBIENT_ZANKA;
            case "zangetsu" -> VfxGraphData.AMBIENT_TENSA;
            // Hihio Zabimaru (the snake is the look), Kamishini no Yari (an instant blade), Benihime Aratame (it
            // remakes what it touches) and Jakuho Raikoben (a launcher) bring no weather: see Design/VFX.md pass 7
            default -> null;
        };
    }

    /**
     * Called every tick for every visible player: {@code graph} = the field they should have now (null = none),
     * {@code dist} = distance to the camera, {@code self} = the local player seen in first person.
     */
    static void watch(Player player, VfxGraph.Effect graph, double dist, boolean self, int clock) {
        if (VfxWeather.forced() >= 0 && player == Minecraft.getInstance().player && player.isAlive()) {
            graph = graphOf(VfxWeather.forced());     // debug: /bleachvfx weather
        }
        Field f = FIELDS.get(player.getId());
        if (f == null) {
            if (graph == null) {
                return;
            }
            f = new Field();
            f.since = clock;
            FIELDS.put(player.getId(), f);
        }
        if (graph != null && f.graph != graph) {
            // a different sword's weather: start over (the old one's particles live out their life)
            f.graph = graph;
            f.kind = kindOf(graph);
            f.inst = null;
            f.outer = null;
            f.level = 0f;
            f.since = clock;
        }
        if (graph != null && !f.want && f.level <= 0f) {
            f.since = clock;      // released again after the last field had gone: wait for the burst again
        }
        f.want = graph != null;
        f.player = player;
        f.self = self;
        f.dist = dist;
        f.stamp = clock;
    }

    /** After every player was watched: fades, ranks, caps and drives the running fields. */
    static void tick(int clock) {
        int option = VfxConfig.bankaiWeather();
        ORDER.clear();
        ObjectIterator<Int2ObjectMap.Entry<Field>> it = FIELDS.int2ObjectEntrySet().fastIterator();
        while (it.hasNext()) {
            Field f = it.next().getValue();
            if (f.stamp != clock || option == 0) {
                it.remove();      // out of view, or switched off: its instance runs out on its own
                continue;
            }
            if (f.want) {
                if (clock >= f.since + VfxTune.AMBIENT_DELAY) {
                    f.level = Math.min(1f, f.level + 1f / VfxTune.AMBIENT_FADE_IN);
                }
            } else {
                f.level = Math.max(0f, f.level - 1f / VfxTune.AMBIENT_FADE_OUT);
                if (f.level <= 0f) {
                    it.remove();
                    continue;
                }
            }
            if (f.level > 0f) {
                ORDER.add(f);
            }
        }
        ORDER.sort((a, b) -> Double.compare(a.dist, b.dist));
        for (int i = 0; i < ORDER.size(); i++) {
            Field f = ORDER.get(i);
            VfxWeather.offer(f.kind, f.player, f.level, f.self);     // the nearest first
        }
        VfxWeather.tick();
        if (ORDER.isEmpty()) {
            return;
        }
        int running = Math.min(ORDER.size(), VfxTune.AMBIENT_MAX_SOURCES);
        float crowd = Math.min(1f, VfxTune.AMBIENT_SHARE / running);
        float base = VfxSpawn.density() * crowd * (option == 1 ? 0.5f : 1f)
                * (VfxConfig.reducedMotion() ? VfxTune.AMBIENT_REDUCED_DENSITY : 1f);
        for (int i = 0; i < ORDER.size(); i++) {
            Field f = ORDER.get(i);
            if (i >= running) {
                f.inst = null;    // beyond the cap: not kept, it ends in a few ticks
                f.outer = null;
                continue;
            }
            if (!VfxTimeline.running(f.inst)) {
                f.inst = VfxTimeline.play(VfxKind.AURA, f.graph, f.player.getX(), f.player.getY(), f.player.getZ(), 0f, 0f, 0f, 1f, -1,
                        f.player);
                if (f.inst == null) {
                    continue;
                }
            }
            double far = (f.dist - VfxTune.AMBIENT_FULL_DISTANCE) / (VfxTune.CULL_DISTANCE - VfxTune.AMBIENT_FULL_DISTANCE);
            float dist = far <= 0 ? 1f : (float) (1.0 - Math.min(1.0, far) * (1.0 - VfxTune.AMBIENT_FAR_DENSITY));
            float density = base * f.level * dist * (f.self ? VfxTune.AMBIENT_FP_DENSITY : 1f);
            // pass 7b: denser, and a second wider instance of the same field, so it reads as weather
            float boost = f.kind >= 0 ? VfxTune.AMBIENT_BOOST[f.kind] : 1f;
            drive(f.inst, f, density * boost, boost);
            float outerScale = f.kind >= 0 ? VfxTune.AMBIENT_OUTER_SCALE[f.kind] : 0f;
            if (outerScale > 0f && f.dist <= VfxTune.SECONDARY_DISTANCE) {
                if (!VfxTimeline.running(f.outer)) {
                    f.outer = VfxTimeline.play(VfxKind.AURA, f.graph, f.player.getX(), f.player.getY(), f.player.getZ(), 0f, 0f, 0f,
                            outerScale, -1, f.player);
                }
                float od = VfxTune.AMBIENT_OUTER_DENSITY[f.kind];
                drive(f.outer, f, density * od, od);
            } else {
                f.outer = null;   // far away: the main field alone (it ends in a few ticks)
            }
        }
    }

    /** Keeps one instance of a field running at this density, its spawn budget times {@code budget}. */
    private static void drive(VfxInstance e, Field f, float density, float budget) {
        if (e == null) {
            return;
        }
        VfxTimeline.keep(e, 3);
        e.firstPerson = f.self;
        e.secondary = f.dist <= VfxTune.SECONDARY_DISTANCE && !VfxSpawn.minimal();
        e.density = density;
        e.budget = Math.max(1, Math.round(e.graph.budget * budget));
    }

    static void clear() {
        FIELDS.clear();
        ORDER.clear();
        VfxWeather.clear();
    }

    private VfxAmbient() {
    }
}
