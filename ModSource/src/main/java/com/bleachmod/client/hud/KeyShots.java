package com.bleachmod.client.hud;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.options.controls.KeyBindsList;
import net.minecraft.client.gui.screens.options.controls.KeyBindsScreen;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;

/**
 * Development only: proof of what Options > Controls > Key Binds lists. Set {@code -Dbleachmod.keyshots=<folder>} (for
 * example through {@code JAVA_TOOL_OPTIONS} before {@code gradlew runClient}); once the first screen is up the client
 * writes every listed key (category, name, key) to {@code <folder>/keys.txt}, opens the Key Binds screen, photographs
 * it page by page into {@code <folder>/screenshots}, and quits. With {@code -Dbleachmod.keyshots.world=true} as well it
 * then makes a flat creative world named {@link #WORLD} and presses the pack's keys there (move 1 with no path, move 2
 * and the path key as a Soul Reaper), logging what each press reached. Nothing here runs without the first property.
 * CLIENT class.
 */
public final class KeyShots {
    public static final @Nullable String DIR = System.getProperty("bleachmod.keyshots");
    private static final boolean IN_WORLD = Boolean.getBoolean("bleachmod.keyshots.world");
    private static final String WORLD = "bleachmod_key_check";
    private static final int MAX_PAGES = 40;
    private static InputConstants.@Nullable Key held;

    private static int phase, wait = 60, idle, page, pages;
    private static boolean taken;

