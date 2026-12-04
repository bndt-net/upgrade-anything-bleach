package com.bleachmod.combat;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * The Ritual of Surrender (Design/Expansion.md section 8), the only way to give up a sword: kneel (sneak) on a
 * Reforging Pool, or inside a ring of 4 Spirit Lanterns, holding the sword, and hold use for 10 seconds. The sword
 * dissolves into a blank Asauchi bound to the player; Imprint and Soul Affinity are gone, all Reiatsu is spent,
 * Weakness for 5 minutes, and {@code Progression.surrenderSword} clears that sword's Shikai and Bankai flags.
 * The blocks are found by id ({@code bleachmod:reforging_pool}, {@code bleachmod:spirit_lantern}).
 */
final class Surrender {
    private static final Identifier POOL = BleachMod.id("reforging_pool");
    private static final Identifier LANTERN = BleachMod.id("spirit_lantern");
    private static final int SECOND = 20;
    /** Players whose current hold-use is the ritual rather than Jinzen. Server side only. */
    private static final Set<UUID> ACTIVE = new HashSet<>();

    /** True if the player kneels at a place of surrender. */
    static boolean atAltar(Player player) {
        Level level = player.level();
        BlockPos feet = player.blockPosition();
        return is(level, feet, POOL) || is(level, feet.below(), POOL) || lanternRing(level, feet);
    }

