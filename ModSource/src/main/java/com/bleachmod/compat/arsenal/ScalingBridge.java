package com.bleachmod.compat.arsenal;

import com.bleachmod.BleachMod;
import com.bleachmod.core.Balance;
import com.upgradearsenal.Mobs;
import com.upgradearsenal.Scaling;

import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/**
 * One scaling system in the pack: Upgrade Arsenal's ({@code com.upgradearsenal.Scaling}, with the addon hook of the
 * bleach-addons patch). Design/Balance.md section 15.
 *
 * <ul>
 * <li><b>Our strength counts.</b> {@code Scaling.addStrength}: a player's spirit path is worth
 * {@link Balance#pathStrength} of Upgrade Arsenal's levels (0 .. 30), for its mob buff, its per-person boss factor and
 * its grade-weighted spawns. So every mob of the pack grows for a Soul Reaper as it does for an equally advanced
 * sorcerer.</li>
 * <li><b>Our ordinary enemies take its buff.</b> They keep the tag {@code upgradearsenal.scaled} from their
 * constructors, so Upgrade Arsenal never buffs them on its own; instead {@link Balance} asks {@code Scaling.buffAt} for
 * the same numbers (same nearest player, same curve and caps, New Game Plus included) and applies them itself. The
 * reason is damage: Upgrade Arsenal raises the attack attribute, and a Cero, a shot or a fixed-damage move never reads
 * it; Balance multiplies every blow of the mob instead.</li>
 * <li><b>Our bosses are its bosses.</b> Vasto Lordes, captains, Jidanbo, Espada and Privaron carry
 * {@code upgradearsenal.boss}: its per-person factor (the boss hits a player g times as hard and takes 1 / g of that
 * player's damage) applies, and so does everything else it does for bosses (techniques that spare them, no gore
 * effect, triple renown), except its boss drops: no guaranteed Greed Island card and no Void Shard, which it keeps for
 * bosses of its own or vanilla type ({@code Mobs.ownBoss}).</li>
 * </ul>
 * {@link Balance#scaledBy} switches bleachmod's own scaling off, so only one system ever runs. The option
 * {@code scaling} in bleachmod-balance.toml turns all three off.
 *
 * <p>Loads {@code com.upgradearsenal.Scaling} and needs its {@code addStrength}: call {@link #init()} only after
 * checking that the method exists, and reference this class from nowhere else.
 */
public final class ScalingBridge {
    /** Addon id of our strength in Upgrade Arsenal. */
    public static final String ID = BleachMod.MODID;

    private static boolean started;

    private ScalingBridge() {
    }

    public static synchronized void init() {
        if (started) {
            return;
        }
        started = true;
        Scaling.addStrength(ID, player -> Balance.scaling() ? Balance.pathStrength(player) : 0);
        Balance.scaledBy((level, pos) -> {
            Scaling.Buff buff = Scaling.buffAt(level, pos);
            return buff == null ? null : new Balance.Buff(buff.health(), buff.damage(), buff.armor(), buff.knockback());
        });
        NeoForge.EVENT_BUS.addListener(ScalingBridge::onJoin);
        BleachMod.LOGGER.info("Upgrade Arsenal scaling: spiritual pressure counts as strength, and our enemies follow its numbers");
    }

    /** Marks our bosses as Upgrade Arsenal bosses (the tag is saved with the mob), or unmarks them while scaling is off. */
    private static void onJoin(EntityJoinLevelEvent event) {
        Entity entity = event.getEntity();
        if (event.getLevel().isClientSide() || !Balance.isBoss(entity)) {
            return;
        }
        boolean marked = entity.entityTags().contains(Mobs.BOSS_TAG);
        if (Balance.scaling()) {
            if (!marked) {
                entity.addTag(Mobs.BOSS_TAG);
            }
        } else if (marked) {
            entity.removeTag(Mobs.BOSS_TAG);
        }
    }
}
