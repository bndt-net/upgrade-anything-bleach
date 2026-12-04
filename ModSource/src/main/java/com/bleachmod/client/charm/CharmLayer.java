package com.bleachmod.client.charm;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.CharmData;
import com.bleachmod.core.ModAttachments;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;

import net.minecraft.client.Minecraft;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.block.dispatch.BlockModelRotation;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.geometry.ItemQuads;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.model.standalone.SimpleUnbakedStandaloneModel;
import net.neoforged.neoforge.client.model.standalone.StandaloneModelKey;
import net.neoforged.neoforge.client.renderstate.AvatarRenderStateModifier;

/**
 * Draws a player's equipped charms on the body as small 3D models (third person, other players, the inventory doll).
 *
 * <p>Flow: the charm attachment is synced to every tracking client; {@link #MODIFIER} copies the equipped charms into
 * the player's render state during extraction (resolving each to its baked {@code <id>_worn} quads, registered as
 * standalone models in {@link #registerModels}); {@link #submit} then places each one on its body part using
 * {@link CharmAnchors}. Nothing is stored or drawn when no charm is equipped. The first-person view never draws the
 * player body, so the layer is not seen there.
 */
public final class CharmLayer extends RenderLayer<AvatarRenderState, PlayerModel> {
    /** Charms to draw, set on the render state by {@link #MODIFIER}; absent when nothing is equipped. */
    public static final ContextKey<List<Worn>> WORN = new ContextKey<>(BleachMod.id("worn_charms"));

    /** Baked worn-model quads per charm item id (keys registered once; values looked up from the model manager). */
    private static final Map<Identifier, StandaloneModelKey<ItemQuads>> KEYS = new ConcurrentHashMap<>();

    /** One charm to draw: its anchor, its index within its anchor group, and either worn quads or a fallback item. */
    public record Worn(CharmAnchors.Anchor anchor, int groupIndex, ItemQuads quads, ItemStackRenderState fallback,
                       boolean foil) {
    }

    private final boolean slim;

    public CharmLayer(RenderLayerParent<AvatarRenderState, PlayerModel> renderer, boolean slim) {
        super(renderer);
        this.slim = slim;
    }

    // ------------------------------------------------------------------ models

    /** Registers every {@code bleachmod:item/<id>_worn} model as a standalone model baked to item quads. */
    static void registerModels(ModelEvent.RegisterStandalone event) {
        for (Identifier itemId : CharmAnchors.wornIds()) {
            Identifier modelId = CharmAnchors.wornModel(itemId);
            StandaloneModelKey<ItemQuads> key = KEYS.computeIfAbsent(itemId,
                    id -> new StandaloneModelKey<>(modelId::toString));
            event.register(key, new SimpleUnbakedStandaloneModel<>(modelId, (model, baker, _) -> ItemQuads.split(
                    model.bakeTopGeometry(model.getTopTextureSlots(), baker, BlockModelRotation.IDENTITY).getAll())));
        }
    }

    // ------------------------------------------------------------------ extraction

