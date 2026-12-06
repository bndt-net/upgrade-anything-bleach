package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.function.Predicate;

import org.jspecify.annotations.Nullable;

import com.bleachmod.charm.Charms;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Container;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * The Zanpakuto roll (Design/Zanpakuto.md, "Which sword"): when a player becomes a Soul Reaper, by any route (the pack's
 * role roll landing on Soul Reaper, binding an Asauchi, {@code /bleach path soul_reaper}, a save from before the roll),
 * the server rolls which of the spirits their Asauchi will become, by the rarity weights in
 * {@link CombatStats#SPIRIT_ROLL_WEIGHTS}, and stores it in {@link SoulData#zanpakuto()} (saved, synced, kept through
 * death). At full Imprint the Asauchi awakens into that spirit ({@link SoulAffinity#outcome}).
 *
 * <p>The roll is shown once ({@link SoulData#FLAG_SPIRIT_UNSEEN}): in the pack, with Upgrade Arsenal's reel
 * ({@link #reel}, set by compat.arsenal.RoleRoll), after any other reveal has landed ({@link #busy}); standalone, with
 * Bleach's own short title flicker and sounds. Then a chat line names the sword and its odds.
 *
 * <p>Migration: a Soul Reaper with no rolled spirit who carries a grown sword of their own (inventory, charm slots,
 * cursor, ender chest) has that sword's spirit stored with no reveal. One who has reached Shikai (so their sword exists
 * somewhere) but carries neither sword nor Asauchi waits until one turns up. Everyone else is rolled, with the reveal.
 *
 * <p>Changed afterwards only by an operator ({@code /bleach spirit}), a Name Slip, the Reforging Pool ({@link #set}) or
 * the Ritual of Surrender ({@link #reroll}: never the same spirit again, with the reveal). Leaving the Soul Reaper path
 * clears it ({@code Progression.forsake}, {@code Progression.changePath}).
 */
public final class SpiritRoll {
    /**
     * A reveal the pack can play (compat.arsenal.RoleRoll: Upgrade Arsenal's reel, as for the role). Returns true when it
     * plays (it runs {@code after} when it lands), false to fall back to Bleach's own flicker.
     */
    public interface Reel {
        boolean play(ServerPlayer player, List<String> names, List<String> icons, Component result, Component subtitle, int rgb,
                Runnable after);
    }

    /** The pack's reel, or null (standalone). Set once at setup by compat. */
    public static volatile @Nullable Reel reel;
    /** True while another reveal is spinning (or about to) for this player: the sword's waits. Set by compat. */
    public static volatile Predicate<ServerPlayer> busy = player -> false;

    private static final String KEY = "message.bleachmod.zanpakuto_roll.";

    /** Players whose reveal is due: the earliest game time it may start. Server thread only. */
    private static final Map<UUID, Long> DUE = new HashMap<>();
    /** Players whose reveal is playing (either kind). Server thread only. */
    private static final Map<UUID, Flicker> PLAYING = new HashMap<>();

    /**
     * A reveal in progress. Bleach's own: the names shown so far and when the next one is due. The pack's reel
     * ({@code pack}): only when it started, so a reel that never reports its landing is closed after
     * {@link CombatStats#SPIRIT_ROLL_PACK_TIMEOUT}.
     */
    private static final class Flicker {
        final ZanpakutoSpirit result;
        final boolean pack;
        final RandomSource random;
        int step;
        long next;
        @Nullable ZanpakutoSpirit last;

        Flicker(ZanpakutoSpirit result, boolean pack, RandomSource random, long now) {
            this.result = result;
            this.pack = pack;
            this.random = random;
            this.next = now;
        }
    }

    private SpiritRoll() {
    }

    static void init() {
        NeoForge.EVENT_BUS.addListener(SpiritRoll::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(SpiritRoll::onLogout);
        NeoForge.EVENT_BUS.addListener(SpiritRoll::onTooltip); // fires on the client only
    }

    // ------------------------------------------------------------------ the table

    /** The rarity weight of a spirit ({@link CombatStats#SPIRIT_ROLL_WEIGHTS}; never below 0). */
    public static int weight(ZanpakutoSpirit spirit) {
        return Math.max(0, CombatStats.SPIRIT_ROLL_WEIGHTS.getOrDefault(spirit.id(), CombatStats.SPIRIT_ROLL_DEFAULT_WEIGHT));
    }

    /** Share of all first rolls in percent. */
    public static float share(ZanpakutoSpirit spirit) {
        int total = 0;
        for (ZanpakutoSpirit s : ZanpakutoSpirit.values()) {
            total += weight(s);
        }
        return total <= 0 ? 0f : 100f * weight(spirit) / total;
    }

    /** A spirit by weight from every spirit the mod has; never {@code not} (null = any). Null only if none is left. */
    public static @Nullable ZanpakutoSpirit pick(RandomSource random, @Nullable ZanpakutoSpirit not) {
        int total = 0;
        for (ZanpakutoSpirit s : ZanpakutoSpirit.values()) {
            if (s != not) {
                total += weight(s);
            }
        }
        if (total <= 0) {
            return null;
        }
        int roll = random.nextInt(total);
        for (ZanpakutoSpirit s : ZanpakutoSpirit.values()) {
            if (s == not) {
                continue;
            }
            roll -= weight(s);
            if (roll < 0) {
                return s;
            }
        }
        return null;
    }

    // ------------------------------------------------------------------ the player's spirit

    /** The player's rolled spirit, or null if none is rolled yet. Works on both sides (the data is synced). */
    public static @Nullable ZanpakutoSpirit of(Player player) {
        return ZanpakutoSpirit.byId(Progression.get(player).zanpakuto());
    }

    /**
     * The player's spirit for an awakening Asauchi: the stored one, else the one a migration finds, else rolled now (the
     * reveal follows). Server only.
     */
    public static ZanpakutoSpirit spiritFor(ServerPlayer player) {
        ZanpakutoSpirit spirit = of(player);
        if (spirit != null) {
            return spirit;
        }
        spirit = carried(player);
        if (spirit != null) {
            set(player, spirit);
            return spirit;
        }
        return roll(player);
    }

    /**
     * Stores {@code spirit} as the player's with no reveal (an operator, a Name Slip, the Reforging Pool, a migration).
     * Server only.
     */
    public static void set(ServerPlayer player, ZanpakutoSpirit spirit) {
        Progression.set(player, Progression.get(player).withZanpakuto(spirit.id()).withoutFlag(SoulData.FLAG_SPIRIT_UNSEEN));
        DUE.remove(player.getUUID());
    }

    /** Rolls the player's spirit from every spirit, stores it and queues the reveal. Server only. */
    public static ZanpakutoSpirit roll(ServerPlayer player) {
        ZanpakutoSpirit spirit = pick(player.getRandom(), null);
        store(player, spirit == null ? ZanpakutoSpirit.ZANGETSU : spirit);
        return spirit == null ? ZanpakutoSpirit.ZANGETSU : spirit;
    }

    /**
     * The Ritual of Surrender: a new spirit for the blank Asauchi, never the one given up (as the Fate Die never rolls
     * the same role), with the reveal. Does nothing for a player who is not a Soul Reaper. Server only.
     */
    public static void reroll(ServerPlayer player, @Nullable ZanpakutoSpirit old) {
        if (!Progression.get(player).isSoulReaper()) {
            return;
        }
        ZanpakutoSpirit not = old != null ? old : of(player);
        ZanpakutoSpirit next = pick(player.getRandom(), not);
        if (next != null) {
            store(player, next);
            player.sendSystemMessage(Component.translatable(KEY + "rerolled").withStyle(ChatFormatting.LIGHT_PURPLE));
        }
    }

    private static void store(ServerPlayer player, ZanpakutoSpirit spirit) {
        Progression.set(player, Progression.get(player).withZanpakuto(spirit.id()).withFlag(SoulData.FLAG_SPIRIT_UNSEEN));
        due(player, CombatStats.SPIRIT_ROLL_REVEAL_DELAY);
    }

    private static void due(ServerPlayer player, int delay) {
        long at = player.level().getGameTime() + delay;
        DUE.merge(player.getUUID(), at, Math::max);
    }

    /**
     * Looks at one Soul Reaper: rolls a missing spirit (or takes the one of a grown sword they carry), and queues an unseen
     * reveal. Called every {@link CombatStats#SPIRIT_ROLL_CHECK_TICKS} from the player tick, and by the tests. Server only.
     */
    public static void check(ServerPlayer player) {
        SoulData data = Progression.get(player);
        if (!data.isSoulReaper()) {
            return;
        }
        if (!data.hasZanpakuto()) {
            ZanpakutoSpirit grown = carried(player);
            if (grown != null) {
                set(player, grown); // an existing sword is kept: no spin
                return;
            }
            // Past Shikai with neither sword nor Asauchi on them: their sword is in a chest somewhere; wait for it.
            if (data.stage() >= Stage.SHIKAI && !carriesAsauchi(player)) {
                return;
            }
            roll(player);
            return;
        }
        UUID id = player.getUUID();
        if (data.hasFlag(SoulData.FLAG_SPIRIT_UNSEEN) && !DUE.containsKey(id) && !PLAYING.containsKey(id)) {
            due(player, CombatStats.SPIRIT_ROLL_REVEAL_DELAY); // after a login, or a reveal cut short
        }
    }

    /**
     * The spirit of a grown sword the player owns and carries (inventory, cursor, charm slots, ender chest); for a save
     * from before the roll, an Asauchi whose outcome a Name Slip already fixed counts too. Null if there is none.
     */
    static @Nullable ZanpakutoSpirit carried(ServerPlayer player) {
        List<ItemStack> stacks = new ArrayList<>();
        addAll(stacks, player.getInventory());
        stacks.add(player.containerMenu.getCarried());
        stacks.addAll(Charms.equipped(player));
        addAll(stacks, player.getEnderChestInventory());
        ZanpakutoSpirit named = null;
        for (ItemStack stack : stacks) {
            if (!Imprint.isOwner(stack, player)) {
                continue;
            }
            ZanpakutoSpirit grown = ZanpakutoItem.spiritOf(stack);
            if (grown != null) {
                return grown;
            }
            if (named == null && stack.is(CombatItems.ASAUCHI.get())) {
                named = ZanpakutoSpirit.byId(stack.get(CombatComponents.SPIRIT.get()));
            }
        }
        return named;
    }

    private static boolean carriesAsauchi(ServerPlayer player) {
        return Imprint.findOwned(player, false) >= 0 || player.containerMenu.getCarried().is(CombatItems.ASAUCHI.get());
    }

    private static void addAll(List<ItemStack> into, Container container) {
        for (int slot = 0; slot < container.getContainerSize(); slot++) {
            into.add(container.getItem(slot));
        }
    }

    // ------------------------------------------------------------------ events

    private static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        UUID id = player.getUUID();
        Flicker flicker = PLAYING.get(id);
        if (flicker != null) {
            if (!flicker.pack) {
                flick(player, flicker);
            } else if (player.level().getGameTime() - flicker.next > CombatStats.SPIRIT_ROLL_PACK_TIMEOUT) {
                landed(player, flicker.result); // the reel never reported its landing: tell the result in chat
            }
            return;
        }
        if (player.tickCount % CombatStats.SPIRIT_ROLL_CHECK_TICKS == 0) {
            check(player);
        }
        Long at = DUE.get(id);
        if (at == null) {
            return;
        }
        if (busy.test(player)) {
            DUE.put(id, player.level().getGameTime() + CombatStats.SPIRIT_ROLL_REVEAL_GAP);
            return;
        }
        if (player.level().getGameTime() >= at) {
            DUE.remove(id);
            reveal(player);
        }
    }

    private static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        DUE.remove(event.getEntity().getUUID());
        PLAYING.remove(event.getEntity().getUUID()); // the unseen flag stays: the reveal plays at the next login
    }

    // ------------------------------------------------------------------ the reveal

    /** Plays the reveal of the stored spirit now (the pack's reel, else Bleach's flicker). Server only. */
    static void reveal(ServerPlayer player) {
        ZanpakutoSpirit spirit = of(player);
        if (spirit == null || !Progression.get(player).hasFlag(SoulData.FLAG_SPIRIT_UNSEEN)) {
            return;
        }
        UUID id = player.getUUID();
        Reel pack = reel;
        if (pack != null) {
            List<String> names = new ArrayList<>();
            List<String> icons = new ArrayList<>();
            for (ZanpakutoSpirit s : ZanpakutoSpirit.values()) {
                names.add(plainName(s));
                icons.add(icon(s));
            }
            Component result = Component.literal(plainName(spirit)).withColor(spirit.color()).withStyle(ChatFormatting.BOLD);
            Component subtitle = Component.translatable(KEY + "share", pct(spirit)).withStyle(ChatFormatting.GRAY);
            PLAYING.put(id, new Flicker(spirit, true, player.getRandom(), player.level().getGameTime()));
            boolean playing;
            try {
                playing = pack.play(player, names, icons, result, subtitle, spirit.color(), () -> landed(player, spirit));
            } catch (RuntimeException e) {
                playing = false;
            }
            if (playing) {
                return;
            }
            PLAYING.remove(id);
        }
        player.connection.send(new ClientboundSetTitlesAnimationPacket(0, CombatStats.SPIRIT_ROLL_FLICKER_MAX_TICKS + 4, 0));
        player.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatable(KEY + "heading").withStyle(ChatFormatting.GRAY)));
        PLAYING.put(id, new Flicker(spirit, false, player.getRandom(), player.level().getGameTime()));
    }

    /** One tick of Bleach's own reveal: the next name when due, the landing after the last. */
    private static void flick(ServerPlayer player, Flicker f) {
        long now = player.level().getGameTime();
        if (now < f.next) {
            return;
        }
        ZanpakutoSpirit result = f.result;
        int n = CombatStats.SPIRIT_ROLL_FLICKERS;
        if (f.step >= n) {
            PLAYING.remove(player.getUUID());
            player.connection.send(new ClientboundSetTitlesAnimationPacket(0, CombatStats.SPIRIT_ROLL_RESULT_TICKS, 20));
            player.connection.send(new ClientboundSetSubtitleTextPacket(Component.translatable(KEY + "share", pct(result))
                    .withStyle(ChatFormatting.GRAY)));
            player.connection.send(new ClientboundSetTitleTextPacket(Component.literal(plainName(result))
                    .withStyle(ChatFormatting.BOLD).withColor(result.color())));
            sound(player, SoundEvents.AMETHYST_BLOCK_CHIME, 1f, 0.8f);
            sound(player, SoundEvents.TRIDENT_RETURN, 0.9f, 1.3f);
            landed(player, result);
            return;
        }
        // Any spirit but the last one shown; the name before the landing is never the result (no early give-away).
        ZanpakutoSpirit[] all = ZanpakutoSpirit.values();
        ZanpakutoSpirit shown;
        do {
            shown = all[f.random.nextInt(all.length)];
        } while (all.length > 2 && (shown == f.last || f.step == n - 1 && shown == result));
        f.last = shown;
        player.connection.send(new ClientboundSetTitleTextPacket(Component.literal(plainName(shown)).withColor(shown.color())));
        sound(player, SoundEvents.UI_BUTTON_CLICK.value(), 0.5f, 0.9f + 0.6f * f.step / n);
        int min = CombatStats.SPIRIT_ROLL_FLICKER_MIN_TICKS;
        int max = CombatStats.SPIRIT_ROLL_FLICKER_MAX_TICKS;
        f.next = now + min + Math.round((max - min) * (float) f.step * f.step / ((float) n * n));
        f.step++;
    }

    /** The reveal landed: the chat lines, and the roll counts as seen. */
    private static void landed(ServerPlayer player, ZanpakutoSpirit spirit) {
        PLAYING.remove(player.getUUID());
        if (player.hasDisconnected()) {
            return; // the flag stays: shown again at the next login
        }
        SoulData data = Progression.get(player);
        if (data.hasFlag(SoulData.FLAG_SPIRIT_UNSEEN)) {
            Progression.set(player, data.withoutFlag(SoulData.FLAG_SPIRIT_UNSEEN));
        }
        player.sendSystemMessage(Component.translatable(KEY + "result",
                Component.translatable(spirit.nameKey()).withColor(spirit.color()), pct(spirit)).withStyle(ChatFormatting.AQUA));
        player.sendSystemMessage(Component.translatable(KEY + "wake").withStyle(ChatFormatting.GRAY));
    }

    private static void sound(ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        Holder<SoundEvent> holder = BuiltInRegistries.SOUND_EVENT.wrapAsHolder(sound);
        player.connection.send(new ClientboundSoundPacket(holder, SoundSource.PLAYERS, player.getX(), player.getY(), player.getZ(),
                volume, pitch, player.getRandom().nextLong()));
    }

    private static String pct(ZanpakutoSpirit spirit) {
        return String.format(Locale.ROOT, "%.0f", share(spirit));
    }

    /**
     * The spirit's name in plain English for the reel and the title flicker (Upgrade Arsenal's reels are plain text, as
     * the role names are): the id's words capitalised, "no" kept small ("Sode no Shirayuki").
     */
    public static String plainName(ZanpakutoSpirit spirit) {
        StringBuilder out = new StringBuilder();
        for (String word : spirit.id().split("_")) {
            if (!out.isEmpty()) {
                out.append(' ');
            }
            out.append(word.equals("no") ? word : Character.toUpperCase(word.charAt(0)) + word.substring(1));
        }
        return out.toString();
    }

    /** The spirit's icon on the pack's reel: its Shikai item texture (32 x 32, drawn larger by the reel). */
    public static String icon(ZanpakutoSpirit spirit) {
        return "bleachmod:textures/item/" + spirit.itemId(ZanpakutoItem.SHIKAI) + ".png";
    }

    // ------------------------------------------------------------------ the Asauchi tooltip

    /**
     * From half the Imprint on, the owner's Asauchi whispers the name of the spirit it will become (the rolled one, or
     * the one a Name Slip fixed), then the spirit's old hint line. Inserted above the Jinzen hint. Client only.
     */
    private static void onTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        Player viewer = event.getEntity();
        if (viewer == null || !stack.is(CombatItems.ASAUCHI.get())
                || Imprint.get(stack) < CombatStats.imprintMax() * CombatStats.AFFINITY_HINT_SHARE) {
            return;
        }
        ZanpakutoSpirit spirit = SoulAffinity.foreseen(stack, viewer);
        if (spirit == null) {
            return;
        }
        List<Component> lines = event.getToolTip();
        int at = lines.size();
        for (int i = 0; i < lines.size(); i++) {
            if (lines.get(i).getContents() instanceof TranslatableContents t && t.getKey().equals("tooltip.bleachmod.jinzen_hint")) {
                at = i;
                break;
            }
        }
        lines.add(at, Component.translatable(spirit.hintKey()).withStyle(ChatFormatting.DARK_AQUA, ChatFormatting.ITALIC));
        lines.add(at, Component.translatable("tooltip.bleachmod.spirit_whisper",
                Component.translatable(spirit.nameKey()).withColor(spirit.color())).withStyle(ChatFormatting.DARK_AQUA, ChatFormatting.ITALIC));
    }
}
