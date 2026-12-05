package com.bleachmod.client.vfx;

import java.util.Locale;

import com.bleachmod.client.VfxClient;
import com.bleachmod.vfx.VfxKind;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;

import net.minecraft.client.Minecraft;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;

/**
 * Client debug commands:
 * <ul>
 * <li>{@code /bleachvfx stats}: live VFX particles (against the cap), running effects and mesh primitives by type
 * (against their pools);</li>
 * <li>{@code /bleachvfx play <kind>}: plays an effect at the local player as if the server had sent it;</li>
 * <li>{@code /bleachvfx screen <treatment>}: plays one edge-of-screen treatment on its own for 2.5 s.</li>
 * </ul>
 */
final class VfxCommands {
    private static final int[] COUNTS = new int[5];

    static void register(RegisterClientCommandsEvent event) {
        CommandDispatcher<CommandSourceStack> d = event.getDispatcher();
        d.register(Commands.literal("bleachvfx")
                .then(Commands.literal("stats").executes(ctx -> {
                    say(Component.translatable("bleachmod.vfx.stats", BleachParticle.live, VfxTune.GLOBAL_PARTICLE_CAP + 1,
                            VfxTimeline.count(), VfxTune.MAX_INSTANCES));
                    VfxMesh.counts(COUNTS);
                    say(Component.translatable("bleachmod.vfx.stats_mesh", COUNTS[0], VfxMesh.MAX_RIBBONS, COUNTS[1], VfxMesh.MAX_BEAMS,
                            COUNTS[2], VfxMesh.MAX_RINGS, COUNTS[3], VfxMesh.MAX_ARCS, COUNTS[4], VfxMesh.MAX_DECALS));
                    say(Component.translatable(VfxConfig.fancyGlow() ? "bleachmod.vfx.stats_glow_on" : "bleachmod.vfx.stats_glow_off"));
                    say(Component.translatable(VfxBigMoment.enabled() ? "bleachmod.vfx.stats_big_on" : "bleachmod.vfx.stats_big_off",
                            VfxBigMoment.active(), VfxBigMoment.SLOTS));
                    say(Component.translatable(VfxLight.enabled() ? "bleachmod.vfx.stats_light_on" : "bleachmod.vfx.stats_light_off",
                            VfxLight.active(), VfxLight.POOL, VfxLight.SLOTS));
                    return 1;
                }))
                .then(Commands.literal("screen").then(Commands.argument("treatment", StringArgumentType.word())
                        .suggests((ctx, builder) -> {
                            for (String name : VfxScreen.NAMES) {
                                if (name.startsWith(builder.getRemainingLowerCase())) {
                                    builder.suggest(name);
                                }
                            }
                            return builder.buildFuture();
                        })
                        .executes(ctx -> {
                            String name = StringArgumentType.getString(ctx, "treatment").toLowerCase(Locale.ROOT);
                            for (int i = 0; i < VfxScreen.NAMES.length; i++) {
                                if (VfxScreen.NAMES[i].equals(name)) {
                                    VfxScreen.start(i, VfxScreen.DEMO_COLORS[i], 1f, 50);
                                    return 1;
                                }
                            }
                            say(Component.translatable("bleachmod.vfx.unknown_kind", name));
                            return 0;
                        })))
                .then(Commands.literal("play").then(Commands.argument("kind", StringArgumentType.word())
                        .suggests((ctx, builder) -> {
                            for (VfxKind k : VfxKind.values()) {
                                String name = k.name().toLowerCase(Locale.ROOT);
                                if (name.startsWith(builder.getRemainingLowerCase())) {
                                    builder.suggest(name);
                                }
                            }
                            return builder.buildFuture();
                        })
                        .executes(ctx -> {
                            String name = StringArgumentType.getString(ctx, "kind").toUpperCase(Locale.ROOT);
                            for (VfxKind k : VfxKind.values()) {
                                if (k.name().equals(name)) {
                                    VfxClient.preview(k);
                                    return 1;
                                }
                            }
                            say(Component.translatable("bleachmod.vfx.unknown_kind", name));
                            return 0;
                        }))));
    }

    private static void say(Component message) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null) {
            mc.player.sendSystemMessage(message);
        }
    }

    private VfxCommands() {
    }
}
