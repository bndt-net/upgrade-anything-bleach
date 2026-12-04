package com.bleachmod.client;

import com.bleachmod.world.BuildingBlocks;
import com.bleachmod.world.HollowTide;
import com.bleachmod.world.WorldRules;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.util.Mth;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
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
 * <li>The Hollow tide's "red moon": the fog is pulled toward red while a tide runs. The client works the tide out from
 * the synced game time ({@link HollowTide#redness}), so nothing is sent for it.</li>
 * </ul>
 */
public final class WorldClient {
    public static void init(IEventBus modBus) {
        NeoForge.EVENT_BUS.addListener(WorldClient::onFogColor);
        // The zabuton's seat entity is invisible, but every entity type needs a renderer or the client crashes.
        modBus.addListener((EntityRenderersEvent.RegisterRenderers event) ->
                event.registerEntityRenderer(BuildingBlocks.SEAT.get(), NoopRenderer::new));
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

    private WorldClient() {
    }
}
