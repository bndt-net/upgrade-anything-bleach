package com.bleachmod.client.bossbar;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.entity.EncounterStats;
import com.bleachmod.entity.HollowKind;
import com.bleachmod.entity.NpcEntity;
import com.bleachmod.entity.bossbar.BossBarRules;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.LerpingBossEvent;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Util;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.CustomizeGuiOverlayEvent;
import net.neoforged.neoforge.common.NeoForge;

/**
 * Client side of the Bleach boss bars: replaces the vanilla bar of every bleachmod boss with a drawn one
 * ({@link BossBarRenderer}) in the boss's own style ({@link BossBarStyles}). Other mods' bars are left alone.
 *
 * <p>Which boss a bar belongs to is read from the bar's name: the server names bars with the boss's display name,
 * whose {@link HoverEvent.ShowEntity} carries the entity type and UUID ({@link BossBarRules}). A wrapping translatable
 * gives the context: {@code pit.bleachmod.champion_bar} (Proving Pit champion) or {@code bossbar.bleachmod.context.*}
 * (field boss, Hollow tide leader). The current phase is read from the boss entity itself (synced data), found by
 * UUID in the client level. No packets of our own. Client only: hooked from EntityClient.
 */
public final class BossBarClient {
    /** The pale ghost waits this long after a blow, then drains at GHOST_RATE (bar shares per second). */
    public static final float GHOST_DELAY = 0.5f;
    public static final float GHOST_RATE = 0.55f;
    /** The white flash when a phase begins. */
    public static final float FLASH_SECONDS = 0.7f;
    /** The animation clock wraps every this many milliseconds (keeps the float seconds precise). */
    private static final long CLOCK_WRAP_MS = 3_600_000L;
    /** State of a bar unseen for this long is dropped. */
    private static final long FORGET_MS = 5000;

    private static final String PIT_KEY = "pit.bleachmod.champion_bar";

    private static final class State {
        float ghost;
        float last;
        float hold;
        int phase;
        float flash;
        long time;
        boolean init;
    }

    private static final Map<UUID, State> STATES = new HashMap<>();

