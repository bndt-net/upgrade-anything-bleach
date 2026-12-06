package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.core.ModKeys;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/**
 * The people of the sites that had nobody (Design/Structures.md "People in the sites"; numbers in {@link NpcKind}).
 * Each stance follows the anime:
 * <ul>
 * <li><b>Shinji Hirako</b> ({@link NpcKind.Role#VISORED}), the Visored warehouse: a sparring partner, as the Visored
 * trained Ichigo there. He never starts a fight; strike him and he spars. Neither side dies: at 0 health he yields
 * (kneels, rests {@link NpcKind#SPAR_REST_TICKS}, heals), and a player he would kill is left at
 * {@link NpcKind#LOSER_HEALTH} with Weakness. At half health he puts his Hollow mask on (model
 * {@code visored_shinji_released}, +{@link NpcKind#MASK_BONUS} damage and speed, a red Cero).</li>
 * <li><b>Kugo Ginjo</b> ({@link NpcKind.Role#FULLBRINGER}), the Xcution hideout: neutral, but he fights back to the
 * death (he is the one who stole Ichigo's Fullbring). Cross of Scaffold blade and its blade wave.</li>
 * <li><b>A wandering Quincy</b> ({@link NpcKind.Role#QUINCY}), the Quincy ruins: neutral to the living, fights back,
 * and destroys Hollows (and Hollow-path players) that come near his ruins, as Quincy do. Heilig Pfeil volleys.</li>
 * <li><b>The pit master</b> ({@link NpcKind.Role#PIT_MASTER}), the Proving Pit: an Arrancar (a Hollow: only the aware
 * see him) who hosts the pit. He never starts a fight and tells a player which tier the gong will take and its Kan;
 * struck, he fights back to the death with Cero and Bala.</li>
 * <li><b>Kukaku Shiba</b> ({@link NpcKind.Role#TOWNSFOLK}), the Shiba house: friendly and unhurtable; she explains the
 * Kakaku Cannon. Hit her and she punches back (a shove and a little damage) and never fights on.</li>
 * <li><b>The town doctor</b> ({@link NpcKind.Role#TOWNSFOLK}), the abandoned clinic: friendly and weak; he still tends
 * the old clinic for those who can see the souls in it. Speak to him hurt and he treats you (Regeneration, once per
 * {@link NpcKind#DOCTOR_COOLDOWN}); hurt him and he runs.</li>
 * </ul>
 * Talk: used with an empty hand, each says one of its {@link NpcKind#FOLK_LINES} lines in chat
 * ({@code message.bleachmod.folk.<id>.<n>}). They drop nothing (owner's rule for NPCs).
 */
public class FolkEntity extends NpcEntity {
    private int talkCooldown;
    private int lastLine;
    /** Ticks with no target (a fighter heals and calms down after {@link NpcKind#FOLK_CALM_TICKS}). */
    private int calm;
    /** Shinji after yielding: ticks left kneeling; he cannot be hurt and does not fight meanwhile. */
    private int restTicks;
    private int punchCooldown;
    /** The doctor: game time each player may be treated again. Not saved: a restart forgives the wait. */
    private final Map<UUID, Long> treatedUntil = new HashMap<>();

    /** Has a target since its last calm spell: Ginjo's Fullbring and the pit master's roar open each fight once. */
    private boolean engaged;

    public FolkEntity(EntityType<? extends NpcEntity> type, Level level) {
        super(type, level);
        if (kind() == NpcKind.KUKAKU_SHIBA) setLeftHanded(true); // her right arm is a stump: she punches with the left
    }

    boolean resting() {
        return this.restTicks > 0;
    }

    // ------------------------------------------------------------------ AI

