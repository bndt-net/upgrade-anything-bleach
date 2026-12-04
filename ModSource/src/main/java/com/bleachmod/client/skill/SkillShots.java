package com.bleachmod.client.skill;

import java.io.File;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.skill.SkillData;
import com.bleachmod.skill.SkillInit;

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
 * Development only: pictures of the skill tree screen for checking its look. Set {@code -Dbleachmod.skillshots=<folder>}
 * (for example through {@code JAVA_TOOL_OPTIONS} before {@code gradlew runClient}); once the first screen is up the
 * client makes a flat world named {@link #WORLD}, turns the player into a level 12 Shikai-stage Soul Reaper in survival
 * with a few ranks bought (so every node state shows), photographs the tree in several states into
 * {@code <folder>/screenshots}, and quits. Nothing here runs without the property. CLIENT class.
 */
final class SkillShots {
    static final @Nullable String DIR = System.getProperty("bleachmod.skillshots");
    private static final String WORLD = "bleachmod_skill_pictures";

    /** One picture: the tab to show, the node to treat as hovered ("" none), a zoom (0 = fit) and the file name. */
    private record Shot(int tab, String hover, float zoom, String name) {
    }

    private static final List<Shot> PLAN = List.of(
            new Shot(0, "", 0f, "tree_overview.png"),
            new Shot(0, "zj_basics", 0f, "tree_hover_ranked.png"),
            new Shot(0, "kd_incant", 0f, "tree_hover_rival.png"),
            new Shot(0, "hh_cost", 1.25f, "tree_zoomed.png"),
            new Shot(1, "hl_instinct", 0f, "tree_hollow_tab.png"),
            new Shot(2, "", 0f, "tree_quincy_locked.png"));

    private static int phase, wait = 40, idle, at;
    private static boolean taken;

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
                        BleachMod.LOGGER.info("Skill tree pictures waiting for the first screen");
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
                wait = 60;
            }
            case 1 -> { // in the world: set the player up on the server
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
                    for (String c : List.of("bleach path soul_reaper", "bleach level 12", "bleach stage 2", "gamemode survival",
                            "time set night", "tp @s ~ ~ ~ 0 -30")) {
                        server.getCommands().performPrefixedCommand(src, c);
                    }
                    Map<String, Integer> ranks = new HashMap<>();
                    ranks.put("hh_swift", 3);
                    ranks.put("hh_cost", 2);
                    ranks.put("zj_basics", 1);
                    ranks.put("hk_conditioning", 4);
                    ranks.put("kd_pool", 1);
                    ranks.put("kd_hado", 1);
                    ranks.put("hl_instinct", 1);
                    sp.setData(SkillInit.SKILLS, new SkillData(ranks));
                });
                BleachMod.LOGGER.info("Skill tree pictures: player set up");
                phase = 2;
                wait = 60;
            }
            case 2 -> { // the pictures
                if (wait-- > 0) {
                    return;
                }
                if (at >= PLAN.size()) {
                    BleachMod.LOGGER.info("Skill tree pictures done");
                    mc.stop();
                    return;
                }
                Shot shot = PLAN.get(at);
                if (!taken) {
                    SkillTreeScreen.shotHover = shot.hover();
                    SkillTreeScreen.shotTab(shot.tab(), shot.zoom());
                    if (!(mc.gui.screen() instanceof SkillTreeScreen)) {
                        SkillScreens.open();
                    }
                    taken = true;
                    wait = 30;
                    return;
                }
                Screenshot.grab(new File(DIR), shot.name(), mc.gameRenderer.mainRenderTarget(), 1,
                        message -> BleachMod.LOGGER.info("{}", message.getString()));
                taken = false;
                at++;
                wait = 4;
            }
            default -> {
            }
        }
    }

    private SkillShots() {
    }
}
