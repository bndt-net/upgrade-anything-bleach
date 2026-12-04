package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.NeutralMob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;

/** The memory replacer: a puff of smoke and every non-Hollow mob within 8 blocks forgets its target for 10 s. 20 uses. */
public class KikanshinkiItem extends Item {
    /** Mob UUID to the game time until which it may not take a target. */
    private static final Map<UUID, Long> FORGETTING = new HashMap<>();

    public KikanshinkiItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer serverPlayer) || !(level instanceof ServerLevel server)) {
            return InteractionResult.SUCCESS;
        }
        long until = server.getGameTime() + CombatStats.KIKANSHINKI_FORGET_TICKS;
        prune(server.getGameTime());
        double range = CombatStats.KIKANSHINKI_RANGE;
        for (Mob mob : server.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(range),
                m -> m.isAlive() && m.distanceTo(player) <= range && ModKeys.tierOf(m) == 0
                        && !m.getType().builtInRegistryHolder().is(ModKeys.HOLLOWS))) {
            FORGETTING.put(mob.getUUID(), until);
            mob.setTarget(null);
            mob.getBrain().eraseMemory(MemoryModuleType.ATTACK_TARGET);
            if (mob instanceof NeutralMob neutral) {
                neutral.stopBeingAngry();
            }
            server.sendParticles(ParticleTypes.POOF, mob.getX(), mob.getY(0.6), mob.getZ(), 6, 0.3, 0.3, 0.3, 0.02);
        }
        server.sendParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 1.2, player.getZ(), 30, 1.0, 0.6, 1.0, 0.03);
        level.playSound(null, player.blockPosition(), SoundEvents.PUFFER_FISH_BLOW_UP, player.getSoundSource(), 0.8f, 1.6f);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.kikanshinki_used"));
        player.getItemInHand(hand).hurtAndBreak(1, serverPlayer, hand);
        return InteractionResult.SUCCESS;
    }

    /** Keeps forgetful mobs from picking a target again until their time is up. */
    static void onChangeTarget(LivingChangeTargetEvent event) {
        LivingEntity mob = event.getEntity();
        if (FORGETTING.isEmpty() || event.getNewAboutToBeSetTarget() == null || mob.level().isClientSide()) {
            return;
        }
        Long until = FORGETTING.get(mob.getUUID());
        if (until == null) {
            return;
        }
        if (mob.level().getGameTime() < until) {
            event.setNewAboutToBeSetTarget(null);
        } else {
            FORGETTING.remove(mob.getUUID());
        }
    }

    private static void prune(long now) {
        for (Iterator<Long> it = FORGETTING.values().iterator(); it.hasNext(); ) {
            if (it.next() <= now) {
                it.remove();
            }
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        builder.accept(Component.translatable("tooltip.bleachmod.kikanshinki").withStyle(ChatFormatting.GRAY));
    }
}
