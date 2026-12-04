package com.bleachmod.compat;

import java.util.List;
import java.util.Map;
import java.util.Set;

import com.bleachmod.BleachMod;
import com.bleachmod.core.SpiritPressure;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.DefaultAttributes;
import net.minecraft.world.entity.monster.Enemy;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;

/**
 * Fitting bleachmod into the Upgrade Anything pack (Integration lane). Everything here is optional: other mods are named
 * by id strings only, and nothing runs for a mod that is not installed. The only class that touches another mod's
 * code is {@code compat.arsenal.ArsenalBridge}, and it is loaded only behind {@link #ARSENAL}'s isLoaded check.
 *
 * <p>Pressure ratings for the pack's mobs (Design/Balance.md scale: Hollow 8, Gillian 22, Adjuchas 36, Vasto Lorde 52,
 * captains 45 to 65; a fully released player tops out near 110). Without a rating every pack monster counts as 3 and a
 * Shikai-level player would slow and scare a 15 m Titan. The named bosses are also in {@code c:bosses}
 * ({@code data/c/tags/entity_type/bosses.json}, optional entries), so pressure never slows or scares them.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class PackCompat {
    public static final String ARSENAL = "upgradearsenal";

    /** Entity type id -> spiritual pressure rating. The only place these numbers live. */
    static final Map<String, Integer> RATINGS = Map.ofEntries(
            // Upgrade Arsenal: Titans (Attack on Titan module)
            Map.entry("upgradearsenal:titan_small", 12),
            Map.entry("upgradearsenal:titan_medium", 20),
            Map.entry("upgradearsenal:titan_large", 30),
            Map.entry("upgradearsenal:titan_runner", 26),
            Map.entry("upgradearsenal:titan_crawler", 26),
            Map.entry("upgradearsenal:titan_peering", 30),
            Map.entry("upgradearsenal:titan_moonlit", 30),
            Map.entry("upgradearsenal:titan_smiling", 34),
            Map.entry("upgradearsenal:titan_talking", 30),
            Map.entry("upgradearsenal:titan_bearded", 30),
            Map.entry("upgradearsenal:titan_housebound", 30),
            Map.entry("upgradearsenal:titan_hopper", 30),
            Map.entry("upgradearsenal:titan_thrower", 32),
            Map.entry("upgradearsenal:titan_crusted", 32),
            Map.entry("upgradearsenal:titan_dragger", 30),
            Map.entry("upgradearsenal:titan_wall", 40),
            Map.entry("upgradearsenal:shifter_cart", 42),
            Map.entry("upgradearsenal:shifter_jaw", 45),
            Map.entry("upgradearsenal:shifter_female", 50),
            Map.entry("upgradearsenal:shifter_attack", 50),
            Map.entry("upgradearsenal:shifter_armored", 52),
            Map.entry("upgradearsenal:shifter_war_hammer", 52),
            Map.entry("upgradearsenal:shifter_beast", 54),
            Map.entry("upgradearsenal:shifter_colossal", 60),
            Map.entry("upgradearsenal:shifter_founding", 65),
            Map.entry("upgradearsenal:kenny_ackerman", 30),
            // Upgrade Arsenal: cursed spirits and sorcerers (Jujutsu module)
            Map.entry("upgradearsenal:curse_kuchisake", 34),
            Map.entry("upgradearsenal:curse_kurourushi", 36),
            Map.entry("upgradearsenal:curse_finger_bearer", 40),
            Map.entry("upgradearsenal:curse_smallpox", 42),
            Map.entry("upgradearsenal:curse_sovereign", 40),
            Map.entry("upgradearsenal:curse_rainbow_dragon", 30),
            Map.entry("upgradearsenal:curse_tamamo", 48),
            Map.entry("upgradearsenal:curse_ganesha", 44),
            Map.entry("upgradearsenal:curse_otake", 52),
            Map.entry("upgradearsenal:haruta", 24),
            Map.entry("upgradearsenal:juzo", 20),
            Map.entry("upgradearsenal:kechizu", 30),
            Map.entry("upgradearsenal:eso", 34),
            Map.entry("upgradearsenal:miguel", 36),
            Map.entry("upgradearsenal:choso", 46),
            Map.entry("upgradearsenal:uraume", 48),
            Map.entry("upgradearsenal:naoya_spirit", 40),
            Map.entry("upgradearsenal:naoya_skull", 44),
            Map.entry("upgradearsenal:kenjaku", 58),
            Map.entry("upgradearsenal:dagon", 50),
            Map.entry("upgradearsenal:hanami", 50),
            Map.entry("upgradearsenal:mahito", 54),
            Map.entry("upgradearsenal:mahito_spirit", 58),
            Map.entry("upgradearsenal:jogo", 55),
            // Toji has no cursed energy at all, but a body strong enough to stand in any pressure.
            Map.entry("upgradearsenal:toji", 45),
            Map.entry("upgradearsenal:sukuna_vessel", 50),
            Map.entry("upgradearsenal:sukuna_awakened", 62),
            Map.entry("upgradearsenal:sukuna_heian", 70),
            Map.entry("upgradearsenal:mahoraga", 65),
            // Upgrade Arsenal: creature bosses and elites
            Map.entry("upgradearsenal:colossus", 50),
            Map.entry("upgradearsenal:storm_titan", 52),
            Map.entry("upgradearsenal:void_knight", 40),
            Map.entry("upgradearsenal:void_reaper", 55),
            Map.entry("upgradearsenal:awakened_void_reaper", 62),
            Map.entry("upgradearsenal:mountain_giant", 30),
            Map.entry("upgradearsenal:thunder_brute", 26),
            Map.entry("upgradearsenal:bog_matron", 24),
            Map.entry("upgradearsenal:deep_lurker", 24),
            Map.entry("upgradearsenal:dune_ravager", 24),
            Map.entry("upgradearsenal:ember_fiend", 24),
            Map.entry("upgradearsenal:frost_stalker", 24),
            Map.entry("upgradearsenal:jungle_stalker", 24),
            // Upgrade Arsenal 1.5.0: Hunter x Hunter bosses (HxhCast health / attack: Hisoka 360/10 ... Meruem 1000/16)
            Map.entry("upgradearsenal:hxh_hisoka", 48),
            Map.entry("upgradearsenal:hxh_illumi", 48),
            Map.entry("upgradearsenal:hxh_genthru", 44),
            Map.entry("upgradearsenal:hxh_uvogin", 52),
            Map.entry("upgradearsenal:hxh_chrollo", 54),
            Map.entry("upgradearsenal:hxh_neferpitou", 58),
            Map.entry("upgradearsenal:hxh_meruem", 68),
            // Chimera Ants (34 / 40 / 90 / 220 health)
            Map.entry("upgradearsenal:hxh_chimera_ant", 14),
            Map.entry("upgradearsenal:chimera_ant_soldier", 12),
            Map.entry("upgradearsenal:chimera_ant_captain", 24),
            Map.entry("upgradearsenal:chimera_ant_guard", 42),
            // HxH friends: Nen users stand in pressure by their strength; Mito and Komugi (civilians) stay unrated
            Map.entry("upgradearsenal:hxh_netero", 55),
            Map.entry("upgradearsenal:hxh_bisky", 36),
            Map.entry("upgradearsenal:hxh_satotz", 30),
            Map.entry("upgradearsenal:hxh_wing", 28),
            Map.entry("upgradearsenal:hxh_hanzo", 28),
            Map.entry("upgradearsenal:hxh_gon", 26),
            Map.entry("upgradearsenal:hxh_killua", 26),
            Map.entry("upgradearsenal:hxh_kurapika", 26),
            Map.entry("upgradearsenal:hxh_leorio", 18),
            Map.entry("upgradearsenal:hxh_zushi", 16),
            // Jujutsu High students and teachers (JjkNpcs health 40 to 200)
            Map.entry("upgradearsenal:jjk_gojo", 60),
            Map.entry("upgradearsenal:jjk_yuta", 44),
            Map.entry("upgradearsenal:jjk_todo", 34),
            Map.entry("upgradearsenal:jjk_nanami", 32),
            Map.entry("upgradearsenal:jjk_panda", 30),
            Map.entry("upgradearsenal:jjk_yuji", 26),
            Map.entry("upgradearsenal:jjk_maki", 26),
            Map.entry("upgradearsenal:jjk_megumi", 24),
            Map.entry("upgradearsenal:jjk_nobara", 22),
            Map.entry("upgradearsenal:jjk_inumaki", 22),
            // Summons: Rika (160 health, special grade) and the Ten Shadows shikigami
            Map.entry("upgradearsenal:rika", 50),
            Map.entry("upgradearsenal:shikigami_totality", 30),
            Map.entry("upgradearsenal:shikigami_elephant", 28),
            Map.entry("upgradearsenal:shikigami_nue", 24),
            Map.entry("upgradearsenal:shikigami_white", 20),
            Map.entry("upgradearsenal:shikigami_black", 20),
            Map.entry("upgradearsenal:shikigami_serpent", 20),
            Map.entry("upgradearsenal:shikigami_toad", 15),
            Map.entry("upgradearsenal:shikigami_rabbit", 5),
            // Arc characters: one body type each for many characters, rated as a mid-strength fighter
            Map.entry("upgradearsenal:hxh_arc_foe", 30),
            Map.entry("upgradearsenal:hxh_arc_folk", 20),
            Map.entry("upgradearsenal:jjk_arc_npc", 30),
            // Scout Regiment recruits (30 health soldiers); Kin residents are townsfolk and stay unrated
            Map.entry("upgradearsenal:aot_rowan", 12),
            Map.entry("upgradearsenal:aot_ilse", 12),
            Map.entry("upgradearsenal:aot_tomas", 12),
            Map.entry("upgradearsenal:aot_mira", 12),
            Map.entry("upgradearsenal:aot_dario", 12),
            Map.entry("upgradearsenal:aot_ash", 12),
            Map.entry("upgradearsenal:aot_nadia", 12),
            Map.entry("upgradearsenal:aot_bram", 12),
            Map.entry("upgradearsenal:aot_lena", 12),
            Map.entry("upgradearsenal:aot_felix", 12),
            // Friends and Foes
            Map.entry("friendsandfoes:wildfire", 30),
            Map.entry("friendsandfoes:iceologer", 10),
            Map.entry("friendsandfoes:illusioner", 10));

    /**
     * Upgrade Arsenal's marks for the players' side, read by tag name (its own {@code Scaling.allied} reads the same):
     * {@code upgradearsenal.ally} (recruits, friendly arc characters, Kin residents, summoned helpers), owner tags of
     * summons and shikigami, Rika's helpers, and scenery props. Its enemies' minions ({@code upgradearsenal.minion}) are
     * not friends.
     */
    static final Set<String> ARSENAL_FRIEND_TAGS = Set.of("upgradearsenal.ally", "upgradearsenal.teche_minion",
            "upgradearsenal.creature_prop", "upgradearsenal.shiki_prop", "upgradearsenal.fx");
    static final List<String> ARSENAL_OWNER_PREFIXES = List.of("upgradearsenal.owner.", "upgradearsenal.teche_owner.",
            "upgradearsenal.techd_owner:");

    /**
     * Upgrade Arsenal's mark for an enemy that is not a monster by class (hostile arc characters and the like; its
     * {@code U.HOSTILE_TAG}): such a one is no friend unless it also carries one of the friend marks above, as in its
     * own {@code U.enemies}.
     */
    static final String ARSENAL_HOSTILE_TAG = "upgradearsenal.hostile";
    /** Upgrade Arsenal's runtime boss mark ({@code Mobs.BOSS_TAG}), put on its bosses when they spawn. */
    static final String ARSENAL_BOSS_TAG = "upgradearsenal.boss";

    /**
     * Ratings for the Upgrade Arsenal monsters {@link #RATINGS} does not name, from their default max health: base
     * health from (inclusive) -> rating. Fitted to the hand-set ratings (scout 30 -> 12, Chimera captain 90 -> 24,
     * Rainbow Dragon 170 -> 30, Finger Bearer 280 -> 40, Hisoka 360 -> 48, Meruem 1000 -> 68). Hand-set ratings win.
     */
    static final double[] AUTO_HEALTH = {0, 20, 40, 80, 130, 200, 350, 600, 1000};
    static final int[] AUTO_RATING = {6, 12, 18, 24, 30, 40, 48, 56, 64};

    private PackCompat() {
    }

    /** The {@link #AUTO_RATING} for a base max health. */
    static int autoRating(double health) {
        int rating = AUTO_RATING[0];
        for (int i = 0; i < AUTO_HEALTH.length; i++) {
            if (health >= AUTO_HEALTH[i]) {
                rating = AUTO_RATING[i];
            }
        }
        return rating;
    }

    /** Rates every Upgrade Arsenal monster type nobody has rated yet from its default max health. Returns how many. */
    @SuppressWarnings("unchecked")
    static int rateUnrated() {
        int rated = 0;
        for (EntityType<?> type : BuiltInRegistries.ENTITY_TYPE) {
            Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
            if (!ARSENAL.equals(id.getNamespace()) || type.getCategory() != MobCategory.MONSTER
                    || SpiritPressure.registeredRating(type) >= 0 || !DefaultAttributes.hasSupplier(type)) {
                continue;
            }
            AttributeSupplier attributes = DefaultAttributes.getSupplier((EntityType<? extends LivingEntity>) type);
            if (attributes == null || !attributes.hasAttribute(Attributes.MAX_HEALTH)) {
                continue;
            }
            SpiritPressure.setRating(type, autoRating(attributes.getBaseValue(Attributes.MAX_HEALTH)));
            rated++;
        }
        return rated;
    }

    /**
     * A friend of players in Upgrade Arsenal: one of its marks above, or one of its own creatures that is not a monster
     * (quest givers, the Hunter x Hunter and Jujutsu High cast, Scout recruits, wildlife). Its hostile arc characters are
     * monsters ({@code Enemy}) without the ally tag, so pressure still weighs on them.
     */
    static boolean arsenalFriend(LivingEntity entity) {
        Set<String> tags = entity.entityTags();
        for (String tag : tags) {
            if (ARSENAL_FRIEND_TAGS.contains(tag)) {
                return true;
            }
            for (String prefix : ARSENAL_OWNER_PREFIXES) {
                if (tag.startsWith(prefix)) {
                    return true;
                }
            }
        }
        return !(entity instanceof Enemy) && !tags.contains(ARSENAL_HOSTILE_TAG)
                && ARSENAL.equals(BuiltInRegistries.ENTITY_TYPE.getKey(entity.getType()).getNamespace());
    }

    @SubscribeEvent
    static void onCommonSetup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> {
            int rated = 0;
            for (Map.Entry<String, Integer> e : RATINGS.entrySet()) {
                Identifier id = Identifier.tryParse(e.getKey());
                if (id != null && ModList.get().isLoaded(id.getNamespace())) {
                    var type = BuiltInRegistries.ENTITY_TYPE.getOptional(id);
                    if (type.isPresent()) {
                        SpiritPressure.setRating(type.get(), e.getValue());
                        rated++;
                    }
                }
            }
            if (rated > 0) {
                BleachMod.LOGGER.info("Pack compat: pressure ratings for {} mobs of other mods", rated);
            }
            if (ModList.get().isLoaded(ARSENAL)) {
                int auto = rateUnrated();
                BleachMod.LOGGER.info("Pack compat: pressure ratings for {} more Upgrade Arsenal monsters from their health", auto);
                var owned = SpiritPressure.friendly;
                SpiritPressure.friendly = e -> owned.test(e) || arsenalFriend(e);
                var marked = SpiritPressure.bossMark;
                SpiritPressure.bossMark = e -> marked.test(e) || e.entityTags().contains(ARSENAL_BOSS_TAG);
                // The only reference to the bridge: the JVM loads ArsenalBridge (and Upgrade Arsenal's classes) here, never before.
                // An Upgrade Arsenal version that lacks something the bridge uses only loses the bridge, never the mod.
                try {
                    com.bleachmod.compat.arsenal.ArsenalBridge.init();
                } catch (LinkageError | RuntimeException e) {
                    BleachMod.LOGGER.warn("Upgrade Arsenal bridge disabled (this Upgrade Arsenal version does not fit it): {}", e.toString());
                }
            }
        });
    }
}