    @Override
    protected void registerGoals() {
        NpcKind k = kind();
        this.goalSelector.addGoal(0, new FloatGoal(this));
        if (k == NpcKind.CLINIC_DOCTOR) this.goalSelector.addGoal(1, new PanicGoal(this, NpcKind.DOCTOR_PANIC_SPEED));
        if (!k.peaceful()) this.goalSelector.addGoal(2, new NpcCombatGoal(this));
        if (k != NpcKind.KUKAKU_SHIBA) this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 8.0f));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        if (k.peaceful()) return;
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        if (k == NpcKind.QUINCY_WANDERER) {
            this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, LivingEntity.class, true,
                    (target, level) -> isWithinHome(target.blockPosition()) && (target.is(ModKeys.HOLLOWS) || hollowPlayer(target))));
        }
    }

    @Override
    public void setTarget(LivingEntity target) {
        if (kind().peaceful() || resting()) target = null;
        super.setTarget(target);
    }

    @Override
    protected int homeRadius() {
        return switch (kind()) {
            case VISORED_SHINJI -> NpcKind.SHINJI_HOME;
            case XCUTION_GINJO -> NpcKind.GINJO_HOME;
            case QUINCY_WANDERER -> NpcKind.QUINCY_HOME;
            case PIT_MASTER -> NpcKind.PIT_MASTER_HOME;
            case KUKAKU_SHIBA -> NpcKind.KUKAKU_HOME;
            default -> NpcKind.DOCTOR_HOME;
        };
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.talkCooldown > 0) this.talkCooldown--;
        if (this.punchCooldown > 0) this.punchCooldown--;
        if (this.restTicks > 0 && --this.restTicks == 0) {
            calmDown(level);
            playAnim(Anim.NONE, 0);
        }
        if (kind().peaceful() || this.showcaseMode) return;
        if (getTarget() != null) {
            this.calm = 0;
            if (!this.engaged) {
                this.engaged = true;
                openFight();
            }
        } else if (++this.calm == NpcKind.FOLK_CALM_TICKS && (getHealth() < getMaxHealth() || phase() > 1)) {
            calmDown(level);
        }
    }

    /** The first moment of a fight: Ginjo draws his Fullbring (misc.release), the pit master roars (misc.roar). */
    private void openFight() {
        if (anim() != Anim.NONE) return;
        if (kind() == NpcKind.XCUTION_GINJO) playAnim(Anim.A_RELEASE, NpcKind.RELEASE_TICKS / 2);
        else if (kind() == NpcKind.PIT_MASTER) {
            playAnim(Anim.A_ROAR, NpcKind.ROAR_TICKS);
            CreatureSounds.play(this, CreatureSounds.Cue.ADJUCHAS_ROAR);
        }
    }

    /** Back to full health and unmasked, the fight forgotten. */
    void calmDown(ServerLevel level) {
        this.engaged = false;
        cancelMove();
        this.hazards.clear();
        setHealth(getMaxHealth());
        if (phase() > 1) {
            setPhase(1);
            NpcMoves.onPhase(this, level, 1);
        }
    }

    /** Shinji's mask: the Hollow mask burst instead of a Zanpakuto release or a Resurreccion roar. */
    @Override
    void enterPhase(ServerLevel level, int phase) {
        if (kind() != NpcKind.VISORED_SHINJI) {
            super.enterPhase(level, phase);
            return;
        }
        setPhase(phase);
        cancelMove();
        getNavigation().stop();
        playAnim(Anim.A_RELEASE, NpcKind.RELEASE_TICKS);
        Vfx.play(level, position().add(0, getBbHeight() * 0.85, 0), VfxKind.MASK_ON, Vec3.ZERO, 1f, NpcKind.MASK_CERO_COLOR);
        CreatureSounds.play(this, CreatureSounds.release(kind(), phase));
        NpcMoves.onPhase(this, level, phase);
    }

    @Override
    protected boolean phasesActive() {
        return !resting();
    }

    @Override
    public String modelKey() {
        return kind() == NpcKind.VISORED_SHINJI && phase() >= 2 ? kind().id + "_released" : kind().id;
    }

    // ------------------------------------------------------------------ damage

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) || this.showcaseMode) return super.hurtServer(level, source, amount);
        if (kind() == NpcKind.KUKAKU_SHIBA) {
            if (source.getEntity() instanceof ServerPlayer p && !p.isCreative() && !p.isSpectator()) punchBack(level, p);
            return false;
        }
        if (resting()) return false;
        return super.hurtServer(level, source, amount);
    }

    /** Kukaku: a fist for whoever hit her, a shove away, and a word about it. */
    private void punchBack(ServerLevel level, ServerPlayer player) {
        if (this.punchCooldown > 0) return;
        this.punchCooldown = NpcKind.KUKAKU_PUNCH_COOLDOWN;
        lookAt(player, 30f, 30f);
        swingForAttack(InteractionHand.MAIN_HAND);
        playAnim(Anim.A_STRIKE, NpcKind.QUICK_LENGTH);
        player.hurtServer(level, damageSources().mobAttack(this), NpcKind.KUKAKU_PUNCH_DAMAGE);
        Vec3 away = new Vec3(player.getX() - getX(), 0, player.getZ() - getZ());
        if (away.lengthSqr() < 1.0e-4) away = getLookAngle().multiply(1, 0, 1);
        if (away.lengthSqr() > 1.0e-4) {
            HollowMoves.fling(player, away.normalize().scale(NpcKind.KUKAKU_PUNCH_PUSH).add(0, NpcKind.KUKAKU_PUNCH_LIFT, 0));
        }
        CreatureSounds.play(this, player.getX(), player.getY(), player.getZ(), CreatureSounds.Cue.PUNCH);
        say(player, Component.translatable("message.bleachmod.folk.kukaku_shiba.struck"));
    }

    @Override
    void callForHelp(ServerLevel level, LivingEntity attacker) {
        // nobody comes running for these: a spar is a spar, and the rest keep their quarrels to themselves
    }

    /**
     * The spar ends without a death (Shinji): he yields at 0 health; a player he would kill is spared. Registered in
     * {@link EntityInit}. {@code /kill} and the void still kill.
     */
    static void onLivingDeath(LivingDeathEvent event) {
        DamageSource source = event.getSource();
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return;
        if (event.getEntity() instanceof FolkEntity f && f.kind().spars() && !f.showcaseMode && f.level() instanceof ServerLevel sl) {
            event.setCanceled(true);
            f.yieldSpar(sl, source.getEntity() instanceof ServerPlayer p ? p : null);
        } else if (event.getEntity() instanceof ServerPlayer player && sparrer(source) instanceof FolkEntity f
                && f.level() instanceof ServerLevel sl) {
            event.setCanceled(true);
            player.setHealth(NpcKind.LOSER_HEALTH);
            player.clearFire();
            player.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, NpcKind.LOSER_WEAKNESS_TICKS, 0));
            f.say(player, Component.translatable("message.bleachmod.folk.visored_shinji.won"));
            f.setTarget(null);
            f.calmDown(sl);
        }
    }

    /** The sparring folk behind this damage (the blow's or the Cero's owner), or null. */
    private static FolkEntity sparrer(DamageSource source) {
        Entity e = source.getEntity();
        return e instanceof FolkEntity f && f.kind().spars() ? f : null;
    }

    private void yieldSpar(ServerLevel level, ServerPlayer winner) {
        setHealth(1f);
        cancelMove();
        this.hazards.clear();
        this.restTicks = NpcKind.SPAR_REST_TICKS;
        setTarget(null);
        setLastHurtByMob(null);
        getNavigation().stop();
        if (phase() > 1) {
            setPhase(1);
            NpcMoves.onPhase(this, level, 1);
        }
        playAnim(Anim.A_YIELD, NpcKind.SPAR_REST_TICKS);
        if (winner != null) say(winner, Component.translatable("message.bleachmod.folk.visored_shinji.yield").withStyle(ChatFormatting.GOLD));
    }

    // ------------------------------------------------------------------ talk

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (this.showcaseMode || hand != InteractionHand.MAIN_HAND || !player.getItemInHand(hand).isEmpty()) {
            return super.mobInteract(player, hand);
        }
        if (getTarget() != null) return InteractionResult.PASS; // busy fighting
        if (player instanceof ServerPlayer sp && this.talkCooldown <= 0) {
            this.talkCooldown = NpcKind.FOLK_TALK_COOLDOWN;
            getNavigation().stop();
            lookAt(player, 30f, 30f);
            setYHeadRot(getYRot());
            if (kind() == NpcKind.CLINIC_DOCTOR && treat(sp)) return InteractionResult.SUCCESS;
            if (resting()) {
                say(sp, Component.translatable("message.bleachmod.folk.visored_shinji.resting"));
                return InteractionResult.SUCCESS;
            }
            say(sp, Component.translatable("message.bleachmod.folk." + kind().id + "." + nextLine()));
            if (kind() == NpcKind.PIT_MASTER) {
                int tier = ProvingPit.nextTier(sp);
                sp.sendOverlayMessage(Component.translatable("message.bleachmod.folk.pit_master.tier", tier, ProvingPit.cost(tier)));
            }
        }
        return InteractionResult.SUCCESS;
    }

    /** The doctor treats a hurt player (once per cooldown); true if he said something about it. */
    private boolean treat(ServerPlayer player) {
        if (player.getHealth() >= player.getMaxHealth()) return false;
        long now = level().getGameTime();
        Long until = this.treatedUntil.get(player.getUUID());
        if (until != null && now < until) {
            say(player, Component.translatable("message.bleachmod.folk.clinic_doctor.later"));
            return true;
        }
        this.treatedUntil.put(player.getUUID(), now + NpcKind.DOCTOR_COOLDOWN);
        player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, NpcKind.DOCTOR_REGEN_TICKS, NpcKind.DOCTOR_REGEN_LEVEL), this);
        say(player, Component.translatable("message.bleachmod.folk.clinic_doctor.treat"));
        return true;
    }

    private void say(ServerPlayer player, Component line) {
        player.sendSystemMessage(Component.translatable("message.bleachmod.folk.say", getDisplayName(), line));
    }

    /** A random line number (1-based), never the one said last. */
    private int nextLine() {
        int n = NpcKind.FOLK_LINES;
        int line = 1 + getRandom().nextInt(n);
        if (line == this.lastLine && n > 1) line = line % n + 1;
        this.lastLine = line;
        return line;
    }

    /** For the game tests: the classes of this NPC's target goals (who it picks a fight with). */
    List<Class<?>> targetGoalTypes() {
        List<Class<?>> list = new ArrayList<>();
        this.targetSelector.getAvailableGoals().forEach(g -> list.add(g.getGoal().getClass()));
        return list;
    }

    // ------------------------------------------------------------------ showcase, saving

    @Override
    public List<String> showcaseAnimations() {
        NpcKind k = kind();
        List<String> list = new ArrayList<>(List.of(Anim.IDLE, Anim.WALK));
        if (k == NpcKind.KUKAKU_SHIBA) list.add(Anim.STRIKE);
        if (!k.peaceful()) list.addAll(List.of(Anim.STRIKE, Anim.CAST, Anim.SPECIAL));
        list.add(Anim.HURT);
        if (k.spars()) list.addAll(List.of(Anim.RELEASE, Anim.YIELD));
        if (k == NpcKind.XCUTION_GINJO) list.add(Anim.RELEASE);
        if (k == NpcKind.PIT_MASTER) list.add(Anim.ROAR);
        if (k != NpcKind.KUKAKU_SHIBA) list.add(Anim.DIE);
        if (k.spars()) list.addAll(List.of("phase.sealed", "phase.released"));
        return list;
    }

    /** A spar is not saved: loaded from disk, Shinji is unmasked (a /test exhibit keeps the phase it was shown in). */
    @Override
    protected void readAdditionalSaveData(net.minecraft.world.level.storage.ValueInput input) {
        super.readAdditionalSaveData(input);
        if (this.showcaseMode || phase() == 1) return;
        setPhase(1);
        if (level() instanceof ServerLevel sl) NpcMoves.onPhase(this, sl, 1);
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource damageSource) {
        return kind() != NpcKind.KUKAKU_SHIBA && super.causeFallDamage(fallDistance, damageModifier, damageSource);
    }
}