    private static boolean is(net.minecraft.world.level.BlockGetter level, BlockPos pos, Identifier id) {
        return id.equals(BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos).getBlock()));
    }

    /** At least one Spirit Lantern in each quarter around the player, 4 in all, within the radius. */
    private static boolean lanternRing(net.minecraft.world.level.BlockGetter level, BlockPos centre) {
        Ring ring = ring(level, centre);
        return ring.found() >= CombatStats.SURRENDER_LANTERNS && ring.quarters() == QUARTERS;
    }

    private static final int QUARTERS = 4;

    /** Spirit Lanterns found around a spot and how many of the four quarters hold one. */
    private record Ring(int found, int quarters) {
    }

    private static Ring ring(net.minecraft.world.level.BlockGetter level, BlockPos centre) {
        int r = CombatStats.SURRENDER_LANTERN_RADIUS;
        boolean[] quarter = new boolean[QUARTERS];
        int found = 0;
        for (BlockPos pos : BlockPos.betweenClosed(centre.offset(-r, -1, -r), centre.offset(r, 2, r))) {
            int dx = pos.getX() - centre.getX();
            int dz = pos.getZ() - centre.getZ();
            if ((dx == 0 && dz == 0) || !is(level, pos, LANTERN)) {
                continue;
            }
            found++;
            quarter[(dx >= 0 ? 0 : 1) + (dz >= 0 ? 0 : 2)] = true;
        }
        int quarters = 0;
        for (boolean q : quarter) {
            quarters += q ? 1 : 0;
        }
        return new Ring(found, quarters);
    }

    /** Last time each player was told their ring is incomplete (game time), so meditating near lanterns does not spam. */
    private static final java.util.Map<UUID, Long> TOLD = new java.util.HashMap<>();

    /**
     * Called when a sneak-use is not a ritual: if Spirit Lanterns stand near but do not make a ring, say what is missing
     * (the player may be trying the ritual). Server side; at most once per {@link CombatStats#SURRENDER_HINT_TICKS}.
     */
    static void hintIncompleteRing(ServerPlayer player) {
        Ring ring = ring(player.level(), player.blockPosition());
        if (ring.found() == 0) {
            return;
        }
        long now = player.level().getGameTime();
        Long last = TOLD.get(player.getUUID());
        if (last != null && now - last < CombatStats.SURRENDER_HINT_TICKS && now >= last) {
            return;
        }
        TOLD.put(player.getUUID(), now);
        player.sendSystemMessage(Component.translatable("message.bleachmod.surrender.ring_incomplete", ring.quarters(), QUARTERS,
                CombatStats.SURRENDER_LANTERN_RADIUS).withStyle(ChatFormatting.GRAY));
    }

    /**
     * The handbook page: one example ring, a lantern {@link CombatStats#SURRENDER_GUIDE_SPREAD} blocks out on each
     * diagonal, the player in the middle. The finished ring must pass {@link #lanternRing} or the page is left out.
     */
    static com.bleachmod.quest.MultiblockGuide guide() {
        int s = CombatStats.SURRENDER_GUIDE_SPREAD;
        java.util.List<com.bleachmod.quest.MultiblockGuide.Cell> lanterns = new java.util.ArrayList<>();
        com.bleachmod.quest.MultiblockGuide.Key lantern = com.bleachmod.quest.MultiblockGuide.block(LANTERN.toString());
        for (int x = -s; x <= s; x += 2 * s) {
            for (int z = -s; z <= s; z += 2 * s) {
                lanterns.add(new com.bleachmod.quest.MultiblockGuide.Cell(x, 0, z, lantern));
            }
        }
        java.util.List<com.bleachmod.quest.MultiblockGuide.Cell> stand = java.util.List.of(
                new com.bleachmod.quest.MultiblockGuide.Cell(0, 0, 0, com.bleachmod.quest.MultiblockGuide.STAND_HERE));
        String sword = BuiltInRegistries.ITEM.getKey(CombatItems.ASAUCHI.get()).toString();
        return com.bleachmod.quest.MultiblockGuide.build("surrender_ring", LANTERN.toString(), 30)
                .place("lanterns", lanterns)
                .place("stand", stand)
                .use("kneel", sword, stand, java.util.List.of())
                .check(built -> lanternRing(built, BlockPos.ZERO))
                .done();
    }

    static void forgetPlayer(UUID id) {
        TOLD.remove(id);
    }

    /** Starts the ritual if the player is at an altar. Returns true if it started (the item use then begins). */
    static boolean begin(Player player) {
        if (!atAltar(player)) {
            return false;
        }
        if (player instanceof ServerPlayer serverPlayer) {
            ACTIVE.add(player.getUUID());
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.begin"));
        }
        return true;
    }

    static boolean active(Player player) {
        return ACTIVE.contains(player.getUUID());
    }

    static void forget(Player player) {
        ACTIVE.remove(player.getUUID());
    }

    /** Called every use tick on the server while the ritual runs. */
    static void tick(ServerPlayer player, ItemStack sword, int usedTicks) {
        if (!player.isShiftKeyDown() || !atAltar(player)) {
            player.stopUsingItem();
            forget(player);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.broken"));
            return;
        }
        ServerLevel level = player.level();
        if (usedTicks % SECOND == 0 && usedTicks > 0) {
            int left = (CombatStats.SURRENDER_TICKS - usedTicks + SECOND - 1) / SECOND;
            player.sendOverlayMessage(Component.translatable("message.bleachmod.surrender.progress", Math.max(0, left)));
            level.sendParticles(ParticleTypes.SOUL, player.getX(), player.getY() + 1, player.getZ(), 10, 0.5, 0.6, 0.5, 0.02);
            level.playSound(null, player.blockPosition(), SoundEvents.SOUL_ESCAPE.value(), player.getSoundSource(), 0.6f, 0.8f);
        }
        if (usedTicks >= CombatStats.SURRENDER_TICKS) {
            complete(player, sword);
        }
    }

    private static void complete(ServerPlayer player, ItemStack sword) {
        forget(player);
        InteractionHand hand = player.getUsedItemHand();
        player.stopUsingItem();
        if (player.getItemInHand(hand) != sword) {
            return;
        }
        ZanpakutoSpirit spirit = ZanpakutoItem.spiritOf(sword);
        int color = spirit != null ? spirit.color() : Vfx.DEFAULT_COLOR;
        ItemStack blank = new ItemStack(CombatItems.ASAUCHI.get());
        blank.set(CombatComponents.OWNER.get(), player.getUUID());
        blank.set(CombatComponents.IMPRINT.get(), 0);
        player.setItemInHand(hand, blank);

        Progression.surrenderSword(player);
        Progression.set(player, Progression.get(player).withRelease(ZanpakutoItem.SEALED).withMasked(false).withReiatsu(0f));
        player.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, CombatStats.SURRENDER_WEAKNESS_TICKS, 0), player);

        ServerLevel level = player.level();
        Vfx.play(level, player.position().add(0, 1, 0), VfxKind.REFORGE, player.getLookAngle(), 1.5f, color);
        level.playSound(null, player.blockPosition(), SoundEvents.BEACON_DEACTIVATE, player.getSoundSource(), 1f, 0.6f);
        player.sendSystemMessage(Component.translatable("message.bleachmod.surrender.done").withStyle(ChatFormatting.DARK_AQUA));
    }

    private Surrender() {
    }
}
