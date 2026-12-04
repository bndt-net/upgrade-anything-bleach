package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.phys.Vec3;

/**
 * Kan, the currency (Design/Expansion.md section 20): coins, strings (9 coins) and ingots (9 strings). No wallet: Kan
 * is items. Helpers to count, pay, hand out, drop and price Kan. Server side.
 */
public final class Kan {
    private Kan() {
    }

    /** Kan value of one item of this stack's kind (0 if it is not Kan). */
    public static int unitValue(ItemStack stack) {
        if (stack.is(ExpansionInit.KAN_COIN.get())) return 1;
        if (stack.is(ExpansionInit.KAN_STRING.get())) return KanStats.COINS_PER_STRING;
        if (stack.is(ExpansionInit.KAN_INGOT.get())) return KanStats.COINS_PER_INGOT;
        return 0;
    }

    /** All the Kan a player carries. */
    public static int count(Player player) {
        int total = 0;
        var inv = player.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            total += unitValue(s) * s.getCount();
        }
        return total;
    }

    /** Takes {@code amount} Kan from the player, smallest pieces first, giving change. False (nothing taken) if too poor. */
    public static boolean take(ServerPlayer player, int amount) {
        if (amount <= 0) return true;
        if (count(player) < amount) return false;
        int left = amount;
        var inv = player.getInventory();
        for (int unit : new int[] {1, KanStats.COINS_PER_STRING, KanStats.COINS_PER_INGOT}) {
            for (int i = 0; i < inv.getContainerSize() && left > 0; i++) {
                ItemStack s = inv.getItem(i);
                if (unitValue(s) != unit) continue;
                int need = (left + unit - 1) / unit;
                int used = Math.min(need, s.getCount());
                s.shrink(used);
                left -= used * unit;
            }
        }
        if (left < 0) give(player, -left); // change
        inv.setChanged();
        return true;
    }

    /** Stacks worth exactly {@code amount}: ingots, strings, coins. */
    public static List<ItemStack> stacks(int amount) {
        List<ItemStack> out = new ArrayList<>();
        int ingots = amount / KanStats.COINS_PER_INGOT;
        int rest = amount % KanStats.COINS_PER_INGOT;
        add(out, ExpansionInit.KAN_INGOT.get(), ingots);
        add(out, ExpansionInit.KAN_STRING.get(), rest / KanStats.COINS_PER_STRING);
        add(out, ExpansionInit.KAN_COIN.get(), rest % KanStats.COINS_PER_STRING);
        return out;
    }

    private static void add(List<ItemStack> out, Item item, int count) {
        while (count > 0) {
            int n = Math.min(count, 64);
            out.add(new ItemStack(item, n));
            count -= n;
        }
    }

    /**
     * One stack worth about {@code amount} (never more): coins up to 64, else strings, else ingots. For trade results;
     * TraderEntity.notifyTrade hands over the rest so a Kan payout is always exact.
     */
    public static ItemStack single(int amount) {
        if (amount <= 64) return new ItemStack(ExpansionInit.KAN_COIN.get(), Math.max(1, amount));
        if (amount / KanStats.COINS_PER_STRING <= 64) return new ItemStack(ExpansionInit.KAN_STRING.get(), amount / KanStats.COINS_PER_STRING);
        return new ItemStack(ExpansionInit.KAN_INGOT.get(), Math.min(64, amount / KanStats.COINS_PER_INGOT));
    }

    /** Into the inventory; what does not fit drops at the player's feet. */
    public static void give(ServerPlayer player, int amount) {
        for (ItemStack s : stacks(amount)) {
            if (!player.getInventory().add(s) && !s.isEmpty()) player.spawnAtLocation((ServerLevel) player.level(), s);
        }
    }

    /** Drops {@code amount} Kan as item entities at a spot. */
    public static void drop(ServerLevel level, Vec3 at, int amount) {
        for (ItemStack s : stacks(amount)) {
            ItemEntity e = new ItemEntity(level, at.x, at.y, at.z, s);
            e.setDefaultPickUpDelay();
            level.addFreshEntity(e);
        }
    }

    /**
     * A Kan price as merchant costs: coins up to 64; else strings (+ coins); else ingots (+ strings, rounded up so the
     * price is never undercut).
     */
    public static ItemCost[] cost(int price) {
        price = Math.max(1, price);
        if (price <= 64) return new ItemCost[] {new ItemCost(ExpansionInit.KAN_COIN.get(), price), null};
        if (price <= 64 * KanStats.COINS_PER_STRING) {
            int strings = price / KanStats.COINS_PER_STRING, coins = price % KanStats.COINS_PER_STRING;
            return new ItemCost[] {new ItemCost(ExpansionInit.KAN_STRING.get(), strings),
                    coins > 0 ? new ItemCost(ExpansionInit.KAN_COIN.get(), coins) : null};
        }
        int ingots = Math.min(64, price / KanStats.COINS_PER_INGOT);
        int strings = (price - ingots * KanStats.COINS_PER_INGOT + KanStats.COINS_PER_STRING - 1) / KanStats.COINS_PER_STRING;
        return new ItemCost[] {new ItemCost(ExpansionInit.KAN_INGOT.get(), ingots),
                strings > 0 ? new ItemCost(ExpansionInit.KAN_STRING.get(), Math.min(64, strings)) : null};
    }

    static Optional<ItemCost> opt(ItemCost c) {
        return Optional.ofNullable(c);
    }
}
