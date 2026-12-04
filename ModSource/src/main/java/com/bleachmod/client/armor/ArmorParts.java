package com.bleachmod.client.armor;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import net.minecraft.resources.Identifier;

/**
 * The one table of 3D armour parts (tune here): for each armour item, which parts its GeckoLib model has, on which
 * body part, where they hang from, how they move and into how many segments hanging cloth is cut.
 *
 * <p>Units are player-model pixels in the space of the named body part (its pivot is the origin; +X is the wearer's
 * left, +Y is DOWN, -Z is the front). {@code x, y, z} is the ANCHOR: the pivot of the part's bone (for a hanging
 * panel, a point on its top edge). The models are {@code assets/bleachmod/geckolib/models/armor/<item>.geo.json},
 * written by {@code ModSource/tools/models/armor/geo_armor.py}, which reads these rows (anchor, sway, segments) and
 * the constants below; {@code armor_check.py} poses the models with them. So keep one {@code row(...)} call per
 * line with plain literals, and run both scripts after a change. The part's bone is named after the model; its
 * further segments are {@code <model>_s2}, {@code <model>_s3}.
 *
 * <p>Movement is {@link SoulArmorRenderer#cloth}: {@code gain} scales the leg (or arm) angle followed; {@code cape}
 * scales the wearer's cape lean / flap (CAPE only). {@code slimDx} shifts arm parts on the slim (3-pixel) arm.
 */
public final class ArmorParts {
    public enum Bone { HEAD, BODY, RIGHT_ARM, LEFT_ARM, RIGHT_LEG, LEFT_LEG }

    /**
     * NONE rigid. FRONT / BACK: a panel in front of (behind) both legs, swings out with whichever leg reaches
     * furthest that way; BACK also streams behind a moving wearer. FRONT_LEFT / FRONT_RIGHT: follows one leg forward
     * only. SIDE_LEFT / SIDE_RIGHT: a hard plate that follows one leg both ways. CAPE: billows with the wearer's cape
     * values and never lets a striding leg through. SLEEVE: turns against its arm's swing so it keeps hanging down.
     */
    public enum Sway { NONE, FRONT, BACK, FRONT_LEFT, FRONT_RIGHT, SIDE_LEFT, SIDE_RIGHT, CAPE, SLEEVE }

    public record Part(String model, Bone bone, float x, float y, float z, Sway sway, float gain, float cape,
                       float slimDx, int segments) {
    }

    /** Extra forward pitch (radians) of FRONT panels while sneaking: the body tips 0.5 forward, the legs stay back. */
    public static final float CROUCH_FRONT_PITCH = 0.85f;
    /** Extra pitch of BACK panels while sneaking: about undoes the body's 0.5 forward tip so they hang straight. */
    public static final float CROUCH_BACK_PITCH = -0.45f;
    /** Extra pitch of CAPE panels while sneaking (vanilla's cape adds nothing either). */
    public static final float CROUCH_CAPE_PITCH = 0.0f;
    /** The top segment of a part never swings further than this (radians). */
    public static final float MAX_SWAY = 1.25f;
    /** A lower segment never bends further than this against the one above it (radians). */
    public static final float MAX_BEND = 0.5f;
    /** Each lower segment bends on by this share of the top segment's leg-pushed angle, so a kicked panel curls. */
    public static final float SEGMENT_CURL = 0.1f;
    /** How a streaming angle (cape lean) is shared: the top segment's share, then each lower segment's. */
    public static final float SPREAD_TOP_2 = 0.7f;
    public static final float SPREAD_REST_2 = 0.4f;
    public static final float SPREAD_TOP_3 = 0.55f;
    public static final float SPREAD_REST_3 = 0.275f;
    /** Share of the wearer's cape angle that BACK panels (coat tails, hakama backs) stream with. */
    public static final float TAIL_LEAN = 0.3f;
    /** Cape angle (radians) of a wearer with no cape values (a mob, an armour stand) at full walking speed. */
    public static final float MOB_CAPE_LEAN = 0.45f;
    /** Ripple down a hanging part while walking: radians per segment at full speed. */
    public static final float WALK_WAVE = 0.045f;
    /** Slow idle sway of hanging cloth: radians per segment. */
    public static final float IDLE_WAVE = 0.012f;

    private static final Map<Identifier, List<Part>> TABLE = new HashMap<>();

