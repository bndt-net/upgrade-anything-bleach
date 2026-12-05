package com.bleachmod.client.vfx;

import java.util.List;

import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.WeatherEffectRenderer;
import net.minecraft.client.renderer.state.level.LevelRenderState;
import net.minecraft.client.renderer.state.level.SkyRenderState;
import net.minecraft.client.renderer.state.level.WeatherRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ExtractLevelRenderStateEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

/**
 * Pass 7b: the sky and air half of the weather a Bankai brings, on top of the particle field of {@link VfxAmbient}.
 * Client only, for everyone near the wielder; its sources are the running fields (fed by {@link VfxAmbient#tick}, with
 * their fade), so it starts, fades and stops with them and obeys the {@code bankaiWeather} option.
 * <ul>
 * <li><b>Sky</b> ({@link ExtractLevelRenderStateEvent}): the sky colour, the clouds' colour and how much sun, moon and
 * stars show, in the extracted {@link SkyRenderState} (overworld-type skies only).</li>
 * <li><b>Fog</b> ({@link ViewportEvent.ComputeFogColor}, {@link ViewportEvent.RenderFog}): its colour and how near it
 * starts and ends, in the open air only (not under water, in lava or powder snow).</li>
 * <li><b>Snowfall and dry ground</b>: vanilla snow columns added to the extracted {@link WeatherRenderState} round the
 * wielder whatever the biome or the level's weather (Hyorinmaru, Shirayuki; rain there turns to snow), and Zanka no
 * Tachi takes the rain and snow columns away round its wielder.</li>
 * </ul>
 * Strength at the camera = the field's fade x distance to the wielder (full to {@link VfxTune#WEATHER_FULL}, none at
 * {@link VfxTune#WEATHER_GONE}) x the option (1 = {@link VfxTune#WEATHER_LIGHT}). The wielder's own weather in first
 * person fogs at {@link VfxTune#WEATHER_FP_FOG} and never nearer than {@link VfxTune#WEATHER_FP_MIN_END}. Numbers by
 * Bankai in {@link VfxTune} ({@code WEATHER_*}), in the order of the constants below.
 */
public final class VfxWeather {
    static final int DAIGUREN = 0, HAKKA = 1, KAGEYOSHI = 2, ZANKA = 3, TENSA = 4, KINDS = 5;
    /** Names for the debug command, in kind order. */
    static final String[] NAMES = {"daiguren", "hakka", "kageyoshi", "zanka", "tensa"};

    private static final int MAX_SOURCES = 8;
    private static final int[] KIND = new int[MAX_SOURCES];
    private static final double[] SX = new double[MAX_SOURCES], SZ = new double[MAX_SOURCES];
    private static final float[] LEVEL = new float[MAX_SOURCES];
    private static final boolean[] SELF = new boolean[MAX_SOURCES];
    private static int sources;
    /** Filled while sources are offered, then swapped in by {@link #tick}, so the render thread reads a whole tick. */
    private static final int[] NKIND = new int[MAX_SOURCES];
    private static final double[] NX = new double[MAX_SOURCES], NZ = new double[MAX_SOURCES];
    private static final float[] NLEVEL = new float[MAX_SOURCES];
    private static final boolean[] NSELF = new boolean[MAX_SOURCES];
    private static int next;

    /** Per kind, strength at the camera this frame (0 to 1) and whether the camera is that wielder in first person. */
    private static final float[] STRENGTH = new float[KINDS];
    private static final boolean[] OWN = new boolean[KINDS];

    private static int forcedKind = -1;
    private static int forcedTicks;

    /** Called by {@link VfxAmbient#tick} for every running field (before its cap): one source of weather. */
    static void offer(int kind, Player player, float level, boolean self) {
        if (kind < 0 || next >= MAX_SOURCES || level <= 0f) {
            return;
        }
        NKIND[next] = kind;
        NX[next] = player.getX();
        NZ[next] = player.getZ();
        NLEVEL[next] = level;
        NSELF[next] = self;
        next++;
    }

    /** After the fields were offered (once a client tick, also with none): the new sources take over. */
    static void tick() {
        int option = VfxConfig.bankaiWeather();
        float opt = option == 0 ? 0f : option == 1 ? VfxTune.WEATHER_LIGHT : 1f;
        int n = 0;
        for (int i = 0; i < next; i++) {
            KIND[n] = NKIND[i];
            SX[n] = NX[i];
            SZ[n] = NZ[i];
            LEVEL[n] = smooth(Math.min(1f, NLEVEL[i])) * opt;     // the field's linear fade, eased in and out
            SELF[n] = NSELF[i];
            if (LEVEL[n] > 0f) {
                n++;
            }
        }
        sources = n;
        next = 0;
        if (forcedTicks > 0 && --forcedTicks == 0) {
            forcedKind = -1;
        }
    }

