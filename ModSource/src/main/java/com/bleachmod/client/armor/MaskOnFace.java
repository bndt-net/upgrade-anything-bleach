package com.bleachmod.client.armor;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModAttachments;
import com.bleachmod.progression.Progression;

import net.minecraft.client.Minecraft;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.renderer.entity.layers.HumanoidArmorLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.renderstate.AvatarRenderStateModifier;
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent;

/**
 * Hollowfication shows on the face. While a player's mask is on ({@code SoulData.masked}, synced to everyone who sees
 * them) and nothing is worn on the head, the Hollow Mask is put into the render state's head item, so the game's own
 * head-item layer draws the fitted model ({@code item/hollow_mask_worn}) exactly as if the item were in the head slot.
 * A mask item really worn there, a skull or an armour helmet is left as it is (a helmet's front plate and the mask would
 * share a plane). Nothing is changed on the player; this is drawing only. Self-registers; physical client only.
 */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class MaskOnFace {
    private static @Nullable ItemStack mask;

    @SubscribeEvent
    public static void onModifiers(RegisterRenderStateModifiersEvent event) {
        event.registerAvatarEntityModifier(MODIFIER);
    }

    private static final AvatarRenderStateModifier MODIFIER = new AvatarRenderStateModifier() {
        @Override
        public <T extends Avatar & ClientAvatarEntity> void accept(T avatar, AvatarRenderState state) {
            if (!(avatar instanceof Player player) || !player.hasData(ModAttachments.SOUL) || !Progression.get(player).masked()) {
                return;
            }
            if (!state.headItem.isEmpty() || state.wornHeadType != null
                    || HumanoidArmorLayer.shouldRender(player.getItemBySlot(EquipmentSlot.HEAD), EquipmentSlot.HEAD)) {
                return;
            }
            ItemStack stack = mask();
            if (!stack.isEmpty()) {
                Minecraft.getInstance().getItemModelResolver().updateForLiving(state.headItem, stack, ItemDisplayContext.HEAD, player);
            }
        }
    };

    /** The mask to show, made once a world is joined (item components are not bound before that). */
    private static ItemStack mask() {
        if (mask == null) {
            Item item = BuiltInRegistries.ITEM.getValue(BleachMod.id("hollow_mask"));
            if (!item.builtInRegistryHolder().areComponentsBound()) {
                return ItemStack.EMPTY;
            }
            mask = new ItemStack(item);
        }
        return mask;
    }

    private MaskOnFace() {
    }
}
