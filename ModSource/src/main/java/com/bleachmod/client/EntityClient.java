package com.bleachmod.client;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import com.bleachmod.BleachMod;
import com.bleachmod.entity.Anim;
import com.bleachmod.entity.BleachAnimatable;
import com.bleachmod.entity.EntityInit;
import com.bleachmod.entity.ExpansionInit;
import com.bleachmod.entity.HellButterflyEntity;
import com.bleachmod.entity.HollowKind;
import com.bleachmod.entity.NpcKind;
import com.bleachmod.entity.RukonAyuEntity;
import com.bleachmod.entity.SpiritKoiEntity;
import com.bleachmod.entity.UraharaEntity;
import com.bleachmod.entity.Wildlife;
import com.geckolib.animatable.GeoAnimatable;
import com.geckolib.cache.BakedModelCache;
import com.geckolib.cache.GeckoLibResources;
import com.geckolib.cache.animation.BakedAnimations;
import com.geckolib.constant.DataTickets;
import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.GeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.GeoRenderer;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/**
 * Entity lane client side: one GeckoLib renderer for every mob of the lane. Assets are found by model key (the entity
 * id, or {@code <id>_released} / {@code espada_ulquiorra_segunda} for a released Espada):
 * geckolib/models/entity/&lt;key&gt;.geo.json, geckolib/animations/entity/&lt;key&gt;.animation.json,
 * textures/entity/&lt;key&gt;.png and, if present, textures/entity/&lt;key&gt;_glowmask.png (drawn fullbright).
 *
 * <p>While a mob's own three files are not all present, {@link #FALLBACK} names the model drawn instead (scaled to the
 * mob's height). Missing animation names fall back through {@link Anim#resolve} using {@link #hasAnimation}.
 */
public final class EntityClient {
    /**
     * TEMPORARY stand-ins until the Modeler delivers each mob's files. Used only when the mob's own model, animation
     * and texture are not all present; remove an entry once its files exist. Chains are followed.
     */
    private static final Map<String, String> FALLBACK = Map.ofEntries(
            Map.entry("kototsu", "hooleer"),
            // Privaron Espada (sealed, released) and the wandering exiles: player-shaped Arrancar.
            Map.entry("privaron_dordoni", "arrancar"),
            Map.entry("privaron_dordoni_released", "privaron_dordoni"),
            Map.entry("privaron_cirucci", "arrancar"),
            Map.entry("privaron_cirucci_released", "privaron_cirucci"),
            Map.entry("privaron_gantenbainne", "arrancar"),
            Map.entry("privaron_gantenbainne_released", "privaron_gantenbainne"),
            Map.entry("exile_chispa", "arrancar"),
            Map.entry("exile_caparazon", "arrancar"),
            Map.entry("exile_pinto", "arrancar"),
            // Soul Society folk.
            Map.entry("expedition_survivor", "soul_reaper"),
            Map.entry("rukongai_merchant", "soul_reaper"),
            Map.entry("mod_soul_kon", "mod_soul"),
            Map.entry("mod_soul", "soul_reaper"),
            // The Royal Guard (Squad Zero), until the Modeler's files land.
            Map.entry("ichibe_hyosube", "soul_reaper"),
            Map.entry("tenjiro_kirinji", "soul_reaper"),
            Map.entry("kirio_hikifune", "soul_reaper"),
            Map.entry("oetsu_nimaiya", "soul_reaper"),
            Map.entry("senjumaru_shutara", "soul_reaper"),
            // The people of the sites (FolkEntity), until the Modeler's files land: Shinji masked falls back to his
            // own unmasked model, the pit master to the Arrancar grunt, the rest to the Soul Reaper's body.
            Map.entry("visored_shinji", "soul_reaper"),
            Map.entry("visored_shinji_released", "visored_shinji"),
            Map.entry("xcution_ginjo", "soul_reaper"),
            Map.entry("quincy_wanderer", "soul_reaper"),
            Map.entry("pit_master", "arrancar"),
            Map.entry("kukaku_shiba", "soul_reaper"),
            Map.entry("clinic_doctor", "soul_reaper"),
            Map.entry("bawabawa", "adjuchas_sung_sun"));