    public static void tick() {
        if (DIR == null) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.gui.overlay() != null) {
            return;
        }
        switch (phase) {
            case 0 -> { // any first screen (the dev client stops at NeoForge's load-warning screen)
                if (mc.gui.screen() == null || mc.level != null) {
                    if (idle++ % 100 == 0) {
                        BleachMod.LOGGER.info("Key pictures waiting for the first screen");
                    }
                    return;
                }
                if (wait-- > 0) {
                    return;
                }
                mc.getWindow().setWindowed(1280, 720);
                list(mc);
                mc.gui.setScreen(new KeyBindsScreen(mc.gui.screen(), mc.options));
                phase = 1;
                wait = 10;
            }
            case 1 -> {
                if (wait-- > 0) {
                    return;
                }
                KeyBindsList list = keyList(mc);
                if (list == null) {
                    BleachMod.LOGGER.warn("Key pictures: no key list on {}", mc.gui.screen());
                    mc.stop();
                    return;
                }
                int view = Math.max(20, list.getHeight() - 20);
                if (pages == 0) {
                    pages = Math.min(MAX_PAGES, list.maxScrollAmount() / view + 1);
                }
                if (!taken) {
                    list.setScrollAmount((double) page * view);
                    taken = true;
                    wait = 4;
                    return;
                }
                Screenshot.grab(new File(DIR), String.format("keys_%02d.png", page), mc.gameRenderer.mainRenderTarget(), 1,
                        message -> BleachMod.LOGGER.info("{}", message.getString()));
                taken = false;
                wait = 2;
                if (++page >= pages) {
                    phase = 2;
                    wait = 20;
                }
            }
            case 2 -> {
                if (wait-- > 0) {
                    return;
                }
                BleachMod.LOGGER.info("Key pictures done: {} pages", pages);
                if (!IN_WORLD) {
                    mc.stop();
                    return;
                }
                mc.options.pauseOnLostFocus = false; // this run only: nothing saves the options after this
                LevelSettings settings = new LevelSettings(WORLD, GameType.CREATIVE, LevelSettings.DifficultySettings.DEFAULT, true,
                        WorldDataConfiguration.DEFAULT);
                mc.createWorldOpenFlows().createFreshLevel(WORLD, settings, new WorldOptions(1L, false, false),
                        registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),
                        mc.gui.screen());
                phase = 3;
                wait = 100;
            }
            case 3 -> { // Creative, no path: Upgrade Arsenal hands nothing over, the pack glue takes the press
                if (!inWorld(mc)) {
                    return;
                }
                press(mc, "key.upgradearsenal.move_1", "Creative with no path, move 1");
                phase = 4;
                wait = 20;
            }
            case 4 -> { // become a Soul Reaper; Upgrade Arsenal then learns the path is Reiatsu
                if (!inWorld(mc)) {
                    return;
                }
                IntegratedServer server = mc.getSingleplayerServer();
                if (server == null) {
                    return;
                }
                var uuid = mc.player.getUUID();
                server.execute(() -> {
                    ServerPlayer sp = server.getPlayerList().getPlayer(uuid);
                    if (sp != null) {
                        var src = sp.createCommandSourceStack().withPermission(net.minecraft.server.permissions.LevelBasedPermissionSet.OWNER);
                        for (String c : List.of("bleach path soul_reaper", "bleach level 12", "gamemode survival")) {
                            server.getCommands().performPrefixedCommand(src, c);
                        }
                    }
                });
                phase = 5;
                wait = 200;
            }
            case 5 -> {
                if (!inWorld(mc)) {
                    return;
                }
                press(mc, "key.upgradearsenal.move_2", "Soul Reaper in survival, move 2");
                phase = 6;
                wait = 20;
            }
            case 6 -> {
                if (!inWorld(mc)) {
                    return;
                }
                press(mc, "key.upgradearsenal.skill_tree", "Soul Reaper in survival, path key");
                phase = 7;
                wait = 30;
            }
            default -> {
                if (wait-- > 0) {
                    return;
                }
                BleachMod.LOGGER.info("Key check: after the path key the screen is {}; the skill tree's key is {}", mc.gui.screen(),
                        com.bleachmod.client.skill.SkillClient.OPEN.getName());
                mc.stop();
            }
        }
    }

    /** In the world with no screen and the wait over. Lets go of the key pressed on the tick before. */
    private static boolean inWorld(Minecraft mc) {
        if (held != null) {
            KeyMapping.set(held, false);
            held = null;
        }
        if (mc.player == null || mc.level == null) {
            return false;
        }
        if (mc.gui.screen() != null) {
            if (idle++ % 40 == 0) {
                BleachMod.LOGGER.info("Key check waiting: screen {}", mc.gui.screen());
            }
            return false;
        }
        return wait-- <= 0;
    }

    /** One press of a listed key, as the keyboard handler does it with no screen open. */
    private static void press(Minecraft mc, String name, String what) {
        KeyMapping key = KeyMapping.get(name);
        if (key == null || key.isUnbound()) {
            BleachMod.LOGGER.info("Key check: {}: {} is not there or has no key", what, name);
            return;
        }
        BleachMod.LOGGER.info("Key check: {}: pressing {} ({})", what, key.getTranslatedKeyMessage().getString(), name);
        held = key.getKey();
        KeyMapping.set(held, true);
        KeyMapping.click(held);
    }

    private static @Nullable KeyBindsList keyList(Minecraft mc) {
        if (mc.gui.screen() == null) {
            return null;
        }
        for (GuiEventListener child : mc.gui.screen().children()) {
            if (child instanceof KeyBindsList list) {
                return list;
            }
        }
        return null;
    }

    /** Every listed key in the order of the options, and whether this mod's own key objects are among them. */
    private static void list(Minecraft mc) {
        List<String> lines = new ArrayList<>();
        int own = 0;
        for (KeyMapping key : mc.options.keyMappings) {
            if (key.getName().startsWith("key." + BleachMod.MODID + ".")) {
                own++;
            }
            lines.add(key.getCategory().label().getString() + "\t" + Component.translatable(key.getName()).getString() + "\t"
                    + key.getName() + "\t" + (key.isUnbound() ? "-" : key.getTranslatedKeyMessage().getString()));
        }
        lines.add(0, "listed keys: " + mc.options.keyMappings.length + "; of this mod: " + own + "; pack keys drive this mod: "
                + AbilityKeys.packKeys() + "; own keys listed: " + AbilityKeys.listed());
        try {
            File dir = new File(DIR);
            dir.mkdirs();
            Files.write(new File(dir, "keys.txt").toPath(), lines, StandardCharsets.UTF_8);
        } catch (IOException e) {
            BleachMod.LOGGER.warn("Key pictures: keys.txt not written: {}", e.toString());
        }
        BleachMod.LOGGER.info("Key pictures: {}", lines.get(0));
    }

    private KeyShots() {
    }
}
