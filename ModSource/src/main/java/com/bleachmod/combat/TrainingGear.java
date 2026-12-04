package com.bleachmod.combat;

import com.bleachmod.charm.Charms;

import net.minecraft.core.BlockPos;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;

/**
 * Training gear rules (Design/Expansion.md section 16): the Bokken never kills, the Reiatsu Weights' multipliers, and
 * the Meditation Mat. The Training Dummy is {@link TrainingDummy}; the weights' damage and speed come from item
 * modifiers on the legs and from {@link CharmEffects} in a charm slot.
 */
final class TrainingGear {
    /** Reiatsu Weights worn on the legs or in a charm slot. */
    static boolean weights(Player player) {
        return player.getItemBySlot(EquipmentSlot.LEGS).is(CombatItems.REIATSU_WEIGHTS.get())
                || Charms.has(player, CombatItems.REIATSU_WEIGHTS.get());
    }

    /** Standing on a Meditation Mat (the mat is thin, so the feet are in its block space). */
    static boolean onMat(Player player) {
        BlockPos feet = player.blockPosition();
        return player.level().getBlockState(feet).is(CombatBlocks.MEDITATION_MAT.get())
                || player.level().getBlockState(feet.below()).is(CombatBlocks.MEDITATION_MAT.get());
    }

    /** Sitting (crouching) on the mat: Reiatsu regeneration x2. */
    static boolean sittingOnMat(Player player) {
        return player.isShiftKeyDown() && onMat(player);
    }

    /** Bokken melee leaves the target at 1 health at least (after armour, before absorption). */
    static void onDamagePre(LivingDamageEvent.Pre event) {
        DamageSource source = event.getSource();
        if (Techniques.dealing || !(source.getEntity() instanceof Player player) || source.getDirectEntity() != player
                || !player.getMainHandItem().is(CombatItems.BOKKEN.get())) {
            return;
        }
        LivingEntity victim = event.getEntity();
        float most = Math.max(0f, victim.getHealth() + victim.getAbsorptionAmount() - 1f);
        if (event.getNewDamage() > most) {
            event.setNewDamage(most);
        }
    }

    private TrainingGear() {
    }
}
