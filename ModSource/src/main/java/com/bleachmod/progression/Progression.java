package com.bleachmod.progression;

import java.util.function.BiConsumer;
import java.util.function.BiFunction;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatComponents;
import com.bleachmod.combat.CombatItems;
import com.bleachmod.combat.FactionGear;
import com.bleachmod.core.ModAttachments;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.Skills;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.bleachmod.world.Dangai;
import com.bleachmod.world.KakakuCannon;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * All progression rules and numbers in one place: spirit levels, Reiatsu, stage unlocks.
 * Everything here that changes data must run on the server.
 */
public final class Progression {
    public static final int MAX_LEVEL = 50;

    /** Spirit XP for killing a Hollow of tier 1..4 (Hollow, Gillian, Adjuchas, Vasto Lorde). */
    private static final int[] XP_BY_TIER = {25, 100, 250, 1500};
    /**
     * Spirit XP multiplier in the Dangai. Design/Balance.md finding 21 and section 11 rule "no doubling" (the Dangai
     * rewards Jinzen instead), so it stays 1; the hook is wired so the owner can change it in one place.
     */
    public static final float DANGAI_XP_MULTIPLIER = 1f;
    /** Hell Butterfly in a charm slot: spirit XP +10% (Design/Expansion.md section 1). Looked up by id. */
    public static final float HELL_BUTTERFLY_XP_MULTIPLIER = 1.1f;
    private static final Identifier HELL_BUTTERFLY = BleachMod.id("hell_butterfly");
    /** Reiatsu regeneration multiplier while standing in a White Bone Hell healing spring (Design/Dimensions.md). */
    public static final float HEALING_SPRING_REGEN_MULTIPLIER = 3f;

    /** How often (in ticks) Reiatsu regenerates or drains. Kept coarse so syncing stays cheap. */
    private static final int UPDATE_INTERVAL = 10;

    private static final float BASE_REIATSU = 100f;
    private static final float REIATSU_PER_LEVEL = 10f;
    private static final float BANKAI_REIATSU_BONUS = 100f;
    private static final float VISORED_REIATSU_BONUS = 100f;

    private static final float REGEN_PER_SECOND = 1.5f;
    private static final float REGEN_PER_SECOND_PER_LEVEL = 0.15f;
    /** Reiatsu drained per second while a form is held. */
    private static final float SHIKAI_UPKEEP = 0.5f;
    private static final float BANKAI_UPKEEP = 4f;
    private static final float MASK_UPKEEP = 6f;

    /** Max Reiatsu bonus by rank 0..6 (cumulative): Unseated +10, Seated +10, Lieutenant +20. Design/Factions.md, "Ranks". */
    private static final float[] RANK_REIATSU_BONUS = {0f, 0f, 10f, 20f, 40f, 40f, 40f};
    /** Reiatsu regeneration multiplier by rank 0..6: Captain +15%, Captain-Commander +25%. */
    private static final float[] RANK_REGEN_MULTIPLIER = {1f, 1f, 1f, 1f, 1f, 1.15f, 1.25f};
    /** Seated Officer and up pay this share of the Shunpo cost. */
    private static final int SHUNPO_DISCOUNT_RANK = 3;
    private static final float SHUNPO_DISCOUNT_MULTIPLIER = 0.75f;
    /**
     * Highest stage per path: every path goes to stage 4 (the Fullbringer's True Fullbring since 2026-12-05; the Hollow's
     * Resurrección). Index = PATH_ constant: none, Soul Reaper, Quincy, Fullbringer, Hollow.
     */
    private static final int[] MAX_STAGE_BY_PATH = {Stage.VISORED, Stage.VISORED, Stage.VISORED, Stage.VISORED, Stage.VISORED};

    private static final double DAMAGE_PER_LEVEL = 0.1;
    private static final double HEALTH_PER_LEVEL = 0.2;
    private static final Identifier LEVEL_DAMAGE_ID = BleachMod.id("spirit_level_damage");
    private static final Identifier LEVEL_HEALTH_ID = BleachMod.id("spirit_level_health");

    public static SoulData get(Player player) {
        return player.getData(ModAttachments.SOUL);
    }

    /**
     * Stores new data. On the server this also syncs it to clients, and tells {@link #onAwakened} when the player has
     * just awakened or just stopped being awakened, whatever the route (so pack compat never misses one).
     */
    public static void set(Player player, SoulData data) {
        SoulData before = get(player);
        if (!data.equals(before)) {
            player.setData(ModAttachments.SOUL, data);
            if (before.isAwakened() != data.isAwakened() && player instanceof ServerPlayer server) {
                onAwakened.accept(server, data.isAwakened());
            }
        }
    }

