package com.bleachmod.structure;

import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/**
 * The sealed door of the Las Noches vault (Design/Factions.md): unbreakable; the whole connected door vanishes when a
 * player uses the {@code exile_key} on it, or uses it while holding all four Espada sigils (inventory or charm slots).
 * Items are looked up by id, so a missing item simply never matches.
 */
public class VaultSealBlock extends Block {
    private static final Identifier EXILE_KEY = BleachMod.id("exile_key");
    static final List<Identifier> SIGILS = List.of(BleachMod.id("espada_sigil_6"), BleachMod.id("espada_sigil_5"),
            BleachMod.id("espada_sigil_4"), BleachMod.id("espada_sigil_1"));
    /** Most seal blocks one use removes (the vault door is 20). */
    private static final int MAX_DOOR = 128;

    public VaultSealBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    private static boolean is(ItemStack stack, Identifier id) {
        return !stack.isEmpty() && id.equals(BuiltInRegistries.ITEM.getKey(stack.getItem()));
    }

    /** Does the player carry this item, in the inventory or a charm slot? */
    private static boolean carries(Player player, Identifier id) {
        if (!BuiltInRegistries.ITEM.containsKey(id)) return false;
        Item item = BuiltInRegistries.ITEM.getValue(id);
        return player.getInventory().contains(s -> s.is(item)) || Charms.has(player, item);
    }

    private static int sigils(Player player) {
        int n = 0;
        for (Identifier id : SIGILS) if (carries(player, id)) n++;
        return n;
    }

    @Override
    protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand,
            BlockHitResult hit) {
        if (!is(stack, EXILE_KEY)) return InteractionResult.TRY_WITH_EMPTY_HAND;
        if (player instanceof ServerPlayer sp) open(level, pos, sp, "message.bleachmod.vault_seal.key");
        return InteractionResult.SUCCESS;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
        int n = sigils(sp);
        if (n >= SIGILS.size()) {
            open(level, pos, sp, "message.bleachmod.vault_seal.sigils");
        } else {
            level.playSound(null, pos, SoundEvents.IRON_DOOR_CLOSE, SoundSource.BLOCKS, 0.8F, 0.5F);
            sp.sendOverlayMessage(Component.translatable("message.bleachmod.vault_seal.locked", n, SIGILS.size()));
        }
        return InteractionResult.SUCCESS;
    }

    /** Removes every seal block connected to {@code start}. */
    private void open(Level level, BlockPos start, ServerPlayer player, String message) {
        Set<BlockPos> seen = new HashSet<>();
        ArrayDeque<BlockPos> todo = new ArrayDeque<>();
        todo.add(start);
        seen.add(start);
        while (!todo.isEmpty() && seen.size() <= MAX_DOOR) {
            BlockPos p = todo.poll();
            for (Direction d : Direction.values()) {
                BlockPos q = p.relative(d);
                if (!seen.contains(q) && level.getBlockState(q).is(this)) {
                    seen.add(q);
                    todo.add(q);
                }
            }
        }
        for (BlockPos p : seen) {
            if (level.getBlockState(p).is(this)) level.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
        }
        level.playSound(null, start, SoundEvents.BEACON_DEACTIVATE, SoundSource.BLOCKS, 1.5F, 0.6F);
        level.playSound(null, start, SoundEvents.IRON_DOOR_OPEN, SoundSource.BLOCKS, 1.0F, 0.5F);
        player.sendOverlayMessage(Component.translatable(message));
        Quests.trigger(player, QuestEvent.OPEN_GATE, "las_noches_vault", 1);
    }
}
