package com.bleachmod.client.armor;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import com.bleachmod.client.armor.ArmorParts.Part;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;

import net.minecraft.client.Minecraft;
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
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.model.standalone.SimpleUnbakedStandaloneModel;
import net.neoforged.neoforge.client.model.standalone.StandaloneModelKey;

/**
 * Draws the true 3D parts of the mod's armour sets (flaring hakama, hanging sleeves, haori skirts, capes, hoods,
 * horns, bone plates) on players, on top of the painted equipment shell.
 *
 * <p>No extra sync or render-state data is needed: vanilla already copies the four worn armour stacks into
 * {@code HumanoidRenderState.head/chest/legs/feetEquipment}. Each stack with rows in {@link ArmorParts} gets its
 * standalone baked models ({@code bleachmod:item/armor/<model>}, registered in {@link #registerModels}) drawn on the
 * named body part of the already-posed {@link PlayerModel}, so they follow walking, sneaking and swinging. Hanging
 * panels add a sway angle derived from the posed legs / arms and the vanilla cape values (see {@link ArmorParts.Sway}).
 * Cost when nothing of ours is worn: four empty-or-map-miss checks.
 */
public final class ArmorGeometryLayer extends RenderLayer<AvatarRenderState, PlayerModel> {
    private static final Map<String, StandaloneModelKey<ItemQuads>> KEYS = new ConcurrentHashMap<>();
    private static final int[] NO_TINT = new int[0];

    private final boolean slim;

    public ArmorGeometryLayer(RenderLayerParent<AvatarRenderState, PlayerModel> renderer, boolean slim) {
        super(renderer);
        this.slim = slim;
    }

    /** {@code bleachmod:item/armor/<model>}. */
    static Identifier modelId(String model) {
        return Identifier.fromNamespaceAndPath("bleachmod", "item/armor/" + model);
    }

    /** Registers every part model of {@link ArmorParts} as a standalone model baked to item quads. */
    static void registerModels(ModelEvent.RegisterStandalone event) {
        for (String model : ArmorParts.modelNames()) {
            Identifier id = modelId(model);
            StandaloneModelKey<ItemQuads> key = KEYS.computeIfAbsent(model, m -> new StandaloneModelKey<>(id::toString));
            event.register(key, new SimpleUnbakedStandaloneModel<>(id, (unbaked, baker, _) -> ItemQuads.split(
                    unbaked.bakeTopGeometry(unbaked.getTopTextureSlots(), baker, BlockModelRotation.IDENTITY).getAll())));
        }
    }

    @Override
    public void submit(PoseStack poseStack, SubmitNodeCollector collector, int lightCoords, AvatarRenderState state,
                       float yRot, float xRot) {
        if (state.isInvisible) {
            return;
        }
        this.submitStack(poseStack, collector, lightCoords, state, state.headEquipment);
        this.submitStack(poseStack, collector, lightCoords, state, state.chestEquipment);
        this.submitStack(poseStack, collector, lightCoords, state, state.legsEquipment);
        this.submitStack(poseStack, collector, lightCoords, state, state.feetEquipment);
    }

    private void submitStack(PoseStack poseStack, SubmitNodeCollector collector, int lightCoords, AvatarRenderState state,
                             ItemStack stack) {
        if (stack.isEmpty()) {
            return;
        }
        List<Part> parts = ArmorParts.get(BuiltInRegistries.ITEM.getKey(stack.getItem()));
        if (parts == null) {
            return;
        }
        PlayerModel model = this.getParentModel();
        var models = Minecraft.getInstance().getModelManager();
        ItemStackRenderState.FoilType foil = stack.hasFoil() ? ItemStackRenderState.FoilType.STANDARD
                : ItemStackRenderState.FoilType.NONE;
        for (Part p : parts) {
            ModelPart bone = bone(model, p.bone());
            if (!bone.visible) {
                continue;
            }
            StandaloneModelKey<ItemQuads> key = KEYS.get(p.model());
            ItemQuads quads = key == null ? null : models.getStandaloneModel(key);
            if (quads == null || quads.isEmpty()) {
                continue;
            }
            poseStack.pushPose();
            model.root().translateAndRotate(poseStack);
            bone.translateAndRotate(poseStack);
            poseStack.translate((p.x() + (this.slim ? p.slimDx() : 0f)) / 16f, p.y() / 16f, p.z() / 16f);
            float pitch = sway(p, model, bone, state);
            if (pitch != 0f) {
                poseStack.rotate(Axis.XP, pitch);
            }
            if (p.sway() == ArmorParts.Sway.CAPE && p.cape() != 0f) {
                poseStack.rotate(Axis.ZP, -p.cape() * state.capeLean2 * 0.5f * Mth.DEG_TO_RAD);
            }
            // same flip as CharmLayer / CustomHeadLayer: model +Y up, model -Z (north) to the front
            poseStack.rotateDegrees(Axis.YP, 180f);
            poseStack.scale(1f, -1f, -1f);
            poseStack.translate(-0.5f, -0.5f, -0.5f);
            collector.submitItem(poseStack, ItemDisplayContext.NONE, lightCoords, OverlayTexture.NO_OVERLAY,
                    state.outlineColor, NO_TINT, quads, foil);
            poseStack.popPose();
        }
    }

    private static ModelPart bone(PlayerModel model, ArmorParts.Bone bone) {
        return switch (bone) {
            case HEAD -> model.head;
            case BODY -> model.body;
            case RIGHT_ARM -> model.rightArm;
            case LEFT_ARM -> model.leftArm;
            case RIGHT_LEG -> model.rightLeg;
            case LEFT_LEG -> model.leftLeg;
        };
    }

    /**
     * Extra pitch (radians, about the part's own X axis at its anchor; positive swings the lower end backward) that
     * keeps a hanging panel clear of the striding legs, lets a cape billow, or lets a sleeve hang.
     */
    static float sway(Part p, PlayerModel model, ModelPart bone, AvatarRenderState state) {
        float r = model.rightLeg.xRot;
        float l = model.leftLeg.xRot;
        float crouchFront = state.isCrouching ? ArmorParts.CROUCH_FRONT_PITCH : 0f;
        float crouchBack = state.isCrouching ? ArmorParts.CROUCH_BACK_PITCH : 0f;
        float a = switch (p.sway()) {
            case NONE -> 0f;
            case FRONT -> p.gain() * Math.min(0f, Math.min(r, l)) - crouchFront;
            case FRONT_LEFT -> p.gain() * Math.min(0f, l) - crouchFront;
            case FRONT_RIGHT -> p.gain() * Math.min(0f, r) - crouchFront;
            case BACK -> p.gain() * Math.max(0f, Math.max(r, l)) + crouchBack;
            case SIDE_LEFT -> p.gain() * l - crouchFront * 0.5f;
            case SIDE_RIGHT -> p.gain() * r - crouchFront * 0.5f;
            case CAPE -> {
                float cape = p.cape() * (state.capeLean * 0.5f + state.capeFlap) * Mth.DEG_TO_RAD;
                float legs = p.gain() * Math.max(0f, Math.max(r, l));
                yield Math.max(Math.max(cape, legs), 0f) + (state.isCrouching ? ArmorParts.CROUCH_CAPE_PITCH : 0f);
            }
            case SLEEVE -> -p.gain() * bone.xRot;
        };
        return Mth.clamp(a, -ArmorParts.MAX_SWAY, ArmorParts.MAX_SWAY);
    }
}