    public static int xpToNext(int level) {
        return 20 + 10 * level + 4 * level * level;
    }

    public static int xpForTier(int tier) {
        return XP_BY_TIER[Math.clamp(tier, 1, XP_BY_TIER.length) - 1];
    }

    /** Max Reiatsu for any awakened path (Paths.md: Reiatsu is shared), including the rank bonus. */
    public static float maxReiatsu(SoulData data) {
        if (!data.isAwakened()) {
            return 0f;
        }
        return BASE_REIATSU + REIATSU_PER_LEVEL * data.level()
                + (data.stage() >= Stage.BANKAI ? BANKAI_REIATSU_BONUS : 0f)
                + (data.stage() >= Stage.VISORED ? VISORED_REIATSU_BONUS : 0f)
                + RANK_REIATSU_BONUS[effectiveRank(data)];
    }

    /**
     * The player's Reiatsu maximum with the gear bonuses (Hogyoku, Royal Feast and whatever else the Combat lane's
     * {@link FactionGear} adds): {@code maxReiatsu(data) * reiatsuBonusMultiplier + reiatsuBonusFlat}. 0 if not awakened.
     * Server-side rules use this one; {@link #maxReiatsu(SoulData)} is the bare pool.
     */
    public static float maxReiatsu(Player player) {
        return maxReiatsu(player, get(player));
    }

    /** {@link #maxReiatsu(Player)} for data that is about to be stored for this player. */
    public static float maxReiatsu(Player player, SoulData data) {
        if (!data.isAwakened()) {
            return 0f;
        }
        return (maxReiatsu(data) * FactionGear.reiatsuBonusMultiplier(player) + FactionGear.reiatsuBonusFlat(player))
                * Skills.bonus(player, SkillStat.REIATSU_MAX);
    }

    /**
     * Net Reiatsu change per second for this player: {@link #reiatsuPerSecond(SoulData)} with regeneration multiplied by
     * the gear ({@link FactionGear#regenMultiplier}) and by 3 in a healing spring. Upkeep is not multiplied by those;
     * the skill tree scales regeneration, release upkeep and mask upkeep ({@link Skills#bonus}).
     */
    public static float reiatsuPerSecond(Player player, SoulData data) {
        float releaseUpkeep = (data.release() == 1 ? SHIKAI_UPKEEP : data.release() == 2 ? BANKAI_UPKEEP : 0f)
                * Skills.bonus(player, SkillStat.RELEASE_UPKEEP);
        float maskUpkeep = data.masked() ? MASK_UPKEEP * Skills.bonus(player, SkillStat.MASK_UPKEEP) : 0f;
        if (data.release() == 2 || data.masked()) {
            return -(releaseUpkeep + maskUpkeep);
        }
        float multiplier = FactionGear.regenMultiplier(player)
                * (KakakuCannon.inHealingSpring(player) ? HEALING_SPRING_REGEN_MULTIPLIER : 1f)
                * com.bleachmod.world.WorldHooks.reiatsuRegenMultiplier(player) // Reishi-dense air in Hueco Mundo
                * com.bleachmod.entity.EntityHooks.unboundRegenMultiplier(player) // mod soul out
                * Skills.bonus(player, SkillStat.REIATSU_REGEN);
        float regen = reiatsuPerSecond(data.withRelease(0));
        return regen * multiplier - releaseUpkeep;
    }

    /**
     * Net Reiatsu change per second from the data alone: regeneration at rest (with the rank bonus), minus the upkeep of
     * the form in {@code release} (0.5 at 1, 4 at 2) and the mask (6); no regeneration at release 2 or masked. This is the
     * only stage-form drain: every path's form held in {@code release} pays it here (Balance.md finding 12).
     */
    public static float reiatsuPerSecond(SoulData data) {
        float upkeep = (data.release() == 1 ? SHIKAI_UPKEEP : data.release() == 2 ? BANKAI_UPKEEP : 0f)
                + (data.masked() ? MASK_UPKEEP : 0f);
        if (data.release() == 2 || data.masked()) {
            return -upkeep;
        }
        float regen = (REGEN_PER_SECOND + REGEN_PER_SECOND_PER_LEVEL * data.level()) * RANK_REGEN_MULTIPLIER[effectiveRank(data)];
        return regen - upkeep;
    }

    // ------------------------------------------------------------------ paths and ranks

    /**
     * The player's path, one of the SoulData.PATH_ constants. A player saved before paths existed who is already
     * awakened reports PATH_SOUL_REAPER; an awakened player with no discipline yet ({@link SoulData#isUndecided()})
     * reports PATH_NONE, like a Human.
     */
    public static int path(Player player) {
        return effectivePath(get(player));
    }

