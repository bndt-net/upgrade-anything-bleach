package com.bleachmod.client.armor;

import java.util.ArrayList;
import java.util.List;

import com.bleachmod.client.armor.ArmorParts.Part;
import com.bleachmod.client.armor.ArmorParts.Sway;
import com.geckolib.animatable.GeoItem;
import com.geckolib.renderer.GeoArmorRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;

import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.PlayerModelType;
import net.minecraft.world.item.Item;

/**
 * Draws one armour item's GeckoLib model on its wearer and moves its cloth.
 *
 * <p>GeckoLib lines the model's {@code armorHead / armorBody / armorLeftArm ...} bones up with the wearer's body
 * parts. Every piece here may carry parts on any of them (a hakama's waist tie sits on the body, a hood's cowl on the
 * shoulders), so all of them are drawn for every slot; a bone the model lacks is skipped. The hanging parts are
 * child bones cut into segments, and {@link #cloth} turns each segment from the wearer's legs, arms and cape values.
 * The same arithmetic is in {@code ModSource/tools/models/armor/geo_view.py}, which the clipping check poses the
 * models with: change both together.
 */
public final class SoulArmorRenderer<T extends Item & GeoItem, R extends HumanoidRenderState & GeoRenderState>
        extends GeoArmorRenderer<T, R> {
    private static final List<ArmorSegment> WORN = List.of(ArmorSegment.HEAD, ArmorSegment.CHEST,
            ArmorSegment.LEFT_ARM, ArmorSegment.RIGHT_ARM, ArmorSegment.LEFT_LEG, ArmorSegment.RIGHT_LEG);
    private static final List<ArmorSegment> WORN_ON_FEET = List.of(ArmorSegment.HEAD, ArmorSegment.CHEST,
            ArmorSegment.LEFT_ARM, ArmorSegment.RIGHT_ARM, ArmorSegment.LEFT_FOOT, ArmorSegment.RIGHT_FOOT);
    private static final int MAX_SEGMENTS = 4;

    /** A part this renderer moves: its row and the bone of each of its segments. */
    private record Driven(Part part, String[] bones) {
    }

    private final Driven[] driven;
    private final float[] pitch = new float[MAX_SEGMENTS];
    private final float[] roll = new float[MAX_SEGMENTS];

    public SoulArmorRenderer(T item) {
        super(item);
        List<Driven> list = new ArrayList<>();
        List<Part> parts = ArmorParts.get(BuiltInRegistries.ITEM.getKey(item));
        if (parts != null) {
            for (Part part : parts) {
                if (part.sway() == Sway.NONE && part.slimDx() == 0f) {
                    continue;
                }
                int n = Math.min(Math.max(part.segments(), 1), MAX_SEGMENTS);
                String[] bones = new String[n];
                for (int k = 0; k < n; k++) {
                    bones[k] = ArmorParts.boneName(part.model(), k);
                }
                list.add(new Driven(part, bones));
            }
        }
        this.driven = list.toArray(Driven[]::new);
    }

    @Override
    public List<ArmorSegment> getSegmentsForSlot(R renderState, EquipmentSlot slot) {
        return switch (slot) {
            case HEAD, CHEST, LEGS -> WORN;
            case FEET -> WORN_ON_FEET;
            default -> List.of();
        };
    }

    @Override
    public void adjustModelBonesForRender(RenderPassInfo<R> renderPassInfo, BoneSnapshots snapshots) {
        super.adjustModelBonesForRender(renderPassInfo, snapshots);
        if (driven.length == 0) {
            return;
        }
        R state = renderPassInfo.renderState();
        HumanoidModel<?> base = state.getGeckolibData(BASE_MODEL);
        if (base == null) {
            return;
        }
        // super has just posed the base model for this wearer, so its parts hold this frame's angles
        float rightLeg = base.rightLeg.xRot;
        float leftLeg = base.leftLeg.xRot;
        boolean player = state instanceof AvatarRenderState;
        boolean slim = false;
        float capeAngle = state.walkAnimationSpeed * ArmorParts.MOB_CAPE_LEAN;
        float capeSide = 0f;
        if (state instanceof AvatarRenderState avatar) {
            slim = avatar.skin.model() == PlayerModelType.SLIM;
            capeAngle = (avatar.capeLean * 0.5f + avatar.capeFlap) * Mth.DEG_TO_RAD;
            capeSide = avatar.capeLean2 * 0.5f * Mth.DEG_TO_RAD;
        }
        for (Driven d : driven) {
            Part part = d.part();
            int n = d.bones().length;
            if (part.sway() != Sway.NONE) {
                float arm = switch (part.bone()) {
                    case RIGHT_ARM -> base.rightArm.xRot;
                    case LEFT_ARM -> base.leftArm.xRot;
                    default -> 0f;
                };
                cloth(part, n, rightLeg, leftLeg, arm, state.isCrouching, player, capeAngle, capeSide,
                        state.walkAnimationPos, state.walkAnimationSpeed, state.ageInTicks, pitch, roll);
            } else {
                pitch[0] = 0f;
                roll[0] = 0f;
            }
            float shift = slim ? part.slimDx() : 0f;
            for (int k = 0; k < n; k++) {
                // a model pitch is the opposite turn about GeckoLib's X; a roll is the same turn about its Z
                final float rx = -pitch[k];
                final float rz = roll[k];
                final float tx = k == 0 ? shift : 0f;
                snapshots.ifPresent(d.bones()[k], snapshot -> snapshot.setRotX(rx).setRotZ(rz).setTranslateX(tx));
            }
        }
    }

    /**
     * The angle of each segment of a hanging part against the one above it, in radians, in the wearer's model space:
     * a positive pitch swings the lower end back, a positive roll tips it to the wearer's right. Segment 0 hangs from
     * the body part. Mirrored line for line by {@code cloth} in {@code geo_view.py}.
     *
     * @param rightLeg  the legs' pitch (negative: that leg is forward)
     * @param arm       the pitch of the arm the part is on (SLEEVE only)
     * @param capeAngle how far a cape streams behind the wearer
     * @param capeSide  how far a cape leans sideways while turning (players only)
     */
    static void cloth(Part part, int n, float rightLeg, float leftLeg, float arm, boolean crouch, boolean player,
                      float capeAngle, float capeSide, float walkPos, float walkSpeed, float age,
                      float[] pitch, float[] roll) {
        float g = part.gain();
        Sway kind = part.sway();
        float crouchFront = crouch ? ArmorParts.CROUCH_FRONT_PITCH : 0f;
        float a = 0f;
        float lean = 0f;
        float spread = 0f;      // the share of the angle that is cloth streaming (spread down the segments)
        switch (kind) {
            case FRONT -> a = g * Math.min(0f, Math.min(rightLeg, leftLeg)) - crouchFront;
            case FRONT_LEFT -> a = g * Math.min(0f, leftLeg) - crouchFront;
            case FRONT_RIGHT -> a = g * Math.min(0f, rightLeg) - crouchFront;
            case BACK -> {
                spread = ArmorParts.TAIL_LEAN * Math.max(0f, capeAngle);
                a = g * Math.max(0f, Math.max(rightLeg, leftLeg)) + (crouch ? ArmorParts.CROUCH_BACK_PITCH : 0f);
            }
            case SIDE_LEFT -> a = g * leftLeg - 0.5f * crouchFront;
            case SIDE_RIGHT -> a = g * rightLeg - 0.5f * crouchFront;
            case CAPE -> {
                spread = part.cape() * Math.max(0f, capeAngle);
                a = g * Math.max(0f, Math.max(rightLeg, leftLeg)) + (crouch ? ArmorParts.CROUCH_CAPE_PITCH : 0f);
                if (player) {
                    lean = -part.cape() * capeSide;
                }
            }
            case SLEEVE -> a = -g * arm;
            default -> {
            }
        }
        float top = n == 1 ? 1f : n == 2 ? ArmorParts.SPREAD_TOP_2 : ArmorParts.SPREAD_TOP_3;
        float rest = n == 1 ? 0f : n == 2 ? ArmorParts.SPREAD_REST_2 : ArmorParts.SPREAD_REST_3;
        boolean front = kind == Sway.FRONT || kind == Sway.FRONT_LEFT || kind == Sway.FRONT_RIGHT;
        boolean moving = kind != Sway.NONE && kind != Sway.SIDE_LEFT && kind != Sway.SIDE_RIGHT;
        for (int k = 0; k < n; k++) {
            float p = k == 0 ? Math.max(a, spread * top) : a * ArmorParts.SEGMENT_CURL + spread * rest;
            if (front && k == 0) {
                p = a;
            }
            if (moving && n > 1) {
                p += ArmorParts.WALK_WAVE * walkSpeed * (k + 1) * Mth.sin(walkPos * 1.3324f - k * 1.1f);
                p += ArmorParts.IDLE_WAVE * (k + 1) * Mth.sin(age * 0.09f + k * 0.8f);
            }
            float limit = k == 0 ? ArmorParts.MAX_SWAY : ArmorParts.MAX_BEND;
            pitch[k] = Mth.clamp(p, -limit, limit);
            roll[k] = lean / n;
        }
    }
}
