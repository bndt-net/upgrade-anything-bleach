package com.bleachmod.client.quest;

import java.io.File;
import java.util.ArrayList;
import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.quest.MultiblockGuide;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Util;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterPictureInPictureRenderersEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

/**
 * Wires the multiblock build preview into the client: the picture renderer for {@link BuildScene}, and the way in
 * from an item. Any {@code bleachmod} item that is a part of a player-built structure, is used on one, or is its icon
 * gets a tooltip line; holding the forward key (W unless rebound) over it for {@link #HOLD_MS} opens the
 * {@link BuildScreen} for that structure. The other way in is the structure's page in the handbook's Index.
 */
public final class BuildPreview {
    /** How long the forward key is held over an item before the preview opens. */
    private static final long HOLD_MS = 700L;
    /** A tooltip not asked for again within this long is no longer under the mouse. */
    private static final long GONE_MS = 250L;
    private static final int BAR_CELLS = 14;

    private static @Nullable Item heldOver;
    private static long seen, held;
    private static int pending = -1;

    public static void init(IEventBus modBus) {
        modBus.addListener((RegisterPictureInPictureRenderersEvent e) -> e.register(BuildSceneRenderer.Shot.class, BuildSceneRenderer::new));
        NeoForge.EVENT_BUS.addListener(BuildPreview::onTooltip);
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post e) -> tick());
    }

    /** Opens the full view of a build over the current screen. */
    public static void open(MultiblockGuide guide) {
        List<MultiblockGuide> all = MultiblockGuide.all();
        open(Math.max(0, all.indexOf(guide)));
    }

    private static void open(int index) {
        Minecraft mc = Minecraft.getInstance();
        List<MultiblockGuide> all = MultiblockGuide.all();
        if (all.isEmpty()) {
            return;
        }
        Screen parent = mc.gui.screen();
        if (parent instanceof AbstractContainerScreen<?> && mc.player != null) {
            // A container cannot be left open behind another screen: close it properly, and go back to the game after.
            mc.player.closeContainer();
            parent = null;
        }
        mc.gui.setScreen(new BuildScreen(parent, all, index));
        mc.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1f));
    }

    /** The first build (in handbook order) this item belongs to, or -1. */
    private static int guideFor(Item item) {
        Identifier id = BuiltInRegistries.ITEM.getKey(item);
        if (!BleachMod.MODID.equals(id.getNamespace())) {
            return -1;
        }
        List<MultiblockGuide> all = MultiblockGuide.all();
        String name = id.toString();
        for (int i = 0; i < all.size(); i++) {
            if (all.get(i).involves(name)) {
                return i;
            }
        }
        return -1;
    }

    private static void onTooltip(ItemTooltipEvent event) {
        Minecraft mc = Minecraft.getInstance();
        Screen screen = mc.gui.screen();
        if (screen == null || screen instanceof BuildScreen || event.getEntity() == null) {
            return;
        }
        Item item = event.getItemStack().getItem();
        int index = guideFor(item);
        if (index < 0) {
            return;
        }
        InputConstants.Key key = mc.options.keyUp.getKey();
        boolean typing = screen.getFocused() instanceof EditBox;
        boolean down = !typing && key.getType() == InputConstants.Type.KEYBOARD && InputConstants.isKeyDown(key.getValue());
        long now = Util.getMillis();
        if (item != heldOver || now - seen > GONE_MS || !down) {
            held = 0;
        } else {
            held += Math.min(100L, now - seen);
        }
        heldOver = item;
        seen = now;
        int filled = (int) Math.min(BAR_CELLS, held * BAR_CELLS / HOLD_MS);
        MutableComponent line = Component.translatable("guide.bleachmod.ui.hold_view", mc.options.keyUp.getTranslatedKeyMessage())
                .withStyle(ChatFormatting.DARK_GRAY);
        if (filled > 0) {
            line = Component.literal("|".repeat(filled)).withStyle(ChatFormatting.GOLD)
                    .append(Component.literal("|".repeat(BAR_CELLS - filled)).withStyle(ChatFormatting.DARK_GRAY));
        }
        event.getToolTip().add(line);
        if (held >= HOLD_MS) {
            held = 0;
            pending = index;
        }
    }

    private static void tick() {
        if (pending >= 0) {
            int index = pending;
            pending = -1;
            open(index);
        }
        if (SHOTS_DIR != null) {
            shots();
        }
    }

    // ------------------------------------------------------------------ pictures for checking (development only)

    /**
     * Set {@code -Dbleachmod.buildshots=<folder>} to have the client, once its first screen is up, show every build
     * in the full view at the end of each step, save a screenshot of each to {@code <folder>/screenshots}, and quit.
     * With {@code -Dbleachmod.buildshots.world=true} as well it then makes a flat creative world named
     * {@link #SHOT_WORLD} and photographs each build's page in the handbook and its full view with item icons (items
     * cannot be shown before a world is joined). Nothing here runs without the first property.
     */
    private static final @Nullable String SHOTS_DIR = System.getProperty("bleachmod.buildshots");
    private static final boolean SHOTS_IN_WORLD = Boolean.getBoolean("bleachmod.buildshots.world");
    private static final String SHOT_WORLD = "bleachmod_build_pictures";
    private static final int SHOT_SETTLE_TICKS = 6, SHOT_PAGE_TICKS = 150;

    /** One picture: a handbook page left to play for {@code settle} ticks, or the full view held at a point of a step. */
    private record Picture(boolean handbook, int guide, int step, int share, int settle, String name) {
    }

    private static @Nullable List<Picture> shotPlan;
    private static int shotAt, shotWait = 40, shotIdle;
    private static boolean shotTaken, shotInWorld;

    private static void shots() {
        Minecraft mc = Minecraft.getInstance();
        // Any first screen will do: with load warnings the game stops at NeoForge's warning screen, not the title.
        boolean ready = mc.gui.overlay() == null
                && (shotInWorld ? mc.level != null && mc.player != null : mc.gui.screen() != null && mc.level == null);
        if (!ready) {
            if (shotIdle++ % 100 == 0) {
                BleachMod.LOGGER.info("Build preview pictures waiting: overlay {}, screen {}, level {}", mc.gui.overlay(), mc.gui.screen(), mc.level);
            }
            return;
        }
        if (shotWait-- > 0) {
            return;
        }
        List<MultiblockGuide> all = MultiblockGuide.all();
        if (shotPlan == null) {
            shotPlan = new ArrayList<>();
            for (int g = 0; g < all.size(); g++) {
                String id = all.get(g).id();
                int steps = all.get(g).steps().size();
                if (shotInWorld) {
                    shotPlan.add(new Picture(true, g, 0, 0, SHOT_PAGE_TICKS, "handbook_" + id + ".png"));
                    shotPlan.add(new Picture(false, g, steps - 1, 85, SHOT_SETTLE_TICKS, "world_" + id + ".png"));
                } else {
                    // the first step part of the way through its arrival, then every step at rest
                    shotPlan.add(new Picture(false, g, 0, 12, SHOT_SETTLE_TICKS, id + "_0_arriving.png"));
                    for (int s = 0; s < steps; s++) {
                        shotPlan.add(new Picture(false, g, s, 85, SHOT_SETTLE_TICKS, id + "_" + s + ".png"));
                    }
                }
            }
            BleachMod.LOGGER.info("Build preview pictures: {} builds, {} pictures, to {}", all.size(), shotPlan.size(), SHOTS_DIR);
        }
        if (shotAt >= shotPlan.size()) {
            if (SHOTS_IN_WORLD && !shotInWorld) {
                shotInWorld = true;
                shotPlan = null;
                shotAt = 0;
                shotWait = 100;
                BleachMod.LOGGER.info("Build preview pictures: making the world {}", SHOT_WORLD);
                LevelSettings settings = new LevelSettings(SHOT_WORLD, GameType.CREATIVE, LevelSettings.DifficultySettings.DEFAULT, true,
                        WorldDataConfiguration.DEFAULT);
                mc.createWorldOpenFlows().createFreshLevel(SHOT_WORLD, settings, new WorldOptions(1L, false, false),
                        registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),
                        mc.gui.screen());
                return;
            }
            BleachMod.LOGGER.info("Build preview pictures done");
            mc.stop();
            return;
        }
        Picture shot = shotPlan.get(shotAt);
        if (!shotTaken) {
            if (shot.handbook()) {
                QuestScreen.showIndex("build:" + all.get(shot.guide()).id());
                mc.gui.setScreen(new QuestScreen());
            } else {
                BuildScreen screen = new BuildScreen(null, all, shot.guide());
                mc.gui.setScreen(screen);
                screen.scene().pause();
                screen.scene().seekStep(shot.step(), shot.share() / 100f);
            }
            shotTaken = true;
            shotWait = shot.settle();
            return;
        }
        Screenshot.grab(new File(SHOTS_DIR), shot.name(), mc.gameRenderer.mainRenderTarget(), 1, message -> BleachMod.LOGGER.info("{}", message.getString()));
        shotTaken = false;
        shotAt++;
        shotWait = 2;
    }

    private BuildPreview() {
    }
}