    static {
        //   item                  model                            bone            x       y       z       sway              gain   cape   slimDx segments
        // ---- shihakusho
        row("shihakusho_kosode",   "shihakusho_sleeve_r",           Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("shihakusho_kosode",   "shihakusho_tamoto_r",           Bone.RIGHT_ARM, -0.65f, 3f,     2.413f, Sway.SLEEVE,      0.6f,  0f,    0.5f,  2);
        row("shihakusho_kosode",   "shihakusho_sleeve_l",           Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("shihakusho_kosode",   "shihakusho_tamoto_l",           Bone.LEFT_ARM,  0.65f,  3f,     2.413f, Sway.SLEEVE,      0.6f,  0f,    -0.5f, 2);
        row("shihakusho_kosode",   "shihakusho_collar",             Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("shihakusho_hakama",   "shihakusho_hakama_r",           Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("shihakusho_hakama",   "shihakusho_hakama_l",           Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("shihakusho_hakama",   "shihakusho_hakama_front",       Bone.BODY,      0f,     11f,    -2.715f, Sway.FRONT,       1f,    0f,    0f,    2);
        row("shihakusho_hakama",   "shihakusho_hakama_back",        Bone.BODY,      0f,     10f,    2.715f, Sway.BACK,        1f,    0f,    0f,    2);
        row("shihakusho_hakama",   "shihakusho_waist",              Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("shihakusho_waraji",   "shihakusho_waraji_r",           Bone.RIGHT_LEG, 0f,     12f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("shihakusho_waraji",   "shihakusho_waraji_l",           Bone.LEFT_LEG,  0f,     12.06f, 0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- captains_haori
        row("captains_haori",      "captains_haori_body",           Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("captains_haori",      "captains_haori_front_r",        Bone.BODY,      0f,     12.333f, -3.515f, Sway.FRONT_RIGHT, 1f,    0f,    0f,    3);
        row("captains_haori",      "captains_haori_front_l",        Bone.BODY,      0f,     12.333f, -3.515f, Sway.FRONT_LEFT,  1f,    0f,    0f,    3);
        row("captains_haori",      "captains_haori_back",           Bone.BODY,      0f,     12.333f, 3.515f, Sway.BACK,        1f,    0f,    0f,    3);
        row("captains_haori",      "captains_haori_sleeve_r",       Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("captains_haori",      "captains_haori_sleeve_l",       Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        // ---- academy_uniform
        row("academy_kosode",      "academy_sleeve_r",              Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("academy_kosode",      "academy_tamoto_r",              Bone.RIGHT_ARM, -0.65f, 3f,     2.413f, Sway.SLEEVE,      0.6f,  0f,    0.5f,  2);
        row("academy_kosode",      "academy_sleeve_l",              Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("academy_kosode",      "academy_tamoto_l",              Bone.LEFT_ARM,  0.65f,  3f,     2.413f, Sway.SLEEVE,      0.6f,  0f,    -0.5f, 2);
        row("academy_kosode",      "academy_collar",                Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("academy_hakama",      "academy_hakama_r",              Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("academy_hakama",      "academy_hakama_l",              Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("academy_hakama",      "academy_hakama_front",          Bone.BODY,      0f,     11f,    -2.715f, Sway.FRONT,       1f,    0f,    0f,    2);
        row("academy_hakama",      "academy_hakama_back",           Bone.BODY,      0f,     10f,    2.715f, Sway.BACK,        1f,    0f,    0f,    2);
        row("academy_hakama",      "academy_waist",                 Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- kido_corps
        row("kido_hood",           "kido_hood",                     Bone.HEAD,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("kido_robe",           "kido_sleeve_r",                 Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("kido_robe",           "kido_tamoto_r",                 Bone.RIGHT_ARM, -0.65f, 3f,     2.413f, Sway.SLEEVE,      0.6f,  0f,    0.5f,  2);
        row("kido_robe",           "kido_sleeve_l",                 Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("kido_robe",           "kido_tamoto_l",                 Bone.LEFT_ARM,  0.65f,  3f,     2.413f, Sway.SLEEVE,      0.6f,  0f,    -0.5f, 2);
        row("kido_robe",           "kido_collar",                   Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("kido_robe",           "kido_sash_tails",               Bone.BODY,      0f,     10.2f,  3.065f, Sway.CAPE,        0.45f, 0.6f,  0f,    3);
        row("kido_sash",           "kido_hakama_r",                 Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("kido_sash",           "kido_hakama_l",                 Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("kido_sash",           "kido_hakama_front",             Bone.BODY,      0f,     11f,    -2.715f, Sway.FRONT,       1f,    0f,    0f,    2);
        row("kido_sash",           "kido_hakama_back",              Bone.BODY,      0f,     10f,    2.715f, Sway.BACK,        1f,    0f,    0f,    2);
        row("kido_sash",           "kido_waist",                    Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- arrancar_uniform
        row("arrancar_jacket",     "arrancar_collar",               Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("arrancar_jacket",     "arrancar_collar_arm_r",         Bone.RIGHT_ARM, 5f,     -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("arrancar_jacket",     "arrancar_collar_arm_l",         Bone.LEFT_ARM,  -5f,    -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("arrancar_jacket",     "arrancar_sleeve_r",             Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("arrancar_jacket",     "arrancar_sleeve_l",             Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("arrancar_jacket",     "arrancar_coat_tails",           Bone.BODY,      0f,     12.189f, 3.015f, Sway.BACK,        0.95f, 0f,    0f,    2);
        row("arrancar_jacket",     "arrancar_front_r",              Bone.BODY,      0f,     12.189f, -3.015f, Sway.FRONT_RIGHT, 1f,    0f,    0f,    1);
        row("arrancar_jacket",     "arrancar_front_l",              Bone.BODY,      0f,     12.189f, -3.015f, Sway.FRONT_LEFT,  1f,    0f,    0f,    1);
        row("arrancar_hakama",     "arrancar_hakama_r",             Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("arrancar_hakama",     "arrancar_hakama_l",             Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("arrancar_hakama",     "arrancar_hakama_front",         Bone.BODY,      0f,     11f,    -2.715f, Sway.FRONT,       1f,    0f,    0f,    2);
        row("arrancar_hakama",     "arrancar_hakama_back",          Bone.BODY,      0f,     10f,    2.715f, Sway.BACK,        1f,    0f,    0f,    2);
        row("arrancar_hakama",     "arrancar_waist",                Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- royal_guard_robes
        row("royal_guard_robe",    "royal_guard_mantle",            Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("royal_guard_robe",    "royal_guard_mantle_arm_r",      Bone.RIGHT_ARM, 5f,     -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("royal_guard_robe",    "royal_guard_mantle_arm_l",      Bone.LEFT_ARM,  -5f,    -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("royal_guard_robe",    "royal_guard_sleeve_r",          Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("royal_guard_robe",    "royal_guard_tamoto_r",          Bone.RIGHT_ARM, -0.65f, 3f,     2.413f, Sway.SLEEVE,      0.6f,  0f,    0.5f,  2);
        row("royal_guard_robe",    "royal_guard_sleeve_l",          Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("royal_guard_robe",    "royal_guard_tamoto_l",          Bone.LEFT_ARM,  0.65f,  3f,     2.413f, Sway.SLEEVE,      0.6f,  0f,    -0.5f, 2);
        row("royal_guard_robe",    "royal_guard_collar",            Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("royal_guard_hakama",  "royal_guard_hakama_r",          Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("royal_guard_hakama",  "royal_guard_hakama_l",          Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("royal_guard_hakama",  "royal_guard_hakama_front",      Bone.BODY,      0f,     11f,    -2.715f, Sway.FRONT,       1f,    0f,    0f,    2);
        row("royal_guard_hakama",  "royal_guard_hakama_back",       Bone.BODY,      0f,     10f,    2.715f, Sway.BACK,        1f,    0f,    0f,    2);
        row("royal_guard_hakama",  "royal_guard_waist",             Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("royal_guard_zori",    "royal_guard_zori_r",            Bone.RIGHT_LEG, 0f,     12f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("royal_guard_zori",    "royal_guard_zori_l",            Bone.LEFT_LEG,  0f,     12.06f, 0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- quincy_uniform
        row("quincy_mantle",       "quincy_hood",                   Bone.HEAD,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("quincy_mantle",       "quincy_cape",                   Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("quincy_tunic",        "quincy_belt",                   Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("quincy_tunic",        "quincy_tunic_front",            Bone.BODY,      0f,     11f,    -2.915f, Sway.FRONT,       1f,    0f,    0f,    2);
        row("quincy_tunic",        "quincy_tunic_back",             Bone.BODY,      0f,     11f,    2.915f, Sway.BACK,        1f,    0f,    0f,    2);
        row("quincy_tunic",        "quincy_cuff_r",                 Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("quincy_tunic",        "quincy_cuff_l",                 Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("quincy_trousers",     "quincy_boot_cuff_r",            Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("quincy_trousers",     "quincy_boot_cuff_l",            Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- hollow_bone
        row("bone_helm",           "bone_helm",                     Bone.HEAD,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("bone_cuirass",        "bone_ribs",                     Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("bone_cuirass",        "bone_ribs_arm_r",               Bone.RIGHT_ARM, 5f,     -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("bone_cuirass",        "bone_ribs_arm_l",               Bone.LEFT_ARM,  -5f,    -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("bone_cuirass",        "bone_pauldron_r",               Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("bone_cuirass",        "bone_pauldron_l",               Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("bone_greaves",        "bone_knee_r",                   Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("bone_greaves",        "bone_tasset_r",                 Bone.BODY,      -4.895f, 10.4f,  0f,     Sway.SIDE_RIGHT,  1f,    0f,    0f,    1);
        row("bone_greaves",        "bone_knee_l",                   Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("bone_greaves",        "bone_tasset_l",                 Bone.BODY,      4.895f, 10.4f,  0f,     Sway.SIDE_LEFT,   1f,    0f,    0f,    1);
        row("bone_sabatons",       "bone_sabaton_r",                Bone.RIGHT_LEG, 0f,     12f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("bone_sabatons",       "bone_sabaton_l",                Bone.LEFT_LEG,  0f,     12.06f, 0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- onmitsukido
        row("onmitsu_hood",        "onmitsu_hood",                  Bone.HEAD,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("onmitsu_hood",        "onmitsu_scarf_tail",            Bone.BODY,      0f,     -0.405f, 3.115f, Sway.CAPE,        0.5f,  1f,    0f,    3);
        row("onmitsu_garb",        "onmitsu_sash",                  Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("onmitsu_garb",        "onmitsu_guard_r",               Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("onmitsu_garb",        "onmitsu_guard_l",               Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("onmitsu_leggings",    "onmitsu_wraps_r",               Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("onmitsu_leggings",    "onmitsu_wraps_l",               Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("onmitsu_tabi",        "onmitsu_tabi_r",                Bone.RIGHT_LEG, 0f,     12f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("onmitsu_tabi",        "onmitsu_tabi_l",                Bone.LEFT_LEG,  0f,     12.06f, 0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- adjuchas_hide
        row("adjuchas_mask",       "adjuchas_mask",                 Bone.HEAD,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("adjuchas_mantle",     "adjuchas_fur_mantle",           Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("adjuchas_mantle",     "adjuchas_fur_mantle_arm_r",     Bone.RIGHT_ARM, 5f,     -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("adjuchas_mantle",     "adjuchas_fur_mantle_arm_l",     Bone.LEFT_ARM,  -5f,    -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("adjuchas_mantle",     "adjuchas_fur_cape",             Bone.BODY,      0f,     1f,     3.745f, Sway.CAPE,        0.6f,  0.8f,  0f,    3);
        row("adjuchas_leggings",   "adjuchas_leg_r",                Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("adjuchas_leggings",   "adjuchas_leg_l",                Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("adjuchas_claws",      "adjuchas_claws_r",              Bone.RIGHT_LEG, 0f,     12f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("adjuchas_claws",      "adjuchas_claws_l",              Bone.LEFT_LEG,  0f,     12.06f, 0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- menos_cloak
        row("menos_cloak",         "menos_cloak_back",              Bone.BODY,      0f,     -0.333f, 3.165f, Sway.CAPE,        0.55f, 1f,    0f,    3);
        row("menos_cloak",         "menos_cloak_collar",            Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("menos_cloak",         "menos_cloak_collar_arm_r",      Bone.RIGHT_ARM, 5f,     -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("menos_cloak",         "menos_cloak_collar_arm_l",      Bone.LEFT_ARM,  -5f,    -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- tentoken
        row("tentoken",            "tentoken_cloak",                Bone.BODY,      0f,     -0.457f, 3.165f, Sway.CAPE,        0.5f,  1.4f,  0f,    3);
        row("tentoken",            "tentoken_collar",               Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("tentoken",            "tentoken_collar_arm_r",         Bone.RIGHT_ARM, 5f,     -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("tentoken",            "tentoken_collar_arm_l",         Bone.LEFT_ARM,  -5f,    -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- crown_of_hueco_mundo
        row("crown_of_hueco_mundo", "crown_of_hueco_mundo",          Bone.HEAD,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- hierro
        row("hierro_helm",         "hierro_helm",                   Bone.HEAD,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("hierro_cuirass",      "hierro_breastplate",            Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("hierro_cuirass",      "hierro_breastplate_arm_r",      Bone.RIGHT_ARM, 5f,     -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("hierro_cuirass",      "hierro_breastplate_arm_l",      Bone.LEFT_ARM,  -5f,    -2f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("hierro_cuirass",      "hierro_arm_r",                  Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("hierro_cuirass",      "hierro_arm_l",                  Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("hierro_cuirass",      "hierro_coat_tails",             Bone.BODY,      0f,     12.245f, 3.495f, Sway.BACK,        0.95f, 0f,    0f,    2);
        row("hierro_greaves",      "hierro_belt",                   Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("hierro_greaves",      "hierro_tasset_r",               Bone.BODY,      -4.895f, 10.6f,  0f,     Sway.SIDE_RIGHT,  1f,    0f,    0f,    1);
        row("hierro_greaves",      "hierro_greave_r",               Bone.RIGHT_LEG, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("hierro_greaves",      "hierro_tasset_l",               Bone.BODY,      4.895f, 10.6f,  0f,     Sway.SIDE_LEFT,   1f,    0f,    0f,    1);
        row("hierro_greaves",      "hierro_greave_l",               Bone.LEFT_LEG,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("hierro_sabatons",     "hierro_sabaton_r",              Bone.RIGHT_LEG, 0f,     12f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("hierro_sabatons",     "hierro_sabaton_l",              Bone.LEFT_LEG,  0f,     12.06f, 0f,     Sway.NONE,        0f,    0f,    0f,    1);
        // ---- urahara
        row("urahara_hat",         "urahara_hat",                   Bone.HEAD,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("urahara_haori",       "urahara_haori_body",            Bone.BODY,      0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("urahara_haori",       "urahara_haori_front_r",         Bone.BODY,      0f,     12.333f, -3.515f, Sway.FRONT_RIGHT, 1f,    0f,    0f,    3);
        row("urahara_haori",       "urahara_haori_front_l",         Bone.BODY,      0f,     12.333f, -3.515f, Sway.FRONT_LEFT,  1f,    0f,    0f,    3);
        row("urahara_haori",       "urahara_haori_back",            Bone.BODY,      0f,     12.333f, 3.515f, Sway.BACK,        1f,    0f,    0f,    3);
        row("urahara_haori",       "urahara_haori_sleeve_r",        Bone.RIGHT_ARM, 0f,     0f,     0f,     Sway.NONE,        0f,    0f,    0.5f,  1);
        row("urahara_haori",       "urahara_haori_sleeve_l",        Bone.LEFT_ARM,  0f,     0f,     0f,     Sway.NONE,        0f,    0f,    -0.5f, 1);
        row("urahara_geta",        "urahara_geta_r",                Bone.RIGHT_LEG, 0f,     12f,    0f,     Sway.NONE,        0f,    0f,    0f,    1);
        row("urahara_geta",        "urahara_geta_l",                Bone.LEFT_LEG,  0f,     12.06f, 0f,     Sway.NONE,        0f,    0f,    0f,    1);
    }

    private static void row(String item, String model, Bone bone, float x, float y, float z, Sway sway, float gain,
                            float cape, float slimDx, int segments) {
        TABLE.computeIfAbsent(Identifier.fromNamespaceAndPath("bleachmod", item), k -> new ArrayList<>(6))
                .add(new Part(model, bone, x, y, z, sway, gain, cape, slimDx, segments));
    }

    /** The moving or shifted parts of an armour item's model, or null if it has none in this table. */
    public static List<Part> get(Identifier itemId) {
        return TABLE.get(itemId);
    }

    /** The bone of a part's segment: the model name, then {@code _s2}, {@code _s3}. */
    public static String boneName(String model, int segment) {
        return segment == 0 ? model : model + "_s" + (segment + 1);
    }

    private ArmorParts() {
    }
}
