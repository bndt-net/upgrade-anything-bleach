package com.bleachmod.client.look;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import com.bleachmod.BleachMod;
import com.bleachmod.client.look.LookPieces.Piece;
import com.bleachmod.combat.SealedBladeItem;
import com.bleachmod.core.ModAttachments;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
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
import net.minecraft.util.Util;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemDisplayContext;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.model.standalone.SimpleUnbakedStandaloneModel;
import net.neoforged.neoforge.client.model.standalone.StandaloneModelKey;
import net.neoforged.neoforge.client.renderstate.AvatarRenderStateModifier;

/**
 * Draws a player's stage look: solid pieces on the body that show their path stage (third person, other players, the
 * inventory doll; the first-person view never draws the body, so it is not seen there).
 *
 * <p>Flow: path, stage, release and the mask flag are synced to every tracking client ({@code ModAttachments.SOUL});
 * {@link #MODIFIER} looks the player's look up in {@link LookPieces}, runs the change animation ({@link LookMotion})
 * and puts the pieces to draw, each with its baked quads and its current scale, into the render state; {@link #submit}
 * then places each on its body part, so it follows the part through walking, sneaking, swimming and swinging. Head
 * pieces are left out under a helmet or any head item and while the Visored mask is on; the hilt is left out while the
 * Sealed Blade is in the main hand. Nothing is stored on the player and nothing is sent: drawing only.
 */
public final class LookLayer extends RenderLayer<AvatarRenderState, PlayerModel> {
    /** Pieces to draw, set on the render state by {@link #MODIFIER}; absent when the player has no look. */
    public static final ContextKey<List<Drawn>> DRAWN = new ContextKey<>(BleachMod.id("stage_look"));

    /** Smallest scale still drawn while a piece grows in or shrinks away. */
    private static final float MIN_SCALE = 0.02f;

    /** Baked quads per piece id (keys registered once; values looked up from the model manager). */
    private static final Map<String, StandaloneModelKey<ItemQuads>> KEYS = new ConcurrentHashMap<>();

    /** One piece to draw at a scale (1 outside a change of look). */
    public record Drawn(Piece piece, ItemQuads quads, float scale) {
    }

    private final boolean slim;

    public LookLayer(RenderLayerParent<AvatarRenderState, PlayerModel> renderer, boolean slim) {
        super(renderer);
        this.slim = slim;
    }

    // ------------------------------------------------------------------ models

    /** Registers every {@code bleachmod:item/look/<id>} model as a standalone model baked to item quads. */
    static void registerModels(ModelEvent.RegisterStandalone event) {
        for (Piece piece : LookPieces.pieces()) {
            var modelId = piece.model();
            StandaloneModelKey<ItemQuads> key = KEYS.computeIfAbsent(piece.id(),
                    id -> new StandaloneModelKey<>(modelId::toString));
            event.register(key, new SimpleUnbakedStandaloneModel<>(modelId, (model, baker, _) -> ItemQuads.split(
                    model.bakeTopGeometry(model.getTopTextureSlots(), baker, BlockModelRotation.IDENTITY).getAll())));
        }
    }

    // ------------------------------------------------------------------ extraction

    /** Puts a player's look into its render state. Cheap no-op for players without one. */
    static final AvatarRenderStateModifier MODIFIER = new AvatarRenderStateModifier() {
        @Override
        public <T extends Avatar & ClientAvatarEntity> void accept(T avatar, AvatarRenderState state) {
            if (!(avatar instanceof Player player) || !LookConfig.enabled() || !player.hasData(ModAttachments.SOUL)) {
                return;
            }
            SoulData data = Progression.get(player);
            LookMotion.Frame frame = LookMotion.update(player.getUUID(), LookPieces.find(data), Util.getMillis());
            if (frame == null) {
                return;
            }
            boolean headFree = player.getItemBySlot(EquipmentSlot.HEAD).isEmpty() && !data.masked();
            boolean bladeOut = player.getMainHandItem().getItem() instanceof SealedBladeItem;
            List<Drawn> out = new ArrayList<>(12);
            if (frame.current() != null) {
                for (Piece piece : frame.current().pieces()) {
                    add(out, piece, frame.in(piece), headFree, bladeOut);
                }
            }
            if (frame.changing() && frame.previous() != null) {
                for (Piece piece : frame.previous().pieces()) {
                    add(out, piece, frame.out(piece), headFree, bladeOut);
                }
            }
            if (!out.isEmpty()) {
                state.setRenderData(DRAWN, out);
            }
        }
    };

    private static void add(List<Drawn> out, Piece piece, float scale, boolean headFree, boolean bladeOut) {
        if (scale < MIN_SCALE || !headFree && piece.has(LookPieces.HEADWEAR) || bladeOut && piece.has(LookPieces.SHEATHED)) {
            return;
        }
        StandaloneModelKey<ItemQuads> key = KEYS.get(piece.id());
        ItemQuads quads = key == null ? null : Minecraft.getInstance().getModelManager().getStandaloneModel(key);
        if (quads != null && !quads.isEmpty()) {
            out.add(new Drawn(piece, quads, scale));
        }
    }

    // ------------------------------------------------------------------ drawing

    @Override
    public void submit(PoseStack poseStack, SubmitNodeCollector collector, int lightCoords, AvatarRenderState state,
                       float yRot, float xRot) {
        List<Drawn> drawn = state.getRenderData(DRAWN);
        if (drawn == null || state.isInvisible) {
            return;
        }
        PlayerModel model = this.getParentModel();
        for (Drawn d : drawn) {
            Piece p = d.piece();
            ModelPart part = switch (p.part()) {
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
            poseStack.pushPose();
            model.root().translateAndRotate(poseStack);
            part.translateAndRotate(poseStack);
            poseStack.translate((p.x() + (this.slim ? p.slimDx() : 0f)) / 16f, p.y() / 16f, p.z() / 16f);
            if (this.slim && p.slimScaleX() != 1f) {
                poseStack.scale(p.slimScaleX(), 1f, 1f);
            }
            float s = d.scale();
            if (s != 1f) {
                // grow out of / shrink into the piece's root on the body
                poseStack.translate(p.px() / 16f, p.py() / 16f, p.pz() / 16f);
                poseStack.scale(s, s, s);
                poseStack.translate(-p.px() / 16f, -p.py() / 16f, -p.pz() / 16f);
            }
            // same flip as CustomHeadLayer.translateToHead: model +Y up, model -Z (north) to the front
            poseStack.rotateDegrees(Axis.YP, 180f);
            poseStack.scale(1f, -1f, -1f);
            poseStack.translate(-0.5f, -0.5f, -0.5f);
            collector.submitItem(poseStack, ItemDisplayContext.NONE, lightCoords, OverlayTexture.NO_OVERLAY,
                    state.outlineColor, new int[0], d.quads(), ItemStackRenderState.FoilType.NONE);
            poseStack.popPose();
        }
    }
}
