package com.bleachmod.goods;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.entity.PlusSoul;
import com.bleachmod.BleachMod;
import com.bleachmod.charm.CharmData;
import com.bleachmod.charm.Charms;
import com.bleachmod.core.ModAttachments;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.MobSpawnEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.BlockDropsEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/** Event handlers of the goods. Registered in {@link GoodsInit}. Everything that changes state runs on the server. */
public final class GoodsEvents {
    private static final Identifier WHETSTONE_ID = BleachMod.id("fang_whetstone");
    /** Entity lane relic, looked up by id. */
    private static final Identifier GRAND_FISHER_LURE = BleachMod.id("grand_fisher_lure");

    /** Amanatto: game time until which each player regenerates extra Reiatsu. */
    private static final Map<UUID, Long> REGEN_UNTIL = new HashMap<>();
    /** Sake Gourd: game time at which each player's Nausea starts. */
    private static final Map<UUID, Long> NAUSEA_AT = new HashMap<>();
    /** Miso soup: game time until which each player's Reiatsu regeneration at rest is raised. */
    private static final Map<UUID, Long> MISO_UNTIL = new HashMap<>();
    /** Takuan: game time until which a Hollow's roar slows each player less (read by {@link GoodsHooks}). */
    static final Map<UUID, Long> TAKUAN_UNTIL = new HashMap<>();
    /** Tea (Expansion.md 23.1): game time until which, and by how much, each player's rest regeneration is raised. */
    private static final Map<UUID, TeaRegen> TEA_REGEN = new HashMap<>();
    /** Hojicha: game time until which each player cannot freeze. */
    private static final Map<UUID, Long> WARM_UNTIL = new HashMap<>();

    private record TeaRegen(long until, float bonus) {
    }

    // ------------------------------------------------------------------ helpers called by items

    /** Adds Reiatsu, capped at the player's maximum. Does nothing for a player with no Reiatsu pool yet. */
    static void addReiatsu(ServerPlayer player, float amount) {
        SoulData data = Progression.get(player);
        float max = Progression.maxReiatsu(player, data);
        if (data.reiatsu() < max) {
            Progression.set(player, data.withReiatsu(Math.min(max, data.reiatsu() + amount)));
        }
    }

    static void startRegen(ServerPlayer player, int seconds) {
        REGEN_UNTIL.put(player.getUUID(), player.level().getGameTime() + seconds * 20L);
    }

    static void startMiso(ServerPlayer player) {
        MISO_UNTIL.put(player.getUUID(), player.level().getGameTime() + GoodsStats.MISO_SECONDS * 20L);
    }

    static void startTakuan(ServerPlayer player) {
        TAKUAN_UNTIL.put(player.getUUID(), player.level().getGameTime() + GoodsStats.TAKUAN_SECONDS * 20L);
    }

    /** A cup of tea: rest regeneration +bonus for this long. A stronger or longer cup replaces a weaker one. */
    static void startTeaRegen(ServerPlayer player, float bonus, int seconds) {
        long now = player.level().getGameTime();
        long until = now + seconds * 20L;
        TeaRegen old = TEA_REGEN.get(player.getUUID());
        if (old != null && old.until() > now && old.bonus() > bonus) {
            return; // a stronger cup is still working
        }
        if (old != null && old.bonus() == bonus) {
            until = Math.max(until, old.until());
        }
        TEA_REGEN.put(player.getUUID(), new TeaRegen(until, bonus));
    }

    /** Hojicha's warmth: no freezing for this long. */
    static void startWarmth(ServerPlayer player, int seconds) {
        long until = player.level().getGameTime() + seconds * 20L;
        WARM_UNTIL.merge(player.getUUID(), until, Math::max);
    }

    /** Reiatsu regeneration at rest, raised by a fraction (miso soup, tea): only while the player regenerates at all. */
    private static void restRegenBonus(ServerPlayer player, float fraction) {
        SoulData data = Progression.get(player);
        if (!SpiritPressure.suppressed(player) && Progression.reiatsuPerSecond(player, data) > 0) {
            float atRest = Progression.reiatsuPerSecond(data.withRelease(0));
            if (atRest > 0) {
                addReiatsu(player, atRest * fraction);
            }
        }
    }

