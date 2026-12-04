package com.bleachmod.client.charm;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.charm.CharmData;
import com.bleachmod.charm.Charms;
import com.bleachmod.core.ModAttachments;
import com.bleachmod.core.ModKeys;
import com.bleachmod.net.CharmClickPayload;
import com.bleachmod.net.OpenCharmsPayload;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.ChatFormatting;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.gui.screens.recipebook.RecipeBookComponent;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Util;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;
import net.neoforged.neoforge.common.NeoForge;

/**
 * The charm slots inside the survival inventory. A small toggle in the corner of the player preview swaps the armour
 * column for the three charm slots; the preview beside them shows the charms as worn ({@link CharmLayer}). The armour
 * slots stay in the menu and stay worn: they are only painted over and their clicks and keys are swallowed while the
 * charm column is shown. Every click becomes a {@link CharmClickPayload}; the server decides and the attachment sync
 * redraws the column. The choice of column is remembered for the session.
 *
 * <p>The creative inventory gets the same toggle as a button that opens the charm screen (its slots are wrapped by the
 * creative menu, so in-place charm slots are not offered there).
 *
 * <p>Built only on NeoForge screen events. Positions are read from the screen every frame ({@code getLeftPos/getTopPos}),
 * so the recipe book shifting the panel and any GUI scale are followed.
 */
public final class CharmInventory {
    // Layout, in pixels from the inventory panel's corner (vanilla inventory.png: armour slots at x 8, y 8 / 26 / 44 / 62).
    /** The armour column painted over: its four slot frames. */
    private static final int COLUMN_X0 = 7;
    private static final int COLUMN_Y0 = 7;
    private static final int COLUMN_X1 = 25;
    private static final int COLUMN_Y1 = 79;
    /** Each charm slot owns a third of the column (24 px) for hover and clicks; its 16 x 16 item sits centred in it. */
    static final int BAND = 24;
    static final int SLOT_X = 8;
    static final int SLOT_Y0 = COLUMN_Y0 + 4;
    /** The toggle: top-left corner of the player preview. */
    static final int TOGGLE_X = 27;
    static final int TOGGLE_Y = 9;
    static final int TOGGLE_SIZE = 10;
    /** Creative inventory tab: free space left of the off-hand slot. */
    static final int CREATIVE_TOGGLE_X = 12;
    static final int CREATIVE_TOGGLE_Y = 8;
    /** How long each charm shows as the empty-slot hint before the next one, in milliseconds. */
    private static final long HINT_PERIOD_MS = 1500L;

    // Vanilla container colours.
    private static final int PANEL = 0xFFC6C6C6;
    private static final int SLOT_DARK = 0xFF373737;
    private static final int SLOT_LIGHT = 0xFFFFFFFF;
    private static final int SLOT_FILL = 0xFF8B8B8B;
    /** Over the hint charm: the slot colour, mostly opaque, so the hint reads as a faint ghost. */
    private static final int HINT_VEIL = 0xB08B8B8B;
    private static final int HOVER = 0x80FFFFFF;

    /** Mouse buttons as 26.3 numbers them: left is 1 and right is 3, not 0 and 1. */
    private static final int LEFT = InputConstants.MOUSE_BUTTON_LEFT;
    private static final int RIGHT = InputConstants.MOUSE_BUTTON_RIGHT;

    private static final Identifier BUTTON =Identifier.withDefaultNamespace("widget/button");
    private static final Identifier BUTTON_HOVER = Identifier.withDefaultNamespace("widget/button_highlighted");

    /** True while the charm column replaces the armour column. Remembered until the game closes. */
    private static boolean showCharms;
    /** A press this class took: its release is swallowed too, so the screen never sees half a click. */
    private static boolean swallowRelease;

    public static void init() {
        NeoForge.EVENT_BUS.addListener(CharmInventory::onRender);
        NeoForge.EVENT_BUS.addListener(CharmInventory::onPress);
        NeoForge.EVENT_BUS.addListener(CharmInventory::onRelease);
        NeoForge.EVENT_BUS.addListener(CharmInventory::onDrag);
        NeoForge.EVENT_BUS.addListener(CharmInventory::onKey);
    }

    // ------------------------------------------------------------------ which screen

