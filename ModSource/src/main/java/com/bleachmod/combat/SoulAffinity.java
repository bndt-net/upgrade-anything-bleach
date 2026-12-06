package com.bleachmod.combat;

import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import org.jspecify.annotations.Nullable;

import com.bleachmod.core.ModKeys;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.biome.Biome.Precipitation;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * What an Asauchi becomes (Design/Zanpakuto.md, "Which sword"): the spirit a Name Slip fixed on it, else its owner's
 * rolled spirit ({@link SpiritRoll}). Also the public hooks for the {@code /bleach spirit} command.
 *
 * <p>The Soul Affinity tallies (one per spirit, fed while the Imprint grows) are still kept on the stack, but since the
 * Zanpakuto roll they decide nothing; their hooks stay so the callers in other files need not change.
 */
public final class SoulAffinity {
    /** Recent Shunpo per player (game time), for Suzumebachi. */
    private static final Map<UUID, Long> LAST_SHUNPO = new HashMap<>();
    /** Plus souls already counted for Konso, so clicking a soul while it rises counts once. */
    private static final Set<UUID> KONSO_SEEN = new LinkedHashSet<>();
    private static final int KONSO_MEMORY = 256;

    // ------------------------------------------------------------------ public hooks (core command)

    /** Every spirit id, in table order. */
    public static List<String> spiritIds() {
        return Arrays.stream(ZanpakutoSpirit.values()).map(ZanpakutoSpirit::id).toList();
    }

    /**
     * An operator's {@code /bleach spirit}: makes {@code spiritId} the player's own spirit ({@link SpiritRoll#set}, no
     * reveal), and the spirit of the sword in their main hand if any. On an Asauchi it fixes the outcome (like a Name
     * Slip); on a grown Zanpakuto it stores the spirit and swaps the item to that spirit's item of the same form.
     * Returns false only if the id is unknown.
     */
    public static boolean setSpirit(ServerPlayer player, String spiritId) {
        ZanpakutoSpirit spirit = ZanpakutoSpirit.byId(spiritId);
        if (spirit == null) {
            return false;
        }
        SpiritRoll.set(player, spirit);
        Inventory inventory = player.getInventory();
        ItemStack held = player.getMainHandItem();
        if (held.is(CombatItems.ASAUCHI.get())) {
            held.set(CombatComponents.SPIRIT.get(), spirit.id());
            return true;
        }
        int form = ZanpakutoItem.formOf(held);
        if (form < 0) {
            return true;
        }
        ItemStack swapped = held.transmuteCopy(CombatItems.sword(spirit, form));
        swapped.set(CombatComponents.SPIRIT.get(), spirit.id());
        inventory.setItem(inventory.getSelectedSlot(), swapped);
        return true;
    }

    // ------------------------------------------------------------------ outcome

    /**
     * What this Asauchi becomes as {@code owner} completes it: the spirit fixed on the stack (a Name Slip, an operator),
     * else the owner's rolled spirit ({@link SpiritRoll#spiritFor}: rolled now if they have none yet). The tallies
     * decide nothing any more (Design/Zanpakuto.md, "Which sword"). Server only.
     */
    static ZanpakutoSpirit outcome(ItemStack asauchi, ServerPlayer owner) {
        ZanpakutoSpirit fixed = ZanpakutoSpirit.byId(asauchi.get(CombatComponents.SPIRIT.get()));
        return fixed != null ? fixed : SpiritRoll.spiritFor(owner);
    }

    /**
     * What the tooltip may tell {@code viewer} this Asauchi will become: the spirit fixed on the stack, else the viewer's
     * rolled spirit if the Asauchi is theirs. Null to say nothing (someone else's sword, or nothing rolled yet).
     */
    static @Nullable ZanpakutoSpirit foreseen(ItemStack asauchi, Player viewer) {
        if (!Imprint.isOwner(asauchi, viewer)) {
            return null;
        }
        ZanpakutoSpirit fixed = ZanpakutoSpirit.byId(asauchi.get(CombatComponents.SPIRIT.get()));
        return fixed != null ? fixed : SpiritRoll.of(viewer);
    }

    // ------------------------------------------------------------------ tallies (kept on the stack; they no longer pick the sword)

    static void add(ItemStack asauchi, ZanpakutoSpirit spirit, int amount) {
        if (amount <= 0 || !asauchi.is(CombatItems.ASAUCHI.get())) {
            return;
        }
        Map<String, Integer> tallies = new HashMap<>(asauchi.getOrDefault(CombatComponents.AFFINITY.get(), Map.of()));
        tallies.merge(spirit.id(), amount, (a, b) -> (int) Math.min(Integer.MAX_VALUE, (long) a + b));
        asauchi.set(CombatComponents.AFFINITY.get(), Map.copyOf(tallies));
    }

