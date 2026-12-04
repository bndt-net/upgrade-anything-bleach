package com.bleachmod.quest;

import com.bleachmod.core.SpiritPressure;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;

/** The Soul Reaper's Handbook. Using it opens the quest screen on the client; the server gives the one-time latent Reiatsu. */
public class SoulHandbookItem extends Item {
    /** Set by the client quest code to open the screen. Stays a no-op on a dedicated server. */
    public static Runnable openBook = () -> { };

    public SoulHandbookItem(Item.Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (level.isClientSide()) {
            openBook.run();
        } else {
            SpiritPressure.onHandbookOpened(player); // first reading wakes a little latent Reiatsu, once
        }
        return InteractionResult.SUCCESS;
    }
}
