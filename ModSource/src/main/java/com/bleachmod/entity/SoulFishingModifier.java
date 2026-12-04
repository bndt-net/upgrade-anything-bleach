package com.bleachmod.entity;

import java.util.Optional;

import com.bleachmod.core.ModKeys;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.core.Holder;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.neoforged.neoforge.common.loot.IGlobalLootModifier;
import net.neoforged.neoforge.common.loot.LootModifier;

/**
 * Fishing in Soul Society (Design/HollowRoster.md, "Fish"): the Sweetfish (weight 60) and the Spirit Koi (weight 15)
 * join the vanilla fish pool (cod 60, salmon 25, tropical fish 2, pufferfish 13). The json in
 * data/bleachmod/loot_modifiers/soul_society_fish.json limits it to the {@code minecraft:gameplay/fishing} table; this
 * class limits it to Soul Society.
 *
 * <p>A catch from the fish pool is always exactly one of the four vanilla fish (the junk and treasure pools never give
 * them), so replacing that fish with a Sweetfish with chance 60/175 and with a Spirit Koi with chance 15/175 gives
 * exactly the odds of one pool holding all six entries, and leaves junk, treasure and Luck of the Sea untouched.
 */
public final class SoulFishingModifier extends LootModifier {
    public static final MapCodec<SoulFishingModifier> CODEC = RecordCodecBuilder.mapCodec(inst -> codecStart(inst).apply(inst, SoulFishingModifier::new));

    public SoulFishingModifier(Optional<Holder<LootItemCondition>> condition, int priority) {
        super(condition, priority);
    }

    @Override
    protected ObjectArrayList<ItemStack> doApply(ObjectArrayList<ItemStack> generatedLoot, LootContext context) {
        if (context.getLevel().dimension() != ModKeys.SOUL_SOCIETY) return generatedLoot;
        int total = WildlifeStats.VANILLA_FISH_WEIGHT + WildlifeStats.FISHING_AYU_WEIGHT + WildlifeStats.FISHING_KOI_WEIGHT;
        RandomSource random = context.getRandom();
        for (int i = 0; i < generatedLoot.size(); i++) {
            ItemStack stack = generatedLoot.get(i);
            if (!isVanillaFish(stack)) continue;
            int roll = random.nextInt(total);
            if (roll < WildlifeStats.FISHING_AYU_WEIGHT) {
                generatedLoot.set(i, new ItemStack(Wildlife.RUKON_AYU_ITEM.get(), stack.getCount()));
            } else if (roll < WildlifeStats.FISHING_AYU_WEIGHT + WildlifeStats.FISHING_KOI_WEIGHT) {
                generatedLoot.set(i, new ItemStack(Wildlife.SPIRIT_KOI_ITEM.get(), stack.getCount()));
            }
        }
        return generatedLoot;
    }

    private static boolean isVanillaFish(ItemStack stack) {
        return stack.is(Items.COD) || stack.is(Items.SALMON) || stack.is(Items.TROPICAL_FISH) || stack.is(Items.PUFFERFISH);
    }

    @Override
    public MapCodec<? extends IGlobalLootModifier> codec() {
        return CODEC;
    }
}
