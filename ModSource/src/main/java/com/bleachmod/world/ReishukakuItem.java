package com.bleachmod.world;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;

/** The spirit core orb. Used while standing on a Kakaku Cannon it forms the cannonball sphere (see {@link KakakuCannon}). */
public class ReishukakuItem extends Item {
    public ReishukakuItem(Item.Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer serverPlayer)) {
            return KakakuCannon.standsOnCannon(player) ? InteractionResult.SUCCESS : InteractionResult.PASS;
        }
        return KakakuCannon.tryCharge(serverPlayer) ? InteractionResult.SUCCESS_SERVER : InteractionResult.FAIL;
    }
}