    public static int effectivePath(SoulData data) {
        // isSoulReaper() is what tells the old save (stage 1+, no path) from the undecided player (the same, flagged).
        return data.path() == SoulData.PATH_NONE && data.isSoulReaper() ? SoulData.PATH_SOUL_REAPER : data.path();
    }

    /**
     * Ranks belong to the Soul Reaper path (or a human who has not chosen yet, e.g. an Academy Student). An awakened
     * player with no discipline holds none: a rank earned as a Human stays stored and counts again as a Soul Reaper.
     */
    public static boolean canHoldRank(SoulData data) {
        if (data.isUndecided()) {
            return false;
        }
        int path = effectivePath(data);
        return path == SoulData.PATH_NONE || path == SoulData.PATH_SOUL_REAPER;
    }

    /** The rank that counts for bonuses: 0 for players on another path. */
    public static int effectiveRank(SoulData data) {
        return canHoldRank(data) ? Math.clamp(data.rank(), 0, SoulData.MAX_RANK) : 0;
    }

    /** Gotei 13 rank 0..6 (0 for Quincy and Fullbringers). */
    public static int rank(Player player) {
        return effectiveRank(get(player));
    }

    /** Translation key of a rank's name, e.g. {@code rank.bleachmod.captain}. */
    public static String rankKey(int rank) {
        return "rank.bleachmod." + RANK_KEYS[Math.clamp(rank, 0, RANK_KEYS.length - 1)];
    }

    /** Translation key of a path's name, e.g. {@code path.bleachmod.quincy}. */
    public static String pathKey(int path) {
        return "path.bleachmod." + PATH_KEYS[Math.clamp(path, 0, PATH_KEYS.length - 1)];
    }

    /** Translation key of this player's path as shown to people: {@code path.bleachmod.undecided} while undecided. */
    public static String pathKey(SoulData data) {
        return data.isUndecided() ? "path.bleachmod.undecided" : pathKey(effectivePath(data));
    }

    /**
     * Translation key of this player's stage as shown to people, named on their path: stage 1 with no discipline is
     * "Awakened", a Quincy's stage 2 is "Ginrei Kojaku", a Hollow's stage 3 is "Arrancar" ({@link #stageKey(int, int)}).
     */
    public static String stageKey(SoulData data) {
        return data.isUndecided() ? "stage.bleachmod.awakened" : stageKey(effectivePath(data), data.stage());
    }

    /**
     * Translation key of a stage's name on a path: the Soul Reaper ladder (and no path) uses {@link Stage#key}
     * ({@code stage.bleachmod.shikai}); every other path {@code stage.bleachmod.<path key>.<stage>}
     * ({@code stage.bleachmod.hollow.2} is "Adjuchas"). Stage 0 is "Human" on every path.
     */
    public static String stageKey(int path, int stage) {
        if (stage <= Stage.HUMAN || path <= SoulData.PATH_SOUL_REAPER || path >= PATH_KEYS.length) {
            return Stage.key(stage);
        }
        return "stage.bleachmod." + PATH_KEYS[path] + "." + Math.min(stage, Stage.VISORED);
    }

    public static final String[] RANK_KEYS = {"none", "academy_student", "unseated_officer", "seated_officer",
            "lieutenant", "captain", "captain_commander"};
    /** Path keys by PATH_ constant: lang {@code path.bleachmod.<key>} and the {@code /bleach path <key>} literals. */
    public static final String[] PATH_KEYS = {"none", "soul_reaper", "quincy", "fullbringer", "hollow"};

    /** Raises the player's rank. Returns false if the rank would not go up or the player is on another path. */
    public static boolean setRank(ServerPlayer player, int rank) {
        return setRank(player, rank, false);
    }

    /**
     * Sets the rank (0..6). Without {@code force} it only raises. Refused for Quincy and Fullbringers. Max Reiatsu
     * follows the rank; the current Reiatsu is kept (clamped if the bar shrank).
     */
    public static boolean setRank(ServerPlayer player, int rank, boolean force) {
        SoulData data = get(player);
        rank = Math.clamp(rank, 0, SoulData.MAX_RANK);
        if (!canHoldRank(data) || rank == data.rank() || (!force && rank < data.rank())) {
            return false;
        }
        boolean raised = rank > data.rank();
        data = data.withRank(rank);
        set(player, data.withReiatsu(Math.min(data.reiatsu(), maxReiatsu(player, data))));
        if (raised) {
            player.sendSystemMessage(Component.translatable("message.bleachmod.rank_reached", Component.translatable(rankKey(rank))));
            player.level().playSound(null, player.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, player.getSoundSource(), 0.7f, 1f);
        }
        return true;
    }