    /** Debug: the local player brings this weather (by {@link #NAMES} index) for {@code ticks}; -1 stops it. */
    static void force(int kind, int ticks) {
        forcedKind = kind;
        forcedTicks = kind < 0 ? 0 : Math.max(1, ticks);
    }

    /** The forced weather on the local player, or -1. */
    static int forced() {
        return forcedKind;
    }

    static void clear() {
        sources = 0;
        next = 0;
        forcedKind = -1;
        forcedTicks = 0;
    }

    /** Strength of each kind at the camera into {@link #STRENGTH} and {@link #OWN}; false when there is none. */
    private static boolean measure(Vec3 cam) {
        boolean any = false;
        for (int k = 0; k < KINDS; k++) {
            STRENGTH[k] = 0f;
            OWN[k] = false;
        }
        for (int i = 0; i < sources; i++) {
            double dx = SX[i] - cam.x, dz = SZ[i] - cam.z;
            double d = Math.sqrt(dx * dx + dz * dz);
            float near = d <= VfxTune.WEATHER_FULL ? 1f
                    : (float) Math.max(0.0, 1.0 - (d - VfxTune.WEATHER_FULL) / (VfxTune.WEATHER_GONE - VfxTune.WEATHER_FULL));
            float s = LEVEL[i] * smooth(near);
            int k = KIND[i];
            if (s > STRENGTH[k]) {
                STRENGTH[k] = s;
                OWN[k] = SELF[i];
            }
            any |= s > 0f;
        }
        return any;
    }

    private static float smooth(float t) {
        return t * t * (3f - 2f * t);
    }

    // ------------------------------------------------------------------------------------------------ fog

    /** The fog's colour, toward each kind's (scaled by daylight, so the night stays dark), in the open air only. */
    public static void onFogColor(ViewportEvent.ComputeFogColor event) {
        if (sources == 0 || event.getCamera().getFluidInCamera() != FogType.NONE || !measure(event.getCamera().position())) {
            return;
        }
        float r = event.getRed(), g = event.getGreen(), b = event.getBlue();
        float day = Mth.clamp(Math.max(r, Math.max(g, b)) / 0.8f, 0.08f, 1f);
        for (int k = 0; k < KINDS; k++) {
            float a = STRENGTH[k] * VfxTune.WEATHER_FOG_AMOUNT[k];
            if (a > 0f) {
                int c = VfxTune.WEATHER_FOG[k];
                r = Mth.lerp(a, r, (c >> 16 & 255) / 255f * day);
                g = Mth.lerp(a, g, (c >> 8 & 255) / 255f * day);
                b = Mth.lerp(a, b, (c & 255) / 255f * day);
            }
        }
        event.setRed(r);
        event.setGreen(g);
        event.setBlue(b);
    }

    /** How near the fog starts and ends: closes in geometrically toward each kind's distances, never pushed out. */
    public static void onFog(ViewportEvent.RenderFog event) {
        if (sources == 0 || event.getType() != FogType.ATMOSPHERIC || !measure(event.getCamera().position())) {
            return;
        }
        float end = Math.min(event.getFarPlaneDistance(), event.getFogData().renderDistanceEnd);
        float start = Math.min(event.getNearPlaneDistance(), end);
        float newEnd = end, newStart = start;
        for (int k = 0; k < KINDS; k++) {
            float a = STRENGTH[k];
            if (a <= 0f) {
                continue;
            }
            float targetEnd = VfxTune.WEATHER_FOG_END[k];
            float targetStart = VfxTune.WEATHER_FOG_START[k];
            if (OWN[k]) {
                // the wielder in first person: their own fog must not blind them
                a *= VfxTune.WEATHER_FP_FOG;
                targetEnd = Math.max(targetEnd, VfxTune.WEATHER_FP_MIN_END);
                targetStart = Math.max(targetStart, targetEnd * 0.25f);
            }
            if (targetEnd < end && end > 1f) {
                newEnd = Math.min(newEnd, end * (float) Math.pow(targetEnd / end, a));
            }
            if (targetStart < start) {
                newStart = Math.min(newStart, Mth.lerp(a, start, targetStart));
            }
        }
        newStart = Math.min(newStart, newEnd * 0.9f);
        if (newEnd < end) {
            event.setFarPlaneDistance(newEnd);
        }
        if (newStart < event.getNearPlaneDistance()) {
            event.setNearPlaneDistance(newStart);
        }
    }

    // ------------------------------------------------------------------------------------------------ sky and snow

