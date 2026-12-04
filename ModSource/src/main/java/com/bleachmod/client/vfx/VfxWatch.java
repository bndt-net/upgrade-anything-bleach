package com.bleachmod.client.vfx;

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
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * Client-driven effects that need no server call. For every visible player it watches the synced {@link SoulData} and
 * the held item, and
 * <ul>
 * <li>plays the release / seal / mask effects when {@code release} or {@code masked} changes;</li>
 * <li>keeps one continuous form effect running while a form is active: the aura (tinted by the held sword's
 * {@code bleachmod:spirit}), Ryujin Jakka's Bankai heat, a Quincy's Vollstandig wings (release 2) or a Fullbringer's
 * clad (release 1 or 2);</li>
 * <li>keeps the ice wings on whoever holds {@code bleachmod:daiguren_hyorinmaru};</li>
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

    private static final class Watch {
        int release;
        boolean masked;
        int seen;
        int stamp;
        VfxInstance form;
        VfxGraph.Effect formGraph;
        int formColor;
        VfxInstance wings;
    }

    private static final Int2ObjectOpenHashMap<Watch> WATCHED = new Int2ObjectOpenHashMap<>();
    private static int clock;
    private static VfxInstance koryu;
    private static DataComponentType<?> spiritType;
    private static boolean spiritLooked;

    static void tick(Minecraft mc) {
        ClientLevel level = mc.level;
        if (level == null) {
            WATCHED.clear();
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
                            case 0 -> VfxTimeline.playAt(VfxKind.RELEASE_SEAL, player,
                                    spiritColor >= 0 ? spiritColor : old == 2 ? VfxTune.BANKAI_CRIMSON : VfxTune.SHIKAI_BLUE);
                            case 2 -> VfxTimeline.playAt(VfxKind.RELEASE_BANKAI, player, bankaiColor(spirit, spiritColor));
                            default -> VfxTimeline.playAt(VfxKind.RELEASE_SHIKAI, player, spiritColor);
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
            if (visible && (w.release > 0 || w.masked)) {
                if (data.isQuincy() && w.release >= 2) {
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
            // --- Daiguren Hyorinmaru's ice wings, on whoever holds it
            if (visible && isItem(player.getMainHandItem(), DAIGUREN_ID)) {
                if (!VfxTimeline.running(w.wings)) {
                    w.wings = VfxTimeline.play(VfxKind.ICE_WINGS, player.getX(), player.getY(), player.getZ(), 0f, 0f, 0f, 1f, -1, player);
                }
                if (w.wings != null) {
                    VfxTimeline.keep(w.wings, KEEP);
                }
            } else {
                w.wings = null;
            }
        }
        ObjectIterator<Int2ObjectMap.Entry<Watch>> it = WATCHED.int2ObjectEntrySet().fastIterator();
        while (it.hasNext()) {
            if (it.next().getValue().stamp != clock) {
                it.remove();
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
        return value instanceof String s ? s : null;
    }

    private static boolean isItem(ItemStack stack, Identifier id) {
        return !stack.isEmpty() && BuiltInRegistries.ITEM.getKey(stack.getItem()).equals(id);
    }

    static void clear() {
        WATCHED.clear();
        koryu = null;
    }

    private VfxWatch() {
    }
}
