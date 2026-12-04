package com.bleachmod.combat;

import java.util.function.Consumer;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PostSpawnProcessor;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Places a {@link TrainingDummy}, the way the vanilla armour stand item places a stand. */
public class TrainingDummyItem extends Item {
    public TrainingDummyItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        if (context.getClickedFace() == Direction.DOWN) {
            return InteractionResult.FAIL;
        }
        Level level = context.getLevel();
        BlockPos pos = new BlockPlaceContext(context).getClickedPos();
        ItemStack stack = context.getItemInHand();
        EntityType<TrainingDummy> type = CombatEntities.TRAINING_DUMMY.get();
        Vec3 at = Vec3.atBottomCenterOf(pos);
        AABB box = type.getDimensions().makeBoundingBox(at.x(), at.y(), at.z());
        if (!level.noCollision(null, box) || !level.getEntities(null, box).isEmpty()) {
            return InteractionResult.FAIL;
        }
        if (level instanceof ServerLevel server) {
            PostSpawnProcessor<TrainingDummy> config = EntityType.createDefaultStackConfig(server, stack, context.getPlayer());
            TrainingDummy dummy = type.create(server, config, pos, EntitySpawnReason.SPAWN_ITEM_USE, true, true);
            if (dummy == null) {
                return InteractionResult.FAIL;
            }
            float yRot = Mth.floor((Mth.wrapDegrees(context.getRotation() - 180.0F) + 22.5F) / 45.0F) * 45.0F;
            dummy.snapTo(dummy.getX(), dummy.getY(), dummy.getZ(), yRot, 0.0F);
            dummy.setShowArms(true);
            server.addFreshEntityWithPassengers(dummy);
            level.playSound(null, dummy.getX(), dummy.getY(), dummy.getZ(), SoundEvents.ARMOR_STAND_PLACE, SoundSource.BLOCKS, 0.75F, 0.8F);
            dummy.gameEvent(GameEvent.ENTITY_PLACE, context.getPlayer());
        }
        stack.shrink(1);
        return InteractionResult.SUCCESS;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.training_dummy").withStyle(ChatFormatting.GRAY));
        builder.accept(Component.translatable("tooltip.bleachmod.training_dummy_pickup").withStyle(ChatFormatting.DARK_GRAY));
    }
}
