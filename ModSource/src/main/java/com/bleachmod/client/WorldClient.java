package com.bleachmod.client;

import java.util.HashMap;
import java.util.Map;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.world.BuildingBlocks;
import com.bleachmod.world.GargantaPortalBlock;
import com.bleachmod.world.HollowTide;
import com.bleachmod.world.SenkaimonPortalBlock;
import com.bleachmod.world.SoulKingCrystalBlockEntity;
import com.bleachmod.world.SoulSocietyBlocks;
import com.bleachmod.world.WorldBlocks;
import com.bleachmod.world.WorldRules;
import com.geckolib.animatable.GeoAnimatable;
import com.geckolib.model.DefaultedBlockGeoModel;
import com.geckolib.renderer.GeoBlockRenderer;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.GeoRenderer;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.ARGB;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.common.NeoForge;

/**
 * World lane client side.
 * <ul>
 * <li>Render layers come from the textures (alpha 0/255 = cutout, partial alpha = translucent) and from
 * {@code force_translucent} on the portal models, not from code.</li>
 * <li>Hueco Mundo's black sky, fixed crescent moon (moon_phase waning_crescent, fixed moon/star angles), pale fog and
 * cloudless sky are environment attributes in {@code data/bleachmod/dimension_type/hueco_mundo.json}; the vanilla
 * sky renderer reads them directly.</li>
 * <li>The Dangai's look (no sky, dark purple fog, dim light) is likewise data in
 * {@code data/bleachmod/dimension_type/dangai.json}; the exit doorway forces translucent in its model.</li>
 * <li>Portal particles and sounds are in the blocks' {@code animateTick}.</li>
 * <li>Crossing a Senkaimon: while the local player stands in the gate's light and it would carry them, the screen fills
 * with that light; on the far side it clears again, as if stepping out of the glare. The server alone decides the
 * crossing; this only draws it.</li>
 * <li>Crossing a Garganta: while the local player stands in a gaping rift, black teeth close over the screen from both
 * sides, and part again on the far side. Again only a drawing of what the server decides.</li>
 * <li>The Hollow tide's "red moon": the fog is pulled toward red while a tide runs. The client works the tide out from
 * the synced game time ({@link HollowTide#redness}), so nothing is sent for it.</li>
 * </ul>
 */
