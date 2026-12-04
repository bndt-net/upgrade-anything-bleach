package com.bleachmod.core;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiPredicate;
import java.util.function.Function;
import java.util.function.Predicate;
import java.util.function.ToIntFunction;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatHooks;
import com.bleachmod.core.pressure.PressureIndicator;
import com.bleachmod.goods.GoodsHooks;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Spiritual pressure (Reiatsu weight) and Sekkiseki suppression. Spec: Design/Progression.md, "Spiritual pressure"
 * and "Sekkiseki". Shared hook: other lanes call {@link #setRating}, {@link #rating} and {@link #suppressed};
 * the HUD reads {@link #pressedLevel} and {@link #suppressed} on the client. All numbers live at the top of this class.
 */
public final class SpiritPressure {
    /**
     * Whether {@code attacker} may affect {@code victim} as PvP (pressure Slowness, Gritz holds). Default: always; the
     * world's pvp rule is checked separately. A pack bridge (compat/arsenal/PvpBridge) replaces it with the pack's
     * opt-in check. Server side.
     */
    public static volatile BiPredicate<ServerPlayer, ServerPlayer> pvpAllowed = (attacker, victim) -> true;

    /**
     * Spirit contact (entity/SpiritSense.contact): whether what {@code actor} does may reach {@code victim}; false
     * between a Hollow or Plus soul and a player who cannot sense it, either way round. Set by the Creature lane at
     * setup, so lanes that must not import {@code entity/} can ask. Default: always.
     */
    public static volatile BiPredicate<Entity, Entity> contact = (actor, victim) -> true;

    /**
     * Spirit sight (entity/SpiritSense.perceives): whether this player perceives this entity (is sent it, sees and
     * hears it). Set by the Creature lane at setup. Default: always.
     */
    public static volatile BiPredicate<Player, Entity> perceives = (player, entity) -> true;

    /**
     * Friendly to players, so a player's pressure never slows, weakens or scares it: anything with an owner (tamed and
     * summoned creatures). Pack compat adds the pack's own marks (compat.PackCompat: Upgrade Arsenal's allies, summons,
     * quest NPCs and residents). Hollows are never spared. Server side.
     */
    public static volatile Predicate<LivingEntity> friendly = SpiritPressure::owned;

    /**
     * Marks a boss that is not one by type (no {@code c:bosses} tag, not in the Design tables): pack compat adds the
     * pack's runtime boss mark (compat.PackCompat: Upgrade Arsenal's {@code upgradearsenal.boss} entity tag). Default:
     * nothing. Server side (entity tags are not synced).
     */
    public static volatile Predicate<LivingEntity> bossMark = entity -> false;

    /**
     * Something besides Sekkiseki that seals a player's spirit power: the lang key of the reason, or null when nothing
     * does. Pack compat sets it (compat.arsenal: Upgrade Arsenal's Titan form). Default: nothing. Server side;
     * {@link #suppressed} folds it in and syncs the result.
     */
    public static volatile Function<Player, String> sealedBy = player -> null;

    /**
     * The pressure rating of a player with no Bleach role, on the scale Bleach players are rated at (-1 or less: none,
     * latent Reiatsu only). Pack compat sets it from the pack's own progress (compat.arsenal.PackHooks). Default: none.
     * Server side; on the client the player reads as latent Reiatsu only.
     */
    public static volatile ToIntFunction<Player> outsideRating = player -> -1;

    private static boolean owned(LivingEntity entity) {
        return entity instanceof OwnableEntity ownable && ownable.getOwnerReference() != null;
    }

    /** True when a player's pressure leaves this entity alone: a friend of players ({@link #friendly}), not a Hollow. */
    public static boolean spared(LivingEntity entity) {
        return !entity.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS) && friendly.test(entity);
    }

    // ------------------------------------------------------------------ numbers (Design/Progression.md)

    /** Player rating: spirit level + this per stage reached. */
    public static final int RATING_PER_STAGE = 5;
    public static final int RATING_SHIKAI = 10;
    public static final int RATING_BANKAI = 25;
    public static final int RATING_MASK = 15;

    public static final int RATING_VANILLA_HOSTILE = 3;
    public static final int RATING_VANILLA_BOSS = 30;
    /** Hollow classes 1..4 (Hollow, Gillian, Adjuchas, Vasto Lorde), used when a Hollow type has no registered rating. */
    private static final int[] RATING_BY_HOLLOW_TIER = {8, 22, 36, 52};

    /** Ratings from Design/Factions.md and HollowRoster.md, used when the owning lane has not called setRating. */
    private static final Map<String, Integer> DEFAULT_RATINGS = Map.ofEntries(
            Map.entry("vasto_horned", 60),
            Map.entry("soul_reaper", 15),
            Map.entry("jidanbo", 30),
            Map.entry("captain_soi_fon", 45),
            Map.entry("captain_byakuya", 50),
            Map.entry("captain_hitsugaya", 50),
            Map.entry("captain_kenpachi", 58),
            Map.entry("captain_yamamoto", 65),
            Map.entry("arrancar", 38),
            Map.entry("espada_grimmjow", 55),
            Map.entry("espada_nnoitra", 56),
            Map.entry("espada_ulquiorra", 60),
            Map.entry("espada_starrk", 62));
    /** Bleach mobs that count as bosses (boss bar, captains, Espada) besides anything in the {@code c:bosses} tag. */
    private static final Set<String> BOSS_IDS = Set.of("vasto_horned", "jidanbo",
            "vasto_harribel", "vasto_baraggan", "vasto_ulquiorra", "vasto_white",
            "captain_soi_fon", "captain_byakuya", "captain_hitsugaya", "captain_kenpachi", "captain_yamamoto",
            "espada_grimmjow", "espada_nnoitra", "espada_ulquiorra", "espada_starrk");

    /** Gap bands: gap >= BAND_GAP[i] gives band i + 1 (Balance.md section 10). */
    private static final int[] BAND_GAP = {15, 30, 50};
    public static final int MAX_BAND = 3;
    /** From this band a weaker mob will not start a fight with the presser (unless hit first). */
    public static final int NO_FIGHT_BAND = 3;
    /** From this rating gap a weaker mob runs away. */
    public static final int FLEE_GAP = 70;
    /** Highest band one player can press on another (Balance.md decision 2: Slowness I at most). */
    public static final int PVP_MAX_BAND = 1;
    /** Bleach mobs that, like Hollows, take the effects but never lose their target and never flee. */
    private static final Set<String> STUBBORN_IDS = Set.of("arrancar");

    // ------------------------------------------------------------------ outrank indicator (Design/Expansion.md section 24)

    /**
     * Gap tiers shown by the indicator: 1 Stronger (gap 1 to 14), 2 Far stronger (15 to 29), 3 Crushing (30 to 49),
     * 4 Overwhelming (50 or more). Tiers 2 to 4 start exactly at the pressure bands ({@link #BAND_GAP}), so from
     * "Far stronger" on the being also weighs on a Spiritual Pressure player in reach.
     */
    public static final int STRONGER_GAP = 1;
    public static final int MAX_GAP_TIER = MAX_BAND + 1;
    /** Beings within this many blocks are marked (HUD and over-head markers). */
    public static final double INDICATOR_RANGE = 24.0;

    // ------------------------------------------------------------------ spirit sense (Design/Expansion.md section 2)

    /** Rating at or above which a player can be noticed by Hollows and sees spirit beings clearly. */
    public static final int NOTICEABLE_RATING = 5;
    public static final int MAX_LATENT = 10;
    /** +1 latent per this many ticks within {@link #SENSE_PLUS_RANGE} of a Plus soul or inside a bleachmod structure. */
    public static final int LATENT_NEAR_TICKS = 1200;
    public static final double SENSE_PLUS_RANGE = 8.0;
    /** +1 latent per this many hostile mobs killed. */
    public static final int LATENT_KILLS = 10;
    /** One-time bonus the first time the Soul Reaper's Handbook is opened. */
    public static final int LATENT_HANDBOOK = 3;
    /** Carrying one of these (inventory or charm slot) sets latent Reiatsu to the maximum. Checked by id. */
    private static final List<Identifier> LATENT_ITEMS = List.of(BleachMod.id("asauchi"), BleachMod.id("quincy_cross"),
            BleachMod.id("memento"), BleachMod.id("substitute_badge"),
            // The Hollow path's first item: a Human on the Encroachment must be able to see and touch the Hollow it kills.
            BleachMod.id("broken_chain"));

    // ------------------------------------------------------------------ Hollow players (Design/Paths.md, "Path rules")

    /**
     * From this stage (Adjuchas) a Hollow player is spared by lesser Hollows: the Crown of Hueco Mundo's rule
     * ({@code entity.SpiritSense.crownSpares}, the same tier limit) also holds for {@link #hollowKin}.
     */
    public static final int HOLLOW_KIN_STAGE = 2;

    /** How far a being's pressure reaches, and how far for a player in a released form (Shikai, Bankai, mask). */
    public static final double REACH = 8.0;
    public static final double REACH_RELEASED = 12.0;
    /** Ticks between pressure scans for one player. */
    public static final int SCAN_INTERVAL = 20;
    /** Effects last a little longer than one scan so they do not flicker. */
    private static final int EFFECT_TICKS = SCAN_INTERVAL + 15;
    /** Fleeing mobs run this far away from the presser, at this speed. */
    private static final int FLEE_DISTANCE = 16;
    private static final int FLEE_VERTICAL = 7;
    private static final double FLEE_SPEED = 1.3;
    private static final float HEARTBEAT_VOLUME = 1.0f;

    /** Sekkiseki seals spirit power within this many blocks; the result is cached per player for this many ticks. */
    public static final int SEKKISEKI_RANGE = 4;
    public static final int SUPPRESSION_CACHE_TICKS = 10;
    private static final Identifier SEKKISEKI_ID = BleachMod.id("sekkiseki");

    /** Radius of the {@code /bleach pressure} listing. */
    public static final double LIST_RANGE = 12.0;

    // ------------------------------------------------------------------ state

    private static final Map<EntityType<?>, Integer> MOB_RATINGS = new ConcurrentHashMap<>();
    /** Per-player Sekkiseki result: game time of the check and the answer. */
    private static final Map<UUID, Cached> SUPPRESSION = new ConcurrentHashMap<>();
    /** The Sekkiseki block, looked up by id once (AIR while the World lane has not registered it). */
    private static volatile Block sekkiseki;

    private record Cached(long time, boolean value) {
    }

    private SpiritPressure() {
    }

    // ------------------------------------------------------------------ public hooks

    /** Lanes that add mobs give each type its pressure rating once, at setup. Unlisted mobs use the default table. */
    public static void setRating(EntityType<?> type, int rating) {
        MOB_RATINGS.put(type, rating);
    }

    /** The registered rating of a mob type, or -1 if none was set. */
    public static int registeredRating(EntityType<?> type) {
        return MOB_RATINGS.getOrDefault(type, -1);
    }

    /**
     * How heavy this being's spirit is right now. Players: spirit level + 5 per stage + form (Shikai 10, Bankai 25,
     * mask 15), 0 while not awakened or suppressed. Mobs: registered rating, else the Design tables, else Hollow class,
     * else 30 for bosses, 3 for hostiles, 0 for everything else.
     */
    public static int rating(LivingEntity entity) {
        if (CombatHooks.bound(entity)) {
            return 0; // Sekkiseki cuffs
        }
        if (entity instanceof Player player) {
            if (suppressed(player)) {
                return 0;
            }
            SoulData data = Progression.get(player);
            if (data.isAwakened()) {
                return playerRating(data);
            }
            return player.level().isClientSide() ? latent(player) : Math.max(latent(player), outsideRating.applyAsInt(player));
        }
        return mobRating(entity.getType());
    }

    /** The rating formula for a player's data, ignoring Sekkiseki and sneaking. */
    public static int playerRating(SoulData data) {
        if (!data.isAwakened()) {
            return 0;
        }
        int form = data.release() == 2 ? RATING_BANKAI : data.release() == 1 ? RATING_SHIKAI : 0;
        return data.level() + RATING_PER_STAGE * data.stage() + form + (data.masked() ? RATING_MASK : 0);
    }

    public static int mobRating(EntityType<?> type) {
        int registered = registeredRating(type);
        if (registered >= 0) {
            return registered;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        if (id != null && BleachMod.MODID.equals(id.getNamespace())) {
            Integer known = DEFAULT_RATINGS.get(id.getPath());
            if (known != null) {
                return known;
            }
        }
        int tier = ModKeys.tierOf(type);
        if (tier > 0) {
            return RATING_BY_HOLLOW_TIER[tier - 1];
        }
        if (type.builtInRegistryHolder().is(Tags.EntityTypes.BOSSES)) {
            return RATING_VANILLA_BOSS;
        }
        // EntityType.getBaseClass() is always Entity in 26.3, so the hostile test goes by spawn category.
        return type.getCategory() == MobCategory.MONSTER ? RATING_VANILLA_HOSTILE : 0;
    }

    /**
     * Bosses (the {@code c:bosses} tag, captains, Espada, the Horned Hollow, and whatever {@link #bossMark} marks) only
     * press; they are never slowed, weakened or scared.
     */
    public static boolean isBoss(LivingEntity entity) {
        EntityType<?> type = entity.getType();
        if (type.builtInRegistryHolder().is(Tags.EntityTypes.BOSSES) || bossMark.test(entity)) {
            return true;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        return id != null && BleachMod.MODID.equals(id.getNamespace()) && BOSS_IDS.contains(id.getPath());
    }

    /** The gap band (0 none, 1..3) for a stronger rating pressing on a weaker one. */
    public static int band(int stronger, int weaker) {
        int gap = stronger - weaker;
        for (int i = BAND_GAP.length - 1; i >= 0; i--) {
            if (gap >= BAND_GAP[i]) {
                return i + 1;
            }
        }
        return 0;
    }

    /** The indicator's gap tier (0 = not stronger, 1..4) of a being rated {@code theirs} over one rated {@code mine}. */
    public static int gapTier(int theirs, int mine) {
        return theirs - mine >= STRONGER_GAP ? 1 + band(theirs, mine) : 0;
    }

    /**
     * True if this being can carry an outrank marker: a Hollow ({@code #bleachmod:hollows}), any other mob of this mod
     * (Arrancar, Espada, captains, Soul Reapers, Urahara...), or a mob of another mod that was given a rating with
     * {@link #setRating} (the pack's mobs, {@code compat/PackCompat}). Vanilla mobs with only the default 3 / 30 are not
     * marked. Players are never marked.
     */
    public static boolean indicates(LivingEntity entity) {
        if (entity instanceof Player) {
            return false;
        }
        EntityType<?> type = entity.getType();
        if (type.builtInRegistryHolder().is(ModKeys.HOLLOWS) || registeredRating(type) >= 0) {
            return true;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        return id != null && BleachMod.MODID.equals(id.getNamespace());
    }

    /**
     * THE one test for "can spiritual pressure weigh on this player at all". True only for a player on the Spiritual
     * Pressure path (awakened in this mod: Soul Reaper, Visored, Quincy, Fullbringer or Hollow) who is not in Creative or
     * Spectator. A player on Cursed Energy, Heaven's Pact or Nen, or with no power yet, gets no pressure Slowness or
     * Weakness, no heartbeat, no crush message and no pressure screen effect, from players, mobs or anything else.
     * Direct attacks (swords, Ceros, techniques) are not pressure and are not covered by this.
     *
     * <p>Works on both sides (SoulData is synced to every client): on the client ask it for the local player, for
     * screen effects. Other lanes: call this before any pressure-driven effect on a player.
     */
    public static boolean feelsPressure(Player player) {
        return !player.isCreative() && !player.isSpectator() && Progression.get(player).isAwakened();
    }

    /**
     * True while the player's spirit abilities are sealed (within 4 blocks of Sekkiseki). Server: checked at most
     * every 10 ticks per player. Client: the value the server last synced (for the HUD).
     */
    public static boolean suppressed(Player player) {
        Level level = player.level();
        if (level.isClientSide()) {
            return player.getData(ModAttachments.PRESSURE).suppressed();
        }
        long now = level.getGameTime();
        Cached cached = SUPPRESSION.get(player.getUUID());
        if (cached != null && now - cached.time() < SUPPRESSION_CACHE_TICKS && now >= cached.time()) {
            return cached.value();
        }
        boolean value = nearSekkiseki(level, player.blockPosition()) || sealedBy.apply(player) != null;
        SUPPRESSION.put(player.getUUID(), new Cached(now, value));
        PressureState state = player.getData(ModAttachments.PRESSURE);
        if (state.suppressed() != value) {
            player.setData(ModAttachments.PRESSURE, state.withSuppressed(value));
        }
        return value;
    }

    /**
     * What a suppressed player is told: {@code sekkisekiKey} when Sekkiseki seals them, else the reason {@link #sealedBy}
     * gives (the Titan form in the pack). Server side.
     */
    public static String sealMessage(Player player, String sekkisekiKey) {
        if (player.level().isClientSide() || nearSekkiseki(player.level(), player.blockPosition())) {
            return sekkisekiKey;
        }
        String other = sealedBy.apply(player);
        return other != null ? other : sekkisekiKey;
    }

    /** True while this player hides their pressure: sneaking, spectating, or a Goods item that masks it. */
    public static boolean hidesPressure(Player player) {
        return player.isShiftKeyDown() || player.isSpectator() || GoodsHooks.hidesPressure(player);
    }

    /**
     * True if Hollows can notice this player: {@link #senseRating} 5 or more. A Soul Reaper, Quincy or Fullbringer uses
     * the normal rating (level + 5 per stage + form, so they always qualify). Everyone else uses latent Reiatsu: a Human,
     * and also a player whose Reiatsu the pack's Awaken card woke but who has no discipline yet (owner rule 2026-12-04:
     * the card alone never draws Hollows; carrying an Asauchi, a Quincy Cross or a memento fills latent Reiatsu, and the
     * other latent sources count as for a Human). Sneaking does not matter; Sekkiseki suppression and cuffs (0) do.
     * Works on both sides: on the client, ask it for the local player only (latent Reiatsu and suppression are synced to
     * their owner alone).
     */
    public static boolean noticeable(Player player) {
        if (CombatHooks.alwaysNoticed(player)) {
            return true;
        }
        return !CombatHooks.bound(player) && !suppressed(player) && senseRating(player, Progression.get(player)) >= NOTICEABLE_RATING;
    }

    /**
     * The rating spirit sense goes by, ignoring Sekkiseki, cuffs and sneaking: {@link #playerRating} once the player has
     * a discipline, latent Reiatsu before that (not awakened, or awakened with no discipline yet). The one place that
     * rule is written; {@code entity.SpiritSense} (sight) asks here too.
     */
    public static int senseRating(Player player, SoulData data) {
        return data.hasDiscipline() ? playerRating(data) : latent(player);
    }

    /**
     * True if this player is a Hollow of stage {@link #HOLLOW_KIN_STAGE} (Adjuchas) or more: Hollows below the crown's
     * tier never start a fight with them (the Creature lane adds "or hollowKin" to {@code SpiritSense.crownSpares}). At
     * stage 1 every Hollow still hunts them: Hollows eat each other. A Hollow player is never a Hollow mob
     * ({@code ModKeys.HOLLOWS}); Konso and anti-Hollow bonuses do not apply to them. Works on both sides (SoulData is synced).
     */
    public static boolean hollowKin(Player player) {
        SoulData data = Progression.get(player);
        return data.isHollow() && data.stage() >= HOLLOW_KIN_STAGE;
    }

    /** True if this player is on the Hollow path (any stage): Soul Society's {@code soul_reaper} mobs and Jidanbo treat them as an enemy, Plus souls flee. */
    public static boolean hollowPlayer(Player player) {
        return Progression.get(player).isHollow();
    }

    /** Latent Reiatsu, 0 to 10. Works on the client for the local player. */
    public static int latent(Player player) {
        return player.getData(ModAttachments.PRESSURE).latent();
    }

    /**
     * Adds latent Reiatsu (clamped to 0..10; it never falls, so negative amounts do nothing). Server only. Shows the
     * one-time "something is watching you" message when a player who has not awakened becomes noticeable.
     */
    public static void addLatent(Player player, int amount) {
        if (amount <= 0 || player.level().isClientSide()) {
            return;
        }
        PressureState state = player.getData(ModAttachments.PRESSURE);
        setLatent(player, state, Math.min(MAX_LATENT, state.latent() + amount));
    }

    /** The first time a player opens the Soul Reaper's Handbook: +3 latent Reiatsu, once. Server only. For the Quest lane. */
    public static void onHandbookOpened(Player player) {
        if (player.level().isClientSide()) {
            return;
        }
        PressureState state = player.getData(ModAttachments.PRESSURE);
        if (state.hasFlag(PressureState.FLAG_HANDBOOK)) {
            return;
        }
        state = state.withFlag(PressureState.FLAG_HANDBOOK);
        player.setData(ModAttachments.PRESSURE, state);
        setLatent(player, state, Math.min(MAX_LATENT, state.latent() + LATENT_HANDBOOK));
    }

    private static void setLatent(Player player, PressureState state, int latent) {
        if (latent <= state.latent()) {
            return;
        }
        state = state.withLatent(latent);
        if (latent >= NOTICEABLE_RATING && !state.hasFlag(PressureState.FLAG_TOLD) && !Progression.get(player).hasDiscipline()) {
            state = state.withFlag(PressureState.FLAG_TOLD);
            player.sendSystemMessage(Component.translatable("message.bleachmod.spirit_sense_watched"));
        }
        player.setData(ModAttachments.PRESSURE, state);
    }

    /** Once a second for a player with no discipline yet (not awakened, or undecided): the time-based and carried-item latent sources. */
    private static void senseTick(ServerPlayer player, ServerLevel level) {
        PressureState state = player.getData(ModAttachments.PRESSURE);
        if (state.latent() >= MAX_LATENT || Progression.get(player).hasDiscipline()) {
            return;
        }
        if (carriesLatentItem(player)) {
            setLatent(player, state, MAX_LATENT);
            return;
        }
        if (!nearSpiritPlace(player, level)) {
            return;
        }
        int ticks = state.nearTicks() + SCAN_INTERVAL;
        if (ticks >= LATENT_NEAR_TICKS) {
            state = state.withNearTicks(0);
            player.setData(ModAttachments.PRESSURE, state);
            setLatent(player, state, state.latent() + 1);
        } else {
            player.setData(ModAttachments.PRESSURE, state.withNearTicks(ticks));
        }
    }

    private static boolean carriesLatentItem(Player player) {
        var inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            if (isLatentItem(inventory.getItem(slot))) {
                return true;
            }
        }
        for (ItemStack stack : Charms.equipped(player)) {
            if (isLatentItem(stack)) {
                return true;
            }
        }
        return false;
    }

    private static boolean isLatentItem(ItemStack stack) {
        return !stack.isEmpty() && LATENT_ITEMS.contains(BuiltInRegistries.ITEM.getKey(stack.getItem()));
    }

    private static boolean nearSpiritPlace(ServerPlayer player, ServerLevel level) {
        AABB box = player.getBoundingBox().inflate(SENSE_PLUS_RANGE);
        double r2 = SENSE_PLUS_RANGE * SENSE_PLUS_RANGE;
        if (!level.getEntitiesOfClass(LivingEntity.class, box,
                e -> e.isAlive() && e.getType().builtInRegistryHolder().is(ModKeys.PLUS_SOULS) && player.distanceToSqr(e) <= r2).isEmpty()) {
            return true;
        }
        return level.structureManager().getStructureWithPieceAt(player.blockPosition(),
                holder -> holder.unwrapKey().map(key -> BleachMod.MODID.equals(key.identifier().getNamespace())).orElse(false)).isValid();
    }

    /** +1 latent Reiatsu per 10 hostile mobs a player with no discipline yet kills. */
    public static void onKill(LivingDeathEvent event) {
        if (!(event.getSource().getEntity() instanceof ServerPlayer player) || !(event.getEntity() instanceof Enemy)
                || Progression.get(player).hasDiscipline()) {
            return;
        }
        PressureState state = player.getData(ModAttachments.PRESSURE);
        if (state.latent() >= MAX_LATENT) {
            return;
        }
        int kills = state.kills() + 1;
        if (kills >= LATENT_KILLS) {
            state = state.withKills(0);
            player.setData(ModAttachments.PRESSURE, state);
            setLatent(player, state, state.latent() + 1);
        } else {
            player.setData(ModAttachments.PRESSURE, state.withKills(kills));
        }
    }

    /** How hard this player is being pressed, 0 to 3, as last computed by the server. Works on the client (HUD). */
    public static int pressedLevel(Player player) {
        return player.getData(ModAttachments.PRESSURE).pressed();
    }

    // ------------------------------------------------------------------ Sekkiseki

    private static Block sekkisekiBlock() {
        Block block = sekkiseki;
        if (block == null) {
            block = BuiltInRegistries.BLOCK.getOptional(SEKKISEKI_ID).orElse(Blocks.AIR);
            sekkiseki = block;
        }
        return block;
    }

    private static boolean nearSekkiseki(Level level, BlockPos center) {
        Block block = sekkisekiBlock();
        if (block == Blocks.AIR) {
            return false;
        }
        int r = SEKKISEKI_RANGE;
        int minY = Math.max(center.getY() - r, level.getMinY());
        int maxY = Math.min(center.getY() + r, level.getMaxY());
        // Walk chunk sections first: most sections cannot contain the block at all, so they are skipped cheaply.
        for (int sx = (center.getX() - r) >> 4; sx <= (center.getX() + r) >> 4; sx++) {
            for (int sz = (center.getZ() - r) >> 4; sz <= (center.getZ() + r) >> 4; sz++) {
                if (!level.hasChunk(sx, sz)) {
                    continue;
                }
                var chunk = level.getChunk(sx, sz);
                for (int sy = minY >> 4; sy <= maxY >> 4; sy++) {
                    LevelChunkSection section = chunk.getSection(level.getSectionIndexFromSectionY(sy));
                    if (section.hasOnlyAir() || !section.maybeHas(s -> s.is(CombatHooks.SEKKISEKI))) {
                        continue;
                    }
                    int x0 = Math.max(center.getX() - r, sx << 4), x1 = Math.min(center.getX() + r, (sx << 4) + 15);
                    int y0 = Math.max(minY, sy << 4), y1 = Math.min(maxY, (sy << 4) + 15);
                    int z0 = Math.max(center.getZ() - r, sz << 4), z1 = Math.min(center.getZ() + r, (sz << 4) + 15);
                    for (int x = x0; x <= x1; x++) {
                        for (int y = y0; y <= y1; y++) {
                            for (int z = z0; z <= z1; z++) {
                                int dx = x - center.getX(), dy = y - center.getY(), dz = z - center.getZ();
                                if (dx * dx + dy * dy + dz * dz <= r * r
                                        && section.getBlockState(x & 15, y & 15, z & 15).is(CombatHooks.SEKKISEKI)) {
                                    return true;
                                }
                            }
                        }
                    }
                }
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ the scan

    /** The rating a being presses others with: players count as 0 while sneaking (they still feel others). */
    private static int pressingRating(LivingEntity entity) {
        if (entity instanceof Player player && hidesPressure(player)) {
            return 0;
        }
        return rating(entity);
    }

    private static double reach(LivingEntity entity) {
        if (entity instanceof Player player) {
            SoulData data = Progression.get(player);
            if (data.release() > 0 || data.masked()) {
                return REACH_RELEASED;
            }
        }
        return REACH;
    }

    /**
     * Once a second per player: who presses on this player (only if {@link #feelsPressure}), which mobs this player
     * presses on, and the outrank indicator list ({@link PressureIndicator}).
     */
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % SCAN_INTERVAL != 0 || !player.isAlive()) {
            return;
        }
        ServerLevel level = player.level();
        senseTick(player, level);
        int mine = rating(player);
        int myPressing = pressingRating(player);
        double myReach = reach(player);
        // The one test: only a Spiritual Pressure player (not Creative / Spectator) feels anyone's pressure.
        boolean feels = feelsPressure(player);
        // A Hollow's pressure never weighs on a player who cannot sense it (Design/Expansion.md section 2).
        boolean unaware = !noticeable(player);
        boolean pvp = level.isPvpAllowed();
        int felt = 0;
        int feltTier = 0;
        AABB box = player.getBoundingBox().inflate(REACH_RELEASED);
        for (LivingEntity other : level.getEntitiesOfClass(LivingEntity.class, box, e -> e != player && e.isAlive())) {
            double distSqr = player.distanceToSqr(other);
            if (other instanceof Player otherPlayer) {
                // Each player's own scan handles what presses on them; here only "other presses on me".
                // Players press each other at band 1 at most, and only a Spiritual Pressure player (feels).
                if (!pvp || player.isAlliedTo(otherPlayer) || !feels
                        || !(otherPlayer instanceof ServerPlayer presser && pvpAllowed.test(presser, player))) {
                    continue;
                }
                double reach = reach(otherPlayer);
                if (distSqr <= reach * reach) {
                    int theirs = pressingRating(otherPlayer);
                    int b = Math.min(PVP_MAX_BAND, band(theirs, mine));
                    if (b > 0) {
                        felt = Math.max(felt, b);
                        feltTier = Math.max(feltTier, Math.min(PVP_MAX_BAND + 1, gapTier(theirs, mine)));
                    }
                }
                continue;
            }
            int theirs = rating(other);
            if (feels && distSqr <= REACH * REACH
                    && !(unaware && other.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS))) {
                int b = band(theirs, mine);
                if (b > 0) {
                    felt = Math.max(felt, b);
                    feltTier = Math.max(feltTier, gapTier(theirs, mine));
                }
            }
            if (distSqr <= myReach * myReach) {
                int pressed = band(myPressing, theirs);
                if (pressed > 0) {
                    pressMob(player, other, pressed, myPressing - theirs);
                }
            }
        }
        felt = Math.max(0, felt - CombatHooks.pressureBandReduction(player)); // Sekkiseki Pendant
        if (felt <= 0) {
            feltTier = 0;
        }
        PressureIndicator.update(player, level, mine, feltTier);
        if (felt > 0) {
            applyEffects(player, felt);
            if (felt >= MAX_BAND) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.pressure_crushed"));
                // The mod's own heartbeat (sound lane, technique.pressure_heartbeat), looked up by id so no lane class is imported.
                player.connection.send(new ClientboundSoundPacket(BuiltInRegistries.SOUND_EVENT.wrapAsHolder(
                        BuiltInRegistries.SOUND_EVENT.getOptional(BleachMod.id("technique.pressure_heartbeat")).orElse(SoundEvents.WARDEN_HEARTBEAT)),
                        SoundSource.PLAYERS, player.getX(), player.getY(), player.getZ(), HEARTBEAT_VOLUME, 1f, player.getRandom().nextLong()));
            }
        }
        PressureState state = player.getData(ModAttachments.PRESSURE);
        if (state.pressed() != felt) {
            player.setData(ModAttachments.PRESSURE, state.withPressed(felt));
        }
    }

    private static void applyEffects(LivingEntity target, int band) {
        if (band <= 0 || isBoss(target)) {
            return;
        }
        int amplifier = band >= MAX_BAND ? 1 : 0;
        target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, EFFECT_TICKS, amplifier, true, false, true));
        if (band >= 2) {
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, EFFECT_TICKS, amplifier, true, false, true));
        }
    }

    /** Hollows and Arrancar hunt spirit power: pressure slows and weakens them but never turns them away. */
    public static boolean isStubborn(LivingEntity entity) {
        EntityType<?> type = entity.getType();
        if (type.builtInRegistryHolder().is(ModKeys.HOLLOWS)) {
            return true;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        return id != null && BleachMod.MODID.equals(id.getNamespace()) && STUBBORN_IDS.contains(id.getPath());
    }

    private static void pressMob(ServerPlayer player, LivingEntity target, int band, int gap) {
        if (spared(target)) {
            return; // allies, summons, pets and the pack's friendly NPCs
        }
        applyEffects(target, band);
        if (band < NO_FIGHT_BAND || !(target instanceof Mob mob) || isBoss(mob) || isStubborn(mob)) {
            return;
        }
        // Band 3: will not start a fight with this player (unless it was hit by them first).
        if (mob.getTarget() == player && mob.getLastHurtByMob() != player) {
            mob.setTarget(null);
        }
        // Gap 70 or more: runs away.
        if (gap >= FLEE_GAP && mob instanceof PathfinderMob pathfinder) {
            if (mob.getTarget() == player) {
                mob.setTarget(null);
            }
            Vec3 away = DefaultRandomPos.getPosAway(pathfinder, FLEE_DISTANCE, FLEE_VERTICAL, player.position());
            if (away != null) {
                pathfinder.getNavigation().moveTo(away.x, away.y, away.z, FLEE_SPEED);
            }
        }
    }

    /** Stops a weaker non-boss, non-Hollow mob from picking a player that presses on it at band 3, unless the player hit it first. */
    public static void onChangeTarget(LivingChangeTargetEvent event) {
        if (!(event.getNewAboutToBeSetTarget() instanceof Player player) || !(event.getEntity() instanceof Mob mob)
                || mob.level().isClientSide() || isBoss(mob) || isStubborn(mob) || spared(mob) || mob.getLastHurtByMob() == player) {
            return;
        }
        double reach = reach(player);
        if (mob.distanceToSqr(player) <= reach * reach && band(pressingRating(player), rating(mob)) >= NO_FIGHT_BAND) {
            event.setCanceled(true);
        }
    }

    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        SUPPRESSION.remove(event.getEntity().getUUID());
        PressureIndicator.forget(event.getEntity().getUUID());
    }
}
