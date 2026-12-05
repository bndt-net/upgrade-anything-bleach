package com.bleachmod.combat;

import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.net.Ability;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.skill.SkillStat;
import com.bleachmod.skill.Skills;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.CommonHooks;

/**
 * The Fullbringer path (Design/Paths.md, reworked 2026-12-05): one set of keys, and the form picks the kit.
 * <ul>
 * <li>Out of a form every Fullbringer works the soul of matter the same way: Dirty Boots (Z at stage 1, before the forms),
 * Bringer Blast (V), Soul Pull (N). Bringer Light is on B always.</li>
 * <li>In Clad, Completed and True Fullbring ({@code SoulData.release} 1 and 2, so the HUD and VFX that watch
 * {@code release} keep working; True is the Completed form at stage 4) V and N are the player's own Fullbring
 * ({@link FullbringKind}): Cross of Scaffold, Brazo Derecha de Gigante or Dirty Boots, each with its passive.</li>
 * </ul>
 * Also the stage 1 passives, absorbing through the Focus, changing the Fullbring, and the stage ladder. Server only,
 * except the routing methods the HUD shares ({@link KeySlots}).
 */
final class Fullbring {
    static final int CLAD = 1;
    static final int COMPLETED = 2;
    private static final int GREEN = 0x4CFF7A;
    private static final int SECOND = 20;
    /** The only blocks Soul Pull uses up (Design/Paths.md); any other block is copied in Reishi and stays. */
    private static final Set<Block> CONSUMED = Set.of(Blocks.DIRT, Blocks.STONE, Blocks.SAND, Blocks.GRAVEL);

    private static final Identifier SAFE_FALL_ID = BleachMod.id("fullbring_safe_fall");
    private static final Identifier MINING_ID = BleachMod.id("fullbring_mining");
    private static final Identifier JUMP_ID = BleachMod.id("fullbring_jump");
    private static final Identifier ARMOR_ID = BleachMod.id("fullbring_armor");
    private static final Identifier SPEED_ID = BleachMod.id("fullbring_speed");
    private static final Identifier DAMAGE_ID = BleachMod.id("fullbring_damage");
    private static final Identifier STEADY_ID = BleachMod.id("fullbring_steady");

    /** Bringer Light steps taken since the player last stood on the ground. */
    private static final Map<UUID, Integer> AIR_CHAIN = new HashMap<>();
    /** Ticks spent running on water since last touching solid ground. */
    private static final Map<UUID, Integer> WATER_TICKS = new HashMap<>();
    /** Game time of the last melee blow that took Reiatsu back (Cross of Scaffold). */
    private static final Map<UUID, Long> STOLE_AT = new HashMap<>();

    // ------------------------------------------------------------------ keys