    /** The survival inventory, when its panel is actually drawn (not covered by the recipe book on a narrow window). */
    private static InventoryScreen survival(Screen screen) {
        Minecraft mc = Minecraft.getInstance();
        if (!(screen instanceof InventoryScreen inventory) || mc.player == null || mc.player.isSpectator()) {
            return null;
        }
        for (GuiEventListener child : inventory.children()) {
            // AbstractRecipeBookScreen draws only its background under a visible book when the window is narrow.
            if (child instanceof RecipeBookComponent<?> book && book.isVisible() && inventory.width < 379) {
                return null;
            }
        }
        return inventory;
    }

    /** The creative screen on its inventory tab. */
    private static CreativeModeInventoryScreen creative(Screen screen) {
        return screen instanceof CreativeModeInventoryScreen creative && creative.isInventoryOpen() ? creative : null;
    }

    // ------------------------------------------------------------------ hit tests (screen coordinates)

    private static boolean inside(AbstractContainerScreen<?> screen, double mx, double my, int x, int y, int w, int h) {
        double rx = mx - screen.getLeftPos();
        double ry = my - screen.getTopPos();
        return rx >= x && rx < x + w && ry >= y && ry < y + h;
    }

    private static boolean onToggle(AbstractContainerScreen<?> screen, double mx, double my) {
        return screen instanceof CreativeModeInventoryScreen
                ? inside(screen, mx, my, CREATIVE_TOGGLE_X, CREATIVE_TOGGLE_Y, TOGGLE_SIZE, TOGGLE_SIZE)
                : inside(screen, mx, my, TOGGLE_X, TOGGLE_Y, TOGGLE_SIZE, TOGGLE_SIZE);
    }

    private static boolean onColumn(AbstractContainerScreen<?> screen, double mx, double my) {
        return inside(screen, mx, my, COLUMN_X0, COLUMN_Y0, COLUMN_X1 - COLUMN_X0, COLUMN_Y1 - COLUMN_Y0);
    }

    /** The charm slot under the mouse (its band of the column), or -1. */
    private static int slotAt(AbstractContainerScreen<?> screen, double mx, double my) {
        if (!onColumn(screen, mx, my)) {
            return -1;
        }
        int band = (int) Math.floor((my - screen.getTopPos() - COLUMN_Y0) / BAND);
        return band >= 0 && band < CharmData.SIZE ? band : -1;
    }

    /** True if a menu slot sits under the painted-over armour column. */
    private static boolean underColumn(Slot slot) {
        return slot.x >= COLUMN_X0 && slot.x < COLUMN_X1 && slot.y >= COLUMN_Y0 && slot.y < COLUMN_Y1;
    }

    // ------------------------------------------------------------------ drawing

    /**
     * Drawn at the screen's foreground stage: after the slots (so the armour column can be painted over), before the
     * carried item and the slot tooltip (so the carried item stays on top and the charm tooltip is the one shown).
     */
    private static void onRender(ScreenEvent.Render.Foreground event) {
        Minecraft mc = Minecraft.getInstance();
        GuiGraphicsExtractor g = event.getGuiGraphics();
        int mx = event.getMouseX();
        int my = event.getMouseY();
        CreativeModeInventoryScreen creative = creative(event.getScreen());
        if (creative != null) {
            int x = creative.getLeftPos() + CREATIVE_TOGGLE_X;
            int y = creative.getTopPos() + CREATIVE_TOGGLE_Y;
            boolean hover = onToggle(creative, mx, my);
            drawToggle(g, x, y, hover, charmIcon(mc.player));
            if (hover) {
                g.setTooltipForNextFrame(mc.font, Component.translatable("gui.bleachmod.charms.open"), mx, my);
            }
            return;
        }
        InventoryScreen screen = survival(event.getScreen());
        if (screen == null) {
            return;
        }
        int left = screen.getLeftPos();
        int top = screen.getTopPos();
        boolean carrying = !screen.getMenu().getCarried().isEmpty();
        if (showCharms) {
            g.fill(left + COLUMN_X0, top + COLUMN_Y0, left + COLUMN_X1, top + COLUMN_Y1, PANEL);
            CharmData data = mc.player.getData(ModAttachments.CHARMS);
            int hovered = slotAt(screen, mx, my);
            for (int i = 0; i < CharmData.SIZE; i++) {
                int x = left + SLOT_X;
                int y = top + SLOT_Y0 + i * BAND;
                frame(g, x - 1, y - 1);
                ItemStack stack = data.get(i);
                if (stack.isEmpty()) {
                    ItemStack hint = hint(i);
                    if (!hint.isEmpty()) {
                        g.fakeItem(hint, x, y);
                        g.fill(x, y, x + 16, y + 16, HINT_VEIL);
                    }
                } else {
                    g.item(stack, x, y);
                }
                if (i == hovered) {
                    g.fill(x, y, x + 16, y + 16, HOVER);
                }
            }
            if (onColumn(screen, mx, my) && !carrying) {
                // Set before the screen's own slot tooltip, which then does not replace it (first one wins).
                if (hovered >= 0 && !data.get(hovered).isEmpty()) {
                    g.setTooltipForNextFrame(mc.font, data.get(hovered), mx, my);
                } else {
                    g.setComponentTooltipForNextFrame(mc.font, emptyTooltip(Math.max(hovered, 0)), mx, my);
                }
            }
        }
        boolean hover = onToggle(screen, mx, my);
        drawToggle(g, left + TOGGLE_X, top + TOGGLE_Y, hover, showCharms ? new ItemStack(Items.IRON_CHESTPLATE) : charmIcon(mc.player));
        if (hover && !carrying) {
            g.setTooltipForNextFrame(mc.font, Component.translatable(showCharms ? "gui.bleachmod.charms.show_armor"
                    : "gui.bleachmod.charms.show_charms"), mx, my);
        }
    }

