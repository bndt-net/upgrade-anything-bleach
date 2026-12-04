package com.bleachmod.client.anim;

import java.lang.reflect.Field;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

import org.slf4j.Logger;

import com.mojang.logging.LogUtils;

import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.entity.ArmorModelSet;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.layers.HumanoidArmorLayer;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.world.entity.player.PlayerModelType;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/**
 * Puts {@link PosedPlayerModel} into the two player renderers (wide and slim), for the body and for the armour layer's
 * models, each time the renderers are built ({@link EntityRenderersEvent.AddLayers}, also after a resource reload).
 *
 * <p>Why this way: in 26.3 the body is posed only inside {@code Model.setupAnim(state)}, which the model feature
 * renderer calls right before drawing; NeoForge offers a render-state hook for part <em>visibility</em> only, a layer
 * cannot move the base model, this project has no mixins, and NeoForge's custom {@code HumanoidModel.ArmPose} needs an
 * enum-extension file in {@code META-INF} (another lane). So the renderer's model fields are set by reflection: the
 * protected {@code LivingEntityRenderer.model} and the armour layer's {@code modelSet} / {@code babyModelSet}. A model
 * is only replaced while it is exactly vanilla's {@link PlayerModel} (another mod's subclass is left alone), and the
 * new model is built on the old one's baked parts. If reflection is refused, poses are simply not drawn.
 */
final class ModelSwap {
    private static final Logger LOG = LogUtils.getLogger();
    private static boolean warned;

    private ModelSwap() {
    }

    static void swap(EntityRenderersEvent.AddLayers event) {
        for (PlayerModelType skin : event.getSkins()) {
            AvatarRenderer<AbstractClientPlayer> renderer = event.getPlayerRenderer(skin);
            if (renderer != null) {
                swap(renderer, skin == PlayerModelType.SLIM);
            }
        }
    }

    @SuppressWarnings({"rawtypes", "unchecked"})
    private static void swap(AvatarRenderer<?> renderer, boolean slim) {
        try {
            Field modelField = LivingEntityRenderer.class.getDeclaredField("model");
            modelField.setAccessible(true);
            Object model = modelField.get(renderer);
            if (model != null && model.getClass() == PlayerModel.class) {
                modelField.set(renderer, new PosedPlayerModel(((PlayerModel) model).root(), slim));
            }
            Field layersField = LivingEntityRenderer.class.getDeclaredField("layers");
            layersField.setAccessible(true);
            Field setField = HumanoidArmorLayer.class.getDeclaredField("modelSet");
            Field babyField = HumanoidArmorLayer.class.getDeclaredField("babyModelSet");
            setField.setAccessible(true);
            babyField.setAccessible(true);
            for (Object layer : (List) layersField.get(renderer)) {
                if (layer instanceof HumanoidArmorLayer armor) {
                    Map<Object, Object> done = new IdentityHashMap<>();
                    ArmorModelSet<?> set = (ArmorModelSet<?>) setField.get(armor);
                    ArmorModelSet<?> baby = (ArmorModelSet<?>) babyField.get(armor);
                    ArmorModelSet<?> posed = posed(set, slim, done);
                    setField.set(armor, posed);
                    babyField.set(armor, baby == set ? posed : posed(baby, slim, done));
                }
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            if (!warned) {
                warned = true;
                LOG.warn("Bleach poses: could not put the posed player model in place, poses will not be drawn", e);
            }
        }
    }

    /** The set with every plain {@link PlayerModel} replaced by a posed one on the same parts (each once). */
    @SuppressWarnings({"rawtypes", "unchecked"})
    private static ArmorModelSet<?> posed(ArmorModelSet<?> set, boolean slim, Map<Object, Object> done) {
        if (set == null) {
            return null;
        }
        return ((ArmorModelSet) set).map(m -> done.computeIfAbsent(m, k -> k != null && k.getClass() == PlayerModel.class
                ? new PosedPlayerModel(((PlayerModel) k).root(), slim) : k));
    }
}
