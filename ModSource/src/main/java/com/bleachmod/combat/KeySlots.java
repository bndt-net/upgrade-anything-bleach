package com.bleachmod.combat;

import org.jspecify.annotations.Nullable;

import com.bleachmod.net.Ability;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

import net.minecraft.world.entity.player.Player;

/**
 * What each of the four move keys (Z release, V special, B Shunpo, N mask) does for a player right now, for the HUD.
 * It asks the same routing methods the server's key handlers use ({@link Abilities}, {@link Quincy}, {@link Fullbring},
 * {@link Hollow}), so the slots follow stage, form, the held item and, for a Soul Reaper, the ability set ({@code sneak}:
 * the second set, a toggle, {@code net.KeySet}; the other paths have one set and ignore it) exactly as the keys do. Safe on either side;
 * display only (the server still decides).
 */
public final class KeySlots {
    /**
     * One key's current move: its name (lang key), icon (item id), and where its cooldown lives: a path technique, a
     * sword technique, or only the key's own ({@code ability}). {@code cost} is the Reiatsu it asks before skill nodes.
     */
    public record Slot(String nameKey, String icon, @Nullable PathTechnique path, @Nullable Technique technique, Ability ability, float cost) {
    }

    private static final Ability[] KEYS = {Ability.RELEASE, Ability.SPECIAL, Ability.SHUNPO, Ability.MASK};

    /**
     * True if this player's keys have a second set to switch to ({@code net.KeySet}; a tap of Sneak). Only the Soul
     * Reaper's do (owner ruling 2026-12-05): a sword has two techniques, Kido is Hado and Bakudo, and the Visored's mask
     * needs a key. The Quincy, the Fullbringer and the Hollow have one set: stage, form and what is in the hand pick
     * what a key does. Safe on either side.
     */
    public static boolean twoSets(Player player) {
        return Unbound.keys(player) == SoulData.PATH_SOUL_REAPER;
    }

    /** The second set is on for this player: the toggle, where the path has one. Safe on either side. */
    public static boolean second(Player player) {
        return twoSets(player) && com.bleachmod.net.KeySet.second(player);
    }

    /** The move on key {@code index} (0 Z, 1 V, 2 B, 3 N) on the second ability set ({@code sneak}) or the first. Null only off range. */
    public static @Nullable Slot resolve(Player player, int index, boolean sneak) {
        if (index < 0 || index >= KEYS.length) {
            return null;
        }
        Ability key = KEYS[index];
        // Shunko Wraps in the main hand take the special key on every role; only a mask's Cero wins (Abilities.onKey).
        if (key == Ability.SPECIAL && Artifacts.holdsWraps(player) && !Progression.get(player).masked()) {
            return move("hud.bleachmod.pack.move.shunko", "bleachmod:shunko_wraps", key, 0f);
        }
        int keys = Unbound.keys(player);
        if (keys == SoulData.PATH_QUINCY) {
            return quincy(player, key);
        }
        if (keys == SoulData.PATH_FULLBRINGER) {
            return fullbring(player, key);
        }
        if (keys == SoulData.PATH_HOLLOW) {
            return hollow(player, key);
        }
        return soulReaper(player, key, sneak);
    }

    // ------------------------------------------------------------------ Soul Reaper (Abilities)