    static void scheduleNausea(ServerPlayer player, int delayTicks) {
        NAUSEA_AT.put(player.getUUID(), player.level().getGameTime() + delayTicks);
    }

    // ------------------------------------------------------------------ ticks

    /**
     * Hollow Bait x4 from Grand Fisher's lure (recipe hollow_bait_from_lure): the lure is not used up. The lure is
     * another lane's item, so instead of a crafting remainder its stack in the grid is grown by one just before the
     * grid takes one of each ingredient (ResultSlot.onTake fires this event first). Runs on both sides, like onTake.
     */
    static void onItemCrafted(PlayerEvent.ItemCraftedEvent event) {
        if (!event.getCrafting().is(GoodsItems.HOLLOW_BAIT.get())) {
            return;
        }
        var grid = event.getInventory();
        for (int slot = 0; slot < grid.getContainerSize(); slot++) {
            ItemStack stack = grid.getItem(slot);
            if (!stack.isEmpty() && GRAND_FISHER_LURE.equals(BuiltInRegistries.ITEM.getKey(stack.getItem()))) {
                stack.grow(1);
                return;
            }
        }
    }

    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 20 != 0) {
            return;
        }
        long now = player.level().getGameTime();
        UUID id = player.getUUID();
        Long regen = REGEN_UNTIL.get(id);
        if (regen != null) {
            if (now > regen) {
                REGEN_UNTIL.remove(id);
            } else {
                addReiatsu(player, GoodsStats.AMANATTO_REGEN_PER_SECOND);
            }
        }
        Long miso = MISO_UNTIL.get(id);
        if (miso != null) {
            if (now > miso) {
                MISO_UNTIL.remove(id);
            } else {
                // A quarter more of the regeneration at rest, only while the player is regenerating at all.
                restRegenBonus(player, GoodsStats.MISO_REIATSU_REGEN_BONUS);
            }
        }
        TeaRegen tea = TEA_REGEN.get(id);
        if (tea != null) {
            if (now > tea.until()) {
                TEA_REGEN.remove(id);
            } else {
                restRegenBonus(player, tea.bonus());
            }
        }
        Long warm = WARM_UNTIL.get(id);
        if (warm != null) {
            if (now > warm) {
                WARM_UNTIL.remove(id);
            } else if (player.getTicksFrozen() > 0) {
                player.setTicksFrozen(0);
            }
        }
        Long takuan = TAKUAN_UNTIL.get(id);
        if (takuan != null && now > takuan) {
            TAKUAN_UNTIL.remove(id);
        }
        Long nausea = NAUSEA_AT.get(id);
        if (nausea != null && now >= nausea) {
            NAUSEA_AT.remove(id);
            player.addEffect(new MobEffectInstance(MobEffects.NAUSEA, GoodsStats.SAKE_NAUSEA_TICKS, 0));
        }
        // A whetstone edge wears off: removing the component changes the stack, so the attribute bonus is re-read.
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = inventory.getItem(slot);
            Long until = stack.get(GoodsItems.SHARPENED_UNTIL.get());
            if (until != null && now >= until) {
                stack.remove(GoodsItems.SHARPENED_UNTIL.get());
            }
        }
    }

    // ------------------------------------------------------------------ Fang Whetstone

    static void onItemAttributes(ItemAttributeModifierEvent event) {
        if (event.getItemStack().has(GoodsItems.SHARPENED_UNTIL.get())) {
            event.addModifier(Attributes.ATTACK_DAMAGE, new AttributeModifier(WHETSTONE_ID, GoodsStats.WHETSTONE_DAMAGE,
                    AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND);
        }
    }

    static void onTooltip(ItemTooltipEvent event) {
        Long until = event.getItemStack().get(GoodsItems.SHARPENED_UNTIL.get());
        if (until == null) {
            return;
        }
        Player player = event.getEntity();
        long left = player == null ? GoodsStats.WHETSTONE_TICKS : Math.max(0, until - player.level().getGameTime());
        long seconds = left / 20;
        event.getToolTip().add(Component.translatable("tooltip.bleachmod.sharpened", seconds / 60, String.format("%02d", seconds % 60))
                .withStyle(ChatFormatting.AQUA));
    }

    // ------------------------------------------------------------------ Reishi Lamp

    /** No Hollow spawns near a Reishi Lamp. Fired for natural, chunk-generation and most other placement-checked spawns. */
    static void onSpawnPlacement(MobSpawnEvent.SpawnPlacementCheck event) {
        if (event.getEntityType().builtInRegistryHolder().is(ModKeys.HOLLOWS)
                && ReishiLampBlockEntity.nearLamp(event.getLevel().getLevel().dimension(), event.getPos())) {
            event.setResult(MobSpawnEvent.SpawnPlacementCheck.Result.FAIL);
        }
    }

    // ------------------------------------------------------------------ seeds from Soul Society plants

    /**
     * In Soul Society (not when sheared): short grass, tall grass and ferns sometimes drop a rice grain, tea leaves or a
     * healing herb; leaves (other than persimmon leaves) sometimes drop a persimmon sapling. Each roll is separate.
     */
    static void onBlockDrops(BlockDropsEvent event) {
        ServerLevel level = event.getLevel();
        if (level.dimension() != ModKeys.SOUL_SOCIETY || event.getTool().is(Items.SHEARS)) {
            return;
        }
        BlockState state = event.getState();
        if (state.is(Blocks.SHORT_GRASS) || state.is(Blocks.TALL_GRASS) || state.is(Blocks.FERN) || state.is(Blocks.LARGE_FERN)) {
            maybeDrop(event, level, GoodsStats.RICE_FROM_GRASS_CHANCE, GoodsItems.RICE.get());
            maybeDrop(event, level, GoodsStats.TEA_FROM_GRASS_CHANCE, GoodsItems.TEA_LEAVES.get());
            maybeDrop(event, level, GoodsStats.HERB_FROM_GRASS_CHANCE, GoodsItems.HEALING_HERB.get());
        } else if (state.is(BlockTags.LEAVES) && !state.is(GoodsBlocks.PERSIMMON_LEAVES.get())) {
            maybeDrop(event, level, GoodsStats.SAPLING_FROM_LEAVES_CHANCE, GoodsItems.PERSIMMON_SAPLING.get());
        }
    }

    private static void maybeDrop(BlockDropsEvent event, ServerLevel level, float chance, ItemLike item) {
        if (level.getRandom().nextFloat() < chance) {
            Vec3 at = Vec3.atCenterOf(event.getPos());
            event.getDrops().add(new ItemEntity(level, at.x, at.y, at.z, new ItemStack(item)));
        }
    }

    // ------------------------------------------------------------------ Gigai Charm

    private static boolean hasGigai(ServerPlayer player) {
        return Charms.has(player, GoodsItems.GIGAI_CHARM.get()) || player.getInventory().contains(stack -> stack.is(GoodsItems.GIGAI_CHARM.get()));
    }

    /**
     * Lowest priority, so a listener that cancels the death runs first. With a Gigai Charm (charm slot or inventory) and
     * keepInventory off, the inventory and charm slots are lifted out before anything drops, minus one Gigai Charm, and
     * given back on respawn ({@link #onClone}).
     */
    static void onDeath(LivingDeathEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !(player.level() instanceof ServerLevel level)
                || level.getGameRules().get(GameRules.KEEP_INVENTORY) || !hasGigai(player)) {
            return;
        }
        Inventory inventory = player.getInventory();
        List<ItemStack> items = new ArrayList<>(inventory.getContainerSize());
        for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
            items.add(inventory.getItem(slot).copy());
        }
        List<ItemStack> charms = new ArrayList<>(player.getData(ModAttachments.CHARMS).slots().stream().map(ItemStack::copy).toList());
        boolean broke = false;
        for (int i = 0; i < charms.size() && !broke; i++) {
            if (charms.get(i).is(GoodsItems.GIGAI_CHARM.get())) {
                charms.set(i, ItemStack.EMPTY);
                broke = true;
            }
        }
        for (int i = 0; i < items.size() && !broke; i++) {
            if (items.get(i).is(GoodsItems.GIGAI_CHARM.get())) {
                items.get(i).shrink(1);
                broke = true;
            }
        }
        inventory.clearContent();
        player.setData(ModAttachments.CHARMS, CharmData.EMPTY);
        // On the dead player, so it is saved with them: a logout or a server stop on the death screen loses nothing.
        player.setData(GoodsAttachments.KEPT_ON_DEATH, new GoodsAttachments.Kept(List.copyOf(items), CharmData.of(charms)));
        level.playSound(null, player.blockPosition(), SoundEvents.ITEM_BREAK.value(), SoundSource.PLAYERS, 1f, 0.8f);
        player.sendSystemMessage(Component.translatable("message.bleachmod.gigai_charm.used").withStyle(ChatFormatting.AQUA));
    }

    /** Low priority, so it runs after NeoForge copies the attachments: the kept charms overwrite the empty copy. */
    static void onClone(PlayerEvent.Clone event) {
        if (!event.isWasDeath()) {
            return;
        }
        GoodsAttachments.Kept kept = event.getOriginal().getExistingDataOrNull(GoodsAttachments.KEPT_ON_DEATH);
        if (kept == null || kept.isEmpty()) {
            return;
        }
        Player player = event.getEntity();
        Inventory inventory = player.getInventory();
        for (int slot = 0; slot < kept.inventory().size() && slot < inventory.getContainerSize(); slot++) {
            ItemStack stack = kept.inventory().get(slot);
            if (stack.isEmpty()) {
                continue;
            }
            stack = stack.copy();
            if (inventory.getItem(slot).isEmpty()) {
                inventory.setItem(slot, stack);
            } else if (!inventory.add(stack)) {
                if (player.level() instanceof ServerLevel serverLevel) {
                    player.spawnAtLocation(serverLevel, stack);
                }
            }
        }
        player.setData(ModAttachments.CHARMS, kept.charms());
    }

    // ------------------------------------------------------------------ Soul Glove

    /**
     * A Soul Glove hit on a Plus soul sends it on: half the Konso XP, quest progress, no Imprint.
     */
    static void onAttack(AttackEntityEvent event) {
        Player player = event.getEntity();
        Entity target = event.getTarget();
        if (!player.getMainHandItem().is(GoodsItems.SOUL_GLOVE.get()) || !target.getType().builtInRegistryHolder().is(ModKeys.PLUS_SOULS)) {
            return;
        }
        event.setCanceled(true);
        // A soul already rising (sword Konso sets no-gravity on it) is left alone.
        if (!(player instanceof ServerPlayer serverPlayer) || !(player.level() instanceof ServerLevel level) || !target.isAlive()
                || target.isNoGravity()) {
            return;
        }
        if (level.dimension() == ModKeys.SOUL_SOCIETY) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.konso.crossed"));
            return;
        }
        if (target instanceof PlusSoul soul) {
            if (!soul.konso(serverPlayer, GoodsStats.SOUL_GLOVE_KONSO_XP, 0)) {
                return;
            }
        } else {
            // Another mod's being tagged as a Plus soul: no rise to play, so it goes at once.
            level.playSound(null, target.blockPosition(), SoundEvents.SOUL_ESCAPE.value(), SoundSource.NEUTRAL, 1.0f, 1.0f);
            Vfx.play(level, target.position(), VfxKind.KONSO, Vec3.ZERO, 1f, Vfx.DEFAULT_COLOR);
            Progression.awardXp(serverPlayer, GoodsStats.SOUL_GLOVE_KONSO_XP);
            Quests.trigger(serverPlayer, QuestEvent.KONSO, "", 1);
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.konso"));
            target.discard();
        }
        player.getMainHandItem().hurtAndBreak(1, player, InteractionHand.MAIN_HAND);
    }

    // ------------------------------------------------------------------ cleanup

    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        UUID id = event.getEntity().getUUID();
        REGEN_UNTIL.remove(id);
        NAUSEA_AT.remove(id);
        MISO_UNTIL.remove(id);
        TAKUAN_UNTIL.remove(id);
        TEA_REGEN.remove(id);
        WARM_UNTIL.remove(id);
    }

    static void onServerStopped(ServerStoppedEvent event) {
        REGEN_UNTIL.clear();
        NAUSEA_AT.clear();
        MISO_UNTIL.clear();
        TAKUAN_UNTIL.clear();
        TEA_REGEN.clear();
        WARM_UNTIL.clear();
        ReishiLampBlockEntity.clearAll();
        HollowBaitBlock.clearAll();
    }

    private GoodsEvents() {
    }
}