public final class WorldClient {
    public static void init(IEventBus modBus) {
        NeoForge.EVENT_BUS.addListener(WorldClient::onFogColor);
        // The zabuton's seat entity is invisible, but every entity type needs a renderer or the client crashes.
        modBus.addListener((EntityRenderersEvent.RegisterRenderers event) -> {
            event.registerEntityRenderer(BuildingBlocks.SEAT.get(), NoopRenderer::new);
            event.registerBlockEntityRenderer(SoulSocietyBlocks.SOUL_KING_CRYSTAL_ENTITY.get(), c -> new CrystalRenderer<>(c));
        });
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> tickCrossings());
        modBus.addListener((RegisterGuiLayersEvent event) -> {
            event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS, BleachMod.id("senkaimon_whiteout"), WorldClient::renderWhiteout);
            event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS, BleachMod.id("garganta_maw"), WorldClient::renderMaw);
        });
    }

    // ---- crossing: the Senkaimon's light closes in, the Garganta's jaws close over the screen ----

    /** Client ticks after leaving a gate during which a change of world still counts as a crossing through it. */
    private static final int CROSSING_WINDOW_TICKS = 60;

    /** How far one crossing effect has taken the screen, 0 to 1, now and one tick ago. */
    private static final class Crossing {
        private float amount;
        private float before;
        private int ticksSince = Integer.MAX_VALUE;

        void reset() {
            this.amount = 0f;
            this.before = 0f;
            this.ticksSince = Integer.MAX_VALUE;
        }

        /** One client tick: grows while {@code inside}, falls away otherwise, and starts full just after a crossing. */
        void tick(boolean inside, boolean worldChanged, int growTicks, int fadeTicks) {
            this.before = this.amount;
            if (worldChanged && this.ticksSince <= CROSSING_WINDOW_TICKS) {
                // Just through (creative players cross in one tick): come out of the full effect.
                this.amount = 1f;
                this.before = 1f;
            }
            if (inside) {
                this.ticksSince = 0;
                this.amount = Math.min(1f, this.amount + 1f / growTicks);
            } else {
                if (this.ticksSince < Integer.MAX_VALUE) {
                    this.ticksSince++;
                }
                this.amount = Math.max(0f, this.amount - 1f / fadeTicks);
            }
        }

        /** The amount this frame, eased so it starts and ends gently. */
        float eased(DeltaTracker delta) {
            float amount = Mth.lerp(delta.getGameTimeDeltaPartialTick(false), this.before, this.amount);
            return amount <= 0.004f ? 0f : amount * amount * (3f - 2f * amount);
        }
    }

    private static final Crossing WHITEOUT = new Crossing();
    private static final Crossing MAW = new Crossing();
    private static @Nullable ResourceKey<Level> lastWorld;

    private static void tickCrossings() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        ClientLevel level = mc.level;
        if (player == null || level == null) {
            WHITEOUT.reset();
            MAW.reset();
            lastWorld = null;
            return;
        }
        if (mc.isPaused()) {
            WHITEOUT.before = WHITEOUT.amount;
            MAW.before = MAW.amount;
            return;
        }
        ResourceKey<Level> world = level.dimension();
        boolean worldChanged = lastWorld != null && world != lastWorld;
        lastWorld = world;
        // What the player stands in: the light of a Senkaimon that would carry them, or a gaping Garganta.
        boolean inLight = false;
        boolean inRift = false;
        AABB box = player.getBoundingBox().deflate(1.0E-4);
        for (BlockPos pos : BlockPos.betweenClosed(BlockPos.containing(box.minX, box.minY, box.minZ),
                BlockPos.containing(box.maxX, box.maxY, box.maxZ))) {
            BlockState state = level.getBlockState(pos);
            if (state.is(WorldBlocks.SENKAIMON_PORTAL.get())) {
                inLight |= SenkaimonPortalBlock.carries(state, level, pos, player);
            } else if (state.is(WorldBlocks.GARGANTA_PORTAL.get())) {
                inRift |= GargantaPortalBlock.swallows(state);
            }
        }
        WHITEOUT.tick(inLight, worldChanged, WorldRules.SENKAIMON_TRANSITION_TICKS, WorldRules.SENKAIMON_WHITEOUT_FADE_TICKS);
        MAW.tick(inRift, worldChanged, WorldRules.GARGANTA_TRANSITION_TICKS, WorldRules.GARGANTA_MAW_OPEN_TICKS);
    }

    private static void renderWhiteout(GuiGraphicsExtractor g, DeltaTracker delta) {
        float eased = WHITEOUT.eased(delta);
        if (eased > 0f) {
            g.fill(0, 0, g.guiWidth(), g.guiHeight(), ARGB.color(eased * WorldRules.SENKAIMON_WHITEOUT_MAX, WorldRules.SENKAIMON_WHITEOUT_COLOR));
        }
    }

    /**
     * The Garganta's jaws: black teeth reach in from both sides of the screen, the right row set half a tooth lower so
     * the two rows mesh, and when the rift takes the traveller they have closed completely. On the far side they part
     * again. Drawn as two-pixel steps, like the teeth of the tear itself.
     */
    private static void renderMaw(GuiGraphicsExtractor g, DeltaTracker delta) {
        float eased = MAW.eased(delta);
        if (eased <= 0f) {
            return;
        }
        int w = g.guiWidth();
        int h = g.guiHeight();
        int color = ARGB.color(1f, WorldRules.GARGANTA_MAW_COLOR);
        float toothHeight = h / (float) WorldRules.GARGANTA_MAW_TEETH;
        float reach = eased * w;
        for (int y = 0; y < h; y += 2) {
            float mid = y + 1f;
            // 0 at a left tooth's tip, 1 in the gap between two left teeth (where a right tooth's tip is)
            float fromTip = Math.abs((mid / toothHeight) % 1f - 0.5f) * 2f;
            int left = Math.round(reach * (1f - fromTip));
            int right = Math.round(reach * fromTip);
            if (left > 0) {
                g.fill(0, y, Math.min(w, left), y + 2, color);
            }
            if (right > 0) {
                g.fill(Math.max(0, w - right), y, w, y + 2, color);
            }
        }
    }

    private static void onFogColor(ViewportEvent.ComputeFogColor event) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level == null) {
            return;
        }
        float red = HollowTide.redness(level, event.getPartialTick()) * WorldRules.TIDE_FOG_BLEND;
        if (red <= 0f) {
            return;
        }
        int c = WorldRules.TIDE_FOG_COLOR;
        event.setRed(Mth.lerp(red, event.getRed(), ((c >> 16) & 0xFF) / 255f));
        event.setGreen(Mth.lerp(red, event.getGreen(), ((c >> 8) & 0xFF) / 255f));
        event.setBlue(Mth.lerp(red, event.getBlue(), (c & 0xFF) / 255f));
    }

    // ---- the Soul King's Crystal ----

    /**
     * The Soul King's Crystal: its GeckoLib model ({@code geckolib/models/block/soul_king_crystal.geo.json}), turned by the
     * block's facing, with the glow mask drawn full-bright when the texture has one. The model stands on the floor centre
     * of the block and is about 3 x 6 blocks, so the render box is widened to match.
     */
    static final class CrystalRenderer<R extends BlockEntityRenderState & GeoRenderState>
            extends GeoBlockRenderer<SoulKingCrystalBlockEntity, R> {
        CrystalRenderer(BlockEntityRendererProvider.Context context) {
            super(context, new DefaultedBlockGeoModel<>(BleachMod.id("soul_king_crystal")));
            withRenderLayer(new OptionalGlow<>(this));
        }

        /** The crystal's faces are partly see-through, so the Soul King inside shows: translucent, not GeckoLib's cutout. */
        @Override
        public RenderType getRenderType(R renderState, Identifier texture) {
            return net.minecraft.client.renderer.rendertype.RenderTypes.entityTranslucent(texture);
        }

        @Override
        public AABB getRenderBoundingBox(SoulKingCrystalBlockEntity crystal) {
            BlockPos p = crystal.getBlockPos();
            return new AABB(p.getX() - 1.5, p.getY(), p.getZ() - 1.5, p.getX() + 2.5, p.getY() + 6.5, p.getZ() + 2.5);
        }
    }

    /** GeckoLib's auto glow layer, skipped while the {@code _glowmask} texture does not exist (a missing one would draw purple). */
    static final class OptionalGlow<T extends GeoAnimatable, R extends GeoRenderState> extends AutoGlowingGeoLayer<T, Void, R> {
        private final Map<Identifier, Boolean> present = new HashMap<>();

        OptionalGlow(GeoRenderer<T, Void, R> renderer) {
            super(renderer);
        }

        @Override
        protected @Nullable RenderType getRenderType(R renderState) {
            Identifier glow = getTextureResource(renderState);
            boolean exists = this.present.computeIfAbsent(glow,
                    id -> Minecraft.getInstance().getResourceManager().getResource(id).isPresent());
            return exists ? super.getRenderType(renderState) : null;
        }
    }

    private WorldClient() {
    }
}
