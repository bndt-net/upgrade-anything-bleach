package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;

/**
 * Kisuke Urahara (Design/Expansion.md sections 5 and 20): stands behind the counter of the Urahara Shop, never hostile,
 * cannot be hurt, and trades Hollow drops through the vanilla merchant screen. Every counter trade also has a Kan price
 * (its item cost's value x {@link KanStats#URAHARA_MARKUP}), and he buys Hollow materials for Kan at
 * {@link KanStats#URAHARA_BUY_RATE}. Stock refills each Minecraft day; rows whose item is not registered are left out.
 */
public class UraharaEntity extends TraderEntity {
    public static final String ID = "urahara";
    /** Hitbox and spiritual pressure rating (Design/Expansion.md). */
    public static final float WIDTH = 0.6f, HEIGHT = 1.95f;
    public static final int PRESSURE = 80;

    /** The counter, item prices (Design/Expansion.md sections 5, 8 and 18). */
    public static final List<Trade> COUNTER = List.of(
            Trade.of("hollow_fragment", 6, "reishi_crystal", 2, 8),
            Trade.of("hollow_fragment", 4, "soul_candy", 3, 8),
            Trade.of("hollow_fragment", 10, "kikanshinki", 1, 2),
            Trade.of("hollow_fragment", 8, "candy_jar", 1, 2),
            Trade.of("hollow_fragment", 12, "reishi_crystal", 1, "bone_charm", 1, 1),
            Trade.of("menos_shard", 3, "garganta_shard", 1, 3),
            Trade.of("menos_shard", 5, "spirit_thread", 2, 4),
            Trade.of("menos_shard", 8, "converter_core", 1, 1),
            Trade.of("menos_shard", 6, "reishi_crystal", 4, "reishi_ward", 1, 1),
            Trade.of("adjuchas_fang", 2, "tempering_stone", 1, 2),
            Trade.of("adjuchas_fang", 4, "name_slip", 1, 1),
            Trade.of("adjuchas_fang", 6, "hell_butterfly", 1, 1),
            Trade.of("vasto_core", 1, "soul_chain_link", 1, 1),
            Trade.of("vasto_core", 1, "gigai_charm", 1, 1),
            Trade.of("vasto_core", 2, "tenshintai", 1, 1),
            // Mod soul pill (section 18): 3 Vasto-tier or 12 Adjuchas-tier drops.
            Trade.of("vasto_core", 3, "mod_soul_pill", 1, 1),
            Trade.of("adjuchas_fang", 12, "mod_soul_pill", 1, 1));

    /** Everything he offers: each counter row followed by its Kan price, then what he buys for Kan. */
    public static final List<Trade> TRADES = build();

    public UraharaEntity(EntityType<? extends UraharaEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder attributes() {
        return TraderEntity.attributes();
    }

    private static List<Trade> build() {
        List<Trade> out = new ArrayList<>();
        for (Trade t : COUNTER) {
            out.add(t);
            out.add(Trade.kan(kanPrice(t), t.result(), t.resultCount(), t.perDay()));
        }
        addBuyRows(out, KanStats.URAHARA_BUY_RATE);
        return List.copyOf(out);
    }

    /** Kan price of an item-priced row: the value of its costs times the mark-up, rounded up. */
    static int kanPrice(Trade t) {
        double v = value(t.costA()) * t.countA() + (t.costB() == null ? 0 : value(t.costB()) * t.countB());
        return (int) Math.ceil(v * KanStats.URAHARA_MARKUP);
    }

    private static int value(String id) {
        return KanStats.VALUE.getOrDefault(id, 1);
    }

    /** "Buys Hollow materials for Kan" rows at a rate (share of the material's value). */
    static void addBuyRows(List<Trade> out, double rate) {
        for (int i = 0; i < KanStats.BUY_ITEMS.length; i++) {
            String id = KanStats.BUY_ITEMS[i];
            int lot = KanStats.BUY_LOTS[i];
            int pay = Math.max(1, (int) Math.floor(value(id) * lot * rate));
            out.add(Trade.buy(id, lot, pay, KanStats.BUY_PER_DAY));
        }
    }

    @Override
    protected List<Trade> trades() {
        return TRADES;
    }

    @Override
    public String modelKey() {
        return ID;
    }
}
