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
import net.minecraft.tags.FluidTags;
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
 * The Fullbringer path (Design/Paths.md): what each ability key does for a Fullbringer, the stage 1 passives, Bringer
 * Light and Bringer Blast, the Clad and Completed forms ({@code SoulData.release} 1 and 2, so the HUD and VFX that
 * watch {@code release} keep working), Soul Pull, absorbing through the Focus, and the stage ladder. Server only.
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
    private static final Identifier ARMOR_ID = BleachMod.id("fullbring_armor");
    private static final Identifier SPEED_ID = BleachMod.id("fullbring_speed");
    private static final Identifier DAMAGE_ID = BleachMod.id("fullbring_damage");

    /** Bringer Light steps taken since the player last stood on the ground. */
    private static final Map<UUID, Integer> AIR_CHAIN = new HashMap<>();
    /** Ticks spent running on water since last touching solid ground. */
    private static final Map<UUID, Integer> WATER_TICKS = new HashMap<>();

    // ------------------------------------------------------------------ keys

    static int key(ServerPlayer player, Ability ability) {
        if (!Paths.carries(player, CombatItems.FULLBRING_FOCUS.get())) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.need_focus"));
            return 0;
        }
        int form = Unbound.pathForm(player, SoulData.PATH_FULLBRINGER);
        boolean creative = Unbound.active(player);
        int stage = stage(player);
        boolean sneak = player.isShiftKeyDown();
        switch (ability) {
            case RELEASE -> {
                PathTechnique art = release(player, sneak);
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
                if (stage < Stage.SHIKAI) {
                    player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.form_locked"));
                    return 0;
                }
                PathTechniques.use(player, stage >= Stage.BANKAI ? PathTechnique.COMPLETED_FULLBRING : PathTechnique.CLAD_FULLBRING);
                return CombatStats.COOLDOWN_RELEASE;
            }
            case SPECIAL -> {
                PathTechniques.use(player, special(player, sneak));
                return 0;
            }
            case SHUNPO -> {
                PathTechniques.use(player, PathTechnique.BRINGER_LIGHT);
                return 0;
            }
            case MASK -> {
                PathTechniques.use(player, mask(player, sneak));
                return 0;
            }
        }
        return 0;
    }

    /**
     * The stage the Fullbring keys answer to. In Creative every stage gate is open and the form, not the stage, picks
     * the wave (none: Bringer Blast, Clad: Bringer Blade, Completed: the piercing wave), so release cycles Clad,
     * Completed, off and every attack is reachable.
     */
    static int stage(Player player) {
        return Unbound.active(player) ? Stage.SOUL_REAPER + Unbound.pathForm(player, SoulData.PATH_FULLBRINGER) : Progression.get(player).stage();
    }

    /** Z: Dirty Boots before the forms are open, and on Sneak + Z always; null means the form toggle. */
    static PathTechnique release(Player player, boolean sneak) {
        return sneak || (!Unbound.active(player) && stage(player) < Stage.SHIKAI) ? PathTechnique.DIRTY_BOOTS : null;
    }

    /** V: the stage's wave; Sneak + V: Soul Pull from stage 2. */
    static PathTechnique special(Player player, boolean sneak) {
        int stage = stage(player);
        if (sneak && (Unbound.active(player) || stage >= Stage.SHIKAI)) {
            return PathTechnique.SOUL_PULL;
        }
        return stage >= Stage.BANKAI ? PathTechnique.BRINGER_BLAST_COMPLETED
                : stage >= Stage.SHIKAI ? PathTechnique.BRINGER_BLADE : PathTechnique.BRINGER_BLAST;
    }

    /** N: El Directo, La Muerte from stage 3 (Completed in Creative); Sneak + N: El Directo always. */
    static PathTechnique mask(Player player, boolean sneak) {
        return !sneak && stage(player) >= Stage.BANKAI ? PathTechnique.LA_MUERTE : PathTechnique.EL_DIRECTO;
    }

    // ------------------------------------------------------------------ technique effects (PathTechnique acts)

    static boolean canBringerLight(ServerPlayer player, ServerLevel level) {
        if (!player.onGround() && AIR_CHAIN.getOrDefault(player.getUUID(), 0)
                >= PathStats.BRINGER_LIGHT_AIR_CHAIN + Math.round(Skills.bonus(player, SkillStat.BRINGER_CHAIN))) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.fullbring.chain_spent"));
            return false;
        }
        return PathTechniques.canDash(player, player.getLookAngle(), PathStats.BRINGER_LIGHT_DISTANCE + Skills.bonus(player, SkillStat.FLASH_RANGE));
    }

    static void bringerLight(ServerPlayer player, ServerLevel level) {
        if (!player.onGround()) {
            AIR_CHAIN.merge(player.getUUID(), 1, Integer::sum);
        }
        PathTechniques.dash(player, player.getLookAngle(), PathStats.BRINGER_LIGHT_DISTANCE + Skills.bonus(player, SkillStat.FLASH_RANGE),
                VfxKind.BRINGER_LIGHT, GREEN);
    }

    static void bringerBlast(ServerPlayer player, ServerLevel level) {
        wave(player, level, ProjectileKind.BRINGER_BLAST, PathStats.BRINGER_BLAST_DAMAGE, false);
    }

    static void bringerBlade(ServerPlayer player, ServerLevel level) {
        wave(player, level, ProjectileKind.BRINGER_BLADE, PathStats.BRINGER_BLADE_DAMAGE, false);
    }

    /** Completed Fullbring's piercing blast: gathered first (the stage 1 and 2 waves leave at once). */
    static void bringerCompleted(ServerPlayer player, ServerLevel level) {
        // BRINGER_CHARGE: a green hexagon with a black edge swells on the fist.
        Delayed.charge(player, PathStats.BRINGER_COMPLETED_CHARGE_TICKS, VfxKind.BRINGER_CHARGE, PathStats.BRINGER_COMPLETED_CHARGE_SCALE, GREEN,
                () -> wave(player, level, ProjectileKind.BRINGER_BLADE, PathStats.BRINGER_COMPLETED_DAMAGE, true));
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

    // ---- the keyed arts (appended 2026-12-04)

    private static float fullbringDamage(ServerPlayer player, float base) {
        return base * Skills.bonus(player, SkillStat.FULLBRING_DAMAGE);
    }

    /** Dirty Boots: a stomp through the soul of the ground; everything round the Fullbringer is hit and thrown up. */
    static void dirtyBoots(ServerPlayer player, ServerLevel level) {
        Vec3 centre = player.position();
        for (var target : Techniques.around(player, centre.add(0, 0.5, 0), PathStats.DIRTY_BOOTS_RADIUS)) {
            if (Techniques.hurt(player, target, fullbringDamage(player, PathStats.DIRTY_BOOTS_DAMAGE))) {
                Techniques.launch(target, target.getDeltaMovement().add(0, PathStats.DIRTY_BOOTS_LIFT, 0));
            }
        }
        // DIRTY_BOOTS: the ground kicked up in a ring, in Fullbring green.
        Vfx.play(level, centre, VfxKind.DIRTY_BOOTS, Vec3.ZERO, (float) (PathStats.DIRTY_BOOTS_RADIUS / 3), GREEN);
        TerrainMarks.dirtyBoots(player, level);
        level.playSound(null, player.blockPosition(), SoundEvents.ANVIL_LAND, player.getSoundSource(), 0.7f, 0.6f);
    }

    /** El Directo: a gathered straight punch of Reishi that flies down the look and knocks foes far back. */
    static void elDirecto(ServerPlayer player, ServerLevel level) {
        // BRINGER_CHARGE (small) in Fullbring green at the fist.
        Delayed.charge(player, PathStats.EL_DIRECTO_CHARGE_TICKS, VfxKind.BRINGER_CHARGE, 0.6f, GREEN, () -> {
            Vec3 from = player.getEyePosition();
            Vec3 to = Techniques.blockEnd(player, PathStats.EL_DIRECTO_RANGE);
            Vec3 push = Arts.flat(player.getLookAngle());
            for (var target : Techniques.onLine(player, from, to, PathStats.EL_DIRECTO_WIDTH)) {
                if (Techniques.hurt(player, target, fullbringDamage(player, PathStats.EL_DIRECTO_DAMAGE))) {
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

    /** La Muerte: the fist is driven into the ground before the Fullbringer and the spot blows apart. */
    static void laMuerte(ServerPlayer player, ServerLevel level) {
        Vec3 spot = Techniques.lookSpot(player, PathStats.LA_MUERTE_RANGE);
        // BRINGER_CHARGE (large) in Fullbring green.
        Delayed.charge(player, PathStats.LA_MUERTE_CHARGE_TICKS, VfxKind.BRINGER_CHARGE, 1.4f, GREEN, () -> {
            for (var target : Techniques.around(player, spot.add(0, 1, 0), PathStats.LA_MUERTE_RADIUS)) {
                if (Techniques.hurt(player, target, fullbringDamage(player, PathStats.LA_MUERTE_DAMAGE))) {
                    Vec3 out = target.position().subtract(spot).multiply(1, 0, 1);
                    Vec3 dir = out.lengthSqr() < 1.0E-4 ? Vec3.ZERO : out.normalize();
                    Techniques.push(target, dir.scale(1.0).add(0, 0.6, 0));
                }
            }
            WorldDamage.blast(level, player, spot, PathStats.LA_MUERTE_CRATER);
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
        setModifier(player, Attributes.ARMOR, ARMOR_ID,
                form == COMPLETED ? PathStats.COMPLETED_ARMOR : form == CLAD ? PathStats.CLAD_ARMOR : 0, AttributeModifier.Operation.ADD_VALUE);
        setModifier(player, Attributes.MOVEMENT_SPEED, SPEED_ID,
                form == COMPLETED ? PathStats.COMPLETED_SPEED : form == CLAD ? PathStats.CLAD_SPEED : 0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        setModifier(player, Attributes.ATTACK_DAMAGE, DAMAGE_ID, form == COMPLETED ? PathStats.COMPLETED_DAMAGE : 0, AttributeModifier.Operation.ADD_VALUE);

        if (player.onGround()) {
            AIR_CHAIN.remove(player.getUUID());
        }
        walkOnWater(player);

        if (player.tickCount % SECOND != 0 || !own) {
            return; // borrowed in Creative: free, and the ladder is not this player's
        }
        float drain = form == COMPLETED ? Paths.extraDrain(player, data, PathStats.COMPLETED_DRAIN, false)
                : form == CLAD ? Paths.extraDrain(player, data, PathStats.CLAD_DRAIN, true) : 0f;
        data = Paths.drain(player, data, drain);
        if (data.reiatsu() <= 0f && !player.isCreative() && data.release() != 0) {
            Progression.set(player, data.withRelease(0));
            player.sendOverlayMessage(Component.translatable("message.bleachmod.exhausted"));
        }
        PathData counters = CombatAttachments.get(player);
        Paths.advance(player, next -> switch (next) {
            case Stage.SHIKAI -> counters.fragments() >= PathStats.FULLBRINGER_STAGE2_FRAGMENTS;
            case Stage.BANKAI -> counters.core();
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

    /** Clad and Completed Fullbring take less damage (Balance.md finding 13). Returns the damage to take. */
    static float onHurt(Player victim, float amount) {
        int form = Unbound.pathForm(victim, SoulData.PATH_FULLBRINGER);
        return form == COMPLETED ? amount * PathStats.COMPLETED_DAMAGE_TAKEN : form == CLAD ? amount * PathStats.CLAD_DAMAGE_TAKEN : amount;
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
        for (Identifier id : new Identifier[] {SAFE_FALL_ID, MINING_ID, ARMOR_ID, SPEED_ID, DAMAGE_ID}) {
            for (Holder<Attribute> attribute : new Holder[] {Attributes.SAFE_FALL_DISTANCE, Attributes.BLOCK_BREAK_SPEED, Attributes.ARMOR,
                    Attributes.MOVEMENT_SPEED, Attributes.ATTACK_DAMAGE}) {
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
    }

    private Fullbring() {
    }
}
