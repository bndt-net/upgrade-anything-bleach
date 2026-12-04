package com.bleachmod.core;

import com.bleachmod.BleachMod;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Enemy;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * The server's balance multipliers, file {@code config/bleachmod-balance.toml} (a world may override it from its
 * {@code serverconfig} folder; the server's values are sent to clients). Each one multiplies what the lanes' own stats
 * tables say ({@code HollowKind}, {@code NpcKind}, {@code CombatStats}, {@code Progression}, {@code KanStats}); all are
 * 1.0 by default, which is the standalone balance of Design/Balance.md section 10. A modpack ships its own file:
 * the Upgrade Anything values are in {@code Pack/overrides/config} and explained in Design/Balance.md section 13.
 *
 * <p>Mob health and mob damage are applied here, for every Hollow and for the Gotei 13 and Las Noches fighters.
 * The other lanes ask for their factor: {@link #playerDamage}, {@link #spiritXp}, {@link #kan}.
 */
public final class Balance {
    public static final String FILE = "bleachmod-balance.toml";

    private static final double MIN = 0.1, MAX = 10.0;
    private static final Identifier HEALTH_ID = BleachMod.id("balance_health");

    private static final ModConfigSpec SPEC;
    private static final ModConfigSpec.DoubleValue HOLLOW_HEALTH, HOLLOW_DAMAGE, NPC_HEALTH, NPC_DAMAGE;
    private static final ModConfigSpec.DoubleValue ZANPAKUTO_DAMAGE, TECHNIQUE_DAMAGE, PVP_DAMAGE, SPIRIT_XP, KAN;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        HOLLOW_HEALTH = value(b, "hollowHealth", "Health of every Hollow, from the ordinary ones to the Vasto Lordes.",
                "Takes effect on Hollows that appear after the change.");
        HOLLOW_DAMAGE = value(b, "hollowDamage", "Damage dealt by every Hollow: claws, Cero and their other moves.");
        NPC_HEALTH = value(b, "npcHealth", "Health of the captains, Jidanbo, Arrancar, Espada and Privaron Espada.",
                "Takes effect on those that appear after the change.");
        NPC_DAMAGE = value(b, "npcDamage", "Damage dealt by the captains, Jidanbo, Arrancar, Espada and Privaron Espada.");
        ZANPAKUTO_DAMAGE = value(b, "zanpakutoDamage", "Damage of a player's sword blows with an Asauchi or a Zanpakuto in any form.");
        TECHNIQUE_DAMAGE = value(b, "techniqueDamage",
                "Damage of a player's techniques: sword techniques, Cero, Quincy arrows, Fullbring blasts.");
        PVP_DAMAGE = value(b, "pvpDamage", "A further factor on zanpakutoDamage and techniqueDamage when the target is another player.");
        SPIRIT_XP = value(b, "spiritXp", "Spirit XP from every source (kills, quests, duels, Jinzen in the Dangai).");
        KAN = value(b, "kan", "Kan dropped by Hollows and paid out by the Proving Pit.");
        SPEC = b.build();
    }

    private static ModConfigSpec.DoubleValue value(ModConfigSpec.Builder b, String key, String... comment) {
        return b.comment(comment).translation("bleachmod.configuration." + key).defineInRange(key, 1.0, MIN, MAX);
    }

    private Balance() {
    }

    public static void init(ModContainer container) {
        container.registerConfig(ModConfig.Type.SYNCED, SPEC, FILE);
        NeoForge.EVENT_BUS.addListener(Balance::onJoinLevel);
        // Before the Combat lane's own damage rules (mask, charms, armour sets, Blut Vene), which then see the scaled blow.
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, Balance::onIncomingDamage);
    }

    // ------------------------------------------------------------------ what the other lanes ask for

    /**
     * Factor on a player's Bleach damage. {@code technique}: a technique or one of our projectiles; otherwise a sword
     * blow with an item in {@code ModKeys.ZANPAKUTO}. {@code againstPlayer}: the target is a player.
     */
    public static float playerDamage(boolean technique, boolean againstPlayer) {
        if (!SPEC.isLoaded()) {
            return 1f;
        }
        double factor = technique ? TECHNIQUE_DAMAGE.getAsDouble() : ZANPAKUTO_DAMAGE.getAsDouble();
        return (float) (againstPlayer ? factor * PVP_DAMAGE.getAsDouble() : factor);
    }

    /** Factor on all spirit XP. */
    public static float spiritXp() {
        return SPEC.isLoaded() ? (float) SPIRIT_XP.getAsDouble() : 1f;
    }

    /** Factor on Kan dropped by Hollows and paid by the Proving Pit. */
    public static double kan() {
        return SPEC.isLoaded() ? KAN.getAsDouble() : 1.0;
    }

    // ------------------------------------------------------------------ mobs

    private enum Group {
        NONE, HOLLOW, NPC
    }

    /**
     * Hollows by their class tag; the fighters of {@code NpcKind} as the hostile or boss mobs of this mod that are not
     * Hollows (captains, Jidanbo, Arrancar, Espada, Privaron). Traders, companions, Plus souls and the rank-and-file
     * Soul Reaper guard are left alone.
     */
    private static Group group(Entity entity) {
        if (!(entity instanceof Mob mob)) {
            return Group.NONE;
        }
        EntityType<?> type = mob.getType();
        if (ModKeys.tierOf(type) > 0) {
            return Group.HOLLOW;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        if (id == null || !BleachMod.MODID.equals(id.getNamespace())) {
            return Group.NONE;
        }
        return mob instanceof Enemy || SpiritPressure.isBoss(mob) ? Group.NPC : Group.NONE;
    }

    /** Max health: one permanent modifier, set when the mob enters the world and corrected when the config changed. */
    private static void onJoinLevel(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide() || !SPEC.isLoaded() || !(event.getEntity() instanceof LivingEntity living)) {
            return;
        }
        Group group = group(living);
        if (group == Group.NONE) {
            return;
        }
        AttributeInstance health = living.getAttribute(Attributes.MAX_HEALTH);
        if (health == null) {
            return;
        }
        double bonus = (group == Group.HOLLOW ? HOLLOW_HEALTH.getAsDouble() : NPC_HEALTH.getAsDouble()) - 1.0;
        AttributeModifier current = health.getModifier(HEALTH_ID);
        if (current == null ? bonus == 0 : current.amount() == bonus) {
            return;
        }
        float share = living.getHealth() / Math.max(1f, living.getMaxHealth());
        if (bonus == 0) {
            health.removeModifier(HEALTH_ID);
        } else {
            health.addOrReplacePermanentModifier(new AttributeModifier(HEALTH_ID, bonus, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
        // A new mob starts full; one loaded from disk keeps the share of health it had.
        living.setHealth(event.loadedFromDisk() ? share * living.getMaxHealth() : living.getMaxHealth());
    }

    /** Damage dealt by our mobs, whatever the move: the blow's source names the mob (melee, shots, hazards). */
    private static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (!SPEC.isLoaded()) {
            return;
        }
        Entity attacker = event.getSource().getEntity();
        if (attacker == null) {
            return;
        }
        double factor = switch (group(attacker)) {
            case HOLLOW -> HOLLOW_DAMAGE.getAsDouble();
            case NPC -> NPC_DAMAGE.getAsDouble();
            case NONE -> 1.0;
        };
        if (factor != 1.0) {
            event.setAmount((float) (event.getAmount() * factor));
        }
    }
}
