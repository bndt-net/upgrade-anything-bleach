package com.bleachmod.quest;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.ToIntFunction;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.entity.Kan;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Prediction;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.handling.IPayloadContext;

/** Quest lane entry point. Other lanes only ever call {@link #trigger}. Everything here runs on the server. */
public final class Quests {
    /** How often (ticks) stage, level and dimension are compared against the open quests. */
    private static final int STATE_CHECK_INTERVAL = 20;

    public static void init(IEventBus modBus) {
        QuestRegistry.register(modBus);
        modBus.addListener(QuestNet::register);
        // LOWEST: the pack bridge of this lane starts after compat.PackCompat has queued the others (see PackQuests).
        modBus.addListener(EventPriority.LOWEST, PackQuests::onCommonSetup);
        NeoForge.EVENT_BUS.addListener(Quests::onLogin);
        NeoForge.EVENT_BUS.addListener(Quests::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(Quests::onChangeDimension);
        NeoForge.EVENT_BUS.addListener(Quests::onServerStarted);
    }

    private static void onServerStarted(ServerStartedEvent event) {
        QuestChecks.validate(event.getServer());
    }

    /**
     * Reports that something quest-relevant happened. Safe to call for any player at any time.
     *
     * @param target what it happened to (a Hollow id, a dimension name, an ability name), or "" if the event has none
     * @param amount how much progress this is worth, normally 1
     */
    public static void trigger(ServerPlayer player, QuestEvent type, String target, int amount) {
        if (player == null || type == null) {
            return;
        }
        String t = normalize(target);
        update(player, type, (o, current) -> advance(o, current, t, amount));
    }

    /**
     * Told after a player's quest progress changed (objectives advanced, quests completed). Server thread. For optional
     * integrations (compat/) that show this progress elsewhere; they only read {@link QuestData}, never change it.
     */
    @FunctionalInterface
    public interface ProgressListener {
        void progressChanged(ServerPlayer player);
    }

    private static final List<ProgressListener> LISTENERS = new java.util.concurrent.CopyOnWriteArrayList<>();

    /** Adds a {@link ProgressListener}. Call once, at setup. */
    public static void addListener(ProgressListener listener) {
        LISTENERS.add(listener);
    }

    /** New progress of one objective, given its current progress. */
    @FunctionalInterface
    interface Step {
        int next(QuestBook.Objective objective, int current);
    }

    /**
     * Sets open objectives of this type to what was just measured, if that is more than before (progress never falls).
     * For the states the quest lane checks itself (QuestChecks).
     */
    static void observe(ServerPlayer player, QuestEvent type, ToIntFunction<QuestBook.Objective> measure) {
        update(player, type, (o, current) -> {
            if (current >= o.count()) {
                return current;
            }
            int now = measure.applyAsInt(o);
            return now > current ? Math.min(o.count(), now) : current;
        });
    }

    private static void update(ServerPlayer player, QuestEvent type, Step step) {
        QuestData data = QuestData.get(player);
        // Decide the open quests first, so one event never also counts for a quest it unlocks. A quest of another path
        // never counts (QuestBook.counts): its events are not this player's to make.
        int path = Progression.path(player);
        List<QuestBook.Quest> open = new ArrayList<>();
        for (QuestBook.Quest q : QuestBook.all()) {
            if (QuestBook.counts(q, path) && data.isActive(q)) {
                open.add(q);
            }
        }
        boolean changed = false;
        List<QuestBook.Quest> finished = new ArrayList<>();
        for (QuestBook.Quest q : open) {
            boolean touched = false;
            List<QuestBook.Objective> objectives = q.objectives();
            for (int i = 0; i < objectives.size(); i++) {
                QuestBook.Objective o = objectives.get(i);
                if (o.type() != type) {
                    continue;
                }
                int current = data.progress(q.id(), i);
                int next = step.next(o, current);
                if (next != current) {
                    data.setProgress(q.id(), i, next);
                    touched = true;
                }
            }
            if (touched) {
                changed = true;
                if (isDone(data, q)) {
                    data.completed.add(q.id());
                    finished.add(q);
                }
            }
        }
        if (changed) {
            sync(player);
            for (ProgressListener l : LISTENERS) {
                l.progressChanged(player);
            }
        }
        if (PackQuests.active()) {
            return; // the pack's quest screen shows its own "quest complete"
        }
        if (!player.connection.hasChannel(QuestNet.Completed.TYPE)) {
            return; // no client that knows the toast packet (a game-test player, or a client without the mod)
        }
        for (QuestBook.Quest q : finished) {
            PacketDistributor.sendToPlayer(player, new QuestNet.Completed(q.id()));
        }
    }

    /** New progress of one objective after an event of its type. */
    private static int advance(QuestBook.Objective o, int current, String target, int amount) {
        switch (o.type()) {
            case STAGE -> {
                // Stage reached: any stage at or above the target counts.
                int need = parse(o.target());
                return parse(target) >= need ? o.count() : current;
            }
            case LEVEL, LATENT -> {
                return Math.max(current, Math.min(o.count(), amount));
            }
            default -> {
                if (!QuestChecks.matches(o.target(), target)) {
                    return current;
                }
                return (int) Math.min(o.count(), (long) current + Math.max(0, amount));
            }
        }
    }

    private static boolean isDone(QuestData data, QuestBook.Quest q) {
        for (int i = 0; i < q.objectives().size(); i++) {
            if (data.progress(q.id(), i) < q.objectives().get(i).count()) {
                return false;
            }
        }
        return true;
    }

    /** Lower case, without a namespace: "bleachmod:Gillian" becomes "gillian". */
    private static String normalize(String target) {
        if (target == null) {
            return "";
        }
        String s = target.trim().toLowerCase(Locale.ROOT);
        int colon = s.indexOf(':');
        return colon >= 0 ? s.substring(colon + 1) : s;
    }

    private static int parse(String s) {
        try {
            return Integer.parseInt(s.trim());
        } catch (NumberFormatException e) {
            return Integer.MIN_VALUE;
        }
    }

    /** Sends the player's quest state to that player only. */
    static void sync(ServerPlayer player) {
        player.syncData(QuestRegistry.DATA);
    }

    // ------------------------------------------------------------------ events the quest lane watches itself

    private static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        QuestData data = QuestData.get(player);
        if (!data.bookGiven) {
            data.bookGiven = true;
            if (data.pinned.isEmpty()) {
                data.pinned = QuestBook.all().getFirst().id();
            }
            give(player, new ItemStack(QuestRegistry.SOUL_HANDBOOK.get()));
            sync(player);
        }
        checkState(player);
    }

