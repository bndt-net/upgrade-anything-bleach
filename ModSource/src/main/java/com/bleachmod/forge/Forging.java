package com.bleachmod.forge;

import java.util.function.Consumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.forge.ForgeComponents.Forged;
import com.bleachmod.forge.ForgeComponents.Workpiece;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.Stage;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.DyedItemColor;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** The rules of the loop, all server-side: judging strikes, quality, quenching, fitting a sword. */
public final class Forging {
    public static final int MISS = 0;
    public static final int GOOD = 1;
    public static final int PERFECT = 2;

    public static final int NO_WATER = 0;
    public static final int WATER = 1;
    public static final int POOL = 2;

    private static final Identifier REFORGING_POOL = BleachMod.id("reforging_pool");
    private static final Identifier ASAUCHI = BleachMod.id("asauchi");
    /** The Asauchi's Imprint component, owned by the Combat lane; looked up by id so this lane imports no combat class. */
    private static final Identifier IMPRINT = BleachMod.id("imprint");

    // ------------------------------------------------------------------ judging

    /** Signed ticks from {@code now} to the nearest tight ring of a pulse that started at {@code origin}. */
    public static int pulseOffset(long origin, long now) {
        long t = now - origin - ForgeStats.PULSE_LEAD;
        long k = Math.round((double) t / ForgeStats.PULSE_PERIOD);
        return (int) (t - k * ForgeStats.PULSE_PERIOD);
    }

    /** Index of the nearest tight ring. */
    public static long pulseIndex(long origin, long now) {
        return Math.round((double) (now - origin - ForgeStats.PULSE_LEAD) / ForgeStats.PULSE_PERIOD);
    }

    public static int judge(int offset) {
        int d = Math.abs(offset);
        return d <= ForgeStats.PERFECT_WINDOW ? PERFECT : d <= ForgeStats.GOOD_WINDOW ? GOOD : MISS;
    }

    /** Quality from five strikes: 0-1 landed Crude, 2-3 Sound, 4 Fine, 5 Fine (Masterwork with 3+ Perfect). */
    public static int quality(Workpiece w) {
        int hits = w.hits();
        if (hits >= ForgeStats.HITS_FOR_MASTERWORK && w.perfect() >= ForgeStats.PERFECTS_FOR_MASTERWORK) {
            return ForgeStats.MASTERWORK;
        }
        return hits >= ForgeStats.HITS_FOR_FINE ? ForgeStats.FINE : hits >= ForgeStats.HITS_FOR_SOUND ? ForgeStats.SOUND : ForgeStats.CRUDE;
    }

    public static Component qualityName(int quality) {
        int q = Math.clamp(quality, 0, ForgeStats.QUALITY_KEYS.length - 1);
        ChatFormatting colour = switch (q) {
            case ForgeStats.CRUDE -> ChatFormatting.GRAY;
            case ForgeStats.SOUND -> ChatFormatting.WHITE;
            case ForgeStats.FINE -> ChatFormatting.AQUA;
            default -> ChatFormatting.GOLD;
        };
        return Component.translatable("quality.bleachmod." + ForgeStats.QUALITY_KEYS[q]).withStyle(colour);
    }

    // ------------------------------------------------------------------ stations

    public static boolean isHammer(ItemStack stack) {
        return stack.is(ForgeItems.FORGE_HAMMERS);
    }

    public static boolean isTongs(ItemStack stack) {
        return stack.is(ForgeItems.FORGE_TONGS.get());
    }

    /** What kind of quench water this block is. */
    public static int quenchWater(BlockState state) {
        if (state.is(ForgeBlocks.QUENCH_TROUGH.get()) || state.is(Blocks.WATER_CAULDRON)) {
            return WATER;
        }
        return REFORGING_POOL.equals(BuiltInRegistries.BLOCK.getKey(state.getBlock())) ? POOL : NO_WATER;
    }

