package com.bleachmod.compat.arsenal;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

import com.bleachmod.BleachMod;
import com.bleachmod.combat.CombatComponents;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.upgradearsenal.AwakenPaths;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * One ability path per player in the pack: spiritual pressure (Soul Reaper, Quincy, Fullbringer, Hollow) is an outside path of
 * Upgrade Arsenal's awakening ({@code com.upgradearsenal.AwakenPaths}, the bleach-addons patch), next to cursed energy,
 * Heaven's Pact and Nen.
 *
 * <ul>
 * <li>On the Awaken screen a player with no path sees a "Reiatsu" choice. Picking it wakes their Reiatsu and rolls
 * their role by weight ({@link #chosen}, {@link RoleRoll}): Soul Reaper, Fullbringer, Quincy or Hollow, with the role's starter
 * and a Fate Die handed over and Upgrade Arsenal's reveal played, the way it rolls a technique. This knowingly departs
 * from discipline 10 for the pack only. The Fate Die rerolls the role. A player who picked the card before it did this
 * (un-awakened, or awake with no discipline) is rolled the next time they log in ({@link #onLogin}).</li>
 * <li>The other way round still works: a player with no path who earns an Asauchi, a Cross or a memento first awakens on
 * that discipline and the path is recorded in Upgrade Arsenal ({@code AwakenPaths.claim}).</li>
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
            "Your Reiatsu wakes at once: a pool of spirit energy, spirit levels and a skill tree.",
            "Fate rolls your role: Soul Reaper, Fullbringer, Quincy or Hollow, with its first tool in hand.",
            "A Fate Die can reroll the role once.");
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

    /** Each player's last refused awakening (armed confirm): game time and the SoulData.PATH_ tried. Server only. */
    private static final Map<UUID, Armed> ARMED = new ConcurrentHashMap<>();

    private record Armed(long at, int path) {
        boolean within(long now) {
            return now >= at && now - at < CONFIRM_TICKS;
        }
    }
    private static final String ASAUCHI = BleachMod.MODID + ":asauchi";

    private PathBridge() {
    }

    /** AwakenPaths.release, or null on an Upgrade Arsenal without it. */
    private static Method release;
    /**
     * Players whose Reiatsu is being ended or replaced by Upgrade Arsenal's own wipe or by a Fate Die reroll: the
     * awakened-state hook stays quiet for them (no release, no claim), which also stops end -> wipe -> forsake -> release
     * from looping. Server thread only.
     */
    private static final Set<UUID> QUIET = new HashSet<>();

    public static void init() {
        AwakenPaths.register(ID, TITLE, LINES, COLOR, ICON,
                p -> Progression.get(p).isAwakened(), PathBridge::chosen, PathBridge::wiped);
        ArsenalBridge.pathRegistered = true; // from here on a failure never falls back to the stock gate
        List<String> linked = new ArrayList<>();
        List<String> missing = new ArrayList<>();
        // The card's emblem and chosen-sound are a newer hook than register: an older patched Upgrade Arsenal has
        // no look(...) and draws the plain card.
        optional("look", new Class<?>[] {String.class, String.class, String.class, float.class}, linked, missing,
                ID, EMBLEM, SOUND, SOUND_PITCH);
        // The role is rolled (RoleRoll); the Fate Die rerolls it through AwakenPaths.reroll, the reveal is
        // AwakenPaths.reveal. Both are newer than register: an older jar rolls the role without spin or reroll.
        (RoleRoll.init() ? linked : missing).add("reveal+spinning");
        RoleRoll.rerollable = optional("reroll", new Class<?>[] {String.class, java.util.function.Predicate.class},
                linked, missing, ID, (java.util.function.Predicate<ServerPlayer>) RoleRoll::reroll);
        try {
            release = AwakenPaths.class.getMethod("release", ServerPlayer.class, String.class);
            linked.add("release");
        } catch (ReflectiveOperationException | LinkageError e) {
            release = null;
            missing.add("release");
        }
        Progression.awakenGate = PathBridge::gate;
        Progression.onAwakened = PathBridge::awakeChanged;
        NeoForge.EVENT_BUS.addListener(PathBridge::onUse);
        NeoForge.EVENT_BUS.addListener(PathBridge::onLogin);
        NeoForge.EVENT_BUS.addListener(PathBridge::onLogout);
        NeoForge.EVENT_BUS.addListener(PathBridge::onTick);
        BleachMod.LOGGER.info("Upgrade Arsenal awakening: spiritual pressure is one path among its own; optional hooks linked {}, missing {}",
                linked, missing);
    }

    /** Calls a static AwakenPaths method by name if this Upgrade Arsenal build has it. True when it was called. */
    private static boolean optional(String method, Class<?>[] types, List<String> linked, List<String> missing, Object... args) {
        try {
            AwakenPaths.class.getMethod(method, types).invoke(null, args);
            linked.add(method);
            return true;
        } catch (ReflectiveOperationException | LinkageError e) {
            missing.add(method);
            return false;
        }
    }

    /**
     * Upgrade Arsenal's wipe of the Reiatsu path ({@code /arsenal reset}, its switch items): the current role's items go
     * as a Fate Die takes them ({@link RoleRoll#clearCurrent}), then {@link Progression#forsake}. Quiet: Upgrade Arsenal
     * is ending the path itself.
     */
    private static void wiped(ServerPlayer player) {
        quietly(player, () -> {
            RoleRoll.clearCurrent(player);
            Progression.forsake(player);
        });
    }

    /** Runs {@code change} with the awakened-state hook quiet for this player. */
    static void quietly(ServerPlayer player, Runnable change) {
        boolean added = QUIET.add(player.getUUID());
        try {
            change.run();
        } finally {
            if (added) {
                QUIET.remove(player.getUUID());
            }
        }
    }

    /**
     * Progression.onAwakened: every route that wakes or ends a player's Reiatsu. Woken: recorded as their path in
     * Upgrade Arsenal (AwakenPaths.claim syncs the client), unless they hold one of Upgrade Arsenal's own paths (a
     * Creative player or an operator's command: they are left unrecorded rather than holding two). Ended by anything
     * but Upgrade Arsenal's own wipe or a reroll ({@code /bleach reset}, {@code /bleach path none}, {@code /bleach stage 0}):
     * the stored id is released (AwakenPaths.release: no wipe, client synced), so Upgrade Arsenal stops counting the path.
     */
    private static void awakeChanged(ServerPlayer player, boolean awake) {
        if (QUIET.contains(player.getUUID())) {
            return;
        }
        try {
            if (awake) {
                if (!ownPath(AwakenPaths.current(player))) {
                    AwakenPaths.claim(player, ID);
                }
            } else if (release != null) {
                release.invoke(null, player, ID);
            }
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            BleachMod.LOGGER.error("Upgrade Arsenal awakening: could not {} the Reiatsu path", awake ? "record" : "release", e);
        }
    }

    /** One of Upgrade Arsenal's own paths (cursed energy, a pact, Nen). */
    static boolean ownPath(String path) {
        return path.equals("energy") || path.equals("pact") || path.equals("nen");
    }

    private static void onTick(PlayerTickEvent.Post event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            RoleRoll.tick(player);
        }
    }

    /**
     * The player picked the Reiatsu card: their Reiatsu wakes now and fate rolls their role ({@link RoleRoll#first}:
     * Soul Reaper, Fullbringer, Quincy or Hollow by weight, saved, its starter and a Fate Die handed over, then Upgrade
     * Arsenal's reveal). Pack only: the standalone mod still earns a discipline by binding (discipline 10 holds there).
     * Upgrade Arsenal has already stored the path and checked that the player held no other.
     */
    static void chosen(ServerPlayer player) {
        RoleRoll.first(player);
    }

    /**
     * A player who holds the Reiatsu path with no role yet: one who picked the card before it woke anything (still
     * un-awakened here), or before it rolled a role (awake with no discipline). Their role is rolled now, as the card
     * does today. A player with one of Upgrade Arsenal's own paths is left alone ({@code current} reports that path).
     */
    private static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !ID.equals(AwakenPaths.current(player))) {
            return;
        }
        var data = Progression.get(player);
        if (!data.isAwakened() || data.isUndecided()) {
            RoleRoll.first(player);
        }
    }

    /**
     * Progression.awakenGate: refuses a Human who holds an Upgrade Arsenal path, the first time with a warning; a second
     * try within {@link #CONFIRM_TICKS} wipes that path and lets the awakening through.
     */
    static Component gate(ServerPlayer player, int tried) {
        String current = AwakenPaths.current(player);
        if (!ownPath(current)) {
            return null;
        }
        long now = player.level().getGameTime();
        Armed armed = ARMED.get(player.getUUID());
        // Only a second try on the same discipline confirms (a refused Cross does not arm a bound Asauchi).
        if (armed != null && armed.path() == tried && armed.within(now)) {
            ARMED.remove(player.getUUID());
            AwakenPaths.wipeOwn(player);
            player.sendSystemMessage(Component.translatable(KEY + "switched", name(current)).withStyle(ChatFormatting.GOLD));
            return null;
        }
        ARMED.put(player.getUUID(), new Armed(now, tried));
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
        Armed armed = ARMED.get(player.getUUID());
        if (armed == null || armed.path() != SoulData.PATH_SOUL_REAPER || !armed.within(player.level().getGameTime())) {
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
        RoleRoll.forget(event.getEntity().getUUID()); // a roll still waiting for a spin is done at the next login
    }
}