    private static Slot soulReaper(Player player, Ability key, boolean sneak) {
        SoulData data = Progression.get(player);
        return switch (key) {
            case RELEASE -> Abilities.maskKey(player, sneak) ? move("hud.bleachmod.pack.move.hollow_mask", "bleachmod:hollow_mask", key,
                    data.masked() ? 0f : CombatStats.MASK_MIN_REIATSU)
                    : Abilities.mayRelease(player) ? move("hud.bleachmod.pack.move.release", heldSword(player), key, 0f)
                    : art(Abilities.releaseArt(), key);
            case SPECIAL -> {
                if (data.masked()) {
                    yield move("hud.bleachmod.pack.move.cero", "bleachmod:cero", key, CombatStats.COST_CERO);
                }
                if (Artifacts.holdsWraps(player)) {
                    yield move("hud.bleachmod.pack.move.shunko", "bleachmod:shunko_wraps", key, 0f);
                }
                ZanpakutoSpirit.Form form = Abilities.releasedForm(player);
                if (form == null) {
                    yield art(Abilities.sealedArt(sneak), key);
                }
                Technique technique = form.technique(sneak);
                yield new Slot(technique.nameKey(), "bleachmod:getsuga_tensho", null, technique, key, technique.cost());
            }
            case SHUNPO -> move("hud.bleachmod.pack.move.shunpo", "bleachmod:shihakusho_waraji", key, CombatStats.COST_SHUNPO);
            default -> art(Abilities.kidoArt(player, sneak), key);
        };
    }

    // ------------------------------------------------------------------ Quincy

    private static Slot quincy(Player player, Ability key) {
        return switch (key) {
            // With the bow in hand from stage 3 the key is Vollständig: free to leave, its price to enter.
            case RELEASE -> !Quincy.releaseKey(player) ? move("hud.bleachmod.pack.move.bow", "bleachmod:quincy_cross", key, 0f)
                    : Quincy.vollstandig(player) ? move("hud.bleachmod.pack.move.seal", "bleachmod:quincy_mantle", key, 0f)
                    : art(PathTechnique.VOLLSTANDIG, key);
            case SPECIAL -> art(Quincy.special(player), key);
            case SHUNPO -> art(PathTechnique.HIRENKYAKU, key);
            default -> art(Quincy.mask(player), key);
        };
    }

    // ------------------------------------------------------------------ Fullbringer

    private static Slot fullbring(Player player, Ability key) {
        return switch (key) {
            case RELEASE -> {
                PathTechnique art = Fullbring.release(player);
                if (art != null) {
                    yield art(art, key);
                }
                // The form toggle, under the name of the player's own Fullbring; free to drop, the form's price to enter.
                int form = Fullbring.form(player);
                FullbringKind kind = FullbringKind.of(player);
                yield move(form != 0 ? "hud.bleachmod.pack.move.seal" : kind.nameKey(), form != 0 ? "bleachmod:fullbring_focus" : kind.icon(), key,
                        form != 0 ? 0f : Fullbring.stage(player) >= Stage.BANKAI ? PathStats.COST_COMPLETED : PathStats.COST_CLAD);
            }
            case SPECIAL -> bringer(player, Fullbring.special(player), key);
            case SHUNPO -> bringer(player, PathTechnique.BRINGER_LIGHT, key);
            default -> bringer(player, Fullbring.mask(player), key);
        };
    }

    /** A Fullbring move at what it costs this player now (by form and Fullbring, {@link Fullbring#cost}). */
    private static Slot bringer(Player player, PathTechnique technique, Ability key) {
        return new Slot(technique.nameKey(), icon(technique), technique, null, key, Fullbring.cost(player, technique));
    }

    // ------------------------------------------------------------------ Hollow

    private static Slot hollow(Player player, Ability key) {
        return switch (key) {
            case RELEASE -> {
                PathTechnique art = Hollow.release(player);
                if (art != null) {
                    yield art(art, key);
                }
                // In the form the key seals it (free); with the blade in hand at stage 4 it releases; else it is the blade.
                yield Hollow.resurreccion(player) ? move("hud.bleachmod.pack.move.seal", "bleachmod:arrancar_zanpakuto", key, 0f)
                        : Hollow.releaseKey(player) ? art(PathTechnique.RESURRECCION, key)
                        : move("item.bleachmod.arrancar_zanpakuto", "bleachmod:arrancar_zanpakuto", key, 0f);
            }
            case SPECIAL -> art(Hollow.special(player), key);
            case SHUNPO -> art(Hollow.shunpo(player), key);
            default -> art(Hollow.mask(player), key);
        };
    }