    /** A vanilla slot frame (18 x 18): dark top-left edge, light bottom-right edge, slot grey inside. */
    private static void frame(GuiGraphicsExtractor g, int x, int y) {
        g.fill(x, y, x + 18, y + 18, SLOT_DARK);
        g.fill(x + 1, y + 1, x + 18, y + 18, SLOT_LIGHT);
        g.fill(x + 1, y + 1, x + 17, y + 17, SLOT_FILL);
    }

    /** A small vanilla button with an item drawn at half size on it. */
    private static void drawToggle(GuiGraphicsExtractor g, int x, int y, boolean hover, ItemStack icon) {
        g.blitSprite(RenderPipelines.GUI_TEXTURED, hover ? BUTTON_HOVER : BUTTON, x, y, TOGGLE_SIZE, TOGGLE_SIZE);
        if (!icon.isEmpty()) {
            g.pose().pushMatrix();
            g.pose().translate(x + 1, y + 1);
            g.pose().scale(0.5f, 0.5f);
            g.fakeItem(icon, 0, 0);
            g.pose().popMatrix();
        }
    }

    private static List<Component> emptyTooltip(int slot) {
        List<Component> lines = new ArrayList<>(2);
        lines.add(Component.translatable("gui.bleachmod.charms.slot", slot + 1));
        lines.add(Component.translatable("gui.bleachmod.charms.slot_hint").withStyle(ChatFormatting.GRAY));
        return lines;
    }

    /** The toggle's charm picture: the first worn charm, else the first charm there is. */
    private static ItemStack charmIcon(LocalPlayer player) {
        if (player != null) {
            List<ItemStack> worn = Charms.equipped(player);
            if (!worn.isEmpty()) {
                return worn.get(0);
            }
        }
        return hint(0);
    }

    /** The empty-slot hint: a charm from {@code #bleachmod:charms}, changing every {@link #HINT_PERIOD_MS}, each slot offset. */
    private static ItemStack hint(int slot) {
        List<Item> charms = new ArrayList<>();
        for (Holder<Item> holder : BuiltInRegistries.ITEM.getTagOrEmpty(ModKeys.CHARMS)) {
            charms.add(holder.value());
        }
        if (charms.isEmpty()) {
            return ItemStack.EMPTY;
        }
        long step = Util.getMillis() / HINT_PERIOD_MS + slot * 7L;
        return new ItemStack(charms.get((int) (step % charms.size())));
    }

    // ------------------------------------------------------------------ input

