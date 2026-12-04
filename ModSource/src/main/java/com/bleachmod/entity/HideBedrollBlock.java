package com.bleachmod.entity;

import java.util.Optional;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.attribute.BedRule;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.StrawBedBlock;

/**
 * Adjuchas hide bedroll (Design/Expansion.md section 13.1): a two-block bedroll built on the 26.3 straw bed (same shape
 * and model layout). Sleep anywhere it is dark (in every dimension, no explosions), it never sets the respawn point,
 * and unlike the straw bed it is not used up when you get up.
 */
public class HideBedrollBlock extends StrawBedBlock {
    private static final BedRule RULE = new BedRule(BedRule.Rule.WHEN_DARK, BedRule.Rule.NEVER, false, false,
            Optional.of(Component.translatable("block.minecraft.bed.no_sleep")));

    public HideBedrollBlock(Properties properties) {
        super(properties);
    }

    @Override
    public BedRule getBedRule(Level level, BlockPos pos) {
        return RULE;
    }
}
