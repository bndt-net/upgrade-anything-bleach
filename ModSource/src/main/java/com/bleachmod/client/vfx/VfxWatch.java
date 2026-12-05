package com.bleachmod.client.vfx;

import java.util.HashMap;
import java.util.Map;

import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.vfx.VfxKind;

import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.objects.ObjectIterator;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Client-driven effects that need no server call. For every visible player it watches the synced {@link SoulData} and
 * the held item, and
 * <ul>
 * <li>plays the release / seal / mask effects when {@code release} or {@code masked} changes;</li>
 * <li>keeps one continuous form effect running while a form is active: the aura (tinted by the held sword's
 * {@code bleachmod:spirit}), Ryujin Jakka's Bankai heat, a Quincy's Vollstandig wings (release 2), a Fullbringer's
 * clad (release 1 or 2) or a Hollow's Resurreccion plates (release 2, from the moment its release locks them on);</li>
 * <li>keeps the ice wings on whoever holds {@code bleachmod:daiguren_hyorinmaru}, and attaches server-called ice wings
 * to the nearest living entity (Captain Hitsugaya), extending them while the server keeps calling;</li>
 * <li>keeps the weather some Bankai bring (pass 7, {@link VfxAmbient}) around their wielder;</li>
 * <li>and, for the local player only, the Koryu drift while in {@code bleachmod:dangai}.</li>
 * </ul>
 * A player first seen (login, coming into view, respawn) is silent for {@link VfxTune#WATCH_GRACE_TICKS} so that a form
 * they already had does not fire its release burst, even if the synced data arrives late.
 */
final class VfxWatch {
    private static final Identifier SPIRIT_ID = Identifier.fromNamespaceAndPath("bleachmod", "spirit");
    private static final Identifier DAIGUREN_ID = Identifier.fromNamespaceAndPath("bleachmod", "daiguren_hyorinmaru");
    private static final Identifier DANGAI_ID = Identifier.fromNamespaceAndPath("bleachmod", "dangai");
    /** Continuous effects are refreshed every tick and end this many ticks after their reason goes away. */
    private static final int KEEP = 3;
    /** A server-called ICE_WINGS attaches to the nearest living entity within this many blocks of its position. */
    private static final double WINGS_ATTACH_RANGE = 2.0;

    private static final class Watch {
        int release;
        boolean masked;
        int seen;
        int stamp;
        VfxInstance form;
        VfxGraph.Effect formGraph;
        int formColor;
        /** No form effect before this clock tick (a Hollow's plates appear when Resurreccion locks them on). */
        int formAfter;
        VfxInstance wings;
    }

    private static final Int2ObjectOpenHashMap<Watch> WATCHED = new Int2ObjectOpenHashMap<>();
    /** Server-called ice wings by entity id. */
    private static final Int2ObjectOpenHashMap<VfxInstance> CALLED = new Int2ObjectOpenHashMap<>();
    private static int clock;
    private static VfxInstance koryu;
    private static DataComponentType<?> spiritType;
    private static boolean spiritLooked;

    static void tick(Minecraft mc) {
        ClientLevel level = mc.level;
        if (level == null) {
            WATCHED.clear();
            VfxAmbient.clear();
            return;
        }
        clock++;
        Vec3 cam = mc.gameRenderer.mainCamera().position();
        boolean firstPersonView = mc.options.getCameraType().isFirstPerson();
        for (AbstractClientPlayer player : level.players()) {
            Watch w = WATCHED.get(player.getId());
            SoulData data = Progression.get(player);
            if (w == null) {
                w = new Watch();
                w.release = data.release();
                w.masked = data.masked();
                WATCHED.put(player.getId(), w);
            }
            w.stamp = clock;
            boolean hidden = player.isSpectator() || (mc.player != null && player != mc.player && player.isInvisibleTo(mc.player));
            String spirit = spirit(player.getMainHandItem());
            int spiritColor = VfxTune.spiritColor(spirit);
            if (w.seen < VfxTune.WATCH_GRACE_TICKS) {
                w.seen++;
                w.release = data.release();
                w.masked = data.masked();
            } else {
                if (data.release() != w.release) {
                    int old = w.release;
                    w.release = data.release();
                    if (!hidden) {
                        switch (w.release) {
                            case 0 -> VfxTimeline.playAt(VfxKind.RELEASE_SEAL, player, data.isHollow() ? VfxTune.HOLLOW_RED
                                    : spiritColor >= 0 ? spiritColor : old == 2 ? VfxTune.BANKAI_CRIMSON : VfxTune.SHIKAI_BLUE);
                            default -> {
                                // every sword has its own release sequence; a sword without a spirit gets the plain one
                                VfxKind kind = releaseKind(data.isQuincy(), data.isFullbringer(), data.isHollow(), spirit, w.release);
                                if (kind == VfxKind.REL_RESURRECCION) {
                                    w.formAfter = clock + VfxTune.RESURRECCION_FORM_DELAY;
                                }
                                VfxTimeline.playAt(kind, player, kind == VfxKind.RELEASE_BANKAI ? bankaiColor(spirit, spiritColor)
                                        : kind == VfxKind.RELEASE_SHIKAI ? spiritColor : -1);
                            }
                        }
                    }
                }
                if (data.masked() != w.masked) {
                    w.masked = data.masked();
                    if (!hidden) {
                        VfxTimeline.playAt(w.masked ? VfxKind.MASK_ON : VfxKind.MASK_BREAK, player, -1);
                    }
                }
            }
            double d = Math.sqrt(player.distanceToSqr(cam));
            boolean visible = !hidden && player.isAlive() && d <= VfxTune.CULL_DISTANCE;
            boolean self = player == mc.player && firstPersonView;
            // --- the continuous form effect
            VfxKind formKind = null;
            VfxGraph.Effect graph = null;
            int color = -1;
            if (visible && (w.release > 0 || w.masked) && clock >= w.formAfter) {
                if (data.isHollow() && w.release >= 2) {
                    formKind = VfxKind.RESURRECCION_FORM;
                } else if (data.isQuincy() && w.release >= 2) {
                    formKind = VfxKind.VOLLSTANDIG_WINGS;
                } else if (data.isFullbringer() && w.release >= 1) {
                    formKind = VfxKind.FULLBRING_CLAD;
                } else if (w.release == 2 && "ryujin_jakka".equals(spirit)) {
                    formKind = VfxKind.ZANKA_HEAT;
                } else {
                    formKind = VfxKind.AURA;
                    color = w.release == 0 ? VfxTune.HOLLOW_RED
                            : w.release == 2 ? bankaiColor(spirit, spiritColor)
                            : spiritColor >= 0 ? spiritColor : VfxTune.SHIKAI_BLUE;
                    if (self) {
                        graph = VfxGraphData.AURA_SELF;
                    }
                }
                if (graph == null) {
                    graph = VfxGraphData.forKind(formKind);
                }
            }
            if (graph == null) {
                w.form = null;
            } else {
                if (!VfxTimeline.running(w.form) || w.formGraph != graph || w.formColor != color) {
                    w.form = VfxTimeline.play(formKind, graph, player.getX(), player.getY(), player.getZ(), 0f, 0f, 0f, 1f, color, player);
                    w.formGraph = graph;
                    w.formColor = color;
                    if (w.form != null && d > VfxTune.SECONDARY_DISTANCE) {
                        w.form.density *= VfxTune.AURA_FAR_DENSITY;
                    }
                }
                if (w.form != null) {
                    VfxTimeline.keep(w.form, KEEP);
                }
            }
            // --- the weather a Bankai brings (pass 7), on top of the body aura; a Soul Reaper's Bankai only
            boolean bankai = visible && w.release == 2 && !data.isHollow() && !data.isQuincy() && !data.isFullbringer();
            VfxAmbient.watch(player, bankai ? VfxAmbient.graphFor(spirit) : null, d, self, clock);
            // --- Daiguren Hyorinmaru's ice wings, on whoever holds it
            if (visible && isItem(player.getMainHandItem(), DAIGUREN_ID)) {
                if (!VfxTimeline.running(w.wings)) {
                    // take over server-called wings already open on this player rather than opening a second pair
                    VfxInstance called = CALLED.remove(player.getId());
                    w.wings = VfxTimeline.running(called) ? called
                            : VfxTimeline.play(VfxKind.ICE_WINGS, player.getX(), player.getY(), player.getZ(), 0f, 0f, 0f, 1f, -1, player);
                }
                if (w.wings != null) {
                    VfxTimeline.keep(w.wings, KEEP);
                }
            } else {
                w.wings = null;
            }
        }
        VfxAmbient.tick(clock);
        ObjectIterator<Int2ObjectMap.Entry<Watch>> it = WATCHED.int2ObjectEntrySet().fastIterator();
        while (it.hasNext()) {
            if (it.next().getValue().stamp != clock) {
                it.remove();
            }
        }
        if (!CALLED.isEmpty()) {
            ObjectIterator<Int2ObjectMap.Entry<VfxInstance>> called = CALLED.int2ObjectEntrySet().fastIterator();
            while (called.hasNext()) {
                if (!VfxTimeline.running(called.next().getValue())) {
                    called.remove();
                }
            }
        }
        // --- the Restrictive Current around the local player in the Dangai (fixed flow along -Z)
        if (mc.player != null && level.dimension().identifier().equals(DANGAI_ID)) {
            if (!VfxTimeline.running(koryu)) {
                koryu = VfxTimeline.play(VfxKind.DANGAI_KORYU, mc.player.getX(), mc.player.getY(), mc.player.getZ(), 0f, 0f, 1f, 1f, -1,
                        mc.player);
            }
            if (koryu != null) {
                VfxTimeline.keep(koryu, KEEP);
            }
        } else {
            koryu = null;
        }
    }

    /**
     * A server call of {@link VfxKind#ICE_WINGS}: attaches the wings to the nearest living entity within
     * {@link #WINGS_ATTACH_RANGE} of the position for {@link VfxTune#CONTINUOUS_PREVIEW_LENGTH} ticks. A call while they
     * are still open on it only extends them (no second opening). Returns false when nothing is there to wear them.
     */
    static boolean serverWings(double x, double y, double z, float scale, int color) {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel level = mc.level;
        if (level == null) {
            return false;
        }
        double r = WINGS_ATTACH_RANGE;
        LivingEntity best = null;
        double bestD = r * r;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(x - r, y - r, z - r, x + r, y + r, z + r))) {
            double d = e.distanceToSqr(x, y, z);
            if (e.isAlive() && d <= bestD) {
                best = e;
                bestD = d;
            }
        }
        if (best == null) {
            return false;
        }
        if (best instanceof Player) {
            Watch w = WATCHED.get(best.getId());
            if (w != null && VfxTimeline.running(w.wings)) {
                return true;      // already wearing them (holding Daiguren): the watcher keeps them
            }
        }
        if (mc.player != null && best != mc.player && best.isInvisibleTo(mc.player)) {
            return true;
        }
        VfxInstance e = CALLED.get(best.getId());
        if (VfxTimeline.running(e)) {
            VfxTimeline.keep(e, VfxTune.CONTINUOUS_PREVIEW_LENGTH);
            return true;
        }
        e = VfxTimeline.play(VfxKind.ICE_WINGS, best.getX(), best.getY(), best.getZ(), 0f, 0f, 0f, scale, color, best);
        if (e != null) {
            CALLED.put(best.getId(), e);
        }
        return true;
    }

    /**
     * The release sequence of a form: by path first (a Quincy, a Fullbringer and a Hollow release without a Zanpakuto), then by
     * the held sword's spirit and the release level (1 Shikai, 2 Bankai). Unknown spirits get the plain pillar.
     */
    static VfxKind releaseKind(boolean quincy, boolean fullbringer, boolean hollow, String spirit, int level) {
        boolean second = level >= 2;
        if (hollow) {
            // Resurreccion; a Hollow has no first release (drawing the Sealed Blade is not one), so level 1 is the plain pillar
            return second ? VfxKind.REL_RESURRECCION : VfxKind.RELEASE_SHIKAI;
        }
        if (quincy) {
            return second ? VfxKind.REL_VOLLSTANDIG : VfxKind.REL_QUINCY;
        }
        if (fullbringer) {
            return second ? VfxKind.REL_FULLBRING_COMPLETE : VfxKind.REL_FULLBRING;
        }
        return VfxKind.forRelease(spirit, second);
    }

    /**
     * A server call of the plain Bankai (a captain boss) whose colour is exactly a spirit's colour plays that sword's own
     * Bankai instead, so a caller that only knows the colour still gets the right release. (Not done for the plain
     * Shikai: the Great Forge flares in a spirit's colour and must stay a plain pillar.)
     */
    static VfxKind serverRelease(VfxKind kind, int color) {
        if (kind != VfxKind.RELEASE_BANKAI) {
            return kind;
        }
        String spirit = VfxTune.spiritOfColor(color);
        return spirit == null ? kind : VfxKind.forRelease(spirit, true);
    }

    /** Ichigo's Bankai (or a sword without a spirit) is black with a crimson edge; other Bankai take the spirit's colour. */
    private static int bankaiColor(String spirit, int spiritColor) {
        return spiritColor < 0 || "zangetsu".equals(spirit) ? VfxTune.BANKAI_BLACK : spiritColor;
    }

    /** The {@code bleachmod:spirit} string component of a stack, looked up by id (no combat-lane import), or null. */
    static String spirit(ItemStack stack) {
        if (stack.isEmpty()) {
            return null;
        }
        if (!spiritLooked) {
            spiritLooked = true;
            spiritType = BuiltInRegistries.DATA_COMPONENT_TYPE.getValue(SPIRIT_ID);
        }
        if (spiritType == null) {
            return null;
        }
        Object value = stack.get(spiritType);
        if (value instanceof String s) {
            return s;
        }
        // no component: the item's own spirit, as the server's ZanpakutoItem.spiritOf falls back to it (a sword from the
        // creative tab, /give or the gallery, and Zangetsu, whose swords never carry one)
        return SWORD_SPIRIT.get(BuiltInRegistries.ITEM.getKey(stack.getItem()));
    }

    /** The spirit of each Zanpakuto item by id, matching combat's ZanpakutoSpirit item ids (sealed, Shikai, Bankai). */
    private static final Map<Identifier, String> SWORD_SPIRIT = swordSpirits(
            "zangetsu", "zanpakuto_sealed", "zangetsu", "tensa_zangetsu",
            "hyorinmaru", "hyorinmaru_sealed", "hyorinmaru", "daiguren_hyorinmaru",
            "sode_no_shirayuki", "sode_no_shirayuki_sealed", "sode_no_shirayuki", "hakka_no_togame",
            "senbonzakura", "senbonzakura_sealed", "senbonzakura", "senbonzakura_kageyoshi",
            "zabimaru", "zabimaru_sealed", "zabimaru", "hihio_zabimaru",
            "ryujin_jakka", "ryujin_jakka_sealed", "ryujin_jakka", "zanka_no_tachi",
            "shinso", "shinso_sealed", "shinso", "kamishini_no_yari",
            "benihime", "benihime_sealed", "benihime", "benihime_aratame",
            "suzumebachi", "suzumebachi_sealed", "suzumebachi", "jakuho_raikoben");

    /** Groups of four: spirit id, then its sealed, Shikai and Bankai item ids. */
    private static Map<Identifier, String> swordSpirits(String... groups) {
        HashMap<Identifier, String> map = new HashMap<>();
        for (int i = 0; i + 3 < groups.length; i += 4) {
            for (int j = 1; j <= 3; j++) {
                map.put(Identifier.fromNamespaceAndPath("bleachmod", groups[i + j]), groups[i]);
            }
        }
        return map;
    }

    private static boolean isItem(ItemStack stack, Identifier id) {
        return !stack.isEmpty() && BuiltInRegistries.ITEM.getKey(stack.getItem()).equals(id);
    }

    static void clear() {
        WATCHED.clear();
        CALLED.clear();
        VfxAmbient.clear();
        koryu = null;
    }

    private VfxWatch() {
    }
}