    // ------------------------------------------------------------------ helpers

    private static Slot art(PathTechnique technique, Ability key) {
        return new Slot(technique.nameKey(), icon(technique), technique, null, key, technique.cost());
    }

    private static Slot move(String nameKey, String icon, Ability key, float cost) {
        return new Slot(nameKey, icon, null, null, key, cost);
    }

    private static String heldSword(Player player) {
        var held = player.getMainHandItem();
        return ZanpakutoItem.formOf(held) >= 0 ? net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(held.getItem()).toString()
                : "bleachmod:zanpakuto_sealed";
    }

    /** The icon (an item id) drawn for each path technique. */
    public static String icon(PathTechnique technique) {
        return switch (technique) {
            // Soul Reaper, off the sword
            case COUNTER_STANCE -> "bleachmod:bokken";
            case ZANJUTSU_CUT -> "bleachmod:asauchi";
            case SENKA -> "bleachmod:onmitsu_tabi";
            case BYAKURAI -> "minecraft:lightning_rod";
            case SHAKKAHO -> "minecraft:fire_charge";
            case SOKATSUI -> "minecraft:soul_lantern";
            case SAI -> "minecraft:iron_chain";
            case HAINAWA -> "minecraft:lead";
            case RIKUJOKORO -> "minecraft:end_rod";
            // Quincy
            case HEILIG_PFEIL, PFEIL_BURST -> "bleachmod:heilig_pfeil";
            case SEELE_SCHNEIDER_SHOT, SEELE_SLASH -> "bleachmod:seele_schneider";
            case LICHT_REGEN, LICHT_REGEN_VOLLSTANDIG -> "bleachmod:ginrei_kojaku";
            case HIRENKYAKU -> "bleachmod:reishi_dust";
            case BLUT_VENE, VOLLSTANDIG -> "bleachmod:quincy_mantle";
            case SKLAVEREI -> "bleachmod:quincy_cross";
            case HEIZEN -> "bleachmod:ginto_heizen";
            case GRITZ -> "bleachmod:ginto_gritz";
            case SANKT_ZWINGER -> "bleachmod:quincy_cross_tile";
            // Fullbringer
            case BRINGER_LIGHT -> "bleachmod:memento";
            case BRINGER_BLAST -> "bleachmod:bringer_blast";
            case BRINGER_BLADE, BRINGER_BLAST_COMPLETED -> "bleachmod:bringer_blade";
            case CLAD_FULLBRING, COMPLETED_FULLBRING -> "bleachmod:fullbring_focus";
            case SOUL_PULL -> "minecraft:dirt";
            case DIRTY_BOOTS -> "minecraft:leather_boots";
            case EL_DIRECTO -> "bleachmod:memento";
            case LA_MUERTE -> "minecraft:netherite_ingot";
            case SCAFFOLD_RUSH -> "minecraft:iron_sword";
            case DIRTY_KICK -> "minecraft:leather_boots";
            // Hollow
            case REND -> "bleachmod:adjuchas_claws";
            case HOLLOW_CERO -> "bleachmod:cero";
            case BALA -> "bleachmod:bala";
            case HOLLOW_LUNGE -> "bleachmod:adjuchas_fang";
            case SONIDO -> "bleachmod:arrancar_hakama";
            case DESCORRER -> "bleachmod:garganta_shard";
            case HIERRO -> "bleachmod:hierro_cuirass";
            case RESURRECCION -> "bleachmod:arrancar_zanpakuto";
            case GRAN_REY_CERO -> "bleachmod:gran_rey_cero";
            case HOLLOW_ROAR -> "bleachmod:adjuchas_horn";
            case ACID_SPIT -> "bleachmod:acid_spit";
            case POUNCE -> "bleachmod:adjuchas_pelt";
            case CERO_DOBLE -> "bleachmod:cero_black";
        };
    }

    private KeySlots() {
    }
}
