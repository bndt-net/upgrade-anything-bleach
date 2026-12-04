package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;

/**
 * The Rukongai merchant (Design/Expansion.md section 20), one per village, placed by the Structure lane by id
 * {@code bleachmod:rukongai_merchant}. Cannot be hurt. Sells seeds, food, Spirit Paper, bandages and building blocks for
 * Kan, and one rotating rare (a charm or a Name Slip) that changes every real day.
 */
public class MerchantEntity extends TraderEntity {
    public static final String ID = "rukongai_merchant";
    public static final float WIDTH = 0.6f, HEIGHT = 1.8f;

    /** Everyday stock: Kan price, item, count, uses per Minecraft day. */
    public static final List<Trade> STOCK = List.of(
            Trade.kan(4, "rice", 4, 16),
            Trade.kan(4, "soybeans", 4, 16),
            Trade.kan(4, "azuki_beans", 4, 16),
            Trade.kan(4, "daikon", 2, 16),
            Trade.kan(5, "tea_leaves", 4, 16),
            Trade.kan(3, "onigiri", 2, 16),
            Trade.kan(4, "dango", 2, 16),
            Trade.kan(5, "miso_soup", 1, 12),
            Trade.kan(6, "mochi", 2, 12),
            Trade.kan(8, "spirit_paper", 4, 12),
            Trade.kan(6, "bandage", 3, 12),
            Trade.kan(8, "rukon_planks", 16, 8),
            Trade.kan(8, "tatami", 4, 8),
            Trade.kan(6, "paper_lantern", 2, 8),
            Trade.kan(6, "shoji_door", 1, 8));

    public MerchantEntity(EntityType<? extends MerchantEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected List<Trade> trades() {
        List<Trade> out = new ArrayList<>(STOCK);
        String rare = KanStats.MERCHANT_RARES[(int) Math.floorMod(KanStats.realDay(), (long) KanStats.MERCHANT_RARES.length)];
        out.add(Trade.kan(KanStats.MERCHANT_RARE_PRICE, rare, 1, 1));
        return out;
    }

    @Override
    public String modelKey() {
        return ID;
    }
}
