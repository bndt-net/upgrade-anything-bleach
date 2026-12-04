package com.bleachmod.compat.arsenal;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatComponents;
import com.bleachmod.progression.Progression;
import com.upgradearsenal.AwakenPaths;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * One ability path per player in the pack: spiritual pressure (Soul Reaper, Quincy, Fullbringer) is an outside path of
 * Upgrade Arsenal's awakening ({@code com.upgradearsenal.AwakenPaths}, the bleach-addons patch), next to cursed energy,
 * Heaven's Pact and Nen.
 *
 * <ul>
 * <li>On the Awaken screen a player with no path sees a "Reiatsu" choice. Picking it only commits them
 * ({@link #chosen}): an Asauchi is still earned (discipline 10), so nothing is handed out.</li>
 * <li>A player holding cursed energy, a pact or Nen who tries to awaken here is refused ({@link #gate}) with a warning;
 * trying again within {@link #CONFIRM_TICKS} wipes their Upgrade Arsenal path ({@code AwakenPaths.wipeOwn}) and the
 * awakening goes on. Creative players are never asked (Progression skips the gate).</li>
 * <li>Upgrade Arsenal's switch items (Cursed Womb, Hunter's Awakening, Wing) end spiritual pressure through
 * {@link Progression#forsake}.</li>
 * <li>Players who already hold both keep both: nothing is wiped on login.</li>
 * </ul>
 *
 * <p>Loads {@code com.upgradearsenal.AwakenPaths}: call {@link #init()} only after checking that the class exists, and
 * reference this class from nowhere else.
 */
public final class PathBridge {
    /** Outside path id saved by Upgrade Arsenal. */
    public static final String ID = "reiatsu";
    /** The card's name on the Awaken screen: the power's own name (spiritual pressure). */
    static final String TITLE = "Reiatsu";
    /** Card text (Upgrade Arsenal draws it as given; plain sentences). */
    static final List<String> LINES = List.of(
            "Awaken your soul's own power: Soul Reaper, Quincy or Fullbringer.",
            "Nothing is handed to you. Earn an Asauchi, a Quincy Cross or a Fullbring memento.");
    static final int COLOR = 0x5FB8E8;
    static final String ICON = "bleachmod:asauchi";
    /** Card emblem (tools/textures/awaken_emblem.py) and the sound of choosing the card: a blade's ring. */
    static final String EMBLEM = "bleachmod:textures/gui/awaken/reiatsu.png";
    static final String SOUND = "minecraft:item.trident.return";
    static final float SOUND_PITCH = 1.3f;
    /** A second try within this many ticks confirms the switch (Upgrade Arsenal's switch items use the same 10 s). */
    static final int CONFIRM_TICKS = 200;
    /** Lang keys (tools/lang/paths.json). */
    static final String KEY = "message.bleachmod.paths.";

    /** Game time of each player's last refused awakening (armed confirm). Server only. */
    private static final Map<UUID, Long> ARMED = new ConcurrentHashMap<>();
    private static final String ASAUCHI = BleachMod.MODID + ":asauchi";

    private PathBridge() {
    }

    public static void init() {
        AwakenPaths.register(ID, TITLE, LINES, COLOR, ICON,
                p -> Progression.get(p).isAwakened(), PathBridge::chosen, Progression::forsake);
        // The card's emblem and chosen-sound are a newer hook than register: an older patched Upgrade Arsenal has
        // no look(...) and draws the plain card.
        optional("look", new Class<?>[] {String.class, String.class, String.class, float.class}, ID, EMBLEM, SOUND, SOUND_PITCH);
        Progression.awakenGate = PathBridge::gate;
        Progression.onAwakened = p -> AwakenPaths.claim(p, ID);
        NeoForge.EVENT_BUS.addListener(PathBridge::onUse);
        NeoForge.EVENT_BUS.addListener(PathBridge::onLogout);
        BleachMod.LOGGER.info("Upgrade Arsenal awakening: spiritual pressure is one path among its own");
    }

    /** Calls a static AwakenPaths method by name if this Upgrade Arsenal build has it. */
    private static void optional(String method, Class<?>[] types, Object... args) {
        try {
            AwakenPaths.class.getMethod(method, types).invoke(null, args);
        } catch (ReflectiveOperationException | LinkageError e) {
            BleachMod.LOGGER.info("Upgrade Arsenal has no AwakenPaths.{}: the Reiatsu card goes without it", method);
        }
    }

    /** The player picked the Reiatsu card: say how to begin. Nothing else (an Asauchi is earned). */
    static void chosen(ServerPlayer player) {
        player.sendSystemMessage(Component.translatable(KEY + "chosen").withStyle(ChatFormatting.AQUA));
        player.sendSystemMessage(Component.translatable(KEY + "chosen.soul_reaper").withStyle(ChatFormatting.GRAY));
        player.sendSystemMessage(Component.translatable(KEY + "chosen.quincy").withStyle(ChatFormatting.GRAY));
        player.sendSystemMessage(Component.translatable(KEY + "chosen.fullbringer").withStyle(ChatFormatting.GRAY));
    }

    /**
     * Progression.awakenGate: refuses a Human who holds an Upgrade Arsenal path, the first time with a warning; a second
     * try within {@link #CONFIRM_TICKS} wipes that path and lets the awakening through.
     */
    static Component gate(ServerPlayer player) {
        String current = AwakenPaths.current(player);
        if (!current.equals("energy") && !current.equals("pact") && !current.equals("nen")) {
            return null;
        }
        long now = player.level().getGameTime();
        Long armed = ARMED.get(player.getUUID());
        if (armed != null && now >= armed && now - armed < CONFIRM_TICKS) {
            ARMED.remove(player.getUUID());
            AwakenPaths.wipeOwn(player);
            player.sendSystemMessage(Component.translatable(KEY + "switched", name(current)).withStyle(ChatFormatting.GOLD));
            return null;
        }
        ARMED.put(player.getUUID(), now);
        return Component.translatable(KEY + "refused", name(current)).withStyle(ChatFormatting.RED)
                .append(Component.literal(" "))
                .append(Component.translatable(KEY + "confirm", CONFIRM_TICKS / 20).withStyle(ChatFormatting.GOLD));
    }

    private static Component name(String path) {
        return Component.translatable(KEY + "name." + path);
    }

    /**
     * An Asauchi binds itself to the player before it awakens them, so after a refusal it is already theirs and its
     * next use would not try again. Within {@link #CONFIRM_TICKS} of a refusal, using an Asauchi bound to this
     * un-awakened player tries the awakening again (the confirm). Nothing happens otherwise.
     */
    private static void onUse(PlayerInteractEvent.RightClickItem event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        Long armed = ARMED.get(player.getUUID());
        long now = player.level().getGameTime();
        if (armed == null || now < armed || now - armed >= CONFIRM_TICKS) {
            return;
        }
        ItemStack stack = event.getItemStack();
        if (!ASAUCHI.equals(BuiltInRegistries.ITEM.getKey(stack.getItem()).toString())
                || !player.getUUID().equals(stack.get(CombatComponents.OWNER.get()))
                || Progression.get(player).isAwakened()) {
            return;
        }
        Progression.becomeSoulReaper(player);
    }

    private static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        ARMED.remove(event.getEntity().getUUID());
    }
}