    private static final DataTicket<String> MODEL_KEY = DataTicket.create("bleachmod_model_key", String.class);
    /** {@link BleachAnimatable#textureKey()}: a second skin on the same model (the Spirit Koi patterns). */
    private static final DataTicket<String> TEXTURE_KEY = DataTicket.create("bleachmod_texture_key", String.class);

    private static final Map<String, String> RESOLVED = new ConcurrentHashMap<>();
    /** Whether textures/entity/&lt;key&gt;.png exists, per key (cleared with {@link #RESOLVED} on a resource reload). */
    private static final Map<String, Boolean> TEXTURES = new ConcurrentHashMap<>();
    private static volatile BakedModelCache seenModels;

    public static void init(IEventBus modBus) {
        modBus.addListener(EntityClient::registerRenderers);
        Anim.available = EntityClient::hasAnimation;
        com.bleachmod.client.bossbar.BossBarClient.init(); // drawn boss bars
    }

    private static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        EntityInit.hollowTypes().forEach((kind, type) -> event.registerEntityRenderer(type.get(), c -> new MobRenderer<>(c, kind.id, false)));
        event.registerEntityRenderer(EntityInit.PLUS.get(), c -> new MobRenderer<>(c, HollowKind.PLUS.id, true));
        EntityInit.npcTypes().forEach((kind, type) -> event.registerEntityRenderer(type.get(), c -> new MobRenderer<>(c, kind.id, false)));
        event.registerEntityRenderer(EntityInit.KOTOTSU.get(), c -> new MobRenderer<>(c, NpcKind.KOTOTSU.id, false));
        event.registerEntityRenderer(EntityInit.URAHARA.get(), c -> new MobRenderer<>(c, UraharaEntity.ID, false));
        // Section 18, 20, 21.2: mod soul, Bawabawa, exiles, survivor, merchant.
        event.registerEntityRenderer(ExpansionInit.MOD_SOUL.get(), c -> new MobRenderer<>(c, "mod_soul", false));
        event.registerEntityRenderer(ExpansionInit.BAWABAWA.get(), c -> new MobRenderer<>(c, "bawabawa", false));
        event.registerEntityRenderer(ExpansionInit.EXILE_CHISPA.get(), c -> new MobRenderer<>(c, "exile_chispa", false));
        event.registerEntityRenderer(ExpansionInit.EXILE_CAPARAZON.get(), c -> new MobRenderer<>(c, "exile_caparazon", false));
        event.registerEntityRenderer(ExpansionInit.EXILE_PINTO.get(), c -> new MobRenderer<>(c, "exile_pinto", false));
        event.registerEntityRenderer(ExpansionInit.EXPEDITION_SURVIVOR.get(), c -> new MobRenderer<>(c, "expedition_survivor", false));
        event.registerEntityRenderer(ExpansionInit.RUKONGAI_MERCHANT.get(), c -> new MobRenderer<>(c, "rukongai_merchant", false));
        // Soul Society wildlife: Hell Butterfly, Spirit Koi (texture follows its pattern), Rukongai Sweetfish.
        event.registerEntityRenderer(Wildlife.HELL_BUTTERFLY.get(), c -> new MobRenderer<>(c, HellButterflyEntity.ID, false));
        event.registerEntityRenderer(Wildlife.SPIRIT_KOI.get(), c -> new MobRenderer<>(c, SpiritKoiEntity.ID, false));
        event.registerEntityRenderer(Wildlife.RUKON_AYU.get(), c -> new MobRenderer<>(c, RukonAyuEntity.ID, false));
        // Thrown Shrieker leech (boss relic): drawn with its item sprite.
        event.registerEntityRenderer(com.bleachmod.entity.BossDrops.LEECH_ENTITY.get(),
                c -> new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(c, 0.75f, true));
    }

    // ------------------------------------------------------------------ asset resolution

    private static Identifier modelId(String key) {
        return BleachMod.id("entity/" + key);
    }

    /** The key whose files are actually drawn for {@code key}: itself if complete, else the fallback chain. */
    static String resolve(String key) {
        BakedModelCache models = GeckoLibResources.getBakedModels();
        if (models != seenModels) {
            // Resources were reloaded: decide again.
            RESOLVED.clear();
            TEXTURES.clear();
            seenModels = models;
        }
        return RESOLVED.computeIfAbsent(key, k -> {
            String at = k;
            for (int guard = 0; guard < 6; guard++) {
                if (complete(at)) return at;
                String next = FALLBACK.get(at);
                if (next == null) break;
                at = next;
            }
            return k; // nothing complete: GeckoLib draws its missing-model cube, nothing crashes
        });
    }

    private static boolean complete(String key) {
        Identifier id = modelId(key);
        return GeckoLibResources.getBakedModels().cache().containsKey(id)
                && GeckoLibResources.getBakedAnimations().cache().containsKey(id)
                && Minecraft.getInstance().getResourceManager().getResource(BleachMod.id("textures/entity/" + key + ".png")).isPresent();
    }

    private static boolean textureExists(String key) {
        resolve(key); // clears the caches after a resource reload
        return TEXTURES.computeIfAbsent(key,
                k -> Minecraft.getInstance().getResourceManager().getResource(BleachMod.id("textures/entity/" + k + ".png")).isPresent());
    }

    /** {@link Anim#available}: does the animation file drawn for this key contain this animation? */
    private static boolean hasAnimation(String key, String name) {
        BakedAnimations anims = GeckoLibResources.getBakedAnimations().cache().get(modelId(resolve(key)));
        return anims != null && anims.getAnimation(name) != null;
    }

    /** Body height of a key from the stat tables, for scaling a stand-in model; 0 if unknown. */
    private static float heightOf(String key) {
        String base = key.replace("_released", "").replace("_segunda", "");
        HollowKind h = HollowKind.byId(base);
        if (h != null) return h.height;
        NpcKind n = NpcKind.byId(base);
        if (n != null) return n.height;
        if (base.equals(UraharaEntity.ID)) return UraharaEntity.HEIGHT;
        return ExpansionInit.HEIGHTS.getOrDefault(base, 0f);
    }

    /*
     * Spirit sense (Design/Expansion.md section 2) is decided on the server: a Hollow or Plus soul is never sent to a
     * player who cannot perceive it (SpiritSense.shownTo, the entities' broadcastToPlayer), so this client has nothing
     * to draw, pick, outline, name or hear. Every mob this client does have is drawn solid. Preview copies that were
     * never added to a level (Upgrade Arsenal's Grand Compendium, spawn egg previews) are therefore always drawn
     * plainly too: there is no client-side fading left at all (the old 15% alpha "shimmer" is gone).
     */

    // ------------------------------------------------------------------ model

    /** Model, texture and animation file chosen per render from the mob's current model key. */
    static final class BleachGeoModel<T extends Entity & BleachAnimatable> extends GeoModel<T> {
        private final String defaultKey;

        BleachGeoModel(String defaultKey) {
            this.defaultKey = defaultKey;
        }

        private String key(GeoRenderState renderState) {
            String key = renderState.getOrDefaultGeckolibData(MODEL_KEY, this.defaultKey);
            return key == null ? this.defaultKey : key;
        }

        @Override
        public void addAdditionalStateData(T animatable, Object relatedObject, GeoRenderState renderState) {
            renderState.addGeckolibData(MODEL_KEY, animatable.modelKey());
            renderState.addGeckolibData(TEXTURE_KEY, animatable.textureKey());
        }

        @Override
        public Identifier getModelResource(GeoRenderState renderState) {
            return modelId(resolve(key(renderState)));
        }

        /**
         * The model key's texture, or the mob's own {@link BleachAnimatable#textureKey()} skin when its own model is
         * drawn (not a stand-in) and that skin exists.
         */
        @Override
        public Identifier getTextureResource(GeoRenderState renderState) {
            String key = key(renderState);
            String drawn = resolve(key);
            String skin = renderState.getOrDefaultGeckolibData(TEXTURE_KEY, drawn);
            if (skin != null && !skin.equals(drawn) && drawn.equals(key) && textureExists(skin)) drawn = skin;
            return BleachMod.id("textures/entity/" + drawn + ".png");
        }

        @Override
        public Identifier getAnimationResource(T animatable) {
            return modelId(resolve(animatable.modelKey()));
        }
    }

    // ------------------------------------------------------------------ renderer

    /**
     * Renderer for every mob of the lane: default cutout render type (translucent for the Plus), the misc.die animation
     * instead of the vanilla tip-over, a fullbright glow mask, and a culling box big enough for the tallest Gillian.
     */
    static final class MobRenderer<T extends Entity & BleachAnimatable, R extends EntityRenderState & GeoRenderState>
            extends GeoEntityRenderer<T, R> {
        /** How far the head bone may turn from the body, in degrees. */
        private static final float HEAD_YAW_MAX = 75f, HEAD_PITCH_MAX = 50f;
        private final boolean translucent;

        MobRenderer(EntityRendererProvider.Context context, String id, boolean translucent) {
            super(context, new BleachGeoModel<>(id));
            this.translucent = translucent;
            HollowKind h = HollowKind.byId(id);
            NpcKind n = NpcKind.byId(id);
            float width = h != null ? h.width : n != null ? n.width : Wildlife.WIDTHS.getOrDefault(id, 1f);
            this.shadowRadius = h != null && h.flies() ? width * 0.3f : Math.min(width * 0.5f, 3f);
            withRenderLayer(new OptionalGlow<>(this));
        }

        @Override
        protected float getDeathMaxRotation(GeoRenderState renderState) {
            return 0f;
        }

        /**
         * Cutout (GeckoLib's default) for every mob; the Plus keeps the translucent type so its texture's own alpha
         * decides (today fully opaque, so it draws solid). An invisible mob keeps GeckoLib's vanilla handling.
         */
        @Override
        public RenderType getRenderType(R renderState, Identifier texture) {
            if (this.translucent && !renderState.isInvisible) return RenderTypes.entityTranslucent(texture);
            return super.getRenderType(renderState, texture);
        }

        /** A stand-in model is scaled to the mob's own height; a mob's own model is drawn at its authored size. */
        @Override
        public void scaleModelForRender(RenderPassInfo<R> renderPassInfo, float widthScale, float heightScale) {
            String key = renderPassInfo.renderState().getOrDefaultGeckolibData(MODEL_KEY, "");
            String drawn = key == null || key.isEmpty() ? "" : resolve(key);
            float f = 1f;
            if (!drawn.equals(key)) {
                float want = heightOf(key), have = heightOf(drawn);
                if (want > 0 && have > 0) f = want / have;
            }
            super.scaleModelForRender(renderPassInfo, widthScale * f, heightScale * f);
        }

        /**
         * The "head" bone turns to where the mob looks, on top of whatever the playing animation does with it
         * (same signs as GeckoLib's DefaultAnimations.hardcodedHeadRotation). A model with no "head" bone is unchanged.
         */
        @Override
        public void adjustModelBonesForRender(RenderPassInfo<R> renderPassInfo, BoneSnapshots snapshots) {
            float pitch = Mth.clamp(renderPassInfo.getOrDefaultGeckolibData(DataTickets.ENTITY_PITCH, 0f), -HEAD_PITCH_MAX, HEAD_PITCH_MAX);
            float yaw = Mth.clamp(renderPassInfo.getOrDefaultGeckolibData(DataTickets.ENTITY_YAW, 0f), -HEAD_YAW_MAX, HEAD_YAW_MAX);
            snapshots.get("head").ifPresent(bone -> {
                bone.setRotX(bone.getRotX() - pitch * Mth.DEG_TO_RAD);
                bone.setRotY(bone.getRotY() - yaw * Mth.DEG_TO_RAD);
            });
        }

        /** Arms, tails, wings and cloaks reach well outside the hit box; never cull a 10-block Gillian by its feet. */
        @Override
        protected AABB getBoundingBoxForCulling(T entity, float partialTicks) {
            return entity.getBoundingBox().inflate(entity.getBbWidth() * 0.5 + entity.getBbHeight() * 0.3 + 1.0);
        }
    }

    /** GeckoLib's auto glow layer (texture &lt;key&gt;_glowmask.png), skipped when a model has no glow mask. */
    static final class OptionalGlow<T extends GeoAnimatable, R extends EntityRenderState & GeoRenderState>
            extends AutoGlowingGeoLayer<T, Void, R> {
        private final Map<Identifier, Boolean> present = new HashMap<>();

        OptionalGlow(GeoRenderer<T, Void, R> renderer) {
            super(renderer);
        }

        @Override
        protected RenderType getRenderType(R renderState) {
            Identifier glow = getTextureResource(renderState);
            boolean exists = this.present.computeIfAbsent(glow,
                    id -> Minecraft.getInstance().getResourceManager().getResource(id).isPresent());
            return exists ? super.getRenderType(renderState) : null;
        }
    }

    private EntityClient() {
    }
}
