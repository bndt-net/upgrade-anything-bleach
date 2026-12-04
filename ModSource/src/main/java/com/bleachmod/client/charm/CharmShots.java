package com.bleachmod.client.charm;

import java.io.File;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModAttachments;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.platform.Window;

import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.input.MouseButtonInfo;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;

/**
 * Development only: an unattended run of the charm slots through the real mouse path. Set
 * {@code -Dbleachmod.charmshots=<folder>} and the client, once its first screen is up, makes a flat survival world
 * named {@link #WORLD}, gives the player two charms, opens the inventory and presses the mouse where a player would
 * (the toggle, a charm in the hotbar, a charm slot, a shift-click), then does the same from the creative inventory.
 * After every step it saves a screenshot to {@code <folder>/screenshots} and logs what the charm slots hold on the
 * client and on the server. The presses go in through {@code MouseHandler.onMove / onButton}, so whatever another mod
 * does to mouse positions or to the inventory screen is part of the test. Nothing here runs without the property.
 */
public final class CharmShots {
    private static final @Nullable String DIR = System.getProperty("bleachmod.charmshots");
    private static final String WORLD = "bleachmod_charm_pictures";
    private static final String[] CHARMS = {"omamori", "kenpachi_bells"};
    private static final List<Runnable> steps = new ArrayList<>();
    private static int at = -1, wait = 40, idle;

