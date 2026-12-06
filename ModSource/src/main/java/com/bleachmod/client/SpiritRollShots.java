package com.bleachmod.client;

import java.io.File;
import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;

import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;

/**
 * Development only: pictures of the Zanpakuto roll's own reveal (combat.SpiritRoll, the title flicker a client without
 * Upgrade Arsenal sees). Set {@code -Dbleachmod.spiritshots=<folder>} (for example through {@code JAVA_TOOL_OPTIONS}
 * before {@code gradlew runClient}); once the first screen is up the client makes a flat world named {@link #WORLD},
 * makes the player a Soul Reaper (which rolls the sword), photographs the screen every {@link #EVERY} ticks while the
 * reveal plays into {@code <folder>/screenshots}, and quits. Nothing here runs without the property. CLIENT class.
 */
final class SpiritRollShots {
    static final @Nullable String DIR = System.getProperty("bleachmod.spiritshots");
    private static final String WORLD = "bleachmod_spirit_roll_pictures";
    /** Ticks after the commands at which the pictures start and stop, and the spacing between them. */
    private static final int FIRST = 40;
    private static final int LAST = 190;
    private static final int EVERY = 6;

    private static int phase, wait = 40, idle, ticks;

    static void tick() {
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
                        BleachMod.LOGGER.info("Zanpakuto roll pictures waiting for the first screen");
                    }
                    return;
                }
                if (wait-- > 0) {
                    return;
                }
                mc.getWindow().setWindowed(1280, 720);
                LevelSettings settings = new LevelSettings(WORLD, GameType.CREATIVE, LevelSettings.DifficultySettings.DEFAULT, true,
                        WorldDataConfiguration.DEFAULT);
                mc.createWorldOpenFlows().createFreshLevel(WORLD, settings, new WorldOptions(1L, false, false),
                        registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),
                        mc.gui.screen());
                phase = 1;
                wait = 80;
            }
            case 1 -> { // in the world: become a Soul Reaper (the roll and its reveal follow on the server)
                if (mc.player == null || mc.level == null || wait-- > 0) {
                    return;
                }
                IntegratedServer server = mc.getSingleplayerServer();
                if (server == null) {
                    return;
                }
                var uuid = mc.player.getUUID();
                server.execute(() -> {
                    ServerPlayer sp = server.getPlayerList().getPlayer(uuid);
                    if (sp == null) {
                        return;
                    }
                    var src = sp.createCommandSourceStack().withPermission(net.minecraft.server.permissions.LevelBasedPermissionSet.OWNER);
                    for (String c : List.of("difficulty peaceful", "time set noon", "gamemode survival",
                            "tp @s ~ ~ ~ 0 -10", "bleach path soul_reaper")) {
                        server.getCommands().performPrefixedCommand(src, c);
                    }
                });
                BleachMod.LOGGER.info("Zanpakuto roll pictures: player set up");
                phase = 2;
            }
            case 2 -> { // the pictures while the reveal plays
                ticks++;
                if (ticks > LAST) {
                    BleachMod.LOGGER.info("Zanpakuto roll pictures done");
                    mc.stop();
                    return;
                }
                if (ticks >= FIRST && (ticks - FIRST) % EVERY == 0) {
                    Screenshot.grab(new File(DIR), String.format("spin_%03d.png", ticks), mc.gameRenderer.mainRenderTarget(), 1,
                            message -> BleachMod.LOGGER.info("{}", message.getString()));
                }
            }
            default -> {
            }
        }
    }

    private SpiritRollShots() {
    }
}