    /** Copies the equipped charms of a player into its render state. Cheap no-op when none are equipped. */
    static final AvatarRenderStateModifier MODIFIER = new AvatarRenderStateModifier() {
        @Override
        public <T extends Avatar & ClientAvatarEntity> void accept(T avatar, AvatarRenderState state) {
            if (!(avatar instanceof Player player) || !player.hasData(ModAttachments.CHARMS)) {
                return;
            }
            CharmData data = player.getData(ModAttachments.CHARMS);
            if (data.isEmpty()) {
                return;
            }
            Minecraft mc = Minecraft.getInstance();
            List<Worn> out = new ArrayList<>(CharmData.SIZE);
            Map<String, Integer> groups = new HashMap<>(4);
            for (ItemStack stack : data.slots()) {
                if (stack.isEmpty()) {
                    continue;
                }
                Identifier id = BuiltInRegistries.ITEM.getKey(stack.getItem());
                CharmAnchors.Anchor anchor = CharmAnchors.get(id);
                ItemQuads quads = null;
                ItemStackRenderState fallback = null;
                if (anchor != null) {
                    StandaloneModelKey<ItemQuads> key = KEYS.get(id);
                    quads = key == null ? null : mc.getModelManager().getStandaloneModel(key);
                }
                if (quads == null || quads.isEmpty()) {
                    // no worn model: draw the item itself (its normal item model) at the anchor or the default hip
                    if (anchor == null) {
                        anchor = CharmAnchors.DEFAULT;
                    }
                    quads = null;
                    fallback = new ItemStackRenderState();
                    mc.getItemModelResolver().updateForLiving(fallback, stack, ItemDisplayContext.FIXED, player);
                    if (fallback.isEmpty()) {
                        continue;
                    }
                }
                int index = groups.merge(anchor.group(), 1, Integer::sum) - 1;
                out.add(new Worn(anchor, index, quads, fallback, stack.hasFoil()));
                if (quads != null && CharmAnchors.paired(id)) {
                    // a pair (weights on both ankles): the same model again on the opposite limb
                    CharmAnchors.Anchor twin = CharmAnchors.mirror(anchor);
                    int twinIndex = groups.merge(twin.group(), 1, Integer::sum) - 1;
                    out.add(new Worn(twin, twinIndex, quads, null, stack.hasFoil()));
                }
            }
            if (!out.isEmpty()) {
                state.setRenderData(WORN, out);
            }
        }
    };

    // ------------------------------------------------------------------ drawing

    @Override
    public void submit(PoseStack poseStack, SubmitNodeCollector collector, int lightCoords, AvatarRenderState state,
                       float yRot, float xRot) {
        List<Worn> worn = state.getRenderData(WORN);
        if (worn == null || state.isInvisible) {
            return;
        }
        PlayerModel model = this.getParentModel();
        for (Worn w : worn) {
            CharmAnchors.Anchor a = w.anchor();
            ModelPart part = switch (a.part()) {
                case HEAD -> model.head;
                case BODY -> model.body;
                case RIGHT_ARM -> model.rightArm;
                case LEFT_ARM -> model.leftArm;
                case RIGHT_LEG -> model.rightLeg;
                case LEFT_LEG -> model.leftLeg;
            };
            if (!part.visible) {
                continue;
            }
            int n = w.groupIndex();
            float dx = a.x() + n * a.stepX() + (this.slim ? a.slimDx() : 0f);
            float dy = a.y() + n * a.stepY();
            float dz = a.z() + n * a.stepZ();
            poseStack.pushPose();
            model.root().translateAndRotate(poseStack);
            part.translateAndRotate(poseStack);
            poseStack.translate(dx / 16f, dy / 16f, dz / 16f);
            if (this.slim && a.slimScaleX() != 1f) {
                poseStack.scale(a.slimScaleX(), 1f, 1f);
            }
            poseStack.rotateDegrees(Axis.YP, a.yaw());
            poseStack.rotateDegrees(Axis.XP, a.pitch());
            poseStack.rotateDegrees(Axis.ZP, a.roll());
            // same flip as CustomHeadLayer.translateToHead: model +Y up, model -Z (north) to the front
            poseStack.rotateDegrees(Axis.YP, 180f);
            float s = a.scale();
            poseStack.scale(s, -s, -s);
            if (w.quads() != null) {
                poseStack.translate(-0.5f, -0.5f, -0.5f);
                collector.submitItem(poseStack, ItemDisplayContext.NONE, lightCoords, OverlayTexture.NO_OVERLAY,
                        state.outlineColor, new int[0], w.quads(),
                        w.foil() ? ItemStackRenderState.FoilType.STANDARD : ItemStackRenderState.FoilType.NONE);
            } else if (w.fallback() != null) {
                w.fallback().submit(poseStack, collector, lightCoords, OverlayTexture.NO_OVERLAY, state.outlineColor);
            }
            poseStack.popPose();
        }
    }
}
