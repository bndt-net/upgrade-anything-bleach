package com.bleachmod.charm;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModAttachments;
import com.bleachmod.core.ModKeys;
import com.mojang.authlib.GameProfile;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.channel.embedded.EmbeddedChannel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.TestData;
import net.minecraft.gametest.framework.TestEnvironmentDefinition;
import net.minecraft.network.Connection;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Game tests of the inventory charm column's server side ({@link Charms#clickSlot}, {@link Charms#equipFromInventory}),
 * run by {@code gradlew runGameTestServer}: test type {@code bleachmod:charm}, {@code "check": "<name>"} in
 * {@code data/bleachmod/test_instance/charm/<name>.json}. Each check makes its own detached server player, as
 * {@code progression.AwakenTest} does.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class CharmTest extends GameTestInstance {
    public static final MapCodec<CharmTest> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.STRING.fieldOf("check").forGetter(t -> t.check),
            TestData.CODEC.forGetter(CharmTest::data)).apply(i, CharmTest::new));

    private static final Map<String, Consumer<GameTestHelper>> CHECKS = Map.of(
            "inventory_click", CharmTest::inventoryClick,
            "inventory_refusals", CharmTest::inventoryRefusals,
            "shared_link", CharmTest::sharedLink);

    private final String check;

    private CharmTest(String check, TestData<Holder<TestEnvironmentDefinition<?>>> info) {
        super(info);
        this.check = check;
    }

    private TestData<Holder<TestEnvironmentDefinition<?>>> data() {
        return info();
    }

    @Override
    public MapCodec<CharmTest> codec() {
        return CODEC;
    }

    @Override
    protected MutableComponent typeDescription() {
        return Component.translatable("test_instance.type.bleachmod.charm");
    }

    @Override
    public Component describe() {
        return describeType().append(descriptionRow("test_instance.description.bleachmod.charm", check)).append(describeInfo());
    }

    @Override
    public void run(GameTestHelper helper) {
        Consumer<GameTestHelper> body = CHECKS.get(check);
        if (body == null) {
            throw helper.assertionException(Component.literal("Unknown charm check: " + check));
        }
        if (Charms.shared() && !check.equals("shared_link")) {
            // Upgrade Arsenal owns the slots: its own self-test covers the inventory panel; ours stands down.
            helper.succeed();
            return;
        }
        body.accept(helper);
        helper.succeed();
    }

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_INSTANCE_TYPE, BleachMod.id("charm"), () -> CODEC);
    }

    // ---------------------------------------------------------------- the checks

    /** Place, refuse a duplicate, swap, pick up, shift back to the inventory, and shift-equip from the inventory. */
    private static void inventoryClick(GameTestHelper helper) {
        List<Item> charms = charms(helper);
        Item a = charms.get(0);
        Item b = charms.get(1);
        ServerPlayer player = player(helper, GameType.SURVIVAL);

        carry(player, a);
        helper.assertTrue(Charms.clickSlot(player, 0, false), "a carried charm is placed in an empty slot");
        helper.assertTrue(slot(player, 0).is(a), "slot 0 holds the placed charm");
        helper.assertTrue(player.inventoryMenu.getCarried().isEmpty(), "nothing carried after placing");
        helper.assertTrue(Charms.has(player, a), "Charms.has sees the placed charm");

        carry(player, a);
        helper.assertFalse(Charms.clickSlot(player, 1, false), "a second charm of the same kind is refused");
        helper.assertTrue(slot(player, 1).isEmpty(), "slot 1 is still empty after the refused duplicate");
        helper.assertTrue(player.inventoryMenu.getCarried().is(a), "the refused duplicate is still carried");

        carry(player, b);
        helper.assertTrue(Charms.clickSlot(player, 0, false), "a different charm swaps with the one in the slot");
        helper.assertTrue(slot(player, 0).is(b), "slot 0 holds the swapped-in charm");
        helper.assertTrue(player.inventoryMenu.getCarried().is(a), "the swapped-out charm is carried");

        helper.assertTrue(Charms.clickSlot(player, 1, false), "the carried charm goes into slot 1");
        helper.assertTrue(Charms.clickSlot(player, 0, false), "an empty hand picks up a charm");
        helper.assertTrue(player.inventoryMenu.getCarried().is(b), "the picked-up charm is carried");
        helper.assertTrue(slot(player, 0).isEmpty(), "slot 0 is empty after the pick-up");
        player.inventoryMenu.setCarried(ItemStack.EMPTY);

        helper.assertTrue(Charms.clickSlot(player, 1, true), "shift-click sends a charm to the inventory");
        helper.assertTrue(slot(player, 1).isEmpty(), "slot 1 is empty after shift-click");
        helper.assertTrue(player.getInventory().contains(new ItemStack(a)), "the charm is in the inventory");
        helper.assertFalse(Charms.clickSlot(player, 1, true), "shift-click on an empty slot does nothing");

        int menuSlot = menuSlotOf(helper, player, a);
        helper.assertTrue(Charms.equipFromInventory(player, menuSlot), "shift-click on a charm in the inventory equips it");
        helper.assertTrue(Charms.has(player, a), "the charm is equipped");
        helper.assertFalse(player.getInventory().contains(new ItemStack(a)), "the charm left the inventory");
    }

    /** Bad indices, non-charms, dead and spectating players, and another open container are all refused. */
    private static void inventoryRefusals(GameTestHelper helper) {
        Item a = charms(helper).get(0);
        ServerPlayer player = player(helper, GameType.SURVIVAL);

        carry(player, a);
        helper.assertFalse(Charms.clickSlot(player, -1, false), "slot -1 is refused");
        helper.assertFalse(Charms.clickSlot(player, CharmData.SIZE, false), "slot " + CharmData.SIZE + " is refused");
        helper.assertFalse(Charms.equipFromInventory(player, -1), "menu slot -1 is refused");
        helper.assertFalse(Charms.equipFromInventory(player, 9999), "menu slot 9999 is refused");

        carry(player, Items.DIRT);
        helper.assertFalse(Charms.clickSlot(player, 0, false), "a non-charm is refused");
        helper.assertTrue(player.getData(ModAttachments.CHARMS).isEmpty(), "no charm slot changed");

        player.inventoryMenu.setCarried(ItemStack.EMPTY);
        player.getInventory().add(new ItemStack(Items.DIRT));
        Slot result = player.inventoryMenu.getSlot(0); // crafting result: not the player's inventory
        helper.assertFalse(Charms.equipFromInventory(player, result.index), "the crafting result slot is refused");

        // Another container open: the carried stack is not the inventory's.
        carry(player, a);
        player.containerMenu = new CharmMenu(1, player.getInventory(), new SimpleContainer(CharmData.SIZE));
        helper.assertFalse(Charms.clickSlot(player, 0, false), "refused while another container is open");
        player.containerMenu = player.inventoryMenu;

        ServerPlayer spectator = player(helper, GameType.SPECTATOR);
        carry(spectator, a);
        helper.assertFalse(Charms.clickSlot(spectator, 0, false), "a spectator is refused");

        ServerPlayer dead = player(helper, GameType.SURVIVAL);
        carry(dead, a);
        dead.setHealth(0f);
        helper.assertFalse(Charms.clickSlot(dead, 0, false), "a dead player is refused");
        helper.assertTrue(dead.getData(ModAttachments.CHARMS).isEmpty(), "a dead player's slots did not change");
    }

    /**
     * The link to Upgrade Arsenal's shared slots: it is made exactly when that API is there. Without it, the hooks read
     * bleachmod's own slots and the migration does nothing. With it, an old bleachmod slot moves to the shared slots
     * once, the old slot is emptied, and nothing is doubled.
     */
    private static void sharedLink(GameTestHelper helper) {
        boolean api;
        try {
            Class.forName("com.upgradearsenal.Charms", false, CharmTest.class.getClassLoader()).getMethod("deathRule",
                    java.util.function.BiFunction.class);
            api = true;
        } catch (ReflectiveOperationException | LinkageError e) {
            api = false;
        }
        helper.assertTrue(com.bleachmod.compat.arsenal.CharmBridge.linked() == api,
                "the shared-slot link is made exactly when Upgrade Arsenal's charm API is present (" + api + ")");
        List<Item> charms = charms(helper);
        Item a = charms.get(0);
        ServerPlayer player = player(helper, GameType.SURVIVAL);
        player.setData(ModAttachments.CHARMS, CharmData.of(List.of(new ItemStack(a))));
        if (!api) {
            helper.assertTrue(com.bleachmod.compat.arsenal.CharmBridge.migrate(player) == 0, "no migration without Upgrade Arsenal");
            helper.assertTrue(Charms.has(player, a) && slot(player, 0).is(a), "the hooks read bleachmod's own slots");
            return;
        }
        Charms.clear(player);
        player.setData(ModAttachments.CHARMS, CharmData.of(List.of(new ItemStack(a))));
        helper.assertTrue(com.bleachmod.compat.arsenal.CharmBridge.migrate(player) == 1, "the old charm is moved");
        helper.assertTrue(player.getData(ModAttachments.CHARMS).isEmpty(), "the old slots are empty");
        helper.assertTrue(Charms.has(player, a), "the charm is in Upgrade Arsenal's slots");
        helper.assertFalse(player.getInventory().contains(new ItemStack(a)), "and not doubled in the inventory");
        helper.assertTrue(com.bleachmod.compat.arsenal.CharmBridge.migrate(player) == 0, "a second login moves nothing");
        // the same charm again cannot be worn twice: it goes to the inventory
        player.setData(ModAttachments.CHARMS, CharmData.of(List.of(new ItemStack(a))));
        com.bleachmod.compat.arsenal.CharmBridge.migrate(player);
        helper.assertTrue(player.getInventory().contains(new ItemStack(a)), "a charm that does not fit goes to the inventory");
    }

    // ---------------------------------------------------------------- helpers

    private static List<Item> charms(GameTestHelper helper) {
        List<Item> out = new ArrayList<>();
        for (Holder<Item> holder : BuiltInRegistries.ITEM.getTagOrEmpty(ModKeys.CHARMS)) {
            out.add(holder.value());
        }
        if (out.size() < 2) {
            throw helper.assertionException(Component.literal("#bleachmod:charms needs two items for this test"));
        }
        return out;
    }

    private static void carry(ServerPlayer player, Item item) {
        player.inventoryMenu.setCarried(new ItemStack(item));
    }

    private static ItemStack slot(ServerPlayer player, int i) {
        return player.getData(ModAttachments.CHARMS).get(i);
    }

    private static int menuSlotOf(GameTestHelper helper, ServerPlayer player, Item item) {
        for (Slot slot : player.inventoryMenu.slots) {
            if (slot.container == player.getInventory() && slot.getItem().is(item)) {
                return slot.index;
            }
        }
        throw helper.assertionException(Component.literal("The charm is not in the inventory menu"));
    }

    /** A detached server player in the given game mode, as in {@code progression.AwakenTest}. */
    private static ServerPlayer player(GameTestHelper helper, GameType mode) {
        ServerLevel level = helper.getLevel();
        MinecraftServer server = level.getServer();
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "bleach-test"), false);
        ServerPlayer player = new ServerPlayer(server, level, cookie.gameProfile(), cookie.clientInformation()) {
            @Override
            public GameType gameMode() {
                return mode;
            }
        };
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        new ServerGamePacketListenerImpl(server, connection, player, cookie);
        player.setPos(Vec3.atBottomCenterOf(helper.absolutePos(BlockPos.ZERO)));
        return player;
    }
}
