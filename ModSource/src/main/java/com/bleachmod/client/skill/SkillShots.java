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
 * {@code <folder>/screenshots} (the Soul Reaper's tab at stages 1 to 4, through commands), and quits. Nothing here runs without the property. CLIENT class.
 */
final class SkillShots {
    static final @Nullable String DIR = System.getProperty("bleachmod.skillshots");
    private static final String WORLD = "bleachmod_skill_pictures";

    /**
     * One picture: the tab to show, the node to treat as hovered ("" none), a zoom (0 = fit; with no hover the graph's
     * centre is framed), the file name, and server commands run first ({@code null} none).
     */
    private record Shot(int tab, String hover, float zoom, String name, List<String> commands) {
        Shot(int tab, String hover, float zoom, String name) {
            this(tab, hover, zoom, name, null);
        }
    }

    private static final List<Shot> PLAN = List.of(
            // the Soul Reaper's tab at each stage: Asauchi open (stage 1), then Shikai, then Bankai, then Visored
            new Shot(1, "", 0f, "tree_soul_reaper_stage1.png", List.of("bleach level 14", "bleach stage 1")),
            new Shot(1, "zp_shikai", 0f, "tree_soul_reaper_stage1_lock.png"),
            new Shot(0, "", 0f, "tree_overview.png", List.of("bleach stage 2", "bleach level 12")),
            new Shot(0, "", 0.4f, "tree_common_whole.png"),
            new Shot(0, "zj_basics", 0f, "tree_hover_ranked.png"),
            new Shot(0, "kd_incant", 0f, "tree_hover_rival.png"),
            new Shot(0, "hh_cost", 1.25f, "tree_zoomed.png"),
            new Shot(1, "", 0f, "tree_soul_reaper_stage2.png"),
            new Shot(1, "zp_bankai", 0f, "tree_soul_reaper_stage2_lock.png"),
            new Shot(2, "", 0f, "tree_quincy_locked.png"),
            new Shot(1, "", 0f, "tree_soul_reaper_stage3.png", List.of("bleach level 32", "bleach stage 3")),
            new Shot(1, "zp_burst", 0f, "tree_soul_reaper_stage3_hover.png"),
            // the Visored stage: the Visored section appears beside the three sword sections
            new Shot(1, "", 0f, "tree_soul_reaper_visored.png", List.of("bleach level 45", "bleach stage 4")),
            new Shot(1, "hl_endure", 0f, "tree_soul_reaper_visored_hover.png"),
            // the other paths' tabs at each stage (a change of path starts at stage 1 with an empty tree; RANKS fills it)
            new Shot(2, "", 0f, "tree_quincy_stage1.png", List.of("bleach path quincy", "bleach level 14")),
            new Shot(2, "qc_vene", 0f, "tree_quincy_stage1_lock.png"),
            new Shot(2, "", 0f, "tree_quincy_stage2.png", List.of("bleach stage 2", "bleach level 25")),
            new Shot(2, "", 0f, "tree_quincy_stage3.png", List.of("bleach level 32", "bleach stage 3")),
            new Shot(2, "", 0f, "tree_quincy_stage4.png", List.of("bleach level 45", "bleach stage 4")),
            new Shot(2, "vs_sklaverei", 0f, "tree_quincy_stage4_hover.png"),
            new Shot(3, "", 0f, "tree_fullbringer_stage1.png", List.of("bleach path fullbringer", "bleach level 14")),
            new Shot(3, "fb_clad", 0f, "tree_fullbringer_stage1_lock.png"),
            new Shot(3, "", 0f, "tree_fullbringer_stage2.png", List.of("bleach stage 2", "bleach level 25")),
            new Shot(3, "fk_own", 0f, "tree_fullbringer_stage2_hover.png"),
            new Shot(3, "", 0f, "tree_fullbringer_stage3.png", List.of("bleach level 32", "bleach stage 3")),
            new Shot(3, "", 0f, "tree_fullbringer_stage4.png", List.of("bleach level 45", "bleach stage 4")),
            new Shot(4, "", 0f, "tree_hollow_stage1.png", List.of("bleach path hollow", "bleach level 14")),
            new Shot(4, "ar_cero", 0f, "tree_hollow_stage1_lock.png"),
            new Shot(4, "", 0f, "tree_hollow_stage2.png", List.of("bleach stage 2", "bleach level 25")),
            new Shot(4, "", 0f, "tree_hollow_stage3.png", List.of("bleach level 32", "bleach stage 3")),
            new Shot(4, "", 0f, "tree_hollow_stage4.png", List.of("bleach level 45", "bleach stage 4")),
            new Shot(4, "hr_roar", 0f, "tree_hollow_stage4_hover.png"));

    /** Ranks put on the player after a shot's commands, by shot name (all the earlier ones stay). */
    private static final Map<String, Map<String, Integer>> RANKS = Map.of(
            "tree_quincy_stage1.png", Map.of("hh_swift", 2, "zj_basics", 1, "qc_pfeil", 3, "qc_gather", 1),
            "tree_quincy_stage3.png", Map.of("qc_licht", 1, "qb_kojaku", 1, "qc_vene", 3, "qc_arterie", 2, "vs_halo", 1),
            "tree_fullbringer_stage1.png", Map.of("hh_swift", 2, "zj_basics", 1, "fb_matter", 2, "fb_blast", 2),
            "tree_fullbringer_stage3.png", Map.of("fb_bringer", 1, "fb_clad", 2, "fb_focus", 1, "fk_own", 1, "fp_upkeep", 2),
            "tree_hollow_stage1.png", Map.of("hh_swift", 2, "zj_basics", 1, "ar_devour", 2, "hb_lunge", 1),
            "tree_hollow_stage3.png", Map.of("ar_regen", 1, "ar_cero", 3, "ha_hide", 1, "ar_hierro", 2, "ar_bala", 1));

    private static int phase, wait = 40, idle, at;
    private static boolean taken, ran;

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
                    for (String c : List.of("difficulty peaceful", "bleach path soul_reaper", "bleach level 12", "bleach stage 2", "gamemode survival",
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
                    ranks.put("zj_bond", 2);
                    ranks.put("as_bond", 1);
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
                if (!taken && shot.commands() != null && !ran) {
                    IntegratedServer server = mc.getSingleplayerServer();
                    var uuid = mc.player.getUUID();
                    if (server != null) {
                        server.execute(() -> {
                            ServerPlayer sp = server.getPlayerList().getPlayer(uuid);
                            if (sp != null) {
                                var src = sp.createCommandSourceStack().withPermission(net.minecraft.server.permissions.LevelBasedPermissionSet.OWNER);
                                for (String c : shot.commands()) {
                                    server.getCommands().performPrefixedCommand(src, c);
                                }
                                Map<String, Integer> add = RANKS.get(shot.name());
                                if (add != null) {
                                    Map<String, Integer> ranks = new HashMap<>(sp.getData(SkillInit.SKILLS).ranks());
                                    ranks.putAll(add);
                                    sp.setData(SkillInit.SKILLS, new SkillData(ranks));
                                }
                            }
                        });
                    }
                    ran = true;
                    wait = 40;
                    return;
                }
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
                ran = false;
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