    /** A melee hit with the Asauchi on a hostile mob or Hollow. Call before the Imprint is added. */
    static void onHit(ServerPlayer player, ItemStack asauchi, LivingEntity target) {
        int n = CombatStats.AFFINITY_HIT;
        if (nightSky(player)) {
            add(asauchi, ZanpakutoSpirit.ZANGETSU, n);
        }
        if (cold(player)) {
            add(asauchi, ZanpakutoSpirit.HYORINMARU, n);
        }
        if (player.getHealth() >= player.getMaxHealth()) {
            add(asauchi, ZanpakutoSpirit.SENBONZAKURA, n);
        }
        if (player.getHealth() < player.getMaxHealth() / 2) {
            add(asauchi, ZanpakutoSpirit.ZABIMARU, n);
        }
        if (target.isOnFire() || player.isOnFire() || hot(player)) {
            add(asauchi, ZanpakutoSpirit.RYUJIN_JAKKA, n);
        }
        if (target instanceof Mob mob && mob.getTarget() != player) {
            add(asauchi, ZanpakutoSpirit.SHINSO, n);
        }
        Long shunpo = LAST_SHUNPO.get(player.getUUID());
        if (shunpo != null && player.level().getGameTime() - shunpo <= CombatStats.AFFINITY_SHUNPO_WINDOW) {
            add(asauchi, ZanpakutoSpirit.SUZUMEBACHI, n);
        }
    }

    /** A kill with the Asauchi. Call before the Imprint is added. */
    static void onKill(ServerPlayer player, ItemStack asauchi) {
        if (nightSky(player)) {
            add(asauchi, ZanpakutoSpirit.ZANGETSU, CombatStats.AFFINITY_HIT);
        }
        if (cold(player)) {
            add(asauchi, ZanpakutoSpirit.HYORINMARU, CombatStats.AFFINITY_HIT);
        }
    }

    /** One second of Jinzen with the Asauchi; {@code second} counts from 1 in this sitting. */
    static void onJinzenSecond(ItemStack asauchi, int second) {
        if (second > 0 && second % CombatStats.AFFINITY_JINZEN_SECONDS == 0) {
            add(asauchi, ZanpakutoSpirit.ZANGETSU, 1);
        }
    }

    /** Imprint fed from a Reishi Crystal or Tempering Stone. */
    static void onCatalyst(ItemStack asauchi, int amount) {
        add(asauchi, ZanpakutoSpirit.BENIHIME, amount);
    }

    static void onShunpo(ServerPlayer player) {
        LAST_SHUNPO.put(player.getUUID(), player.level().getGameTime());
    }

    /** Konso: the click on a Plus soul with a sword. Runs before the soul's own handler adds the Imprint. */
    static void onEntityInteract(PlayerInteractEvent.EntityInteract event) {
        Entity target = event.getTarget();
        if (!(event.getEntity() instanceof ServerPlayer player) || !target.isAlive()
                || !target.getType().builtInRegistryHolder().is(ModKeys.PLUS_SOULS)
                || !event.getItemStack().is(ModKeys.ZANPAKUTO)
                // A soul in Soul Society has already crossed over: Konso there earns nothing (Balance.md).
                || player.level().dimension() == ModKeys.SOUL_SOCIETY) {
            return;
        }
        if (!KONSO_SEEN.add(target.getUUID())) {
            return;
        }
        if (KONSO_SEEN.size() > KONSO_MEMORY) {
            KONSO_SEEN.remove(KONSO_SEEN.iterator().next());
        }
        int slot = Imprint.findOwned(player, false);
        if (slot >= 0) {
            add(player.getInventory().getItem(slot), ZanpakutoSpirit.SODE_NO_SHIRAYUKI, CombatStats.AFFINITY_KONSO);
        }
    }

    static void forget(Player player) {
        LAST_SHUNPO.remove(player.getUUID());
    }

    // ------------------------------------------------------------------ conditions

    private static boolean nightSky(ServerPlayer player) {
        ServerLevel level = player.level();
        return level.isDarkOutside() && level.canSeeSky(BlockPos.containing(player.getEyePosition()));
    }

    private static boolean cold(ServerPlayer player) {
        ServerLevel level = player.level();
        BlockPos feet = player.blockPosition();
        Biome biome = level.getBiome(feet).value();
        if (biome.coldEnoughToSnow(feet, level.getSeaLevel())) {
            return true;
        }
        if (level.precipitationAt(BlockPos.containing(player.getEyePosition())) != Precipitation.NONE) {
            return true;
        }
        BlockState at = level.getBlockState(feet);
        BlockState below = level.getBlockState(feet.below());
        return at.is(Blocks.SNOW) || at.is(Blocks.POWDER_SNOW) || below.is(Blocks.SNOW_BLOCK) || below.is(Blocks.POWDER_SNOW);
    }

    private static boolean hot(ServerPlayer player) {
        return player.level().getBiome(player.blockPosition()).value().getBaseTemperature() >= CombatStats.HOT_BIOME_TEMPERATURE;
    }

    private SoulAffinity() {
    }
}
