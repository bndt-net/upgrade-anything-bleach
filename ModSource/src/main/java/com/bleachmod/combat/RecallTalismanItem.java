package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;

import com.bleachmod.BleachMod;

import net.minecraft.ChatFormatting;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.Vec3;

/**
 * Recall Talisman (Design/Expansion.md section 9.3). Sneak + use binds it to where you stand (any dimension). Use: hold
 * still for 4 s and it returns you there, then burns away. Not in the Dangai, nor within 16 blocks of an Espada or a
 * captain who is fighting. Neither bound nor used in a sealed world (Upgrade Arsenal arcs) or within 16 blocks of a boss.
 */
public class RecallTalismanItem extends ArtifactItem {
    private static final Identifier DANGAI = BleachMod.id("dangai");
    private static final String ESPADA_PREFIX = "espada_";
    private static final String CAPTAIN_PREFIX = "captain_";
    /** Where each player began the recall, to tell whether they moved. */
    private static final Map<UUID, Vec3> STARTS = new HashMap<>();

    public RecallTalismanItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.isShiftKeyDown()) {
            if (player instanceof ServerPlayer serverPlayer) {
                if (refusedHere(serverPlayer, "message.bleachmod.recall.bind_boss")) {
                    return InteractionResult.FAIL;
                }
                stack.set(CombatComponents.RECALL_POINT.get(), GlobalPos.of(level.dimension(), player.blockPosition().immutable()));
                serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.recall.bound"));
                level.playSound(null, player.blockPosition(), SoundEvents.BOOK_PAGE_TURN, player.getSoundSource(), 1f, 0.8f);
            }
            return InteractionResult.SUCCESS;
        }
        if (!stack.has(CombatComponents.RECALL_POINT.get())) {
            if (player instanceof ServerPlayer serverPlayer) {
                serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.recall.unbound"));
            }
            return InteractionResult.FAIL;
        }
        if (player instanceof ServerPlayer serverPlayer && refused(serverPlayer)) {
            return InteractionResult.FAIL;
        }
        STARTS.put(player.getUUID(), player.position());
        player.startUsingItem(hand);
        return InteractionResult.CONSUME;
    }

    @Override
    public int getUseDuration(ItemStack stack, LivingEntity user) {
        return CombatStats.RECALL_TICKS;
    }

    @Override
    public ItemUseAnimation getUseAnimation(ItemStack stack) {
        return ItemUseAnimation.BOW;
    }

    @Override
    public void onUseTick(Level level, LivingEntity user, ItemStack stack, int ticksRemaining) {
        if (!(user instanceof ServerPlayer player) || !(level instanceof ServerLevel server)) {
            return;
        }
        Vec3 start = STARTS.get(player.getUUID());
        if (start == null || start.distanceTo(player.position()) > CombatStats.RECALL_STILL_DISTANCE) {
            STARTS.remove(player.getUUID());
            player.stopUsingItem();
            player.sendOverlayMessage(Component.translatable("message.bleachmod.recall.moved"));
            return;
        }
        if (ticksRemaining % 5 == 0) {
            server.sendParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 1, player.getZ(), 4, 0.4, 0.8, 0.4, 0.01);
        }
    }

    @Override
    public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity user) {
        if (!(user instanceof ServerPlayer player) || !(level instanceof ServerLevel)) {
            return stack;
        }
        Vec3 start = STARTS.remove(player.getUUID());
        GlobalPos point = stack.get(CombatComponents.RECALL_POINT.get());
        if (start == null || point == null || refused(player)) {
            return stack;
        }
        ServerLevel target = player.level().getServer().getLevel(point.dimension());
        if (target == null) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.recall.lost"));
            return stack;
        }
        player.level().sendParticles(ParticleTypes.REVERSE_PORTAL, player.getX(), player.getY() + 1, player.getZ(), 40, 0.4, 0.8, 0.4, 0.05);
        player.teleport(new TeleportTransition(target, Vec3.atBottomCenterOf(point.pos()), Vec3.ZERO, player.getYRot(), player.getXRot(),
                TeleportTransition.DO_NOTHING));
        player.resetFallDistance();
        target.playSound(null, point.pos(), SoundEvents.ENDERMAN_TELEPORT, player.getSoundSource(), 0.8f, 1.2f);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.recall.done"));
        stack.consume(1, player);
        return stack;
    }

    @Override
    public boolean releaseUsing(ItemStack stack, Level level, LivingEntity user, int remainingTime) {
        STARTS.remove(user.getUUID());
        return false;
    }

    /**
     * Binding or recalling is refused in a sealed world (an Upgrade Arsenal arc, {@code Travel.sealed}) and within
     * {@link CombatStats#RECALL_FIGHT_RANGE} of a living boss ({@code SpiritPressure.isBoss}): says why ({@code bossKey}
     * for the boss) and returns true.
     */
    private static boolean refusedHere(ServerPlayer player, String bossKey) {
        if (com.bleachmod.world.Travel.sealed(player.level())) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.recall.sealed"));
            return true;
        }
        double range = CombatStats.RECALL_FIGHT_RANGE;
        boolean boss = !player.level().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range),
                e -> e.isAlive() && e.distanceTo(player) <= range && com.bleachmod.core.SpiritPressure.isBoss(e)).isEmpty();
        if (boss) {
            player.sendOverlayMessage(Component.translatable(bossKey).withStyle(ChatFormatting.RED));
        }
        return boss;
    }

    /** Dangai, a sealed world, a boss nearby, or an Espada or captain in a fight nearby: says why and returns true. */
    private static boolean refused(ServerPlayer player) {
        if (DANGAI.equals(player.level().dimension().identifier())) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.recall.dangai"));
            return true;
        }
        if (refusedHere(player, "message.bleachmod.recall.fight")) {
            return true;
        }
        double range = CombatStats.RECALL_FIGHT_RANGE;
        boolean fight = !player.level().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(range), mob -> {
            if (!mob.isAlive() || mob.getTarget() == null || mob.distanceTo(player) > range) {
                return false;
            }
            Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(mob.getType());
            return id != null && BleachMod.MODID.equals(id.getNamespace())
                    && (id.getPath().startsWith(ESPADA_PREFIX) || id.getPath().startsWith(CAPTAIN_PREFIX));
        }).isEmpty();
        if (fight) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.recall.fight").withStyle(ChatFormatting.RED));
        }
        return fight;
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        super.appendHoverText(stack, context, display, builder, flag);
        GlobalPos point = stack.get(CombatComponents.RECALL_POINT.get());
        if (point != null) {
            builder.accept(Component.translatable("tooltip.bleachmod.recall_point", point.pos().getX(), point.pos().getY(), point.pos().getZ(),
                    point.dimension().identifier().toString()).withStyle(ChatFormatting.DARK_AQUA));
        }
    }
}