    /** After the level's render state was extracted: the sky, the clouds, and the snow and rain columns. */
    public static void onExtract(ExtractLevelRenderStateEvent event) {
        if (sources == 0) {
            return;
        }
        Camera camera = event.getCamera();
        Vec3 cam = camera.position();
        LevelRenderState state = event.getRenderState();
        if (measure(cam)) {
            sky(state);
        }
        if (camera.getFluidInCamera() == FogType.NONE || camera.getFluidInCamera() == FogType.ATMOSPHERIC) {
            precipitation(event.getLevel(), cam, state.weatherRenderState, event.getDeltaTracker().getGameTimeDeltaPartialTick(false));
        }
    }

    private static void sky(LevelRenderState state) {
        SkyRenderState sky = state.skyRenderState;
        if (sky.skybox == DimensionType.Skybox.OVERWORLD && sky.skyColor != null) {
            float r = sky.skyColor.x(), g = sky.skyColor.y(), b = sky.skyColor.z();
            float day = Mth.clamp(Math.max(r, Math.max(g, b)), 0.06f, 1f);
            float hide = 0f;
            for (int k = 0; k < KINDS; k++) {
                float a = STRENGTH[k] * VfxTune.WEATHER_SKY_AMOUNT[k];
                if (a > 0f) {
                    int c = VfxTune.WEATHER_SKY[k];
                    r = Mth.lerp(a, r, (c >> 16 & 255) / 255f * day);
                    g = Mth.lerp(a, g, (c >> 8 & 255) / 255f * day);
                    b = Mth.lerp(a, b, (c & 255) / 255f * day);
                }
                hide = Math.max(hide, STRENGTH[k] * VfxTune.WEATHER_SUN_HIDE[k]);
            }
            sky.skyColor = new org.joml.Vector3f(r, g, b);
            sky.rainBrightness *= 1f - hide;
            sky.starBrightness *= 1f - hide;
        }
        int cloud = state.cloudColor;
        int alpha = cloud >>> 24;
        if (alpha > 0) {
            float r = (cloud >> 16 & 255) / 255f, g = (cloud >> 8 & 255) / 255f, b = (cloud & 255) / 255f;
            float day = Mth.clamp(Math.max(r, Math.max(g, b)), 0.06f, 1f);
            for (int k = 0; k < KINDS; k++) {
                float a = STRENGTH[k] * VfxTune.WEATHER_CLOUD_AMOUNT[k];
                if (a > 0f) {
                    int c = VfxTune.WEATHER_CLOUD[k];
                    r = Mth.lerp(a, r, (c >> 16 & 255) / 255f * day);
                    g = Mth.lerp(a, g, (c >> 8 & 255) / 255f * day);
                    b = Mth.lerp(a, b, (c & 255) / 255f * day);
                }
            }
            state.cloudColor = alpha << 24 | Mth.clamp(Math.round(r * 255f), 0, 255) << 16 | Mth.clamp(Math.round(g * 255f), 0, 255) << 8
                    | Mth.clamp(Math.round(b * 255f), 0, 255);
        }
    }

    /** Snowfall (share of columns, 0 to 1) at a column; the strongest snow-bringing wielder near it. Speed into {@link #snowSpeed}. */
    private static float snowAt(int x, int z) {
        float best = 0f;
        for (int i = 0; i < sources; i++) {
            float share = VfxTune.WEATHER_SNOW[KIND[i]];
            if (share <= 0f) {
                continue;
            }
            float s = LEVEL[i] * share * zone(x + 0.5 - SX[i], z + 0.5 - SZ[i]);
            if (s > best) {
                best = s;
                snowSpeed = VfxTune.WEATHER_SNOW_SPEED[KIND[i]];
            }
        }
        return best;
    }

    private static float snowSpeed = 1f;

    /** How dry Zanka no Tachi makes a column (0 to 1). */
    private static float dryAt(int x, int z) {
        float best = 0f;
        for (int i = 0; i < sources; i++) {
            if (KIND[i] == ZANKA) {
                best = Math.max(best, LEVEL[i] * zone(x + 0.5 - SX[i], z + 0.5 - SZ[i]));
            }
        }
        return best;
    }

    /** 1 within {@link VfxTune#WEATHER_SNOW_FULL} blocks (horizontally), easing to 0 at {@link VfxTune#WEATHER_SNOW_EDGE}. */
    private static float zone(double dx, double dz) {
        double d = Math.sqrt(dx * dx + dz * dz);
        if (d <= VfxTune.WEATHER_SNOW_FULL) {
            return 1f;
        }
        if (d >= VfxTune.WEATHER_SNOW_EDGE) {
            return 0f;
        }
        return smooth((float) (1.0 - (d - VfxTune.WEATHER_SNOW_FULL) / (VfxTune.WEATHER_SNOW_EDGE - VfxTune.WEATHER_SNOW_FULL)));
    }