    /** True if a kindled Great Forge Heart is within reach of {@code pos}. */
    public static boolean nearKindledForge(Level level, BlockPos pos) {
        int r = ForgeStats.GREAT_FORGE_REACH;
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-r, -r, -r), pos.offset(r, r, r))) {
            if (level.getBlockState(p).is(ForgeBlocks.FORGE_HEART.get()) && level.getBlockState(p).getValue(ForgeHeartBlock.KINDLED)) {
                return true;
            }
        }
        return false;
    }

    /** Bare hands on a glowing piece: burnt, and the piece falls at {@code at}. */
    public static void burn(ServerPlayer player, ServerLevel level, Vec3 at, ItemStack piece) {
        player.hurtServer(level, level.damageSources().inFire(), ForgeStats.BARE_HAND_BURN);
        ItemEntity dropped = new ItemEntity(level, at.x, at.y, at.z, piece);
        dropped.setDefaultPickUpDelay();
        level.addFreshEntity(dropped);
        level.playSound(null, BlockPos.containing(at), SoundEvents.FIRE_EXTINGUISH, SoundSource.PLAYERS, 0.6f, 1.2f);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.burn").withStyle(ChatFormatting.RED));
    }

    /** Gives a piece taken with the tongs to the player (main hand if free), or drops it at their feet. */
    public static void give(Player player, ItemStack piece) {
        if (!player.getInventory().add(piece) && player.level() instanceof ServerLevel level) {
            player.spawnAtLocation(level, piece);
        }
    }

    /** First glowing workpiece in the player's inventory, or -1. */
    public static int findGlowing(Player player, long now, boolean struck) {
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            if (stack.getItem() instanceof WorkpieceItem) {
                Workpiece w = WorkpieceItem.state(stack);
                if (w.glowing(now) && (w.stage() == Workpiece.STRUCK) == struck) {
                    return slot;
                }
            }
        }
        return -1;
    }

    // ------------------------------------------------------------------ quench

    /** Quench the piece held in {@code hand} at {@code pos}. */
    public static boolean quench(ServerPlayer player, ServerLevel level, InteractionHand hand, BlockPos pos, boolean pool) {
        ItemStack piece = player.getItemInHand(hand);
        ItemStack other = player.getItemInHand(hand == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND);
        return quench(player, level, piece, stack -> player.setItemInHand(hand, stack), other, pos, pool);
    }

    /** Tongs on quench water: quench the first struck, glowing piece in the inventory. */
    public static boolean quenchWithTongs(ServerPlayer player, ServerLevel level, BlockPos pos, boolean pool) {
        int slot = findGlowing(player, level.getGameTime(), true);
        if (slot < 0) {
            return false;
        }
        Inventory inventory = player.getInventory();
        return quench(player, level, inventory.getItem(slot), stack -> inventory.setItem(slot, stack), ItemStack.EMPTY, pos, pool);
    }

    private static boolean quench(ServerPlayer player, ServerLevel level, ItemStack piece, Consumer<ItemStack> replace, ItemStack other,
            BlockPos pos, boolean pool) {
        if (!(piece.getItem() instanceof WorkpieceItem item)) {
            return false;
        }
        WorkpieceItem.Kind kind = item.kind();
        long now = level.getGameTime();
        // Struck pieces were checked at the anvil; the wrap is never struck, so it is checked here.
        if (kind == WorkpieceItem.Kind.WRAP && !nearKindledForge(level, pos)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.needs_great_forge").withStyle(ChatFormatting.RED));
            return false;
        }
        if (kind == WorkpieceItem.Kind.WRAP) {
            DyeColor dye = other.get(DataComponents.DYE);
            if (dye == null) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.needs_dye"));
                return false;
            }
            other.shrink(1);
            ItemStack wrap = new ItemStack(ForgeItems.HILT_WRAP.get());
            wrap.set(DataComponents.DYED_COLOR, new DyedItemColor(dye.getTextureDiffuseColor() & 0xFFFFFF));
            replace.accept(wrap);
            steam(level, pos, 0.6f);
            finish(player, ForgeStats.WRAP_XP);
            return true;
        }
        Workpiece w = WorkpieceItem.state(piece);
        if (w.strikes() < kind.strikes()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.not_struck"));
            return false;
        }
        if (w.stage() != Workpiece.STRUCK || !w.glowing(now)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.too_cold"));
            return false;
        }
        if (kind == WorkpieceItem.Kind.ASAUCHI) {
            if (!pool) {
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.asauchi_pool").withStyle(ChatFormatting.RED));
                return false;
            }
            replace.accept(ItemStack.EMPTY);
            asauchi(player, level, pos, w);
            return true;
        }
        int quality = quality(w);
        if (pool) {
            quality = Math.min(ForgeStats.MASTERWORK, quality + ForgeStats.POOL_QUALITY_BONUS);
        }
        ItemStack result = result(item, w, quality);
        replace.accept(result);
        steam(level, pos, 1f);
        player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.done", result.getHoverName(), qualityName(quality)));
        finish(player, ForgeStats.XP_BY_QUALITY[quality]);
        return true;
    }

    private static ItemStack result(WorkpieceItem item, Workpiece w, int quality) {
        ItemStack out = switch (item.kind()) {
            case TEMPER -> new ItemStack(ForgeItems.TEMPER_PLATES.get(Math.clamp(item.tier(), 1, ForgeStats.TIERS) - 1).get());
            case TSUBA -> new ItemStack(ForgeItems.TSUBA.get());
            case MENUKI -> new ItemStack(ForgeItems.MENUKI.get());
            case PICKAXE -> new ItemStack(ForgeItems.PICKAXE.get());
            case AXE -> new ItemStack(ForgeItems.AXE.get());
            case SHOVEL -> new ItemStack(ForgeItems.SHOVEL.get());
            case HOE -> new ItemStack(ForgeItems.HOE.get());
            default -> new ItemStack(ForgeItems.SPIRIT_STEEL_INGOT.get());
        };
        out.set(ForgeComponents.QUALITY.get(), quality);
        if (item.kind() == WorkpieceItem.Kind.TEMPER && w.sure()) {
            out.set(ForgeComponents.FLAWLESS.get(), true);
        }
        if (item.kind() == WorkpieceItem.Kind.TSUBA) {
            out.set(ForgeComponents.TSUBA_SHAPE.get(), Math.floorMod(w.shape(), ForgeStats.TSUBA_KEYS.length));
        }
        if (ForgeItems.isSpiritSteelTool(out) && quality == ForgeStats.MASTERWORK) {
            out.set(DataComponents.MAX_DAMAGE, Math.round(out.getMaxDamage() * ForgeStats.MASTERWORK_TOOL_BONUS));
        }
        return out;
    }

    /** 12.2: the struck Asauchi billet in the Reforging Pool. The sword lies at the pool's edge as a dropped item. */
    private static void asauchi(ServerPlayer player, ServerLevel level, BlockPos pos, Workpiece w) {
        int hits = w.hits();
        int imprint;
        if (hits >= ForgeStats.ASAUCHI_MASTER_HITS && w.perfect() >= ForgeStats.ASAUCHI_MASTER_PERFECTS) {
            imprint = ForgeStats.ASAUCHI_MASTER_IMPRINT;
        } else if (hits >= ForgeStats.ASAUCHI_SOUND_HITS) {
            imprint = ForgeStats.ASAUCHI_SOUND_IMPRINT;
        } else {
            imprint = -1;
        }
        Item asauchi = BuiltInRegistries.ITEM.getValue(ASAUCHI);
        Vec3 at = Vec3.atCenterOf(pos).add(0, 0.8, 0);
        if (imprint < 0 || asauchi == Items.AIR) {
            give(player, new ItemStack(ForgeItems.SPIRIT_STEEL_INGOT.get(), ForgeStats.ASAUCHI_SHATTER_INGOTS));
            level.playSound(null, pos, SoundEvents.ITEM_BREAK.value(), SoundSource.BLOCKS, 1f, 0.6f);
            steam(level, pos, 1f);
            player.sendSystemMessage(Component.translatable("message.bleachmod.forge.asauchi_shattered").withStyle(ChatFormatting.GRAY));
            return;
        }
        ItemStack sword = new ItemStack(asauchi);
        DataComponentType<Integer> imprintType = imprintComponent();
        if (imprintType != null) {
            sword.set(imprintType, imprint);
        }
        sword.set(ForgeComponents.IMPRINT_BONUS.get(), imprint);
        ItemEntity dropped = new ItemEntity(level, at.x, at.y, at.z, sword, 0, 0.1, 0);
        dropped.setDefaultPickUpDelay();
        level.addFreshEntity(dropped);
        steam(level, pos, 2f);
        Vfx.play(level, at, VfxKind.IMPRINT_COMPLETE, Vec3.ZERO, 1.5f, Vfx.DEFAULT_COLOR);
        level.playSound(null, pos, SoundEvents.BEACON_POWER_SELECT, SoundSource.BLOCKS, 1f, 1.2f);
        player.sendSystemMessage(Component.translatable(imprint == ForgeStats.ASAUCHI_MASTER_IMPRINT ? "message.bleachmod.forge.asauchi_master"
                : "message.bleachmod.forge.asauchi_sound").withStyle(ChatFormatting.AQUA));
        finish(player, ForgeStats.ASAUCHI_XP);
        Quests.trigger(player, QuestEvent.ABILITY, "forge_asauchi", 1);
    }

    @SuppressWarnings("unchecked")
    private static @Nullable DataComponentType<Integer> imprintComponent() {
        return (DataComponentType<Integer>) BuiltInRegistries.DATA_COMPONENT_TYPE.getValue(IMPRINT);
    }

    /** Only a smith who has reached Bankai can strike an Asauchi billet. */
    public static boolean mayForgeAsauchi(ServerPlayer player) {
        return Progression.get(player).stage() >= Stage.BANKAI;
    }

    private static void finish(ServerPlayer player, int xp) {
        Progression.awardXp(player, xp);
        Quests.trigger(player, QuestEvent.ABILITY, "forge", 1);
    }

    public static void steam(ServerLevel level, BlockPos pos, float scale) {
        level.sendParticles(ParticleTypes.CLOUD, pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5, Math.round(20 * scale), 0.3, 0.3, 0.3, 0.05);
        level.playSound(null, pos, SoundEvents.LAVA_EXTINGUISH, SoundSource.BLOCKS, 1f, 1f);
    }

    // ------------------------------------------------------------------ fitting a sword (at the Forge Anvil)

    /** Fitting in main hand, sword in off hand, used on a Forge Anvil. True if anything was consumed. */
    public static boolean fit(ServerPlayer player, ServerLevel level, BlockPos pos, ItemStack fitting, FittingItem item) {
        ItemStack sword = player.getOffhandItem();
        if (!sword.is(ModKeys.ZANPAKUTO)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.sword_offhand"));
            return false;
        }
        Forged forged = ForgeHooks.forged(sword);
        int quality = Math.clamp(fitting.getOrDefault(ForgeComponents.QUALITY.get(), ForgeStats.SOUND), 0, ForgeStats.MASTERWORK);
        switch (item.kind()) {
            case TEMPER_PLATE -> {
                if (forged.temper() != item.tier() - 1) {
                    player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.temper_order", forged.temper() + 1));
                    return false;
                }
                boolean flawless = fitting.getOrDefault(ForgeComponents.FLAWLESS.get(), false);
                fitting.shrink(1);
                if (!flawless && level.getRandom().nextFloat() < ForgeStats.TEMPER_FAIL_CHANCE[quality]) {
                    level.playSound(null, pos, SoundEvents.ITEM_BREAK.value(), SoundSource.BLOCKS, 1f, 0.8f);
                    player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.temper_failed").withStyle(ChatFormatting.RED));
                    return true;
                }
                float extra = quality == ForgeStats.MASTERWORK ? ForgeStats.MASTERWORK_TEMPER_BONUS : 0f;
                sword.set(ForgeComponents.FORGED.get(), forged.withTemper(item.tier(), extra));
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.tempered", item.tier()).withStyle(ChatFormatting.AQUA));
            }
            case TSUBA -> {
                int shape = Math.floorMod(fitting.getOrDefault(ForgeComponents.TSUBA_SHAPE.get(), 0), ForgeStats.TSUBA_KEYS.length);
                fitting.shrink(1);
                sword.set(ForgeComponents.FORGED.get(), forged.withTsuba(shape, quality));
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.fitted", Component.translatable("item.bleachmod.tsuba")));
            }
            case WRAP -> {
                DyedItemColor colour = fitting.get(DataComponents.DYED_COLOR);
                fitting.shrink(1);
                sword.set(ForgeComponents.FORGED.get(), forged.withWrap(colour != null ? colour.rgb() & 0xFFFFFF : 0xFFFFFF));
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.fitted", Component.translatable("item.bleachmod.hilt_wrap")));
            }
            case MENUKI -> {
                fitting.shrink(1);
                sword.set(ForgeComponents.FORGED.get(), forged.withMenuki(quality));
                player.sendOverlayMessage(Component.translatable("message.bleachmod.forge.fitted", Component.translatable("item.bleachmod.menuki")));
            }
        }
        level.playSound(null, pos, SoundEvents.SMITHING_TABLE_USE, SoundSource.BLOCKS, 1f, 1f);
        return true;
    }

    private Forging() {
    }
}
