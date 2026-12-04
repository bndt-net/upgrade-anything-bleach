package com.bleachmod.entity;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import org.jspecify.annotations.Nullable;

/**
 * Mod souls in play (Design/Expansion.md section 18): one per player. Using the pill splits the body (the mod soul
 * stands where the player was, the player is "Unbound" while it lasts); using it again, the 60 s running out or the mod
 * soul dying ends it, and the pill rests 3 min (10 min after a death). In memory; the cooldown is in the {@link Ledger}.
 */
public final class ModSouls {
    /** Owner to the mod soul entity. */
    private static final Map<UUID, ModSoulEntity> ACTIVE = new HashMap<>();

    private ModSouls() {
    }

    /** True while the player's mod soul stands (the "Unbound" buffs apply). */
    public static boolean unbound(Player player) {
        ModSoulEntity soul = ACTIVE.get(player.getUUID());
        return soul != null && soul.isAlive() && !soul.isRemoved();
    }

    /** The pill: split, or call the mod soul back. Server side. */
    static InteractionResult usePill(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer sp) || !(level instanceof ServerLevel server)) return InteractionResult.SUCCESS;
        ModSoulEntity current = ACTIVE.get(sp.getUUID());
        if (current != null && current.isAlive() && !current.isRemoved()) {
            current.returnToPill(false);
            return InteractionResult.SUCCESS_SERVER;
        }
        long now = System.currentTimeMillis();
        long ready = Ledger.get(sp).modSoulReadyMs();
        if (now < ready) {
            sp.sendOverlayMessage(Component.translatable("message.bleachmod.mod_soul.resting", (ready - now + 999) / 1000)
                    .withStyle(ChatFormatting.GRAY));
            return InteractionResult.FAIL;
        }
        Item plush = TraderEntity.item("kon_plush");
        boolean kon = plush != null && sp.getOffhandItem().is(plush);
        ModSoulEntity soul = ExpansionInit.MOD_SOUL.get().create(server, EntitySpawnReason.TRIGGERED);
        if (soul == null) return InteractionResult.FAIL;
        soul.snapTo(sp.getX(), sp.getY(), sp.getZ(), sp.getYRot(), 0f);
        soul.setup(sp, kon);
        server.addFreshEntity(soul);
        ACTIVE.put(sp.getUUID(), soul);
        Vfx.play(server, sp.position().add(0, 1, 0), VfxKind.SHUNPO, Vec3.ZERO, 1f, Vfx.DEFAULT_COLOR);
        server.playSound(null, sp.blockPosition(), SoundEvents.CHORUS_FRUIT_TELEPORT, SoundSource.PLAYERS, 0.8f, 1.4f);
        sp.sendOverlayMessage(Component.translatable(kon ? "message.bleachmod.mod_soul.kon_out" : "message.bleachmod.mod_soul.out"));
        if (kon) Quests.trigger(sp, QuestEvent.ABILITY, "kon", 1);
        return InteractionResult.SUCCESS_SERVER;
    }

    /** The mod soul is gone (returned or died): cooldown on the owner's pill. */
    static void ended(ModSoulEntity soul, boolean died) {
        if (soul.owner == null) return;
        if (ACTIVE.get(soul.owner) == soul) ACTIVE.remove(soul.owner);
        ServerPlayer owner = soul.ownerPlayer();
        if (owner == null) return;
        long rest = died ? CompanionStats.MOD_SOUL_DEATH_COOLDOWN_MS : CompanionStats.MOD_SOUL_COOLDOWN_MS;
        Ledger.set(owner, Ledger.get(owner).withModSoulReady(System.currentTimeMillis() + rest));
        owner.getCooldowns().addCooldown(new ItemStack(ExpansionInit.MOD_SOUL_PILL.get()), (int) (rest / 50));
        owner.sendOverlayMessage(Component.translatable(died ? "message.bleachmod.mod_soul.died" : "message.bleachmod.mod_soul.back")
                .withStyle(died ? ChatFormatting.RED : ChatFormatting.GRAY));
    }

    /**
     * Hollows prefer the mod soul: a Hollow with no target, or hunting a player, turns to the nearest mod soul within
     * {@link CompanionStats#DECOY_RANGE}. Called about once a second by {@link HollowEntity}.
     */
    static @Nullable ModSoulEntity decoy(HollowEntity hollow) {
        if (ACTIVE.isEmpty() || hollow.getTarget() instanceof ModSoulEntity) return null;
        if (hollow.getTarget() != null && !(hollow.getTarget() instanceof Player)) return null;
        double r = CompanionStats.DECOY_RANGE;
        ModSoulEntity best = null;
        double bestD = Double.MAX_VALUE;
        for (ModSoulEntity s : hollow.level().getEntitiesOfClass(ModSoulEntity.class, new AABB(hollow.blockPosition()).inflate(r),
                s -> s.isAlive() && s.owner != null)) {
            double d = s.distanceToSqr(hollow);
            if (d < bestD && d <= r * r) {
                best = s;
                bestD = d;
            }
        }
        return best;
    }

    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        ModSoulEntity soul = ACTIVE.remove(event.getEntity().getUUID());
        if (soul != null && !soul.isRemoved()) soul.returnToPill(true);
    }
}
