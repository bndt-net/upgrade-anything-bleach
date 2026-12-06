package com.bleachmod.quest;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;

import com.bleachmod.BleachMod;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.ModList;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;

/**
 * The handbook's side of the pack's quest screen. In the Upgrade Anything pack there is one quest GUI, Upgrade Arsenal's:
 * its screen and tracker show the handbook's quest line as one more path, and its Claim button pays the rewards. This
 * class is everything the quest lane does for that, with no Upgrade Arsenal type in it; {@code compat.arsenal.QuestBridge}
 * is the only class that talks to Upgrade Arsenal, and it is loaded only when that mod is there.
 *
 * <p>Who owns what while the pack's screen is {@link #active}:
 * <ul>
 * <li><b>Progress</b> stays here ({@link QuestData}, fed by {@link Quests#trigger}). The pack's goals read it
 * ({@link #progress}); nothing is counted twice.</li>
 * <li><b>Claims</b> are made in the pack's screen. It gives the path-neutral items; {@link #paid} gives what only this
 * mod can (the items of the player's path, spirit XP or renown, Kan: {@link QuestRewards}) and records the claim here too, so a world that later loses Upgrade Arsenal does not offer the reward again.
 * The handbook's own Claim is refused.</li>
 * <li><b>Old saves</b>: {@link #reconcile} tells the pack which quests were claimed in the handbook before (it marks
 * them paid without paying), and hands over, once, rewards that were earned but never claimed where the pack already
 * counts the quest as closed.</li>
 * </ul>
 * Without Upgrade Arsenal, or with one that lacks the hooks, nothing here is active and the handbook works by itself.
 */
public final class PackQuests {
    /** Mod id of Upgrade Arsenal. */
    public static final String MOD = "upgradearsenal";
    /** Shown for a reward handed over by {@link #reconcile}: how many rewards. */
    static final String DELIVERED = "quest.bleachmod.pack.delivered";
    /** Chat line after a claim in the pack's screen: the items given for the player's path. */
    static final String PATH_ITEMS = "quest.bleachmod.pack.path_items";

    private static volatile boolean active;

    private PackQuests() {
    }

    /** The pack's quest screen shows and pays the quest line: no tracker, toast, quest page or Claim of our own. Both sides. */
    public static boolean active() {
        return active;
    }

    /** Called by {@code compat.arsenal.QuestBridge}, on both sides, once its path is registered. */
    public static void activate() {
        active = true;
    }

    /** For the game tests only. */
    static void set(boolean on) {
        active = on;
    }

    /** The quest lane starts its own bridge, after {@code compat.PackCompat} has started the others. */
    static void onCommonSetup(FMLCommonSetupEvent event) {
        if (ModList.get().isLoaded(MOD)) {
            event.enqueueWork(PackQuests::startBridge);
        }
    }

    private static void startBridge() {
        // The only reference to the bridge: the JVM loads it (and Upgrade Arsenal's classes) here, never before.
        try {
            com.bleachmod.compat.arsenal.QuestBridge.init();
        } catch (LinkageError | RuntimeException e) {
            BleachMod.LOGGER.warn("Quest bridge to Upgrade Arsenal disabled (this Upgrade Arsenal version does not fit it): {}", e.toString());
        }
    }

    /** One objective's progress as the pack's screen shows it: full once the quest is complete. */
    public static int progress(Player player, QuestBook.Quest quest, int objective) {
        QuestData data = QuestData.get(player);
        return data.isCompleted(quest.id()) ? quest.objectives().get(objective).count() : data.progress(quest.id(), objective);
    }

    /**
     * The pack's screen has just paid this quest's path-neutral items ({@link QuestRewards#neutral}): records the claim
     * here and pays everything that depends on the player's path, which the pack's screen cannot know: the items that
     * change with the path ({@link QuestRewards#pathItems}), spirit XP or renown, and Kan. Does nothing the second time.
     *
     * @return whether anything was paid
     */
    public static boolean paid(ServerPlayer player, QuestBook.Quest quest) {
        QuestData data = QuestData.get(player);
        if (!data.claimed.add(quest.id())) {
            return false;
        }
        List<QuestBook.Reward> gear = QuestRewards.pathItems(quest, QuestRewards.pathOf(player));
        Quests.giveAll(player, quest, gear);
        Quests.payBonus(player, quest);
        if (!gear.isEmpty()) {
            player.sendSystemMessage(Component.translatable(PATH_ITEMS, names(gear)).withStyle(ChatFormatting.GOLD));
        }
        Quests.sync(player);
        return true;
    }

    /** "2 x Quincy Tunic, 1 x Shunko Wraps": the items a claim in the pack's screen gave for the player's path. */
    private static Component names(List<QuestBook.Reward> rewards) {
        MutableComponent out = Component.empty();
        for (int i = 0; i < rewards.size(); i++) {
            QuestBook.Reward r = rewards.get(i);
            Identifier id = Identifier.tryParse(r.item());
            if (i > 0) {
                out.append(", ");
            }
            out.append(r.count() + " x ");
            out.append(id != null && BuiltInRegistries.ITEM.containsKey(id)
                    ? new ItemStack(BuiltInRegistries.ITEM.getValue(id)).getHoverName() : Component.literal(r.item()));
        }
        return out;
    }

    /**
     * Brings the handbook's claims and the pack's into line. Cheap; the bridge calls it at login and once a second.
     *
     * <ul>
     * <li>Claimed here, not there (a save from before the pack's screen took over, or the pack's quest data was reset):
     * returned, for the pack to mark as paid without paying.</li>
     * <li>Complete and never claimed here, but closed there (the earlier bridge closed every finished quest in the pack's
     * screen by itself, whether its reward was taken or not; an operator's "advance" does the same): the whole reward is
     * handed over now, once.</li>
     * </ul>
     *
     * @param paidInPack whether the pack counts this quest's reward as paid
     * @return the quests the pack has to mark as paid
     */
    public static List<QuestBook.Quest> reconcile(ServerPlayer player, Predicate<QuestBook.Quest> paidInPack) {
        QuestData data = QuestData.get(player);
        List<QuestBook.Quest> settle = new ArrayList<>();
        int delivered = 0;
        for (QuestBook.Quest quest : QuestBook.all()) {
            boolean here = data.isClaimed(quest.id());
            boolean there = paidInPack.test(quest);
            if (here && !there) {
                settle.add(quest);
            } else if (!here && there && data.isCompleted(quest.id())) {
                data.claimed.add(quest.id()); // first, so nothing that happens while paying can pay it again
                Quests.payItems(player, quest);
                Quests.payBonus(player, quest);
                QuestRewards.payInsight(player, quest);
                delivered++;
            }
        }
        if (delivered > 0) {
            player.sendSystemMessage(Component.translatable(DELIVERED, delivered).withStyle(ChatFormatting.GOLD));
            Quests.sync(player);
        }
        return settle;
    }
}
