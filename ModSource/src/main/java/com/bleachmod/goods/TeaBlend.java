package com.bleachmod.goods;

import java.util.Comparator;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * The five tea blends of the teapot (Design/Expansion.md 23.1): which leaves steep into which cup, and what a cup does.
 * Reiatsu goes through the goods' food hooks ({@link GoodsEvents#addReiatsu}, {@link GoodsEvents#startTeaRegen}). A
 * stewed (over-steeped) cup applies the weaker form ({@code full = false}). Server side.
 */
public enum TeaBlend {
    GREEN("green"),
    HOJICHA("hojicha"),
    KAKINOHA("kakinoha"),
    LUNAR("lunar"),
    MEDICINAL("medicinal");

    public final String id;

    TeaBlend(String id) {
        this.id = id;
    }

    public static @Nullable TeaBlend byId(@Nullable String id) {
        for (TeaBlend blend : values()) {
            if (blend.id.equals(id)) {
                return blend;
            }
        }
        return null;
    }

    /** The leaves that steep into this blend. The moon lily leaves exist only while the World lane's moon lily does. */
    public Item leaves() {
        return switch (this) {
            case GREEN -> GoodsItems.DRIED_TEA.get();
            case HOJICHA -> GoodsItems.ROASTED_TEA.get();
            case KAKINOHA -> GoodsItems.DRIED_PERSIMMON_LEAVES.get();
            case LUNAR -> GoodsItems.LUNAR_TEA_LEAVES.get();
            case MEDICINAL -> GoodsItems.DRIED_HEALING_HERB.get();
        };
    }

    /** The full cup poured from a ready pot of this blend. */
    public Item cup() {
        return switch (this) {
            case GREEN -> GoodsItems.CUP_OF_GREEN_TEA.get();
            case HOJICHA -> GoodsItems.CUP_OF_HOJICHA.get();
            case KAKINOHA -> GoodsItems.CUP_OF_KAKINOHA_TEA.get();
            case LUNAR -> GoodsItems.CUP_OF_LUNAR_TEA.get();
            case MEDICINAL -> GoodsItems.CUP_OF_MEDICINAL_TEA.get();
        };
    }

    /** The blend these leaves steep into, or null if the stack is not tea leaves. */
    public static @Nullable TeaBlend ofLeaves(ItemStack stack) {
        for (TeaBlend blend : values()) {
            if (stack.is(blend.leaves())) {
                return blend;
            }
        }
        return null;
    }

    /** What drinking a cup of this blend does. {@code full} is false for a stewed cup. */
    public void apply(ServerPlayer player, boolean full) {
        switch (this) {
            case GREEN -> {
                if (full) {
                    GoodsEvents.addReiatsu(player, GoodsStats.SENCHA_REIATSU);
                }
                GoodsEvents.startTeaRegen(player, scaled(GoodsStats.SENCHA_REGEN_BONUS, full), scaled(GoodsStats.SENCHA_SECONDS, full));
            }
            case HOJICHA -> GoodsEvents.startWarmth(player, scaled(GoodsStats.HOJICHA_WARMTH_SECONDS, full));
            case KAKINOHA -> {
                clearWorstHarmful(player);
                if (full) {
                    player.addEffect(new MobEffectInstance(MobEffects.HEALTH_BOOST, GoodsStats.KAKINOHA_HEALTH_BOOST_TICKS, 0));
                }
            }
            case LUNAR -> {
                GoodsEvents.addReiatsu(player, scaled(GoodsStats.LUNAR_POT_REIATSU, full));
                GoodsEvents.startTeaRegen(player, scaled(GoodsStats.LUNAR_REGEN_BONUS, full), scaled(GoodsStats.LUNAR_SECONDS, full));
                if (full) {
                    player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, GoodsStats.LUNAR_NIGHT_VISION_TICKS, 0));
                }
            }
            case MEDICINAL -> {
                player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, scaled(GoodsStats.MEDICINAL_REGENERATION_TICKS, full), 0));
                if (full) {
                    player.removeEffect(MobEffects.POISON);
                }
            }
        }
    }

    private static float scaled(float value, boolean full) {
        return full ? value : value * GoodsStats.BITTER_STRENGTH;
    }

    private static int scaled(int value, boolean full) {
        return full ? value : Math.round(value * GoodsStats.BITTER_STRENGTH);
    }

    /** Removes the harmful effect with the most time left (an endless one counts as the most). */
    private static void clearWorstHarmful(ServerPlayer player) {
        player.getActiveEffects().stream()
                .filter(e -> e.getEffect().value().getCategory() == MobEffectCategory.HARMFUL)
                .max(Comparator.comparingInt(e -> e.isInfiniteDuration() ? Integer.MAX_VALUE : e.getDuration()))
                .ifPresent(e -> player.removeEffect(e.getEffect()));
    }

    /** Translation key of the blend's name, for tooltips. */
    public String nameKey() {
        return "tea_blend." + BleachMod.MODID + "." + this.id;
    }
}