    private static void onPlayerTick(PlayerTickEvent.Post event) {
        if (event.getEntity() instanceof ServerPlayer player && player.tickCount % STATE_CHECK_INTERVAL == 0) {
            checkState(player);
        }
    }

    private static void onChangeDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            String name = dimensionName(event.getTo());
            if (name != null) {
                trigger(player, QuestEvent.ENTER_DIMENSION, name, 1);
            }
        }
    }

    /** STAGE, LEVEL and "already in that dimension" are states, so they are compared rather than counted. */
    private static void checkState(ServerPlayer player) {
        SoulData soul = Progression.get(player);
        if (!soul.isUndecided()) { // awakened with no discipline yet: stage 1 means a discipline was taken
            trigger(player, QuestEvent.STAGE, Integer.toString(soul.stage()), 1);
        }
        if (soul.isSoulReaper()) {
            trigger(player, QuestEvent.LEVEL, "", soul.level());
        }
        trigger(player, QuestEvent.LATENT, "", soul.hasDiscipline() ? SpiritPressure.MAX_LATENT : SpiritPressure.latent(player));
        trigger(player, QuestEvent.PATH, Integer.toString(Progression.path(player)), 1);
        QuestChecks.run(player);
        String name = dimensionName(player.level().dimension());
        if (name != null) {
            trigger(player, QuestEvent.ENTER_DIMENSION, name, 1);
        }
    }

    private static String dimensionName(ResourceKey<Level> key) {
        if (ModKeys.SOUL_SOCIETY.equals(key)) {
            return "soul_society";
        }
        if (ModKeys.HUECO_MUNDO.equals(key)) {
            return "hueco_mundo";
        }
        return null;
    }

    // ------------------------------------------------------------------ client requests

    static void onClaim(QuestNet.Claim payload, IPayloadContext context) {
        if (!(context.player() instanceof ServerPlayer player)) {
            return;
        }
        claim(player, QuestBook.get(payload.quest()));
    }

    /**
     * The handbook's own Claim: pays a complete quest's whole reward, once. Refused while the pack's quest screen pays
     * the rewards ({@link PackQuests}).
     *
     * @return whether the reward was paid
     */
    static boolean claim(ServerPlayer player, QuestBook.Quest quest) {
        if (PackQuests.active()) {
            return false;
        }
        QuestData data = QuestData.get(player);
        if (quest == null || !data.isCompleted(quest.id()) || data.isClaimed(quest.id())) {
            return false;
        }
        data.claimed.add(quest.id()); // first, so nothing that happens while paying can pay it again
        payItems(player, quest);
        payBonus(player, quest);
        QuestRewards.payInsight(player, quest);
        if (quest.id().equals(data.pinned)) {
            data.pinned = nextOpen(data, Progression.path(player));
        }
        player.sendSystemMessage(Component.translatable("quest.bleachmod.claimed", Component.translatable(quest.key("title"))));
        player.level().playSound(null, player.blockPosition(), SoundEvents.PLAYER_LEVELUP, player.getSoundSource(), 0.6f, 1.4f);
        sync(player);
        return true;
    }

    /** The quest's item rewards for this player's path ({@link QuestRewards#items}). The caller has recorded the claim. */
    static void payItems(ServerPlayer player, QuestBook.Quest quest) {
        giveAll(player, quest, QuestRewards.items(quest, QuestRewards.pathOf(player)));
    }

    /** Gives these rewards of a quest. */
    static void giveAll(ServerPlayer player, QuestBook.Quest quest, List<QuestBook.Reward> rewards) {
        for (QuestBook.Reward reward : rewards) {
            Identifier id = Identifier.tryParse(reward.item());
            if (id == null || !BuiltInRegistries.ITEM.containsKey(id)) {
                BleachMod.LOGGER.warn("Quest {}: reward item {} is not registered, skipped", quest.id(), reward.item());
                continue;
            }
            Item item = BuiltInRegistries.ITEM.getValue(id);
            int left = reward.count();
            while (left > 0) {
                ItemStack stack = new ItemStack(item, Math.min(left, item.getDefaultMaxStackSize()));
                if (stack.isEmpty()) {
                    break; // an item that makes no stack (air) would never count down
                }
                left -= stack.getCount();
                give(player, stack);
            }
        }
    }

    /**
     * The quest's spirit XP (renown on another mod's path, {@link QuestRewards#payGrowth}) and Kan: what only this mod can
     * pay. The caller has recorded the claim.
     */
    static void payBonus(ServerPlayer player, QuestBook.Quest quest) {
        QuestRewards.payGrowth(player, quest, QuestRewards.pathOf(player));
        if (quest.kan() > 0) {
            Kan.give(player, quest.kan());
        }
    }

    static void onPin(QuestNet.Pin payload, IPayloadContext context) {
        if (!(context.player() instanceof ServerPlayer player)) {
            return;
        }
        String id = payload.quest();
        if (!id.isEmpty() && QuestBook.get(id) == null) {
            return;
        }
        QuestData data = QuestData.get(player);
        if (!data.pinned.equals(id)) {
            data.pinned = id;
            sync(player);
        }
    }

    /** The first quest in book order the player sees that is open or waiting to be claimed, or "" if none. */
    private static String nextOpen(QuestData data, int path) {
        for (QuestBook.Quest q : QuestBook.all()) {
            if (!QuestBook.shows(q, path)) {
                continue;
            }
            QuestState s = data.state(q);
            if (s == QuestState.ACTIVE || s == QuestState.COMPLETE) {
                return q.id();
            }
        }
        return "";
    }

    /** Into the inventory, or at the player's feet if it is full. */
    private static void give(ServerPlayer player, ItemStack stack) {
        if (!player.getInventory().add(stack) && !stack.isEmpty()) {
            player.drop(stack, false, Prediction.SERVER_ONLY);
        }
    }

    private Quests() {
    }
}
