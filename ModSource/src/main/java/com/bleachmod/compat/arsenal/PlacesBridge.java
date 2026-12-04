package com.bleachmod.compat.arsenal;

import java.util.List;
import java.util.Map;

import com.bleachmod.BleachMod;
import com.upgradearsenal.SquadPlaces;

/**
 * Shows bleachmod's structures as known places on Upgrade Arsenal's team map, minimap, HUD markers and JourneyMap, through
 * its addon hook ({@code SquadPlaces.addGroup / addSource}, patched Upgrade Arsenal only). Upgrade Arsenal finds the places
 * on the server (a player near a structure); this class only says which bleachmod structure belongs in which group.
 * Loaded only by {@link ArsenalBridge#init} after it checked that the hook exists. Both sides; once.
 *
 * <p>No "done" state: bleachmod keeps no cheap per-structure cleared flag, so its places never show the done icon.
 */
final class PlacesBridge {
    // One group per family of structures, so each family has its own icon; the ring colour is the faction.
    static final String SOUL_SOCIETY = group("soul_society"), DOJOS = group("dojos"), SHOPS = group("shops"), VILLAGES = group("villages"),
            SHRINES = group("shrines"), LAS_NOCHES = group("las_noches"), TOWERS = group("towers"), DENS = group("dens"),
            QUINCY = group("quincy"), HIDEOUTS = group("hideouts");

    private static final int SOUL_REAPER = 0x5F9CF0, SHRINE = 0xA8DC64, HOLLOW = 0x40E0D0, OTHER = 0xF08CC8;

    /** Group id, colour (0xRRGGBB) and icon name under textures/gui/places, in legend order. Matches tools/textures/place_icons.py. */
    record Group(String id, int rgb, String icon) {
        String texture() {
            return BleachMod.MODID + ":textures/gui/places/" + icon + ".png";
        }
    }

    static final List<Group> GROUPS = List.of(
            new Group(SOUL_SOCIETY, SOUL_REAPER, "soul_society"),
            new Group(DOJOS, SOUL_REAPER, "dojos"),
            new Group(SHOPS, SOUL_REAPER, "shops"),
            new Group(VILLAGES, SOUL_REAPER, "villages"),
            new Group(SHRINES, SHRINE, "shrines"),
            new Group(LAS_NOCHES, HOLLOW, "las_noches"),
            new Group(TOWERS, HOLLOW, "towers"),
            new Group(DENS, HOLLOW, "dens"),
            new Group(QUINCY, OTHER, "quincy"),
            new Group(HIDEOUTS, OTHER, "hideouts"));

    /** Every current structure (data/bleachmod/worldgen/structure) by name. */
    static final Map<String, String> KNOWN = Map.ofEntries(
            Map.entry("seireitei", SOUL_SOCIETY),
            Map.entry("royal_palace", SOUL_SOCIETY),
            Map.entry("academy_dojo", DOJOS),
            Map.entry("urahara_shop", SHOPS),
            Map.entry("rukongai_village", VILLAGES),
            Map.entry("shiba_house", VILLAGES),
            Map.entry("lost_expedition_camp", VILLAGES),
            Map.entry("roadside_shrine", SHRINES),
            Map.entry("torii_shrine", SHRINES),
            Map.entry("senkaimon_shrine", SHRINES),
            Map.entry("soul_burial_ground", SHRINES),
            Map.entry("las_noches", LAS_NOCHES),
            Map.entry("las_noches_outpost", LAS_NOCHES),
            Map.entry("privaron_tower_dordoni", TOWERS),
            Map.entry("privaron_tower_cirucci", TOWERS),
            Map.entry("privaron_tower_gantenbainne", TOWERS),
            Map.entry("hollow_den", DENS),
            Map.entry("menos_pit", DENS),
            Map.entry("proving_pit", DENS),
            Map.entry("quincy_ruins", QUINCY),
            Map.entry("xcution_hideout", HIDEOUTS),
            Map.entry("visored_warehouse", HIDEOUTS),
            Map.entry("abandoned_clinic", HIDEOUTS),
            Map.entry("menos_rift", DENS));

    /** Words in a future structure's name that pick its group, checked in this order. */
    private static final List<Map.Entry<String, List<String>>> HINTS = List.of(
            Map.entry(LAS_NOCHES, List.of("noches")),
            Map.entry(TOWERS, List.of("tower", "privaron")),
            Map.entry(DENS, List.of("hollow", "menos", "arrancar", "garganta", "hueco", "_pit", "_den")),
            Map.entry(SHRINES, List.of("shrine", "torii", "grave", "burial", "tomb", "jizo", "senkaimon")),
            Map.entry(QUINCY, List.of("quincy", "vandenreich", "wandenreich")),
            Map.entry(HIDEOUTS, List.of("xcution", "visored", "fullbring", "clinic", "warehouse", "hideout")),
            Map.entry(SHOPS, List.of("shop", "urahara", "merchant", "store")),
            Map.entry(DOJOS, List.of("academy", "dojo")),
            Map.entry(VILLAGES, List.of("rukon", "village", "house", "camp", "shiba")),
            Map.entry(SOUL_SOCIETY, List.of("seireitei", "royal", "division", "squad", "barracks", "gotei", "soul_king")));

    private static String group(String name) {
        return BleachMod.MODID + ":" + name;
    }

    private PlacesBridge() {
    }

    static void init() {
        // Upgrade Arsenal refuses a bad or taken group with IllegalArgumentException; that must cost only the map places,
        // never the rest of ArsenalBridge (quests, scaling) that runs after this call.
        try {
            for (Group g : GROUPS) {
                SquadPlaces.addGroup(g.id(), g.rgb(), g.texture(), g.texture());
            }
            SquadPlaces.addSource(BleachMod.MODID, PlacesBridge::groupOf);
        } catch (RuntimeException e) {
            BleachMod.LOGGER.warn("Upgrade Arsenal places: hook refused bleachmod's groups, no bleachmod places on its map: {}", e.toString());
            return;
        }
        BleachMod.LOGGER.info("Upgrade Arsenal places: {} bleachmod structures in {} map groups", KNOWN.size(), GROUPS.size());
    }

    /** The group of a bleachmod structure; never null, so a structure added later is a place too (Soul Society by default). */
    static String groupOf(String path) {
        String known = KNOWN.get(path);
        if (known != null) {
            return known;
        }
        for (Map.Entry<String, List<String>> hint : HINTS) {
            for (String word : hint.getValue()) {
                if (path.contains(word)) {
                    return hint.getKey();
                }
            }
        }
        return SOUL_SOCIETY;
    }
}