    /** Multiplier on Shunpo's Reiatsu cost: 0.75 from Seated Officer (rank 3) up, else 1. */
    public static float shunpoCostMultiplier(Player player) {
        return rank(player) >= SHUNPO_DISCOUNT_RANK ? SHUNPO_DISCOUNT_MULTIPLIER : 1f;
    }

    /**
     * Asked before a Human awakens on a path (the SoulData.PATH_ constant being tried; never for Creative players): the
     * refusal to show, or null to let them.
     * Pack compat sets it (one ability path per player in the pack: compat.arsenal.PathBridge). Server only.
     */
    public static BiFunction<ServerPlayer, Integer, Component> awakenGate = (player, path) -> null;
    /**
     * Told from {@link #set} whenever a player's awakened state flips, by any route (the Awaken card, binding an
     * Asauchi, a Cross or a memento, {@link #forsake}, {@code /bleach reset}, {@code /bleach stage}, {@code /bleach path}):
     * {@code true} when they have just awakened, {@code false} when they have just become Human again. Pack compat
     * records or releases the path in Upgrade Arsenal (compat.arsenal.PathBridge). Server only.
     */
    public static BiConsumer<ServerPlayer, Boolean> onAwakened = (player, awake) -> {
    };
    /**
     * On death, keep the player's own power items (their bound Zanpakuto, the Quincy Cross) and their charm slots, as a
     * pack whose own powers hold no item and keep their loadout does. Off standalone (they drop, as Design says); pack
     * compat sets it (compat.arsenal.ArsenalBridge). Read by combat.PathEvents and charm.Charms. Server only.
     */
    public static volatile boolean keepPowerOnDeath;

    /** Tint of the awakening burst: the Reiatsu card's colour on the pack's Awaken screen. */
    private static final int AWAKEN_COLOR = 0x5FB8E8;
    private static final float AWAKEN_AURA_SCALE = 1.5f;

    /**
     * Wakes a Human's Reiatsu without a discipline (the Reiatsu card of the pack's Awaken screen): stage 1, a full
     * pool, spirit levels and XP, and {@link SoulData#isUndecided()} until an Asauchi, a Quincy Cross or a memento
     * decides Soul Reaper, Quincy or Fullbringer through {@link #choosePath}. Nothing is handed out (discipline 10),
     * and spirit sense does not change: Hollows notice this player by latent Reiatsu, as they notice a Human
     * ({@code SpiritPressure.noticeable}). The moment is announced here: a chat line, a sound and an aura burst.
     *
     * <p>{@link #awakenGate} is not asked: the caller is the pack's own awakening, which has already checked that the
     * player holds no other power and has recorded this one ({@link #onAwakened} is still told). Returns false, and does nothing,
     * for a player who is already awakened. Server only.
     */
    public static boolean awaken(ServerPlayer player) {
        SoulData data = get(player);
        if (data.isAwakened()) {
            return false;
        }
        data = data.withPath(SoulData.PATH_NONE).withStage(Stage.SOUL_REAPER).withRelease(0).withMasked(false)
                .withFlag(SoulData.FLAG_UNDECIDED);
        data = data.withReiatsu(maxReiatsu(player, data));
        set(player, data);
        applyAttributes(player, data);
        player.sendSystemMessage(Component.translatable("message.bleachmod.paths.awakened").withStyle(ChatFormatting.AQUA));
        player.level().playSound(null, player.blockPosition(), SoundEvents.BEACON_ACTIVATE, player.getSoundSource(), 0.9f, 1.3f);
        Vfx.play(player.level(), player.position(), VfxKind.AURA, Vec3.ZERO, AWAKEN_AURA_SCALE, AWAKEN_COLOR);
        Vfx.play(player.level(), player.position(), VfxKind.LEVEL_UP, Vec3.ZERO, AWAKEN_AURA_SCALE, AWAKEN_COLOR);
        return true;
    }