    /** A steady 0..1 value per column and salt, so a column keeps its place in the pattern from frame to frame. */
    private static float hash(int x, int z, int salt) {
        int h = x * 0x27D4EB2D ^ z * 0x165667B1 ^ salt * 0x5BD1E995;
        h ^= h >>> 15;
        h *= 0x2C1B3C6D;
        h ^= h >>> 12;
        h *= 0x297A2D39;
        h ^= h >>> 15;
        return (h & 0xFFFFFF) / (float) 0x1000000;
    }

    private static final boolean[] HAS_SNOW = new boolean[32 * 32];

    private static void precipitation(ClientLevel level, Vec3 cam, WeatherRenderState weather, float partialTicks) {
        boolean snows = false, dries = false;
        float strongest = 0f;
        for (int i = 0; i < sources; i++) {
            double dx = SX[i] - cam.x, dz = SZ[i] - cam.z;
            double reach = VfxTune.WEATHER_SNOW_EDGE + VfxTune.WEATHER_SNOW_RANGE + 2;
            if (dx * dx + dz * dz > reach * reach) {
                continue;
            }
            if (VfxTune.WEATHER_SNOW[KIND[i]] > 0f) {
                snows = true;
                strongest = Math.max(strongest, LEVEL[i]);
            }
            dries |= KIND[i] == ZANKA;
        }
        if (!snows && !dries) {
            return;
        }
        int cx = Mth.floor(cam.x), cy = Mth.floor(cam.y), cz = Mth.floor(cam.z);
        // the level's own rain and snow: rain turns to snow where snow falls; Zanka dries both away
        java.util.Arrays.fill(HAS_SNOW, false);
        removeColumns(weather.rainColumns, cx, cz, true, false);
        removeColumns(weather.snowColumns, cx, cz, false, true);
        if (!snows) {
            return;
        }
        int range = Math.min(VfxTune.WEATHER_SNOW_RANGE, 15);
        int radius = Math.max(weather.radius, Minecraft.getInstance().options.weatherRadius().get());
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        long ticks = level.getGameTime();
        float time = (int) (ticks & 131071L) + partialTicks;
        int added = 0;
        for (int z = cz - range; z <= cz + range; z++) {
            for (int x = cx - range; x <= cx + range; x++) {
                int slot = (z - cz + 16) * 32 + (x - cx + 16);
                if (HAS_SNOW[slot]) {
                    continue;
                }
                float share = snowAt(x, z) * (1f - dryAt(x, z));
                if (share <= 0f || hash(x, z, 1) >= share) {
                    continue;
                }
                int terrain = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
                int y0 = Math.max(cy - radius, terrain);
                int y1 = Math.max(cy + radius, terrain);
                if (y1 == y0) {
                    continue;
                }
                int light = LightCoordsUtil.getLightCoords(level, pos.set(x, Math.max(cy, terrain), z));
                light = LightCoordsUtil.pack((LightCoordsUtil.block(light) * 3 + 15) / 4, (LightCoordsUtil.sky(light) * 3 + 15) / 4);
                // as vanilla snow: a slow sideways drift and a steady fall, both times this Bankai's speed
                float speed = snowSpeed;
                float u = hash(x, z, 2) + time * 0.01f * speed * (hash(x, z, 3) * 2f - 1f);
                float v = hash(x, z, 4) + time * 0.001f * speed * (hash(x, z, 5) * 2f - 1f);
                float fall = (time * speed / 512f) % 1f;
                weather.snowColumns.add(new WeatherEffectRenderer.ColumnInstance(x, z, y0, y1, u, v - fall, light));
                added++;
            }
        }
        if (added > 0) {
            weather.radius = radius;
            weather.intensity = Math.max(weather.intensity, Math.min(1f, 0.35f + 0.65f * strongest));
        }
    }

    /**
     * Takes the level's own columns away where this weather replaces them, and marks the snow columns that stay (no
     * second column is added there). Rain goes where snow falls or Zanka dries the air; snow only where Zanka does.
     */
    private static void removeColumns(List<WeatherEffectRenderer.ColumnInstance> columns, int cx, int cz, boolean rain, boolean mark) {
        if (columns.isEmpty()) {
            return;
        }
        columns.removeIf(c -> {
            float dry = dryAt(c.x(), c.z());
            boolean gone = dry > 0f && hash(c.x(), c.z(), 6) < dry;
            if (!gone && rain) {
                float snow = snowAt(c.x(), c.z());
                gone = snow > 0f && hash(c.x(), c.z(), 7) < Math.min(1f, snow * 1.5f);
            }
            if (!gone && mark) {
                int dx = c.x() - cx + 16, dz = c.z() - cz + 16;
                if (dx >= 0 && dx < 32 && dz >= 0 && dz < 32) {
                    HAS_SNOW[dz * 32 + dx] = true;
                }
            }
            return gone;
        });
    }

    private VfxWeather() {
    }
}