    static int key(ServerPlayer player, Ability ability) {
        if (!Paths.carries(player, CombatItems.FULLBRING_FOCUS.get())) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.need_focus"));
            return 0;
        }
        int form = Unbound.pathForm(player, SoulData.PATH_FULLBRINGER);
        boolean creative = Unbound.active(player);
        int stage = stage(player);
        switch (ability) {
            case RELEASE -> {
                PathTechnique art = release(player);
                if (art != null) {
                    PathTechniques.use(player, art);
                    return 0;
                }
                if (form != 0 && !(creative && form == CLAD)) {
                    Unbound.setPathForm(player, SoulData.PATH_FULLBRINGER, 0);
                    player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.form_off"));
                    return CombatStats.COOLDOWN_RELEASE;
                }
                if (creative) {
                    PathTechniques.use(player, form == CLAD ? PathTechnique.COMPLETED_FULLBRING : PathTechnique.CLAD_FULLBRING);
                    return CombatStats.COOLDOWN_RELEASE;
                }
                PathTechniques.use(player, stage >= Stage.BANKAI ? PathTechnique.COMPLETED_FULLBRING : PathTechnique.CLAD_FULLBRING);
                return CombatStats.COOLDOWN_RELEASE;
            }
            case SPECIAL -> {
                PathTechniques.use(player, special(player));
                return 0;
            }
            case SHUNPO -> {
                PathTechniques.use(player, PathTechnique.BRINGER_LIGHT);
                return 0;
            }
            case MASK -> {
                PathTechniques.use(player, mask(player));
                return 0;
            }
        }
        return 0;
    }

    /**
     * The stage the Fullbring keys answer to. In Creative every stage gate is open and the form stands for the stage
     * (none: stage 1, Clad: stage 2, Completed: the top of the ladder, True Fullbring), so release cycles Clad,
     * Completed, off.
     */
    static int stage(Player player) {
        if (!Unbound.active(player)) {
            return Progression.get(player).stage();
        }
        int form = Unbound.pathForm(player, SoulData.PATH_FULLBRINGER);
        return form == COMPLETED ? Stage.VISORED : form == CLAD ? Stage.SHIKAI : Stage.SOUL_REAPER;
    }

    /** The form the kit follows: 0 none, {@link #CLAD}, {@link #COMPLETED}. Safe on either side. */
    static int form(Player player) {
        return Math.clamp(Unbound.pathForm(player, SoulData.PATH_FULLBRINGER), 0, COMPLETED);
    }

    /** True Fullbring: the Completed form at stage 4. */
    static boolean trueForm(Player player) {
        return form(player) == COMPLETED && stage(player) >= Stage.VISORED;
    }

    /** Index into the "by form" arrays of {@link PathStats}: 0 Clad, 1 Completed, 2 True; -1 out of a form. */
    static int tier(Player player) {
        int form = form(player);
        return form == 0 ? -1 : trueForm(player) ? 2 : form == COMPLETED ? 1 : 0;
    }

    /** Z: Dirty Boots before the forms are open (stage 1); null means the form toggle (stage 2 and up, and in Creative). */
    static @org.jspecify.annotations.Nullable PathTechnique release(Player player) {
        return !Unbound.active(player) && stage(player) < Stage.SHIKAI ? PathTechnique.DIRTY_BOOTS : null;
    }

    /** V: Bringer Blast out of a form; in one, the Fullbring's own: the blade's crescent, El Directo or Dirty Kick. */
    static PathTechnique special(Player player) {
        int form = form(player);
        if (form == 0) {
            return PathTechnique.BRINGER_BLAST;
        }
        return switch (FullbringKind.of(player)) {
            case SCAFFOLD -> form == COMPLETED ? PathTechnique.BRINGER_BLAST_COMPLETED : PathTechnique.BRINGER_BLADE;
            case GIANT -> PathTechnique.EL_DIRECTO;
            case BOOTS -> PathTechnique.DIRTY_KICK;
        };
    }

    /** N: Soul Pull out of a form; in one, the Fullbring's own: Scaffold Rush, La Muerte or the stomp. */
    static PathTechnique mask(Player player) {
        if (form(player) == 0) {
            return PathTechnique.SOUL_PULL;
        }
        return switch (FullbringKind.of(player)) {
            case SCAFFOLD -> PathTechnique.SCAFFOLD_RUSH;
            case GIANT -> PathTechnique.LA_MUERTE;
            case BOOTS -> PathTechnique.DIRTY_BOOTS;
        };
    }

    /**
     * What a Fullbring technique costs this player now: the moves of a form cost by form ({@link PathStats}), and the
     * boots make Bringer Light cheaper. Anything else: the technique's own cost. Safe on either side (the HUD shows it).
     */
    static float cost(Player player, PathTechnique technique) {
        if (technique == PathTechnique.BRINGER_LIGHT) {
            return FullbringKind.of(player) == FullbringKind.BOOTS ? PathStats.BOOTS_LIGHT_COST : technique.cost();
        }
        int tier = tier(player);
        if (tier < 0) {
            return technique.cost();
        }
        return switch (technique) {
            case SCAFFOLD_RUSH -> PathStats.SCAFFOLD_RUSH_COST[tier];
            case EL_DIRECTO -> PathStats.EL_DIRECTO_COST[tier];
            case LA_MUERTE -> PathStats.LA_MUERTE_COST[tier];
            case DIRTY_KICK -> PathStats.DIRTY_KICK_COST[tier];
            case DIRTY_BOOTS -> PathStats.STOMP_COST[tier];
            default -> technique.cost();
        };
    }

    // ------------------------------------------------------------------ changing the Fullbring

    /**
     * Every second for a Fullbringer: a Fullbring not chosen yet is fixed to the one the player's id gives, and named
     * once, so it is saved and the client knows it.
     */
    private static void settleKind(ServerPlayer player) {
        if (player.getData(CombatAttachments.FULLBRING_KIND) == 0) {
            FullbringKind kind = FullbringKind.of(player);
            player.setData(CombatAttachments.FULLBRING_KIND, kind.number());
            player.sendSystemMessage(Component.translatable("message.bleachmod.fullbring.kind", Component.translatable(kind.nameKey()))
                    .withStyle(ChatFormatting.GREEN));
        }
    }

    /**
     * Sneak-using the Focus: the next Fullbring. Only out of a form. From stage 2 the Focus has to be emptied and
     * filled again, which takes the whole Reiatsu bar (nothing in Creative). Returns true if it changed.
     */
    static boolean retune(ServerPlayer player) {
        if (form(player) != 0) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.retune_in_form"));
            return false;
        }
        FullbringKind next = FullbringKind.of(player).next();
        player.setData(CombatAttachments.FULLBRING_KIND, next.number());
        SoulData data = Progression.get(player);
        if (!Unbound.active(player) && data.stage() >= PathStats.FULLBRING_RETUNE_FREE_BELOW_STAGE) {
            Progression.set(player, data.withReiatsu(0f));
        }
        player.sendSystemMessage(Component.translatable("message.bleachmod.fullbring.kind", Component.translatable(next.nameKey()))
                .withStyle(ChatFormatting.GREEN));
        player.level().playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, player.getSoundSource(), 1f, 0.8f);
        return true;
    }

    // ------------------------------------------------------------------ technique effects (PathTechnique acts)

    private static double lightDistance(ServerPlayer player) {
        int tier = tier(player);
        double base = tier < 0 ? PathStats.BRINGER_LIGHT_DISTANCE : PathStats.BRINGER_LIGHT_FORM_DISTANCE[tier];
        if (FullbringKind.of(player) == FullbringKind.BOOTS) {
            base += PathStats.BOOTS_LIGHT_DISTANCE_BONUS;
        }
        return base + Skills.bonus(player, SkillStat.FLASH_RANGE);
    }

    static boolean canBringerLight(ServerPlayer player, ServerLevel level) {
        int tier = tier(player);
        int chain = (tier < 0 ? PathStats.BRINGER_LIGHT_AIR_CHAIN : PathStats.BRINGER_LIGHT_FORM_AIR_CHAIN[tier])
                + (FullbringKind.of(player) == FullbringKind.BOOTS ? PathStats.BOOTS_LIGHT_CHAIN_BONUS : 0)
                + Math.round(Skills.bonus(player, SkillStat.BRINGER_CHAIN));
        if (!player.onGround() && AIR_CHAIN.getOrDefault(player.getUUID(), 0) >= chain) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.chain_spent"));
            return false;
        }
        return PathTechniques.canDash(player, player.getLookAngle(), lightDistance(player));
    }

    static void bringerLight(ServerPlayer player, ServerLevel level) {
        if (!player.onGround()) {
            AIR_CHAIN.merge(player.getUUID(), 1, Integer::sum);
        }
        PathTechniques.dash(player, player.getLookAngle(), lightDistance(player), VfxKind.BRINGER_LIGHT, GREEN);
    }

    static void bringerBlast(ServerPlayer player, ServerLevel level) {
        wave(player, level, ProjectileKind.BRINGER_BLAST, PathStats.BRINGER_BLAST_DAMAGE, false);
    }

    /** Cross of Scaffold in Clad: the blade's crescent. */
    static void bringerBlade(ServerPlayer player, ServerLevel level) {
        wave(player, level, ProjectileKind.BRINGER_BLADE, PathStats.BRINGER_BLADE_DAMAGE[Math.max(0, tier(player))], false);
    }

    /** Cross of Scaffold in Completed and True Fullbring: the piercing crescent, gathered first. */
    static void bringerCompleted(ServerPlayer player, ServerLevel level) {
        float damage = PathStats.BRINGER_BLADE_DAMAGE[Math.max(1, tier(player))];
        // BRINGER_CHARGE: a green hexagon with a black edge swells on the fist.
        Delayed.charge(player, PathStats.BRINGER_COMPLETED_CHARGE_TICKS, VfxKind.BRINGER_CHARGE, PathStats.BRINGER_COMPLETED_CHARGE_SCALE, GREEN,
                () -> wave(player, level, ProjectileKind.BRINGER_BLADE, damage, true));
    }

    private static void wave(ServerPlayer player, ServerLevel level, ProjectileKind kind, float damage, boolean pierce) {
        BleachProjectile shot = Projectiles.shoot(player, kind, damage * Skills.bonus(player, SkillStat.FULLBRING_DAMAGE), PathStats.BRINGER_SPEED);
        if (shot != null) {
            shot.setKnockback(PathStats.BRINGER_KNOCKBACK);
            shot.setPiercing(pierce);
        }
        Vfx.play(level, player.getEyePosition(), VfxKind.BRINGER_BLAST, player.getLookAngle(), damage / PathStats.BRINGER_BLAST_DAMAGE, GREEN);
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, player.getSoundSource(), 1f, 0.7f);
    }

    private static float fullbringDamage(ServerPlayer player, float base) {
        return base * Skills.bonus(player, SkillStat.FULLBRING_DAMAGE);
    }

    /**
     * The shared quest counters for a form's move whose technique does not carry them itself: {@code shikai_special} in
     * Clad, {@code bankai_special} in Completed. {@code finisher}: the N move of a Completed form also counts as
     * {@code la_muerte}, so the Fullbringer chapter's last quest (written for La Muerte) can be done with any Fullbring.
     */
    private static void formQuests(ServerPlayer player, PathTechnique technique, boolean finisher) {
        if (!Unbound.earned(player, technique)) {
            return;
        }
        int form = form(player);
        if (form == CLAD && technique.tier != PathTechnique.Tier.SHIKAI) {
            Quests.trigger(player, QuestEvent.ABILITY, PathTechnique.Tier.SHIKAI.questId, 1);
        } else if (form == COMPLETED) {
            if (technique.tier != PathTechnique.Tier.BANKAI) {
                Quests.trigger(player, QuestEvent.ABILITY, PathTechnique.Tier.BANKAI.questId, 1);
            }
            if (finisher && technique != PathTechnique.LA_MUERTE) {
                Quests.trigger(player, QuestEvent.ABILITY, PathTechnique.LA_MUERTE.id(), 1);
            }
        }
    }

    /**
     * Dirty Boots: a stomp through the soul of the ground; everything round the Fullbringer is hit and thrown up. The
     * basic one out of a form (Z at stage 1); the boots' own, grown by form, on N in one.
     */
    static void dirtyBoots(ServerPlayer player, ServerLevel level) {
        int tier = tier(player);
        double radius = tier < 0 ? PathStats.DIRTY_BOOTS_RADIUS : PathStats.STOMP_RADIUS[tier];
        float base = tier < 0 ? PathStats.DIRTY_BOOTS_DAMAGE : PathStats.STOMP_DAMAGE[tier];
        if (tier >= 0) {
            formQuests(player, PathTechnique.DIRTY_BOOTS, true);
        }
        Vec3 centre = player.position();
        // The dirtier the boots, the harder the kick: more on dirt, mud, sand or gravel (Jackie's Fullbring).
        BlockState ground = level.getBlockState(BlockPos.containing(centre.x, centre.y - 0.2, centre.z));
        boolean dirty = ground.is(BlockTags.DIRT) || ground.is(BlockTags.SAND) || ground.is(Blocks.GRAVEL);
        float damage = fullbringDamage(player, base) * (dirty ? PathStats.DIRTY_BOOTS_DIRT_BONUS : 1f);
        for (var target : Techniques.around(player, centre.add(0, 0.5, 0), radius)) {
            if (Techniques.hurt(player, target, damage)) {
                Techniques.launch(target, target.getDeltaMovement().add(0, PathStats.DIRTY_BOOTS_LIFT, 0));
            }
        }
        // DIRTY_BOOTS: the ground kicked up in a ring, in Fullbring green.
        Vfx.play(level, centre, VfxKind.DIRTY_BOOTS, Vec3.ZERO, (float) (radius / 3), GREEN);
        TerrainMarks.dirtyBoots(player, level);
        level.playSound(null, player.blockPosition(), SoundEvents.ANVIL_LAND, player.getSoundSource(), 0.7f, 0.6f);
    }

    static boolean hasKickTarget(ServerPlayer player, ServerLevel level) {
        return Arts.needTarget(player, PathStats.DIRTY_KICK_RANGE);
    }

    /** Dirty Kick (the boots, V in a form): a Bringer Light leap onto the foe in sight and a kick that sends it flying. */
    static void dirtyKick(ServerPlayer player, ServerLevel level) {
        LivingEntity target = Arts.lineTarget(player, PathStats.DIRTY_KICK_RANGE);
        if (target == null) {
            PathTechniques.abort();
            return;
        }
        formQuests(player, PathTechnique.DIRTY_KICK, false);
        Vec3 start = player.position();
        Vec3 toward = target.position().subtract(start);
        double reach = Math.max(0, toward.length() - (target.getBbWidth() / 2 + 0.6));
        Vec3 offset = toward.lengthSqr() < 1.0E-4 ? Vec3.ZERO : Abilities.clearPath(player, toward.normalize(), reach);
        player.teleportTo(start.x + offset.x, start.y + offset.y, start.z + offset.z);
        player.resetFallDistance();
        // BRINGER_LIGHT along the leap, FULLBRING_IMPACT where the boot lands.
        Vfx.play(level, start, VfxKind.BRINGER_LIGHT, offset, 1f, GREEN);
        if (Techniques.hurt(player, target, fullbringDamage(player, PathStats.DIRTY_KICK_DAMAGE[Math.max(0, tier(player))]))) {
            Techniques.push(target, Arts.flat(toward).scale(PathStats.DIRTY_KICK_KNOCKBACK).add(0, 0.4, 0));
        }
        Vfx.play(level, new Vec3(target.getX(), target.getY(0.5), target.getZ()), VfxKind.FULLBRING_IMPACT, toward, 1f, GREEN);
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, player.getSoundSource(), 1.2f, 0.8f);
    }

    static boolean canScaffoldRush(ServerPlayer player, ServerLevel level) {
        return PathTechniques.canDash(player, player.getLookAngle(), PathStats.SCAFFOLD_RUSH_DISTANCE);
    }

    /** Scaffold Rush (the blade, N in a form): a Bringer Light step with the blade out; everything on the path is cut. */
    static void scaffoldRush(ServerPlayer player, ServerLevel level) {
        formQuests(player, PathTechnique.SCAFFOLD_RUSH, true);
        Vec3 from = player.position().add(0, player.getBbHeight() * 0.5, 0);
        Vec3 look = player.getLookAngle();
        PathTechniques.dash(player, look, PathStats.SCAFFOLD_RUSH_DISTANCE, VfxKind.BRINGER_LIGHT, GREEN);
        Vec3 to = player.position().add(0, player.getBbHeight() * 0.5, 0);
        float damage = fullbringDamage(player, PathStats.SCAFFOLD_RUSH_DAMAGE[Math.max(0, tier(player))]);
        for (var target : Techniques.onLine(player, from, to, PathStats.SCAFFOLD_RUSH_WIDTH)) {
            Techniques.hurt(player, target, damage);
        }
        // BRINGER_BLAST as the cut's flash along the path.
        Vfx.play(level, from, VfxKind.BRINGER_BLAST, look, 1.2f, GREEN);
        level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, player.getSoundSource(), 1f, 0.9f);
    }

    /** El Directo (the arm, V in a form): a gathered straight punch of Reishi that flies down the look and knocks foes far back. */
    static void elDirecto(ServerPlayer player, ServerLevel level) {
        formQuests(player, PathTechnique.EL_DIRECTO, false);
        float damage = fullbringDamage(player, PathStats.EL_DIRECTO_DAMAGE[Math.max(0, tier(player))]);
        // BRINGER_CHARGE (small) in Fullbring green at the fist.
        Delayed.charge(player, PathStats.EL_DIRECTO_CHARGE_TICKS, VfxKind.BRINGER_CHARGE, 0.6f, GREEN, () -> {
            Vec3 from = player.getEyePosition();
            Vec3 to = Techniques.blockEnd(player, PathStats.EL_DIRECTO_RANGE);
            Vec3 push = Arts.flat(player.getLookAngle());
            for (var target : Techniques.onLine(player, from, to, PathStats.EL_DIRECTO_WIDTH)) {
                if (Techniques.hurt(player, target, damage)) {
                    Techniques.push(target, push.scale(PathStats.EL_DIRECTO_KNOCKBACK).add(0, 0.35, 0));
                }
            }
            // EL_DIRECTO along the line and FULLBRING_IMPACT at its end, both in Fullbring green.
            Vfx.play(level, from, VfxKind.EL_DIRECTO, player.getLookAngle(), 1f, GREEN);
            Vfx.play(level, to, VfxKind.FULLBRING_IMPACT, player.getLookAngle(), 1f, GREEN);
            TerrainMarks.elDirecto(player, level, PathStats.EL_DIRECTO_RANGE);
            level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, player.getSoundSource(), 1.2f, 0.6f);
        });
    }

    /** La Muerte (the arm, N in a form): the fist is driven into the ground before the Fullbringer and the spot blows apart. */
    static void laMuerte(ServerPlayer player, ServerLevel level) {
        formQuests(player, PathTechnique.LA_MUERTE, true);
        int tier = Math.max(0, tier(player));
        float damage = fullbringDamage(player, PathStats.LA_MUERTE_DAMAGE[tier]);
        Vec3 spot = Techniques.lookSpot(player, PathStats.LA_MUERTE_RANGE);
        // BRINGER_CHARGE (large) in Fullbring green.
        Delayed.charge(player, PathStats.LA_MUERTE_CHARGE_TICKS, VfxKind.BRINGER_CHARGE, 1.4f, GREEN, () -> {
            for (var target : Techniques.around(player, spot.add(0, 1, 0), PathStats.LA_MUERTE_RADIUS)) {
                if (Techniques.hurt(player, target, damage)) {
                    Vec3 out = target.position().subtract(spot).multiply(1, 0, 1);
                    Vec3 dir = out.lengthSqr() < 1.0E-4 ? Vec3.ZERO : out.normalize();
                    Techniques.push(target, dir.scale(1.0).add(0, 0.6, 0));
                }
            }
            WorldDamage.blast(level, player, spot, PathStats.LA_MUERTE_CRATER[tier]);
            // LA_MUERTE and TERRAIN_DEBRIS in Fullbring green.
            Vfx.play(level, spot, VfxKind.LA_MUERTE, Vec3.ZERO, (float) (PathStats.LA_MUERTE_RADIUS / 2.5), GREEN);
            Vfx.play(level, spot, VfxKind.TERRAIN_DEBRIS, Vec3.ZERO, (float) (PathStats.LA_MUERTE_RADIUS / 2.5), GREEN);
            level.playSound(null, spot.x, spot.y, spot.z, SoundEvents.GENERIC_EXPLODE.value(), player.getSoundSource(), 1.2f, 0.8f);
        });
    }

    static void cladOn(ServerPlayer player, ServerLevel level) {
        Unbound.setPathForm(player, SoulData.PATH_FULLBRINGER, CLAD);
        level.playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_DIAMOND.value(), player.getSoundSource(), 1f, 0.8f);
    }

    static void completedOn(ServerPlayer player, ServerLevel level) {
        Unbound.setPathForm(player, SoulData.PATH_FULLBRINGER, COMPLETED);
        level.playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_NETHERITE.value(), player.getSoundSource(), 1f, 0.6f);
    }

    /** The block Soul Pull would take, or null: in reach, not air or fluid, no block entity, and the player may break it. */
    private static BlockPos pullTarget(ServerPlayer player) {
        Vec3 from = player.getEyePosition();
        Vec3 to = from.add(player.getLookAngle().scale(PathStats.SOUL_PULL_RANGE + Skills.bonus(player, SkillStat.SOUL_PULL_RANGE)));
        BlockHitResult hit = player.level().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        if (hit.getType() != HitResult.Type.BLOCK) {
            return null;
        }
        BlockPos pos = hit.getBlockPos();
        BlockState state = player.level().getBlockState(pos);
        if (state.isAir() || state.hasBlockEntity() || state.getBlock().asItem() == net.minecraft.world.item.Items.AIR
                || state.getDestroySpeed(player.level(), pos) < 0) {
            return null;
        }
        return pos;
    }

    static boolean canSoulPull(ServerPlayer player, ServerLevel level) {
        BlockPos pos = pullTarget(player);
        if (pos == null) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.pull_nothing"));
            return false;
        }
        if (CONSUMED.contains(level.getBlockState(pos).getBlock()) && !mayTake(player, level, pos)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.pull_protected"));
            return false;
        }
        return true;
    }

    /** Spawn protection, adventure mode, world border and protection mods (through the block break event). */
    private static boolean mayTake(ServerPlayer player, ServerLevel level, BlockPos pos) {
        return player.mayBuild() && level.mayInteract(player, pos)
                && !CommonHooks.fireBlockBreak(level, player.gameMode.getGameModeForPlayer(), player, pos, level.getBlockState(pos)).isCanceled();
    }

    /**
     * Soul Pull: the block flies from where it is toward (and past) the player, hitting foes on the way. Dirt, stone,
     * sand and gravel are torn out and used up; any other block stays and a Reishi copy flies instead.
     */
    static void soulPull(ServerPlayer player, ServerLevel level) {
        BlockPos pos = pullTarget(player);
        if (pos == null) {
            return;
        }
        BlockState state = level.getBlockState(pos);
        ItemStack shape = new ItemStack(state.getBlock().asItem());
        if (CONSUMED.contains(state.getBlock()) && mayTake(player, level, pos)) {
            level.removeBlock(pos, false);
        }
        Vec3 from = Vec3.atCenterOf(pos);
        Projectiles.shootStack(player, shape, PathStats.SOUL_PULL_DAMAGE * Skills.bonus(player, SkillStat.FULLBRING_DAMAGE), PathStats.SOUL_PULL_SPEED, from,
                player.getEyePosition().subtract(from));
        level.playSound(null, pos, SoundEvents.GRAVEL_BREAK, player.getSoundSource(), 1f, 0.6f);
    }

    // ------------------------------------------------------------------ the Focus

    /** Hollow Fragments or a Vasto Core in the other hand fed to the Focus. Returns true if something was absorbed. */
    static boolean absorb(ServerPlayer player, ItemStack offered) {
        PathData counters = CombatAttachments.get(player);
        if (offered.is(CombatItems.HOLLOW_FRAGMENT.get())) {
            int count = offered.getCount();
            offered.shrink(count);
            counters = counters.withFragments(counters.fragments() + count);
            CombatAttachments.set(player, counters);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.absorbed_fragments", counters.fragments(),
                    PathStats.FULLBRINGER_STAGE2_FRAGMENTS));
        } else if (offered.is(CombatItems.VASTO_CORE.get()) && !counters.core()) {
            offered.shrink(1);
            CombatAttachments.set(player, counters.withCore(true));
            player.sendSystemMessage(Component.translatable("message.bleachmod.fullbring.absorbed_core").withStyle(ChatFormatting.GREEN));
        } else {
            return false;
        }
        player.level().playSound(null, player.blockPosition(), SoundEvents.SCULK_CATALYST_BLOOM, player.getSoundSource(), 1f, 1.2f);
        return true;
    }

    // ------------------------------------------------------------------ every tick

    /**
     * Every tick for a Fullbringer, and for a Creative player borrowing the Fullbring keys ({@code own} false: the
     * passives and the borrowed form run, but nothing about the ladder does; Unbound clears the modifiers when the
     * borrow ends).
     */
    static void tick(ServerPlayer player, SoulData data, boolean own) {
        int form = Unbound.pathForm(player, SoulData.PATH_FULLBRINGER);
        setModifier(player, Attributes.SAFE_FALL_DISTANCE, SAFE_FALL_ID, PathStats.FULLBRING_SAFE_FALL_BONUS, AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.BLOCK_BREAK_SPEED, MINING_ID, PathStats.FULLBRING_MINING_BONUS, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        int tier = tier(player);
        FullbringKind kind = FullbringKind.of(player);
        setModifier(player, Attributes.JUMP_STRENGTH, JUMP_ID, PathStats.FULLBRING_JUMP_BONUS, AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.ARMOR, ARMOR_ID,
                tier < 0 ? 0 : PathStats.FORM_ARMOR[tier] + (kind == FullbringKind.GIANT ? PathStats.GIANT_ARMOR : 0),
                AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.MOVEMENT_SPEED, SPEED_ID,
                tier < 0 ? 0 : PathStats.FORM_SPEED[tier] + (kind == FullbringKind.BOOTS ? PathStats.BOOTS_SPEED : 0),
                AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        setModifier(player, Attributes.ATTACK_DAMAGE, DAMAGE_ID,
                tier < 0 ? 0 : PathStats.FORM_DAMAGE[tier] * (kind == FullbringKind.SCAFFOLD ? 1 : PathStats.UNBLADED_MELEE_SHARE),
                AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.KNOCKBACK_RESISTANCE, STEADY_ID,
                tier >= 0 && kind == FullbringKind.GIANT ? PathStats.GIANT_KNOCKBACK_RESISTANCE : 0, AttributeModifier.Operation.ADD_VALUE);

        if (player.onGround()) {
            AIR_CHAIN.remove(player.getUUID());
        }
        walkOnWater(player);

        if (player.tickCount % SECOND != 0 || !own) {
            return; // borrowed in Creative: free, and the ladder is not this player's
        }
        settleKind(player);
        float drain = form == COMPLETED ? Paths.extraDrain(player, data, PathStats.COMPLETED_DRAIN, false)
                : form == CLAD ? Paths.extraDrain(player, data, PathStats.CLAD_DRAIN, true) : 0f;
        data = Paths.drain(player, data, drain);
        if (data.reiatsu() <= 0f && data.release() != 0) {
            Progression.set(player, data.withRelease(0));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.exhausted"));
        }
        PathData counters = CombatAttachments.get(player);
        SoulData now = Progression.get(player);
        Paths.advance(player, next -> switch (next) {
            case Stage.SHIKAI -> counters.fragments() >= PathStats.FULLBRINGER_STAGE2_FRAGMENTS;
            case Stage.BANKAI -> counters.core();
            case Stage.VISORED -> now.hasFlag(SoulData.FLAG_INNER_HOLLOW); // True Fullbring: the Horned Hollow, as the other paths
            default -> false;
        });
    }

    /**
     * Out of Creative (from {@link Unbound#settle}): a Fullbringer's form above what the stage has earned (entered
     * through Creative's open gates) ends now. A no-op for anyone else and for an earned form.
     */
    static void dropUnearned(ServerPlayer player) {
        SoulData data = Progression.get(player);
        if (!data.isFullbringer() || data.release() == 0) {
            return;
        }
        int earned = data.stage() >= PathTechnique.COMPLETED_FULLBRING.stage() ? COMPLETED
                : data.stage() >= PathTechnique.CLAD_FULLBRING.stage() ? CLAD : 0;
        if (data.release() > earned) {
            Progression.set(player, data.withRelease(0));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.form_off"));
        }
    }

    /** A form takes less damage (Balance.md finding 13), the arm a little less again. Returns the damage to take. */
    static float onHurt(Player victim, float amount) {
        int tier = tier(victim);
        if (tier < 0) {
            return amount;
        }
        return amount * PathStats.FORM_DAMAGE_TAKEN[tier] * (FullbringKind.of(victim) == FullbringKind.GIANT ? PathStats.GIANT_DAMAGE_TAKEN : 1f);
    }

    /**
     * Cross of Scaffold takes what it cuts (Ginjo's Fullbring), from Completed Fullbring: Reiatsu back for each foe the
     * form's techniques and waves hurt, and for melee blows at most once per {@link PathStats#SCAFFOLD_STEAL_MELEE_TICKS}.
     * From an awakened player it is taken out of their bar, and never more than they have. Called for damage about to land.
     */
    static void onDealt(ServerPlayer attacker, LivingEntity victim, boolean melee) {
        int tier = tier(attacker);
        if (tier < 0 || FullbringKind.of(attacker) != FullbringKind.SCAFFOLD || Unbound.free(attacker)) {
            return;
        }
        float stolen = melee ? PathStats.SCAFFOLD_STEAL_MELEE[tier] : PathStats.SCAFFOLD_STEAL_TECHNIQUE[tier];
        if (stolen <= 0f) {
            return;
        }
        if (melee) {
            long now = attacker.level().getGameTime();
            Long last = STOLE_AT.get(attacker.getUUID());
            if (last != null && now - last < PathStats.SCAFFOLD_STEAL_MELEE_TICKS) {
                return;
            }
            STOLE_AT.put(attacker.getUUID(), now);
        }
        if (victim instanceof ServerPlayer other && Progression.get(other).isAwakened()) {
            SoulData theirs = Progression.get(other);
            stolen = Math.min(stolen, theirs.reiatsu());
            Progression.set(other, theirs.withReiatsu(theirs.reiatsu() - stolen));
        }
        PathTechniques.refund(attacker, stolen);
    }

    /** Sprinting over water holds the Fullbringer up for {@link PathStats#WATER_WALK_TICKS}, renewed on solid ground. */
    private static void walkOnWater(ServerPlayer player) {
        UUID id = player.getUUID();
        if (player.onGround() && !player.isInWater()) {
            WATER_TICKS.remove(id);
            return;
        }
        BlockPos below = BlockPos.containing(player.getX(), player.getY() - 0.1, player.getZ());
        boolean overWater = player.level().getFluidState(below).is(FluidTags.WATER) && !player.isUnderWater();
        if (!overWater || !player.isSprinting()) {
            return;
        }
        int ticks = WATER_TICKS.getOrDefault(id, 0);
        if (ticks >= PathStats.WATER_WALK_TICKS) {
            return;
        }
        WATER_TICKS.put(id, ticks + 1);
        Vec3 v = player.getDeltaMovement();
        Techniques.launch(player, new Vec3(v.x, Math.max(0, v.y), v.z));
        player.resetFallDistance();
    }

    /** Removes every Fullbring modifier (a player who is no longer a Fullbringer). */
    static void clear(ServerPlayer player) {
        for (Identifier id : new Identifier[] {SAFE_FALL_ID, MINING_ID, JUMP_ID, ARMOR_ID, SPEED_ID, DAMAGE_ID, STEADY_ID}) {
            for (Holder<Attribute> attribute : new Holder[] {Attributes.SAFE_FALL_DISTANCE, Attributes.BLOCK_BREAK_SPEED, Attributes.JUMP_STRENGTH,
                    Attributes.ARMOR, Attributes.MOVEMENT_SPEED, Attributes.ATTACK_DAMAGE, Attributes.KNOCKBACK_RESISTANCE}) {
                AttributeInstance instance = player.getAttribute(attribute);
                if (instance != null && instance.hasModifier(id)) {
                    instance.removeModifier(id);
                }
            }
        }
    }

    private static void setModifier(ServerPlayer player, Holder<Attribute> attribute, Identifier id, double amount, AttributeModifier.Operation op) {
        AttributeInstance instance = player.getAttribute(attribute);
        if (instance == null) {
            return;
        }
        if (amount != 0) {
            instance.addOrUpdateTransientModifier(new AttributeModifier(id, amount, op));
        } else if (instance.hasModifier(id)) {
            instance.removeModifier(id);
        }
    }

    static void forget(Player player) {
        AIR_CHAIN.remove(player.getUUID());
        WATER_TICKS.remove(player.getUUID());
        STOLE_AT.remove(player.getUUID());
    }

    private Fullbring() {
    }
}
