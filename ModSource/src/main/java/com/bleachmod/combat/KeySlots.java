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
 * {@link Hollow}), so the slots follow stage, form and the sneak key exactly as the keys do. Safe on either side;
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

    /** The move on key {@code index} (0 Z, 1 V, 2 B, 3 N) with the sneak key held or not. Null only off range. */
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
            return quincy(player, key, sneak);
        }
        if (keys == SoulData.PATH_FULLBRINGER) {
            return fullbring(player, key, sneak);
        }
        if (keys == SoulData.PATH_HOLLOW) {
            return hollow(player, key, sneak);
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

    private static Slot quincy(Player player, Ability key, boolean sneak) {
        return switch (key) {
            case RELEASE -> sneak && Unbound.stage(player) >= Stage.BANKAI ? art(PathTechnique.VOLLSTANDIG, key)
                    : move("hud.bleachmod.pack.move.bow", "bleachmod:quincy_cross", key, 0f);
            case SPECIAL -> art(Quincy.special(player, sneak), key);
            case SHUNPO -> art(Quincy.shunpo(player, sneak), key);
            default -> art(Quincy.mask(player, sneak), key);
        };
    }

    // ------------------------------------------------------------------ Fullbringer

    private static Slot fullbring(Player player, Ability key, boolean sneak) {
        return switch (key) {
            case RELEASE -> {
                PathTechnique art = Fullbring.release(player, sneak);
                yield art != null ? art(art, key) : move("hud.bleachmod.pack.move.fullbring", "bleachmod:fullbring_focus", key, 0f);
            }
            case SPECIAL -> art(Fullbring.special(player, sneak), key);
            case SHUNPO -> art(PathTechnique.BRINGER_LIGHT, key);
            default -> art(Fullbring.mask(player, sneak), key);
        };
    }

    // ------------------------------------------------------------------ Hollow

    private static Slot hollow(Player player, Ability key, boolean sneak) {
        return switch (key) {
            case RELEASE -> {
                PathTechnique art = Hollow.release(player, sneak);
                if (art != null) {
                    yield art(art, key);
                }
                yield sneak && Hollow.stage(player) >= Stage.VISORED ? art(PathTechnique.RESURRECCION, key)
                        : move("item.bleachmod.arrancar_zanpakuto", "bleachmod:arrancar_zanpakuto", key, 0f);
            }
            case SPECIAL -> art(Hollow.special(player, sneak), key);
            case SHUNPO -> art(Hollow.shunpo(player, sneak), key);
            default -> art(Hollow.mask(player, sneak), key);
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
            // Hollow
            case REND -> "bleachmod:adjuchas_claws";
            case HOLLOW_CERO -> "bleachmod:cero";
            case BALA -> "bleachmod:bala";
            case HOLLOW_LUNGE -> "bleachmod:adjuchas_fang";
            case SONIDO -> "bleachmod:arrancar_hakama";
            case DESCORRER -> "bleachmod:garganta_shard";
            case HIERRO -> "bleachmod:hierro_cuirass";
            case RESURRECCION -> "bleachmod:bound_mask";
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
