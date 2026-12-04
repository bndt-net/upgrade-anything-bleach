package com.bleachmod.goods;

import java.util.List;
import java.util.function.Consumer;

import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/**
 * The Soul Reaper's phone. Use: a chat line naming the nearest Hollow within 96 blocks, its class, distance and compass
 * direction. The 5 s cooldown is the item's use-cooldown component.
 */
public class DenreishinkiItem extends Item {
    private static final String[] DIRECTIONS = {"south", "south_west", "west", "north_west", "north", "north_east", "east", "south_east"};

    public DenreishinkiItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (player instanceof ServerPlayer serverPlayer) {
            report(serverPlayer);
        }
        level.playSound(player, player.getX(), player.getY(), player.getZ(), SoundEvents.NOTE_BLOCK_BIT.value(), SoundSource.PLAYERS, 0.6f, 1.8f);
        return InteractionResult.SUCCESS;
    }

    private static void report(ServerPlayer player) {
        double range = GoodsStats.DENREISHINKI_RANGE;
        List<LivingEntity> hollows = player.level().getEntitiesOfClass(LivingEntity.class, new AABB(player.blockPosition()).inflate(range),
                e -> e.isAlive() && e.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS) && e.distanceToSqr(player) <= range * range);
        LivingEntity nearest = null;
        double best = Double.MAX_VALUE;
        for (LivingEntity e : hollows) {
            double d = e.distanceToSqr(player);
            if (d < best) {
                best = d;
                nearest = e;
            }
        }
        if (nearest == null) {
            player.sendSystemMessage(Component.translatable("message.bleachmod.denreishinki.none", (int) range).withStyle(ChatFormatting.GRAY));
            return;
        }
        double dx = nearest.getX() - player.getX();
        double dz = nearest.getZ() - player.getZ();
        // Yaw convention: 0 = south (+z), 90 = west (-x).
        double yaw = Math.toDegrees(Math.atan2(-dx, dz));
        int octant = Math.floorMod((int) Math.round(yaw / 45.0), 8);
        int tier = Math.max(1, ModKeys.tierOf(nearest));
        player.sendSystemMessage(Component.translatable("message.bleachmod.denreishinki.found",
                nearest.getType().getDescription(),
                Component.translatable("message.bleachmod.denreishinki.tier_" + tier),
                (int) Math.round(Math.sqrt(best)),
                Component.translatable("message.bleachmod.direction." + DIRECTIONS[octant])).withStyle(ChatFormatting.RED));
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.denreishinki", (int) GoodsStats.DENREISHINKI_RANGE).withStyle(ChatFormatting.GRAY));
    }
}