    public static void init() {
        NeoForge.EVENT_BUS.addListener(BossBarClient::onBossBar);
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut event) -> STATES.clear());
    }

    private BossBarClient() {
    }

    /** What the bar's name says about its boss. */
    private record Boss(String id, EntityType<?> type, UUID uuid, @Nullable String context, Component shown) {
    }

    private static void onBossBar(CustomizeGuiOverlayEvent.BossEventProgress event) {
        LerpingBossEvent bar = event.getBossEvent();
        Boss boss = identify(bar.getName());
        if (boss == null) return;
        event.setCanceled(true);
        event.setIncrement(BossBarRenderer.INCREMENT);

        long now = Util.getMillis();
        State s = STATES.computeIfAbsent(bar.getId(), id -> new State());
        float dt = s.init ? Math.clamp((now - s.time) / 1000f, 0f, 0.25f) : 0f;
        s.time = now;
        float progress = Math.clamp(bar.getProgress(), 0f, 1f);

        // Phase: from the NPC itself; a first-encounter Hollow on a notched bar "enrages" under the threshold.
        HollowKind hollow = HollowKind.byId(boss.id());
        boolean encounter = boss.context() == null && hollow != null && hollow.tier < 4;
        int phases = BossBarStyles.phases(boss.id());
        float[] marks = BossBarStyles.marks(boss.id());
        int phase = 1;
        String phaseKey = null;
        Entity entity = Minecraft.getInstance().level == null ? null : Minecraft.getInstance().level.getEntity(boss.uuid());
        if (entity instanceof NpcEntity npc) {
            phase = Math.clamp(npc.phase(), 1, phases);
        }
        if (phase > 1) phaseKey = BossBarStyles.phaseKey(boss.id(), phase);
        if (encounter && bar.getOverlay() != BossEvent.BossBarOverlay.PROGRESS) {
            phases = 2;
            marks = new float[] {EncounterStats.ENRAGE_AT};
            phase = progress <= EncounterStats.ENRAGE_AT && progress > 0f ? 2 : 1;
            phaseKey = phase > 1 ? "bossbar.bleachmod.phase.enraged" : null;
        }

        // Ghost and flash.
        if (!s.init) {
            s.ghost = s.last = progress;
            s.phase = phase;
            s.init = true;
        }
        if (progress < s.last - 1e-4f) s.hold = GHOST_DELAY;
        s.last = progress;
        if (progress >= s.ghost) {
            s.ghost = progress;
        } else if (s.hold > 0f) {
            s.hold -= dt;
        } else {
            s.ghost = Math.max(progress, s.ghost - GHOST_RATE * dt);
        }
        if (phase > s.phase) s.flash = 1f;
        s.phase = phase;
        s.flash = Math.max(0f, s.flash - dt / FLASH_SECONDS);
        float seconds = (now % CLOCK_WRAP_MS) / 1000f;

        // Text.
        Identifier badge = "pit".equals(boss.context()) || "tide".equals(boss.context()) ? BossBarStyles.badge(boss.context()) : null;
        BarStyle style = BossBarStyles.style(boss.id(), bar.getColor(), boss.context());
        String name = name(boss);
        boolean isPhase = phaseKey != null && has(phaseKey);
        String title = isPhase ? tr(phaseKey) : title(boss, hollow, encounter, bar.getColor());

        int centreX = event.getGuiGraphics().guiWidth() / 2;
        BossBarRenderer.draw(event.getGuiGraphics(), Minecraft.getInstance().font, centreX, event.getY(),
                new BarView(style, name, title, isPhase, progress, s.ghost, phase, phases, marks, s.flash, phase > 1, seconds, badge));

        if (STATES.size() > 8) prune(now);
    }

    private static void prune(long now) {
        for (Iterator<State> it = STATES.values().iterator(); it.hasNext(); ) {
            if (now - it.next().time > FORGET_MS) it.remove();
        }
    }

    // ---------------------------------------------------------------- identifying the boss

    /** The bleachmod boss behind a bar name, or null for any other bar (left to vanilla or its own mod). */
    static @Nullable Boss identify(Component name) {
        HoverEvent.ShowEntity show = findEntity(name, 0);
        if (show == null) return null;
        EntityType<?> type = show.entity().type;
        Identifier key = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        if (key == null || !BleachMod.MODID.equals(key.getNamespace())) return null;
        String context = null;
        Component shown = name;
        if (name.getContents() instanceof TranslatableContents tc) {
            if (tc.getKey().startsWith(BossBarRules.CONTEXT_PREFIX)) {
                context = tc.getKey().substring(BossBarRules.CONTEXT_PREFIX.length());
                shown = arg(tc, 0, name);
            } else if (tc.getKey().equals(PIT_KEY)) {
                context = "pit";
                shown = arg(tc, 0, name);
            }
        }
        return new Boss(key.getPath(), type, show.entity().uuid, context, shown);
    }

    private static HoverEvent.@Nullable ShowEntity findEntity(Component c, int depth) {
        if (c.getStyle().getHoverEvent() instanceof HoverEvent.ShowEntity show) return show;
        if (depth > 3) return null;
        if (c.getContents() instanceof TranslatableContents tc) {
            for (Object a : tc.getArgs()) {
                if (a instanceof Component ac) {
                    HoverEvent.ShowEntity found = findEntity(ac, depth + 1);
                    if (found != null) return found;
                }
            }
        }
        for (Component sib : c.getSiblings()) {
            HoverEvent.ShowEntity found = findEntity(sib, depth + 1);
            if (found != null) return found;
        }
        return null;
    }

    private static Component arg(TranslatableContents tc, int i, Component fallback) {
        Object[] args = tc.getArgs();
        if (i >= args.length) return fallback;
        return args[i] instanceof Component c ? c : Component.literal(String.valueOf(args[i]));
    }

    /** The name line: the table's short name unless the boss has a custom name. */
    private static String name(Boss boss) {
        boolean plain = boss.shown().getContents() instanceof TranslatableContents tc && tc.getKey().equals(boss.type().getDescriptionId());
        if (plain && has(BossBarStyles.nameKey(boss.id()))) return tr(BossBarStyles.nameKey(boss.id()));
        return boss.shown().getString();
    }

    /** The title line: rank from the table, else the Hollow class or faction; plus the context or encounter band. */
    private static String title(Boss boss, @Nullable HollowKind hollow, boolean encounter, BossEvent.BossBarColor colour) {
        Component base;
        if (has(BossBarStyles.titleKey(boss.id()))) base = Component.translatable(BossBarStyles.titleKey(boss.id()));
        else if (hollow != null && hollow.isHollow()) base = Component.translatable("encounter.bleachmod.class." + hollow.tier);
        else base = Component.translatable(BossBarStyles.familyTitleKey(BossBarStyles.familyOf(boss.id())));
        if ("pit".equals(boss.context())) return Component.translatable("bossbar.bleachmod.title.pit", base).getString();
        if ("tide".equals(boss.context())) return Component.translatable("bossbar.bleachmod.title.tide", base).getString();
        if (encounter) {
            String band = switch (colour) {
                case WHITE -> "beneath_you";
                case BLUE -> "worthy";
                case YELLOW -> "dangerous";
                case RED -> "overwhelming";
                default -> null;
            };
            if (band != null) {
                return Component.translatable("bossbar.bleachmod.title.encounter", base,
                        Component.translatable("encounter.bleachmod.gap." + band)).getString();
            }
        }
        return base.getString();
    }

    private static boolean has(String key) {
        return Language.getInstance().has(key);
    }

    private static String tr(String key) {
        return Component.translatable(key).getString();
    }
}