    private static void onPress(ScreenEvent.MouseButtonPressed.Pre event) {
        Minecraft mc = Minecraft.getInstance();
        double mx = event.getMouseX();
        double my = event.getMouseY();
        CreativeModeInventoryScreen creative = creative(event.getScreen());
        if (creative != null) {
            if (onToggle(creative, mx, my)) {
                take(event);
                if (event.getButton() == LEFT && creative.getMenu().getCarried().isEmpty() && mc.getConnection() != null) {
                    click(mc);
                    ClientPacketDistributor.sendToServer(OpenCharmsPayload.INSTANCE);
                }
            }
            return;
        }
        InventoryScreen screen = survival(event.getScreen());
        if (screen == null) {
            return;
        }
        if (onToggle(screen, mx, my)) {
            take(event);
            if (event.getButton() == LEFT) {
                showCharms = !showCharms;
                click(mc);
            }
            return;
        }
        if (!showCharms) {
            return;
        }
        boolean shift = event.getMouseButtonEvent().hasShiftDown();
        if (onColumn(screen, mx, my)) {
            take(event);
            int slot = slotAt(screen, mx, my);
            if (slot >= 0 && (event.getButton() == LEFT || event.getButton() == RIGHT)) {
                ClientPacketDistributor.sendToServer(new CharmClickPayload(shift ? CharmClickPayload.SHIFT_CLICK : CharmClickPayload.CLICK, slot));
            }
            return;
        }
        // Shift-click on a charm in the inventory goes to a free charm slot while the column is shown.
        Slot hovered = screen.getHoveredSlot();
        if (shift && event.getButton() == LEFT && hovered != null && hovered.container == mc.player.getInventory()
                && screen.getMenu().getCarried().isEmpty() && hasRoomFor(mc.player, hovered.getItem())) {
            take(event);
            ClientPacketDistributor.sendToServer(new CharmClickPayload(CharmClickPayload.EQUIP, hovered.index));
        }
    }

    /** A guess from the synced slots, only to decide whether to take the click; the server checks again. */
    private static boolean hasRoomFor(LocalPlayer player, ItemStack stack) {
        CharmData data = player.getData(ModAttachments.CHARMS);
        for (int i = 0; i < CharmData.SIZE; i++) {
            if (data.get(i).isEmpty() && Charms.canPlace(data::get, i, stack)) {
                return true;
            }
        }
        return false;
    }

    private static void take(ScreenEvent.MouseButtonPressed.Pre event) {
        event.setCanceled(true);
        swallowRelease = true;
    }

    private static void click(Minecraft mc) {
        mc.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1.0F));
    }

    /**
     * Swallows the release of a press taken above, and any release over the charm column (a drag that ends there must
     * not drop the carried stack into a hidden armour slot).
     */
    private static void onRelease(ScreenEvent.MouseButtonReleased.Pre event) {
        boolean ours = event.getScreen() instanceof InventoryScreen || event.getScreen() instanceof CreativeModeInventoryScreen;
        if (swallowRelease && ours) {
            swallowRelease = false;
            event.setCanceled(true);
            return;
        }
        swallowRelease = false;
        InventoryScreen screen = survival(event.getScreen());
        if (screen != null && showCharms && onColumn(screen, event.getMouseX(), event.getMouseY())) {
            event.setCanceled(true);
        }
    }

    /** No drag-spreading of a stack into the hidden armour slots. */
    private static void onDrag(ScreenEvent.MouseDragged.Pre event) {
        InventoryScreen screen = survival(event.getScreen());
        if (screen != null && showCharms && onColumn(screen, event.getMouseX(), event.getMouseY())) {
            event.setCanceled(true);
        }
    }

    /** Hotbar-number, off-hand-swap and drop keys act on the hovered slot: not on a hidden armour slot. */
    private static void onKey(ScreenEvent.KeyPressed.Pre event) {
        InventoryScreen screen = survival(event.getScreen());
        if (screen == null || !showCharms) {
            return;
        }
        Slot hovered = screen.getHoveredSlot();
        if (hovered == null || !underColumn(hovered)) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        KeyEvent key = event.getKeyEvent();
        boolean slotKey = mc.options.keyDrop.matches(key) || mc.options.keySwapOffhand.matches(key);
        for (KeyMapping hotbar : mc.options.keyHotbarSlots) {
            slotKey |= hotbar.matches(key);
        }
        if (slotKey) {
            event.setCanceled(true);
        }
    }

    private CharmInventory() {
    }
}