    public static void init() {
        if (DIR != null) {
            NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tick());
        }
    }

    private static void tick() {
        Minecraft mc = Minecraft.getInstance();
        boolean inWorld = at >= 0;
        boolean ready = mc.gui.overlay() == null && (inWorld ? mc.level != null && mc.player != null : mc.gui.screen() != null && mc.level == null);
        if (!ready) {
            if (idle++ % 100 == 0) {
                BleachMod.LOGGER.info("Charm test waiting: overlay {}, screen {}, level {}", mc.gui.overlay(), mc.gui.screen(), mc.level);
            }
            return;
        }
        if (wait-- > 0) {
            return;
        }
        if (at < 0) {
            at = 0;
            wait = 100;
            plan(mc);
            BleachMod.LOGGER.info("Charm test: making the world {}", WORLD);
            LevelSettings settings = new LevelSettings(WORLD, GameType.SURVIVAL, LevelSettings.DifficultySettings.DEFAULT, true,
                    WorldDataConfiguration.DEFAULT);
            mc.createWorldOpenFlows().createFreshLevel(WORLD, settings, new WorldOptions(1L, false, false),
                    registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),
                    mc.gui.screen());
            return;
        }
        if (at >= steps.size()) {
            BleachMod.LOGGER.info("Charm test done");
            mc.stop();
            return;
        }
        wait = 12;
        steps.get(at++).run();
    }

    private static void plan(Minecraft mc) {
        steps.add(() -> server(mc, player -> {
            for (String id : CHARMS) {
                player.getInventory().add(new ItemStack(BuiltInRegistries.ITEM.getValue(BleachMod.id(id))));
            }
        }));
        steps.add(() -> mc.gui.setScreen(new InventoryScreen(mc.player)));
        steps.add(() -> shot(mc, "1_inventory"));
        steps.add(() -> press(mc, CharmInventory.TOGGLE_X + 5, CharmInventory.TOGGLE_Y + 5, 0));
        steps.add(() -> shot(mc, "2_after_toggle"));
        steps.add(() -> pressItem(mc, CHARMS[0], 0));
        steps.add(() -> shot(mc, "3_charm_picked_up"));
        steps.add(() -> press(mc, CharmInventory.SLOT_X + 8, CharmInventory.SLOT_Y0 + 8, 0));
        steps.add(() -> shot(mc, "4_charm_in_slot_1"));
        steps.add(() -> pressItem(mc, CHARMS[1], InputConstants.MOD_SHIFT));
        steps.add(() -> shot(mc, "5_shift_click_second"));
        steps.add(() -> {
            mc.player.closeContainer();
            server(mc, player -> player.setGameMode(GameType.CREATIVE));
        });
        steps.add(() -> {
            CreativeModeInventoryScreen screen = new CreativeModeInventoryScreen(mc.player, mc.player.connection.enabledFeatures(),
                    mc.options.operatorItemsTab().get());
            mc.gui.setScreen(screen);
        });
        steps.add(() -> selectInventoryTab(mc));
        steps.add(() -> shot(mc, "6_creative_inventory"));
        steps.add(() -> press(mc, CharmInventory.CREATIVE_TOGGLE_X + 5, CharmInventory.CREATIVE_TOGGLE_Y + 5, 0));
        steps.add(() -> shot(mc, "7_creative_after_toggle"));
    }

    private static void server(Minecraft mc, java.util.function.Consumer<ServerPlayer> action) {
        var server = mc.getSingleplayerServer();
        if (server == null || mc.player == null) {
            return;
        }
        java.util.UUID id = mc.player.getUUID();
        server.execute(() -> {
            ServerPlayer player = server.getPlayerList().getPlayer(id);
            if (player != null) {
                action.accept(player);
            }
        });
    }

    /** The creative screen has no public way to pick a tab; a test may reach in. */
    private static void selectInventoryTab(Minecraft mc) {
        if (!(mc.gui.screen() instanceof CreativeModeInventoryScreen screen)) {
            BleachMod.LOGGER.info("Charm test: no creative screen, but {}", mc.gui.screen());
            return;
        }
        try {
            Method select = CreativeModeInventoryScreen.class.getDeclaredMethod("selectTab", CreativeModeTab.class);
            select.setAccessible(true);
            select.invoke(screen, BuiltInRegistries.CREATIVE_MODE_TAB.getValue(CreativeModeTabs.INVENTORY));
        } catch (ReflectiveOperationException e) {
            BleachMod.LOGGER.info("Charm test: could not pick the inventory tab", e);
        }
    }

    /** A press on the inventory slot that holds the named item, wherever the starter kit pushed it. */
    private static void pressItem(Minecraft mc, String item, int modifiers) {
        if (mc.gui.screen() instanceof AbstractContainerScreen<?> container) {
            for (net.minecraft.world.inventory.Slot slot : container.getMenu().slots) {
                if (slot.container == mc.player.getInventory() && name(slot.getItem()).startsWith(item + " ")) {
                    press(mc, slot.x + 8, slot.y + 8, modifiers);
                    return;
                }
            }
        }
        BleachMod.LOGGER.info("Charm test: no slot holds {} on {}", item, mc.gui.screen());
    }

    /** A full press and release at a point of the open container screen's panel, through the game's own mouse handler. */
    private static void press(Minecraft mc, int panelX, int panelY, int modifiers) {
        Screen screen = mc.gui.screen();
        if (!(screen instanceof AbstractContainerScreen<?> container)) {
            BleachMod.LOGGER.info("Charm test: press skipped, the screen is {}", screen);
            return;
        }
        Window window = mc.getWindow();
        double gx = container.getLeftPos() + panelX, gy = container.getTopPos() + panelY;
        double px = gx * window.getScreenWidth() / window.getGuiScaledWidth();
        double py = gy * window.getScreenHeight() / window.getGuiScaledHeight();
        mc.mouseHandler.onMove(window.handle(), px, py, 0, 0);
        MouseButtonInfo left = new MouseButtonInfo(InputConstants.MOUSE_BUTTON_LEFT, modifiers);
        mc.mouseHandler.onButton(window.handle(), left, InputConstants.PRESS);
        mc.mouseHandler.onButton(window.handle(), left, InputConstants.RELEASE);
        BleachMod.LOGGER.info("Charm test: pressed panel ({}, {}) = gui ({}, {}) on {}", panelX, panelY, gx, gy, screen.getClass().getSimpleName());
    }

    private static void shot(Minecraft mc, String name) {
        Screen screen = mc.gui.screen();
        String carried = screen instanceof AbstractContainerScreen<?> container ? name(container.getMenu().getCarried()) : "-";
        BleachMod.LOGGER.info("Charm test {}: screen {}, carried {}, client slots {}", name, screen == null ? "none" : screen.getClass().getSimpleName(),
                carried, names(mc.player.getData(ModAttachments.CHARMS).slots()));
        server(mc, player -> BleachMod.LOGGER.info("Charm test {}: server slots {}, menu {}", name,
                names(player.getData(ModAttachments.CHARMS).slots()), player.containerMenu.getClass().getSimpleName()));
        Screenshot.grab(new File(DIR), name + ".png", mc.gameRenderer.mainRenderTarget(), 1, message -> { });
    }

    private static String names(List<ItemStack> stacks) {
        List<String> out = new ArrayList<>();
        for (ItemStack stack : stacks) {
            out.add(name(stack));
        }
        return out.toString();
    }

    private static String name(ItemStack stack) {
        if (stack.isEmpty()) {
            return "empty";
        }
        Identifier id = BuiltInRegistries.ITEM.getKey(stack.getItem());
        return id.getPath() + " x" + stack.getCount();
    }

    private CharmShots() {
    }
}
