package com.bleachmod.client.skill;

import com.bleachmod.BleachMod;
import com.bleachmod.client.hud.AbilityKeys;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.common.NeoForge;

/**
 * Client wiring of the skill tree: its key (unbound, in the mod's key category), the inventory "Skills" button, and
 * Upgrade Arsenal's path key (K) for a player who holds the Reiatsu path. Call {@code SkillClient.init(modBus)} from the
 * client init. CLIENT class.
 */
public final class SkillClient {
    /** This mod's own skill tree key: listed in Controls standalone, never in the pack ({@link AbilityKeys#listed}). */
    private static final KeyMapping OWN = AbilityKeys.key("skill_tree");
    /**
     * The key that opens and closes the skill tree, for the screen's hint and its close-on-key: {@link #OWN}, or in
     * the pack Upgrade Arsenal's path key (K). Only {@link #OWN} is ever polled here; the pack's key is Upgrade Arsenal's.
     */
    public static KeyMapping OPEN = OWN;
    private static final String ARSENAL_TREE_KEY = "key.upgradearsenal.skill_tree";
    private static boolean packKeyLooked;

    /** Upgrade Arsenal's mod id and the class and method of its hook, named by strings only: nothing of it is loaded here. */
    private static final String ARSENAL = "upgradearsenal";
    private static final String ARSENAL_PATHS = "com.upgradearsenal.AwakenPaths";
    private static final String ARSENAL_OPENER = "opener";
    /** Our outside path id in Upgrade Arsenal (the same string as {@code compat.arsenal.PathBridge.ID}). */
    private static final String ARSENAL_PATH_ID = "reiatsu";

    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterKeyMappingsEvent event) -> {
            if (AbilityKeys.listed()) {
                event.register(OWN);
            }
        });
        modBus.addListener((RegisterRenderPipelinesEvent event) -> SkillDraw.registerPipelines(event));
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tick());
        NeoForge.EVENT_BUS.addListener(SkillButton::onInit);
        if (SkillShots.DIR != null) {
            NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> SkillShots.tick());
        }
        linkArsenalKey();
    }

    /**
     * Upgrade Arsenal's path key (K) opens the Awaken screen; once the player holds a path it opens that path's skill
     * tree. For the Reiatsu path that tree is ours: {@code AwakenPaths.opener("reiatsu", SkillScreens::open)}. The hook
     * is newer than the rest of {@code AwakenPaths}, so it is looked up by name; an Upgrade Arsenal without it (or
     * without {@code AwakenPaths}) keeps showing its card and nothing is said. Without Upgrade Arsenal no class of it
     * is asked for at all.
     */
    private static void linkArsenalKey() {
        if (!ModList.get().isLoaded(ARSENAL)) {
            return;
        }
        try {
            Class<?> paths = Class.forName(ARSENAL_PATHS, false, SkillClient.class.getClassLoader());
            Runnable open = SkillScreens::open;
            paths.getMethod(ARSENAL_OPENER, String.class, Runnable.class).invoke(null, ARSENAL_PATH_ID, open);
        } catch (ReflectiveOperationException | LinkageError e) {
            BleachMod.LOGGER.debug("Upgrade Arsenal has no AwakenPaths.{}: its path key does not open the Bleach skill tree", ARSENAL_OPENER);
        }
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        if (!packKeyLooked) {
            packKeyLooked = true;
            // In the pack the tree's own key is not listed: its hint and close-on-key follow the pack's path key.
            KeyMapping pack = AbilityKeys.listed() ? null : KeyMapping.get(ARSENAL_TREE_KEY);
            if (pack != null) {
                OPEN = pack;
            }
        }
        while (OWN.consumeClick()) {
            if (mc.gui.screen() == null) {
                SkillScreens.open();
            }
        }
    }

    private SkillClient() {
    }
}
