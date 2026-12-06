package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.BossEvent;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Every humanoid NPC of Seireitei and Las Noches: unseated Soul Reapers, Jidanbo, the Arrancar grunts; captains
 * ({@link CaptainEntity}) and Espada ({@link EspadaEntity}) build on it. Numbers come from {@link NpcKind}; the
 * moves are in {@link NpcMoves}; the fight loop is {@link NpcCombatGoal}.
 *
 * <p>Synced state: an action byte ({@link Anim}), the phase (1 sealed .. 3) and the showcase name. The client picks
 * animations from them; Espada swap to the {@code <id>_released} model in phase 2+.
 */
public class NpcEntity extends PathfinderMob implements BleachAnimatable {
    private static final EntityDataAccessor<Byte> ANIM = SynchedEntityData.defineId(NpcEntity.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Byte> PHASE = SynchedEntityData.defineId(NpcEntity.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(NpcEntity.class, EntityDataSerializers.STRING);

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private NpcKind kind;
    /** Boss bar for captains (duelist only) and Espada (everyone who sees them); null for the rest. */
    protected final ServerBossEvent bar;

    // server-side combat state, driven by NpcCombatGoal and NpcMoves
    int animTicks;
    int meleeCooldown;
    int shotCooldown = 40;
    /** Cooldown of each signature (slot 0 = attack.special, 1 = attack.special2); a regular fighter uses slot 0 only. */
    final int[] sigCooldown = {NpcKind.SPECIAL_COOLDOWN, NpcKind.SPECIAL_COOLDOWN + NpcKind.SIGNATURE_GAP};
    /** The signature slot used last (-1 none), and a slot that must come next whatever its cooldown (-1 none). */
    int lastSignature = -1, forcedSignature = -1;
    /** The move in progress (wind-up, hit, recovery), or null. */
    Move move;
    final List<Hazard> hazards = new ArrayList<>();
    /** Soi Fon's Homonka marks: entity id to game time it expires. */
    final Map<Integer, Long> marks = new HashMap<>();
    protected boolean showcaseMode;
    /** Players tracking this NPC; an Espada's bar shows only to those who sense it (spirit sense). */
    private final java.util.Set<ServerPlayer> seen = new java.util.HashSet<>();

    public NpcEntity(EntityType<? extends NpcEntity> type, Level level) {
        super(type, level);
        NpcKind k = kind();
        this.xpReward = 0; // NPCs drop nothing, orbs included; rewards go straight to the player
        addTag(SpiritSense.SCALING_EXEMPT_TAG);
        this.bar = k.bar == null ? null
                : new ServerBossEvent(UUID.randomUUID(), getDisplayName(), k.bar, BossEvent.BossBarOverlay.NOTCHED_10);
    }

    public NpcKind kind() {
        if (this.kind == null) {
            this.kind = NpcKind.byId(BuiltInRegistries.ENTITY_TYPE.getKey(getType()).getPath());
            if (this.kind == null) this.kind = NpcKind.SOUL_REAPER;
        }
        return this.kind;
    }

    public static AttributeSupplier.Builder attributes(NpcKind k) {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, k.health)
                .add(Attributes.ATTACK_DAMAGE, k.attack)
                .add(Attributes.ARMOR, k.armour)
                .add(Attributes.MOVEMENT_SPEED, k.speed)
                .add(Attributes.KNOCKBACK_RESISTANCE, k.role == NpcKind.Role.ROYAL_GUARD ? 1.0
                        : k.isBoss() || k.role == NpcKind.Role.GATEKEEPER ? 0.8 : 0.2)
                .add(Attributes.STEP_HEIGHT, Math.clamp(k.height * 0.3, 0.6, 1.5))
                .add(Attributes.FOLLOW_RANGE, k.isBoss() ? 48.0 : 32.0);
    }

    // ------------------------------------------------------------------ synced state

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ANIM, Anim.NONE);
        builder.define(PHASE, (byte) 1);
        builder.define(SHOWCASE, "");
    }

    public byte anim() {
        return this.entityData.get(ANIM);
    }

    public void playAnim(byte anim, int ticks) {
        this.entityData.set(ANIM, anim);
        this.animTicks = ticks;
    }

    public int phase() {
        return this.entityData.get(PHASE);
    }

    void setPhase(int phase) {
        this.entityData.set(PHASE, (byte) Math.clamp(phase, 1, kind().phases()));
    }

    /** True while a pose (release, roar, challenge, yield) holds the NPC still. */
    boolean posing() {
        byte a = anim();
        return a == Anim.A_RELEASE || a == Anim.A_ROAR || a == Anim.A_CHALLENGE || a == Anim.A_YIELD;
    }

    // ------------------------------------------------------------------ animation

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<NpcEntity>("main", 4, this::animate));
    }

    private PlayState animate(AnimationTest<NpcEntity> test) {
        String key = modelKey();
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, key, show, true);
        if (isDeadOrDying()) return Anim.play(test, key, Anim.DIE, false);
        byte a = anim();
        if (a != Anim.NONE) return Anim.play(test, key, Anim.nameOf(a), false);
        if (kind().flies(phase()) && !onGround()) return Anim.play(test, key, Anim.FLY, true);
        return Anim.play(test, key, test.isMoving() ? Anim.WALK : Anim.IDLE, true);
    }

    @Override
    public String modelKey() {
        NpcKind k = kind();
        if (k.role != NpcKind.Role.ESPADA || phase() < 2) return k.id;
        return phase() >= 3 ? k.id + "_segunda" : k.id + "_released";
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    public void showcase(String animation) {
        this.showcaseMode = true;
        cancelMove();
        setNoAi(true);
        setTarget(null);
        getNavigation().stop();
        this.hazards.clear();
        this.animTicks = 0;
        this.entityData.set(ANIM, Anim.NONE);
        String name = animation == null ? "" : animation;
        if (name.startsWith("phase.")) {
            setPhase(switch (name) {
                case "phase.released" -> 2;
                case "phase.segunda" -> 3;
                default -> 1;
            });
            name = "";
        }
        this.entityData.set(SHOWCASE, name);
        if (isAddedToLevel()) SpiritSense.refreshSight(level()); // an exhibit is shown to everyone, aware or not
    }

    @Override
    public List<String> showcaseAnimations() {
        NpcKind k = kind();
        List<String> list = new ArrayList<>(List.of(Anim.IDLE, Anim.WALK));
        if (k == NpcKind.CAPTAIN_HITSUGAYA || k == NpcKind.ESPADA_ULQUIORRA || k == NpcKind.PRIVARON_CIRUCCI) list.add(Anim.FLY);
        list.addAll(List.of(Anim.STRIKE, Anim.CAST, Anim.SPECIAL));
        if (k.isBoss()) list.add(Anim.SPECIAL2);
        if (k == NpcKind.JIDANBO) list.add(Anim.SLAM);
        list.add(Anim.HURT);
        if (k.role == NpcKind.Role.CAPTAIN) list.addAll(List.of(Anim.CHALLENGE, Anim.YIELD, Anim.RELEASE));
        if (k.role == NpcKind.Role.ESPADA) list.addAll(List.of(Anim.RELEASE, Anim.ROAR));
        list.add(Anim.DIE);
        if (k.role == NpcKind.Role.ESPADA) {
            list.add("phase.sealed");
            list.add("phase.released");
            if (k.phases() >= 3) list.add("phase.segunda");
        }
        return list;
    }

    // ------------------------------------------------------------------ AI

    @Override
    protected void registerGoals() {
        NpcKind k = kind();
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new NpcCombatGoal(this));
        if (k.role == NpcKind.Role.SOUL_REAPER || k.role == NpcKind.Role.ARRANCAR) {
            this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.7));
        }
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0f));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));

        switch (k.role) {
            case SOUL_REAPER -> {
                this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
                this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, LivingEntity.class, true,
                        (target, level) -> target.is(ModKeys.HOLLOWS) || hollowPlayer(target)));
            }
            case GATEKEEPER -> {
                this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
                this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, false,
                        (target, level) -> trespasser(target)));
            }
            case ARRANCAR, ESPADA -> {
                this.targetSelector.addGoal(1, new HurtByTargetGoal(this, NpcEntity.class));
                this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true,
                        (target, level) -> isWithinHome(target.blockPosition()) && target instanceof Player p
                                && SpiritSense.senses(this, p) && SpiritSense.withinNotice(this, p)));
                if (k.role == NpcKind.Role.ARRANCAR) {
                    this.targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, NpcEntity.class, true,
                            (target, level) -> target instanceof NpcEntity n && n.kind().role == NpcKind.Role.SOUL_REAPER));
                }
            }
            default -> {
                // Captains pick their target only through a duel.
            }
        }
    }

    @Override
    public void setTarget(LivingEntity target) {
        if (kind().role == NpcKind.Role.GATEKEEPER && target instanceof ServerPlayer p && target != getTarget()) {
            p.sendOverlayMessage(Component.translatable("message.bleachmod.jidanbo.halt"));
        }
        super.setTarget(target);
    }

    /** Soul Society's enemy: a player on the Hollow path, any stage (Design/Paths.md "Path rules"). */
    static boolean hollowPlayer(LivingEntity target) {
        return target instanceof Player p && !p.isCreative() && !p.isSpectator() && SpiritPressure.hollowPlayer(p);
    }

    /** Jidanbo's gate rule: a player below the pass rank, or any Hollow player, standing at his gate. */
    boolean trespasser(LivingEntity target) {
        if (!(target instanceof Player p) || p.isCreative() || p.isSpectator()) return false;
        if (!SpiritPressure.hollowPlayer(p) && Progression.rank(p) >= NpcKind.JIDANBO_PASS_RANK) return false;
        BlockPos post = hasHome() ? getHomePosition() : blockPosition();
        return post.closerToCenterThan(p.position(), NpcKind.JIDANBO_GATE_RADIUS);
    }

    /** True if this NPC may hurt {@code e} with an area move. */
    boolean canHarm(LivingEntity e) {
        if (e == this || !e.isAlive()) return false;
        if (e instanceof Player p && (p.isCreative() || p.isSpectator())) return false;
        if (e instanceof Player p && SpiritSense.isHollow(this) && !SpiritSense.senses(this, p)) return false; // spirit sense
        if (kind().hostile()) return !e.is(ModKeys.HOLLOWS);
        return e == getTarget() || e.is(ModKeys.HOLLOWS);
    }

    // Spirit sense (Arrancar and Espada are Hollows): unseen, unheard and untouchable for a player who cannot sense them.
    @Override
    public boolean broadcastToPlayer(ServerPlayer player) {
        return SpiritSense.shownTo(player, this, this.showcaseMode);
    }

    @Override
    public void playSound(SoundEvent sound, float volume, float pitch) {
        if (!SpiritSense.sound(this, sound, volume, pitch)) super.playSound(sound, volume, pitch);
    }

    @Override
    public void push(Entity other) {
        if (!SpiritSense.passesThrough(this, other)) super.push(other);
    }

    @Override
    protected void doPush(Entity other) {
        if (!SpiritSense.passesThrough(this, other)) super.doPush(other);
    }

    @Override
    public boolean canAttack(LivingEntity target) {
        if (kind().hostile() && target.is(ModKeys.HOLLOWS)) return false;
        if (!kind().hostile() && target instanceof NpcEntity n && !n.kind().hostile()) return false;
        return super.canAttack(target);
    }

    @Override
    protected AABB getAttackBoundingBox(double horizontalExpansion) {
        return super.getAttackBoundingBox(horizontalExpansion + kind().reach);
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (!hasHome()) setHomeTo(blockPosition(), homeRadius());
        if (this.meleeCooldown > 0) this.meleeCooldown--;
        if (this.shotCooldown > 0) this.shotCooldown--;
        for (int i = 0; i < this.sigCooldown.length; i++) {
            if (this.sigCooldown[i] > 0) this.sigCooldown[i]--;
        }
        if (this.animTicks > 0 && --this.animTicks == 0 && this.move == null) this.entityData.set(ANIM, Anim.NONE);
        checkPhase(level);
        // Spirit sense (Arrancar and Espada are Hollows): a player who is no longer noticeable slips out of sight.
        if (getTarget() instanceof Player p && SpiritSense.isHollow(this) && !SpiritSense.senses(this, p)) setTarget(null);
        NpcMoves.tickPassive(this, level);
        if (getTarget() == null && hasHome() && !isWithinHome() && getNavigation().isDone() && this.tickCount % 20 == 0) {
            Vec3 home = Vec3.atBottomCenterOf(getHomePosition());
            getNavigation().moveTo(home.x, home.y, home.z, 1.0);
        }
        if (this.bar != null) this.bar.setProgress(Math.clamp(getHealth() / getMaxHealth(), 0f, 1f));
        if (this.bar != null && this.tickCount % 20 == 0) {
            if (barForAll() && !this.showcaseMode) SpiritSense.syncBar(this.bar, this, this.seen);
            else com.bleachmod.entity.bossbar.BossBarRules.refreshName(this.bar, this); // captains: duelist only
        }
    }

    /** How far from its post this NPC roams: the Espada hall, Jidanbo's leash, the duel ring. */
    protected int homeRadius() {
        return switch (kind().role) {
            case ESPADA -> NpcKind.HALL_RADIUS;
            case GATEKEEPER -> (int) NpcKind.JIDANBO_LEASH;
            case CAPTAIN -> (int) (NpcKind.RING_RADIUS + NpcKind.FORFEIT_MARGIN);
            case ROYAL_GUARD -> NpcKind.GUARD_POST_RADIUS;
            default -> 48;
        };
    }

    /** Releases (phase 2, 3) when health falls under the table's share. */
    protected void checkPhase(ServerLevel level) {
        NpcKind k = kind();
        if (!isAlive() || !phasesActive()) return;
        float share = getHealth() / getMaxHealth();
        if (phase() < 2 && k.phase2At > 0 && share <= k.phase2At) enterPhase(level, 2);
        else if (phase() < 3 && k.phase3At > 0 && share <= k.phase3At) enterPhase(level, 3);
    }

    /** Captains only change phase during a duel; everyone else whenever. */
    protected boolean phasesActive() {
        return true;
    }

    void enterPhase(ServerLevel level, int phase) {
        setPhase(phase);
        cancelMove();
        getNavigation().stop();
        playAnim(Anim.A_RELEASE, NpcKind.RELEASE_TICKS);
        Vec3 mid = position().add(0, getBbHeight() * 0.5, 0);
        if (kind().role == NpcKind.Role.ESPADA) {
            Vfx.play(level, mid, VfxKind.BOSS_ROAR, Vec3.ZERO, Math.max(1f, getBbHeight() / 2f), NpcMoves.color(kind()),
                    p -> SpiritSense.shownTo(p, this, this.showcaseMode));
            CreatureSounds.play(this, CreatureSounds.release(kind(), phase));
        } else {
            // The captain's own Bankai sequence (Design/Factions.md); Kenpachi's blade is nameless, so the plain one.
            String spirit = switch (kind()) {
                case CAPTAIN_BYAKUYA -> "senbonzakura";
                case CAPTAIN_HITSUGAYA -> "hyorinmaru";
                case CAPTAIN_YAMAMOTO -> "ryujin_jakka";
                case CAPTAIN_SOI_FON -> "suzumebachi";
                default -> null;
            };
            Vfx.play(level, mid, VfxKind.forRelease(spirit, true), Vec3.ZERO, 1.5f, NpcMoves.color(kind()),
                    p -> SpiritSense.shownTo(p, this, this.showcaseMode));
            CreatureSounds.play(this, CreatureSounds.release(kind(), phase));
        }
        if (getCustomName() == null && this.bar != null) this.bar.setName(getDisplayName());
        NpcMoves.onPhase(this, level, phase);
    }

    // ------------------------------------------------------------------ moves (Design/MobAttacks.md section 1)

    /** One step of a move: its hit, or what it does every tick (Motion moves, bursts). */
    @FunctionalInterface
    interface Step {
        void run(NpcEntity npc, ServerLevel level, Move move);
    }

    /**
     * A move in progress. It starts with its animation and tell; {@link #hit} runs at tick {@link #hitAt} (the timing
     * class), {@link #tick} every tick, and the move holds the NPC until {@link #length} or {@link #done}. The aim is
     * taken when the move starts, so a target that moves out in time is missed.
     */
    static final class Move {
        final byte anim;
        final int hitAt;
        final int length;
        /** Regular blows: the NPC keeps chasing during the wind-up. Signatures hold it still. */
        final boolean mobile;
        final LivingEntity target;
        /** The target's feet, and the unit direction from the NPC's eyes to the target's middle, when the move started. */
        final Vec3 aimPoint, aimDir;
        Step hit, tick;
        int age;
        /** Free counters for multi-hit moves (blows landed, shots fired). */
        int count;
        boolean done, landed;
        /** A Motion move: its {@link #tick} drives the body, so the fight loop must not hold it still. */
        boolean motion;
        /** Spots a move marked when it started (Ennetsu Jigoku's circles), and who it already struck. */
        final List<Vec3> points = new ArrayList<>();
        final java.util.Set<Integer> struck = new java.util.HashSet<>();

        Move(NpcEntity npc, LivingEntity target, byte anim, int hitAt, int length, boolean mobile) {
            this.anim = anim;
            this.hitAt = hitAt;
            this.length = length;
            this.mobile = mobile;
            this.target = target;
            this.aimPoint = target.position();
            this.aimDir = NpcMoves.aim(npc, target);
        }
    }

    /** Starts a move: its animation plays for the move's length (or {@code animTicks} if positive). */
    void startMove(Move m, int animTicks) {
        this.move = m;
        playAnim(m.anim, animTicks > 0 ? animTicks : m.length);
        if (!m.mobile) getNavigation().stop();
    }

    /** Drops the move in progress (death, lost target, phase change, yield, reset, showcase) without its hit. */
    void cancelMove() {
        Move m = this.move;
        if (m == null) return;
        this.move = null;
        if (anim() == m.anim) {
            this.entityData.set(ANIM, Anim.NONE);
            this.animTicks = 0;
        }
    }

    /** Runs one tick of the move in progress; true while it holds the NPC. Called by {@link NpcCombatGoal}. */
    boolean tickMove(ServerLevel level) {
        Move m = this.move;
        if (m == null) return false;
        if (!isAlive() || this.showcaseMode || m.target != getTarget() || !m.target.isAlive()) {
            cancelMove();
            return false;
        }
        m.age++;
        if (m.tick != null) m.tick.run(this, level, m);
        if (this.move == m && m.age == m.hitAt && m.hit != null && !m.done) m.hit.run(this, level, m);
        if (this.move == m && (m.done || m.age >= m.length)) {
            this.move = null;
            if (this.animTicks <= 0 && anim() == m.anim) this.entityData.set(ANIM, Anim.NONE);
        }
        return true;
    }

    // ------------------------------------------------------------------ damage

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (this.showcaseMode && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && isAlive()) {
            if (anim() == Anim.NONE && this.move == null) playAnim(Anim.A_HURT, 6);
            if (!kind().hostile() && source.getEntity() instanceof LivingEntity attacker) callForHelp(level, attacker);
        }
        return hurt;
    }

    /** Soul Reapers defend each other and their captains (never against a duelist). */
    void callForHelp(ServerLevel level, LivingEntity attacker) {
        if (attacker instanceof ServerPlayer p && Duels.inDuel(p)) return;
        if (attacker instanceof NpcEntity n && !n.kind().hostile()) return;
        for (NpcEntity ally : level.getEntitiesOfClass(NpcEntity.class, getBoundingBox().inflate(16),
                n -> n.kind().role == NpcKind.Role.SOUL_REAPER && n.getTarget() == null && n != this)) {
            ally.setTarget(attacker);
        }
    }

    @Override
    public boolean doHurtTarget(ServerLevel level, Entity target) {
        boolean hit = super.doHurtTarget(level, target);
        if (hit && target instanceof LivingEntity living) NpcMoves.onMeleeHit(this, living, level);
        return hit;
    }

    // ------------------------------------------------------------------ boss bar

    /** Espada show the bar to everyone who sees them; captains only to their duelist (see CaptainEntity). */
    protected boolean barForAll() {
        return kind().role == NpcKind.Role.ESPADA;
    }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        this.seen.add(player);
        if (this.bar != null && barForAll() && !this.showcaseMode && com.bleachmod.entity.bossbar.BossBarRules.wants(this.bar, this, player)) {
            this.bar.addPlayer(player);
        }
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        this.seen.remove(player);
        if (this.bar != null) this.bar.removePlayer(player);
    }

    @Override
    public void setCustomName(Component name) {
        super.setCustomName(name);
        if (this.bar != null) this.bar.setName(getDisplayName());
    }

    @Override
    public void die(DamageSource source) {
        cancelMove();
        super.die(source);
        if (this.bar != null && this.dead) this.bar.setProgress(0f);
    }

    @Override
    public void remove(RemovalReason reason) {
        super.remove(reason);
        if (this.bar != null) this.bar.removeAllPlayers();
        this.seen.clear();
    }

    // ------------------------------------------------------------------ NPCs drop nothing (owner's rule)

    @Override
    protected boolean shouldDropLoot(ServerLevel level) {
        return false;
    }

    @Override
    protected void dropEquipment(ServerLevel level) {
    }

    @Override
    public boolean shouldDropExperience() {
        return false;
    }

    // ------------------------------------------------------------------ misc

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (kind().role == NpcKind.Role.SOUL_REAPER && !this.showcaseMode && hand == InteractionHand.MAIN_HAND) {
            if (player instanceof ServerPlayer sp && Progression.rank(sp) >= 2) {
                sp.sendOverlayMessage(Component.translatable("message.bleachmod.soul_reaper.greet"));
                lookAt(player, 30f, 30f);
            }
            return InteractionResult.SUCCESS;
        }
        return super.mobInteract(player, hand);
    }

    @Override
    public boolean removeWhenFarAway(double distSqr) {
        return false; // placed by structures: never despawn
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource damageSource) {
        return !kind().isBoss() && kind().role != NpcKind.Role.GATEKEEPER && super.causeFallDamage(fallDistance, damageModifier, damageSource);
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CreatureSounds.npc(kind()).hurtSound();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CreatureSounds.npc(kind()).deathSound();
    }

    /** Sandals on the block's own step sound; Jidanbo adds a heavy footfall. */
    @Override
    protected void playStepSound(BlockPos pos, net.minecraft.world.level.block.state.BlockState blockState) {
        super.playStepSound(pos, blockState);
        CreatureSounds.Voice voice = CreatureSounds.npc(kind());
        if (voice.step() != null) playSound(voice.step().get(), voice.volume() * CreatureSounds.STEP_SHARE, voice.pitch(this));
    }

    @Override
    protected float getSoundVolume() {
        return CreatureSounds.npc(kind()).volume();
    }

    @Override
    public float getVoicePitch() {
        return CreatureSounds.npc(kind()).pitch(this);
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putInt("bleachmod_phase", phase());
        output.putBoolean("bleachmod_showcase_mode", this.showcaseMode);
        output.putString("bleachmod_showcase", this.entityData.get(SHOWCASE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        setPhase(input.getIntOr("bleachmod_phase", 1));
        if (input.getBooleanOr("bleachmod_showcase_mode", false)) {
            int phase = phase();
            showcase(input.getStringOr("bleachmod_showcase", ""));
            setPhase(phase);
        }
        if (kind().flies(phase())) setNoGravity(true);
    }
}