    /**
     * Puts a player on {@code path}. A Human awakens on it (stage 1, full Reiatsu, announced, {@link #awakenGate} asked
     * first and {@link #onAwakened} told through {@link #set}). A player who is awakened with no discipline yet
     * ({@link SoulData#isUndecided()}) takes it as their discipline: no gate, no second announcement, Reiatsu, level and
     * XP kept. Fails, with the "soul already has a shape" message, if the player is on a different path; fails quietly
     * if they are already awakened on this one.
     */
    public static boolean choosePath(ServerPlayer player, int path) {
        if (path <= SoulData.PATH_NONE || path > SoulData.MAX_PATH) {
            return false;
        }
        SoulData data = get(player);
        int current = effectivePath(data);
        if (current != SoulData.PATH_NONE && current != path) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.path_taken"));
            return false;
        }
        if (data.isAwakened() && current == path) {
            if (data.path() != path) {
                set(player, data.withPath(path)); // old save: store the path it already counted as
            }
            return false;
        }
        boolean wasAwakened = data.isAwakened(); // true here only for an undecided player
        if (!wasAwakened && !player.isCreative()) {
            Component refusal = awakenGate.apply(player, path);
            if (refusal != null) {
                player.sendSystemMessage(refusal);
                return false;
            }
        }
        data = data.withPath(path).withStage(Math.max(data.stage(), Stage.SOUL_REAPER));
        if (path != SoulData.PATH_SOUL_REAPER) {
            data = data.withRank(0);
        }
        if (!wasAwakened) {
            data = data.withReiatsu(maxReiatsu(player, data));
        }
        set(player, data); // tells onAwakened for a Human
        if (!wasAwakened) {
            announceStage(player, Stage.SOUL_REAPER);
        }
        return true;
    }

    /**
     * Moves a player to {@code path} whatever they were (an operator's {@code /bleach path}; PATH_NONE makes them an
     * un-awakened Human). Unlike {@link #choosePath} it never refuses, asks no gate and announces nothing, and it does
     * everything a change of role does in play (the pack's Fate Die, compat.arsenal.RoleRoll):
     * <ul>
     * <li>the old path's items are taken ({@link PathKit#clear}: bound swords, Cross and bows, Focus, Bound Mask and
     * Sealed Blade; inventory and charm slots);</li>
     * <li>release and mask end, the sword-bound unlocks ({@link SoulData#FLAG_JINZEN}, {@link SoulData#FLAG_VASTO_SLAIN})
     * are forgotten, the rank goes unless the new path is Soul Reaper, the skill tree is wiped (points refunded) and the
     * {@link #onForsake} listeners run (Combat: Devoured points, Hierro, claws);</li>
     * <li>the new path starts at stage 1 with a full pool (a Human: stage 0, Reiatsu 0); spirit level and XP are kept;</li>
     * <li>the new path's starter is handed over ({@link PathKit#give}).</li>
     * </ul>
     * The data is stored once, so {@link #onAwakened} is told only if the awakened state really flipped. A player with
     * no discipline yet (a Human, or {@link SoulData#isUndecided()}) keeps their skill tree, as with {@link #choosePath}.
     * Already on {@code path}: nothing changes, except that a missing starter is handed over again. Returns true if the
     * path changed. Server only.
     */
    public static boolean changePath(ServerPlayer player, int path) {
        path = Math.clamp(path, SoulData.PATH_NONE, SoulData.MAX_PATH);
        SoulData data = get(player);
        int old = effectivePath(data);
        boolean same = path == SoulData.PATH_NONE ? !data.isAwakened() && old == path : data.isAwakened() && old == path;
        if (same) {
            if (data.path() != path) {
                set(player, data.withPath(path)); // old save: store the path it already counted as
            }
            if (!PathKit.carries(player, path)) {
                PathKit.give(player, path);
            }
            return false;
        }
        SoulData next = data.withPath(path).withoutFlag(SoulData.FLAG_JINZEN | SoulData.FLAG_VASTO_SLAIN)
                .withRelease(0).withMasked(false);
        if (path == SoulData.PATH_NONE) {
            next = next.withStage(Stage.HUMAN).withRank(0).withReiatsu(0f);
        } else {
            next = next.withStage(Stage.SOUL_REAPER);
            if (path != SoulData.PATH_SOUL_REAPER) {
                next = next.withRank(0);
            }
            next = next.withReiatsu(maxReiatsu(player, next));
        }
        if (path != SoulData.PATH_SOUL_REAPER) {
            // The rolled Zanpakuto goes with the Soul Reaper path (combat.SpiritRoll rolls again on a return).
            next = next.withZanpakuto("").withoutFlag(SoulData.FLAG_SPIRIT_UNSEEN);
        }
        set(player, next);
        applyAttributes(player, next);
        shed(player, old);
        PathKit.give(player, path);
        return true;
    }

    /**
     * What leaving {@code oldPath} takes besides the data, for a caller that has just stored the new {@link SoulData}
     * itself ({@link #changePath}, {@code /bleach path undecided}): the path's items ({@link PathKit#clear}), the skill
     * tree (wiped, points refunded) and the {@link #onForsake} listeners. Nothing for PATH_NONE. Server only.
     */
    public static void shed(ServerPlayer player, int oldPath) {
        if (oldPath == SoulData.PATH_NONE) {
            return;
        }
        PathKit.clear(player, oldPath);
        Skills.reset(player);
        for (var listener : FORSAKE_LISTENERS) {
            listener.accept(player);
        }
    }

    /**
     * The Hollow path's own items, by id (Combat registers them; looked up at use time so this lane imports nothing of
     * theirs): the Bound Mask and the Sealed Blade. {@link #forsake} takes them from the inventory and the charm slots.
     */
    private static final java.util.List<Identifier> HOLLOW_PATH_ITEMS = java.util.List.of(
            BleachMod.id("bound_mask"), BleachMod.id("arrancar_zanpakuto"));

    /**
     * Told at the end of every {@link #forsake}, after the data is cleared: lanes reset their own per-path state there
     * (Combat: the Hollow's Devoured points). Register once at setup. Server only.
     */
    private static final java.util.List<java.util.function.Consumer<ServerPlayer>> FORSAKE_LISTENERS =
            new java.util.concurrent.CopyOnWriteArrayList<>();

    /** Adds a {@link #forsake} listener (see {@link #FORSAKE_LISTENERS}). */
    public static void onForsake(java.util.function.Consumer<ServerPlayer> listener) {
        FORSAKE_LISTENERS.add(listener);
    }

    /**
     * Makes the player an un-awakened Human again (leaving spiritual pressure for another ability path in the pack).
     * Path none (and no longer undecided), stage Human, release 0, mask off, rank 0, Reiatsu 0. Spirit level and XP are kept, like
     * {@code /bleach path none}: they give nothing while Human (no attribute bonus, no XP gain) and count again only
     * if the player awakens again. Every sword bound to the player in their inventory (Asauchi or Zanpakuto) ends as
     * the Ritual of Surrender leaves it: a blank Asauchi still bound to them, Imprint 0, Shikai and Bankai flags
     * cleared ({@link #surrenderSword}). A bound blade never awakens its owner, so coming back takes a new unbound
     * Asauchi (loot, a worn-out sword that awakens, the Great Forge) or the Quincy or Fullbring route. Server only.
     */
    public static void forsake(ServerPlayer player) {
        var inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            boolean sword = stack.is(CombatItems.ASAUCHI.get()) || stack.is(ModKeys.ZANPAKUTO);
            if (sword && player.getUUID().equals(stack.get(CombatComponents.OWNER.get()))) {
                ItemStack blank = new ItemStack(CombatItems.ASAUCHI.get());
                blank.set(CombatComponents.OWNER.get(), player.getUUID());
                blank.set(CombatComponents.IMPRINT.get(), 0);
                inventory.setItem(slot, blank);
            }
        }
        surrenderSword(player);
        // A Hollow leaving the path loses the Bound Mask and a drawn Sealed Blade (Design/Paths.md, "Leaving the path").
        for (Identifier id : HOLLOW_PATH_ITEMS) {
            BuiltInRegistries.ITEM.getOptional(id).ifPresent(item -> {
                for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
                    if (inventory.getItem(slot).is(item)) {
                        inventory.setItem(slot, ItemStack.EMPTY);
                    }
                }
                Charms.remove(player, item);
            });
        }
        // The rolled Zanpakuto goes with the path: coming back as a Soul Reaper rolls again (combat.SpiritRoll).
        SoulData data = get(player).withPath(SoulData.PATH_NONE).withoutFlag(SoulData.FLAG_UNDECIDED | SoulData.FLAG_SPIRIT_UNSEEN)
                .withStage(Stage.HUMAN).withRelease(0).withMasked(false).withRank(0).withReiatsu(0f).withZanpakuto("");
        set(player, data);
        applyAttributes(player, data);
        Skills.reset(player);
        for (var listener : FORSAKE_LISTENERS) {
            listener.accept(player);
        }
    }

    /** Highest stage the player's path allows (no discipline yet stops at stage 1). */
    public static int maxStage(SoulData data) {
        if (data.isUndecided()) {
            return Stage.SOUL_REAPER;
        }
        return MAX_STAGE_BY_PATH[Math.clamp(effectivePath(data), 0, MAX_STAGE_BY_PATH.length - 1)];
    }

    /** Takes {@code cost} Reiatsu if the player has it. Returns false (and changes nothing) otherwise. */
    public static boolean spend(ServerPlayer player, float cost) {
        SoulData data = get(player);
        // Creative pays like anyone: the bar a Creative player sees is the bar that is spent (owner report 2026-12-05).
        if (!data.isAwakened() || data.reiatsu() < cost) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.no_reiatsu"));
            return false;
        }
        set(player, data.withReiatsu(data.reiatsu() - cost));
        return true;
    }

    /**
     * Turns a human into a Soul Reaper with a full Reiatsu bar. Returns false if they already were one, or if they
     * are on another path (they also get the "soul already has a shape" message).
     */
    public static boolean becomeSoulReaper(ServerPlayer player) {
        return choosePath(player, SoulData.PATH_SOUL_REAPER);
    }

    public static void awardXp(ServerPlayer player, int amount) {
        SoulData data = get(player);
        if (!data.isAwakened() || amount <= 0 || data.level() >= MAX_LEVEL) {
            return;
        }
        amount = Math.round(amount * xpMultiplier(player) * com.bleachmod.core.Balance.spiritXp());
        int level = data.level();
        int xp = data.xp() + amount;
        while (level < MAX_LEVEL && xp >= xpToNext(level)) {
            xp -= xpToNext(level);
            level++;
        }
        if (level >= MAX_LEVEL) {
            xp = 0;
        }
        boolean leveled = level != data.level();
        data = data.withLevel(level).withXp(xp);
        if (leveled) {
            data = data.withReiatsu(maxReiatsu(player, data));
            player.sendSystemMessage(Component.translatable("message.bleachmod.level_up", level));
            player.level().playSound(null, player.blockPosition(), SoundEvents.PLAYER_LEVELUP, player.getSoundSource(), 0.8f, 1.2f);
        }
        set(player, data);
        if (leveled) {
            applyAttributes(player, data);
            checkAdvance(player);
        }
    }

    /**
     * Adds {@code amount} skill points from outside the level formula ({@link SoulData#bonusSkillPoints}; the pack's
     * Awakening Insight through compat.arsenal.PackHooks). They are added to {@code Skills.pointsEarned} and kept
     * through death, a change of path and a skill-tree reset. A negative amount takes points back (never below 0); the
     * caller then checks that the spent points still fit. Synced with the rest of the data. Returns the new bonus.
     * Server only.
     */
    public static int addBonusSkillPoints(ServerPlayer player, int amount) {
        SoulData data = get(player);
        int next = (int) Math.clamp((long) data.bonusSkillPoints() + amount, 0L, Integer.MAX_VALUE);
        set(player, data.withBonusSkillPoints(next));
        return next;
    }

    /** Spirit XP multiplier: Hell Butterfly charm x1.1, Dangai x{@link #DANGAI_XP_MULTIPLIER}. */
    public static float xpMultiplier(Player player) {
        float multiplier = Dangai.isDangai(player.level()) ? DANGAI_XP_MULTIPLIER : 1f;
        multiplier *= FactionGear.xpMultiplier(player);
        var butterfly = BuiltInRegistries.ITEM.getOptional(HELL_BUTTERFLY);
        if (butterfly.isPresent() && Charms.has(player, butterfly.get())) {
            multiplier *= HELL_BUTTERFLY_XP_MULTIPLIER;
        }
        return multiplier;
    }

    /** Records a one-off achievement and advances the stage if that was the missing piece. */
    public static void grantFlag(ServerPlayer player, int flag) {
        SoulData data = get(player);
        if (!data.isAwakened() || data.hasFlag(flag)) {
            return;
        }
        set(player, data.withFlag(flag));
        checkAdvance(player);
    }

    /**
     * True if a Soul Reaper meets every requirement for {@code stage} (which must be the next one up). Soul Reapers only:
     * the Quincy, Fullbringer and Hollow ladders are advanced by the Combat lane ({@code Paths.advance}).
     */
    public static boolean canReach(SoulData data, int stage) {
        if (!data.isSoulReaper() || stage != data.stage() + 1 || stage > maxStage(data) || data.level() < Stage.LEVEL_REQUIRED[stage]) {
            return false;
        }
        return switch (stage) {
            case Stage.SHIKAI -> data.hasFlag(SoulData.FLAG_JINZEN);
            case Stage.BANKAI -> data.hasFlag(SoulData.FLAG_VASTO_SLAIN);
            case Stage.VISORED -> data.hasFlag(SoulData.FLAG_INNER_HOLLOW);
            default -> false;
        };
    }

    /** Moves a Soul Reaper up as many stages as they now qualify for. Does nothing on the other paths. */
    public static void checkAdvance(ServerPlayer player) {
        SoulData data = get(player);
        while (canReach(data, data.stage() + 1)) {
            data = data.withStage(data.stage() + 1);
            data = data.withReiatsu(maxReiatsu(player, data));
            set(player, data);
            announceStage(player, data.stage());
        }
    }

    /**
     * True if the player's sword may take {@code form} (1 Shikai, 2 Bankai) now: the stage is reached and the unlock flag
     * for the current sword is held (Shikai: {@link SoulData#FLAG_JINZEN}; Bankai: also {@link SoulData#FLAG_VASTO_SLAIN}).
     * After {@link #surrenderSword} the stage stays but the flags must be earned again with the new sword. 0 is always true.
     */
    public static boolean canRelease(SoulData data, int form) {
        return switch (form) {
            case 0 -> true;
            case 1 -> data.stage() >= Stage.SHIKAI && data.hasFlag(SoulData.FLAG_JINZEN);
            case 2 -> data.stage() >= Stage.BANKAI && data.hasFlag(SoulData.FLAG_JINZEN) && data.hasFlag(SoulData.FLAG_VASTO_SLAIN);
            default -> false;
        };
    }

    /**
     * Ritual of Surrender support (Design/Expansion.md section 8): forgets the sword-bound unlocks so the next sword must
     * earn Shikai and Bankai again. Clears {@link SoulData#FLAG_JINZEN} and {@link SoulData#FLAG_VASTO_SLAIN} and drops
     * {@code release} to 0 (sealed). Keeps spirit level, XP, stage reached, path, rank, Reiatsu, the mask and
     * {@link SoulData#FLAG_INNER_HOLLOW}. Synced. Reiatsu cost, Weakness, Imprint and Soul Affinity are the caller's.
     */
    public static void surrenderSword(ServerPlayer player) {
        SoulData data = get(player);
        set(player, data.withoutFlag(SoulData.FLAG_JINZEN | SoulData.FLAG_VASTO_SLAIN).withRelease(0));
    }

    private static void announceStage(ServerPlayer player, int stage) {
        player.sendSystemMessage(Component.translatable("message.bleachmod.stage_reached",
                Component.translatable(stageKey(path(player), stage))));
        player.level().playSound(null, player.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, player.getSoundSource(), 0.7f, 1f);
    }

    /** Level-based bonus damage and health. Re-applied regularly because respawning clears it. */
    public static void applyAttributes(ServerPlayer player, SoulData data) {
        int level = data.isAwakened() ? data.level() : 0;
        setModifier(player.getAttribute(Attributes.ATTACK_DAMAGE), LEVEL_DAMAGE_ID, level * DAMAGE_PER_LEVEL);
        setModifier(player.getAttribute(Attributes.MAX_HEALTH), LEVEL_HEALTH_ID, level * HEALTH_PER_LEVEL);
    }

    private static void setModifier(AttributeInstance attribute, Identifier id, double amount) {
        if (attribute == null) {
            return;
        }
        if (amount == 0) {
            attribute.removeModifier(id);
        } else {
            attribute.addOrUpdateTransientModifier(new AttributeModifier(id, amount, AttributeModifier.Operation.ADD_VALUE));
        }
    }

    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % UPDATE_INTERVAL != 0) {
            return;
        }
        SoulData data = get(player);
        applyAttributes(player, data);
        if (!data.isAwakened()) {
            return;
        }
        float max = maxReiatsu(player);
        if (SpiritPressure.suppressed(player)) {
            // Sekkiseki: forms drop and nothing regenerates.
            if (data.release() != 0 || data.masked()) {
                data = data.withRelease(0).withMasked(false);
                player.sendOverlayMessage(Component.translatable(SpiritPressure.sealMessage(player, "message.bleachmod.sealed")));
            }
            set(player, data.withReiatsu(Math.min(data.reiatsu(), max)));
            return;
        }
        float next = Math.clamp(data.reiatsu() + reiatsuPerSecond(player, data) * UPDATE_INTERVAL / 20f, 0f, max);
        // Creative too: an empty bar ends the form there as well (owner report 2026-12-05).
        if (next <= 0f && (data.release() != 0 || data.masked())) {
            // Out of energy: every active form collapses.
            data = data.withRelease(0).withMasked(false);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.exhausted"));
        }
        set(player, data.withReiatsu(next));
    }

    /**
     * A player died: every form ends (release sealed, mask off), on every path, so nobody respawns still in Bankai,
     * Vollstandig, a Fullbring form or the mask because {@link SoulData} is kept through death. Reiatsu is left as it
     * was. Listened at the lowest priority: a death that something cancelled (a skill's death save) ends nothing.
     */
    public static void onDeath(LivingDeathEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            SoulData data = get(player);
            if (data.release() != 0 || data.masked()) {
                set(player, data.withRelease(0).withMasked(false));
            }
        }
    }

    private Progression() {
    }
}
