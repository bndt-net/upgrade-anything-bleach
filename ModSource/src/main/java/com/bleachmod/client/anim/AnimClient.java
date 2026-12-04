package com.bleachmod.client.anim;

import com.bleachmod.BleachMod;
import com.bleachmod.anim.PosePayload;

import net.minecraft.client.Minecraft;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.player.Player;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.network.event.RegisterClientPayloadHandlersEvent;
import net.neoforged.neoforge.client.renderstate.AvatarRenderStateModifier;
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent;
import net.neoforged.neoforge.registries.NewRegistryEvent;

/**
 * Wires the player pose animations on the physical client, self-registered: the option, the {@link PosePayload}
 * handler, the render-state modifier that works out each player's pose for the frame, the posed player models
 * ({@link ModelSwap}), the first-person hand ({@link FirstPersonPose}) and the per-tick bookkeeping.
 *
 * <p>Flow: the server sends a pose ({@code com.bleachmod.anim.Poses}); {@link PoseTracks} times it on the player's
 * ticks; every frame {@link #MODIFIER} samples it (or the melee cut of {@link SwingCuts}) into the render state; the
 * {@link PosedPlayerModel}s of the body and the armour put it on the parts right before drawing.
 */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class AnimClient {
    /** This frame's pose of a player, set on its render state by {@link #MODIFIER}; absent when it is not posing. */
    static final ContextKey<PoseSample> SAMPLE = new ContextKey<>(BleachMod.id("pose"));

    /** Samples the player's pose (a power's, else a melee cut's) into the render state. Pure: may run several times a frame. */
    static final AvatarRenderStateModifier MODIFIER = new AvatarRenderStateModifier() {
        @Override
        public <T extends Avatar & ClientAvatarEntity> void accept(T avatar, AvatarRenderState state) {
            if (!(avatar instanceof Player player) || !AnimConfig.enabled() || AnimBlock.blocked(player)) {
                return;
            }
            PoseSample sample = PoseTracks.sample(player.getId(), state.ageInTicks);
            if (sample == null) {
                sample = SwingCuts.sample(player, state.currentSwing, state.swingAnimation);
            }
            if (sample != null && sample.weight() > 0.001f) {
                state.setRenderData(SAMPLE, sample);
            }
        }
    };

    private AnimClient() {
    }

    /** Fired once before the client configs are loaded: the option's file is registered here. */
    @SubscribeEvent
    public static void onNewRegistry(NewRegistryEvent event) {
        AnimConfig.register();
    }

    @SubscribeEvent
    public static void onPayloads(RegisterClientPayloadHandlersEvent event) {
        event.register(PosePayload.TYPE, (payload, context) -> PoseTracks.notice(payload));
    }

    @SubscribeEvent
    public static void onModifiers(RegisterRenderStateModifiersEvent event) {
        event.registerAvatarEntityModifier(MODIFIER);
    }

    /** Late, so a mod that replaces the player model on purpose is seen first and left alone. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onLayers(EntityRenderersEvent.AddLayers event) {
        ModelSwap.swap(event);
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        PoseTracks.tick(mc);
        if (mc.level == null) {
            SwingCuts.clear();
        }
    }

    @SubscribeEvent
    public static void onRenderHand(RenderHandEvent event) {
        FirstPersonPose.onHand(event);
    }
}
