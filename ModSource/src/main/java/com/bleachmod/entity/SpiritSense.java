package com.bleachmod.entity;

import java.util.Collection;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatHooks;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.TraceableEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.hurtingprojectile.AbstractHurtingProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerExplosion;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.EntityHitResult;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.ProjectileImpactEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.living.MobEffectEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.level.ExplosionEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Spirit sense (Design/Expansion.md section 2, Creature part) and the small shared rules of this lane:
 * <ul>
 * <li><b>Contact</b>: anything in {@code #bleachmod:hollows} never targets and never touches (damage, effects,
 * explosions, pushing) a player who is not {@link SpiritPressure#noticeable noticeable}, and that player's attacks,
 * projectiles, techniques and pets do nothing to it. The same holds between such a player and a Plus soul.
 * Exception: a grudge Hollow and its maker. Creative and Spectator players always count as sensing.
 * A Bone Charm wearer is only noticed from half the follow range.</li>
 * <li><b>Sight</b>: a player who is not {@link #aware} is never sent Hollows or Plus souls at all
 * ({@link #shownTo}, used by each spirit's {@code broadcastToPlayer}), so nothing of them is drawn, picked or heard
 * on that client; their sounds and particles go only to players who perceive them ({@link #sound}, {@link #particles}).</li>
 * <li>Sekkiseki: mobs cannot fire spirit shots (Cero and the like) from within its range.</li>
 * <li>Melee tracking for Nnoitra's Hierro, and the Upgrade Arsenal exemption tag.</li>
 * </ul>
 * Items of other lanes are looked up by id; a missing id means nobody has one.
 */
public final class SpiritSense {
    /**
     * Upgrade Arsenal (References/UpgradeAnything, {@code Scaling}) buffs every {@code Mob & Enemy} one tick after it
     * joins a level unless the mob's scoreboard tags contain this string; it adds the tag itself once it has judged a
     * mob. Carrying it from construction means Upgrade Arsenal never buffs our mobs on its own: {@code core.Balance}
     * gives them the same buff itself (from Upgrade Arsenal's numbers in the pack), so that it also reaches Cero and
     * moves that do not read the attack attribute (Design/Balance.md section 15). Plain string, no dependency.
     */
    public static final String SCALING_EXEMPT_TAG = "upgradearsenal.scaled";
    public static final Identifier BONE_CHARM = BleachMod.id("bone_charm");
    public static final Identifier REISHI_WARD = BleachMod.id("reishi_ward");
    private static final Identifier SEKKISEKI = BleachMod.id("sekkiseki");
    /** A Bone Charm wearer is noticed only within this share of a Hollow's follow range. */
    public static final double BONE_CHARM_NOTICE_SHARE = 0.5;
    /** Ticks between checks of each player's sight (a change re-sends or withdraws the spirits around them). */
    public static final int SIGHT_CHECK_TICKS = 20;

    /** Game time of each player's last melee swing (AttackEntityEvent), for Hierro. */
    private static final Map<UUID, Long> SWINGS = new HashMap<>();
    /** Each player's last known sight (server), so a change can refresh what they are sent. */
    private static final Map<UUID, Boolean> SIGHT = new HashMap<>();

    private SpiritSense() {
    }

    // ------------------------------------------------------------------ queries

    public static boolean isHollow(Entity e) {
        return e != null && e.is(ModKeys.HOLLOWS);
    }

    /** Hollows and Plus souls: the beings an unaware person neither sees nor touches. */
    public static boolean isSpirit(Entity e) {
        return e != null && (e.is(ModKeys.HOLLOWS) || e.is(ModKeys.PLUS_SOULS));
    }

    /**
     * Contact: true if this player and this Hollow (or Plus soul) can touch each other, so the Hollow may notice,
     * target and hurt them and they may hurt it. Creative and Spectator players always (Hollows still ignore them as
     * vanilla mobs do); the Hollow's grudge maker always; otherwise {@link SpiritPressure#noticeable} (rating 5 or
     * more; Sekkiseki suppression counts). Works on both sides for the local player.
     */
    public static boolean senses(Entity hollow, Player player) {
        if (player.isCreative() || player.isSpectator()) return true;
        if (hollow instanceof HollowEntity h && h.isGrudgeOf(player)) return true;
        return SpiritPressure.noticeable(player);
    }

    /**
     * Sight: the player's own spirit awareness, ignoring Sekkiseki and cuffs (sealed power still sees; Rukia in a
     * gigai sees Hollows). Players with a discipline use their rating (level + 5 per stage, so always), others latent
     * Reiatsu 5: {@link SpiritPressure#senseRating}, the same rule Hollows notice a player by.
     */
    public static boolean aware(Player player) {
        if (CombatHooks.alwaysNoticed(player) || CombatHooks.seesSpirits(player)) return true;
        return SpiritPressure.senseRating(player, Progression.get(player)) >= SpiritPressure.NOTICEABLE_RATING;
    }

    /**
     * True if this player perceives this entity (it is sent to them, drawn and heard). Everything that is not a spirit
     * always; spirits: Creative and Spectator players, the grudge maker and {@link #aware} players.
     */
    public static boolean perceives(Player player, Entity e) {
        if (player == null || !isSpirit(e) || player.isCreative() || player.isSpectator()) return true;
        if (e instanceof HollowEntity h && h.isGrudgeOf(player)) return true;
        return aware(player);
    }

    /**
     * {@code Entity.broadcastToPlayer} of every spirit: a player who does not perceive it is never sent it, so their
     * client has nothing to draw, pick, outline, name, shadow or show in a health HUD. {@code exhibit}: a /test
     * showcase copy, always shown.
     */
    public static boolean shownTo(ServerPlayer player, Entity spirit, boolean exhibit) {
        return exhibit || perceives(player, spirit);
    }

    /** Players Hollows spawn for and hunt: not spectating, and Creative or {@link SpiritPressure#noticeable}. */
    public static boolean hunts(Player player) {
        return !player.isSpectator() && player.isAlive() && (player.isCreative() || SpiritPressure.noticeable(player));
    }

    /**
     * Who answers for this entity: itself if it is a player or a spirit, else the owner of a projectile, a pet, a
     * summon or an area cloud (followed a few steps), else itself.
     */
    public static Entity responsible(Entity e) {
        for (int i = 0; i < 4 && e != null; i++) {
            if (e instanceof Player || isSpirit(e)) return e;
            Entity owner = e instanceof OwnableEntity pet ? pet.getOwner() : e instanceof TraceableEntity t ? t.getOwner() : null;
            if (owner == null || owner == e) return e;
            e = owner;
        }
        return e;
    }

    /**
     * True if what {@code actor} does (a blow, a shot, a technique, a pet's bite, an effect, a blast) may reach
     * {@code victim}: false between a spirit and a player who does not {@link #senses sense} it, either way round.
     */
    public static boolean contact(Entity actor, Entity victim) {
        Entity a = responsible(actor);
        if (a == null || victim == null) return true;
        if (a instanceof Player p && isSpirit(victim)) return senses(victim, p);
        if (isSpirit(a) && victim instanceof Player p) return senses(a, p);
        return true;
    }

    /** Body contact: a spirit and a player who does not sense it walk through each other (no pushing either way). */
    public static boolean passesThrough(Entity spirit, Entity other) {
        return other instanceof Player p && isSpirit(spirit) && !senses(spirit, p);
    }

    // ------------------------------------------------------------------ what unaware players do not hear or see

    /**
     * Plays a sound made by {@code spirit} at x/y/z, sent only to players in range who {@link #perceives perceive}
     * it (others hear nothing). Server side; returns false on the client so the caller can fall back.
     */
    public static boolean sound(Entity spirit, double x, double y, double z, SoundEvent sound, SoundSource source,
                                float volume, float pitch) {
        if (!(spirit.level() instanceof ServerLevel level) || sound == null) return false;
        if (spirit.isSilent()) return true;
        double range = sound.getRange(volume);
        ClientboundSoundPacket packet = new ClientboundSoundPacket(BuiltInRegistries.SOUND_EVENT.wrapAsHolder(sound), source,
                x, y, z, volume, pitch, level.getRandom().nextLong());
        for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(x, y, z) < range * range && perceives(p, spirit)) p.connection.send(packet);
        }
        return true;
    }

    /**
     * {@link #sound} at the spirit's own position with its own sound source (for {@code Entity.playSound} overrides);
     * false for an entity that is not a spirit, so the override falls back to vanilla.
     */
    public static boolean sound(Entity spirit, SoundEvent sound, float volume, float pitch) {
        if (!isSpirit(spirit)) return false; // captains and the like: the vanilla path
        return sound(spirit, spirit.getX(), spirit.getY(), spirit.getZ(), sound, spirit.getSoundSource(), volume, pitch);
    }

    /** Server particles made by {@code spirit}, sent only to players who perceive it. */
    public static void particles(Entity spirit, ParticleOptions particle, double x, double y, double z, int count,
                                 double dx, double dy, double dz, double speed) {
        if (!(spirit.level() instanceof ServerLevel level)) return;
        for (ServerPlayer p : level.players()) {
            if (perceives(p, spirit)) level.sendParticles(p, particle, false, false, x, y, z, count, dx, dy, dz, speed);
        }
    }

    /**
     * Re-checks which entities each player in this level is sent (after a spirit became a /test exhibit, or anything
     * else that changes {@link #shownTo} without the entity moving). Server side.
     */
    static void refreshSight(Level level) {
        if (!(level instanceof ServerLevel server)) return;
        for (ServerPlayer p : server.players()) {
            if (!p.isCreative() && !p.isSpectator() && !aware(p)) server.getChunkSource().move(p);
        }
    }

    /** True if this registered item (by id) sits in one of the player's charm slots. */
    public static boolean wears(Player player, Identifier itemId) {
        Item item = BuiltInRegistries.ITEM.getOptional(itemId).orElse(Items.AIR);
        return item != Items.AIR && Charms.has(player, item);
    }

    /**
     * Multiplier on the distance from which Hollows notice this player: Bone Charm 0.5, Kenpachi's Bells 1.5
     * ({@link CombatHooks#noticeRangeMultiplier}), Grand Fisher's lure 1.25 ({@link RelicEffects#noticeMultiplier}).
     */
    public static double noticeMultiplier(Player player) {
        double m = wears(player, BONE_CHARM) ? BONE_CHARM_NOTICE_SHARE : 1.0;
        return m * CombatHooks.noticeRangeMultiplier(player) * RelicEffects.noticeMultiplier(player);
    }

    /** Within the notice range: the follow range times {@link #noticeMultiplier} (farther than follow range: {@link #noticeFar}). */
    static boolean withinNotice(Mob hollow, Player player) {
        double m = noticeMultiplier(player);
        if (m >= 1.0) return true;
        double r = hollow.getAttributeValue(Attributes.FOLLOW_RANGE) * m;
        return hollow.distanceToSqr(player) <= r * r;
    }

    /**
     * A Hollow with no target looks past its follow range for players whose notice multiplier is above 1 (Bells, lure)
     * and that it can see. Called about once a second by {@link HollowEntity}.
     */
    static void noticeFar(HollowEntity hollow) {
        double follow = hollow.getAttributeValue(Attributes.FOLLOW_RANGE);
        Player best = null;
        double bestD = Double.MAX_VALUE;
        for (Player p : hollow.level().players()) {
            if (p.isSpectator() || p.isCreative() || !p.isAlive()) continue;
            double m = noticeMultiplier(p);
            if (m <= 1.0) continue;
            double d = hollow.distanceToSqr(p), r = follow * m;
            if (d <= follow * follow || d > r * r || d >= bestD) continue;
            if (!senses(hollow, p) || crownSpares(hollow, p) || !hollow.hasLineOfSight(p)) continue;
            best = p;
            bestD = d;
        }
        if (best != null) hollow.setTarget(best);
    }

    /**
     * Hollows below Adjuchas ({@link EncounterStats#CROWN_SPARES_BELOW_TIER}) leave this player alone:
     * <ul>
     * <li>the Crown of Hueco Mundo's wearer, always (they never attack the wearer, even when struck);</li>
     * <li>a Hollow player of stage {@link SpiritPressure#HOLLOW_KIN_STAGE} or more ({@link SpiritPressure#hollowKin},
     * Design/Paths.md "Path rules"): they never <i>start</i> a fight, but one the player has hit fights back
     * ({@link #provoked}). A stage-1 Hollow player is still prey; tier 3 and up always fight.</li>
     * </ul>
     */
    public static boolean crownSpares(Entity hollow, Player player) {
        if (!(hollow instanceof HollowEntity h) || h.kind().tier >= EncounterStats.CROWN_SPARES_BELOW_TIER) return false;
        return RelicEffects.crowned(player) || (SpiritPressure.hollowKin(player) && !provoked(h, player));
    }

    /** True if this mob was hurt by the player lately (vanilla's 100-tick memory) or is already fighting them. */
    static boolean provoked(Mob mob, Player player) {
        return mob.getLastHurtByMob() == player || mob.getTarget() == player;
    }

    /** True if a Sekkiseki block is within {@link SpiritPressure#SEKKISEKI_RANGE} of the mob (loaded blocks only). */
    public static boolean sealed(Entity mob) {
        Block block = BuiltInRegistries.BLOCK.getOptional(SEKKISEKI).orElse(Blocks.AIR);
        if (block == Blocks.AIR) return false;
        Level level = mob.level();
        BlockPos c = mob.blockPosition();
        int r = SpiritPressure.SEKKISEKI_RANGE;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int x = -r; x <= r; x++) {
            for (int z = -r; z <= r; z++) {
                p.set(c.getX() + x, c.getY(), c.getZ() + z);
                if (!level.isLoaded(p)) continue;
                for (int y = -r; y <= r; y++) {
                    p.setY(c.getY() + y);
                    if (level.getBlockState(p).is(block)) return true;
                }
            }
        }
        return false;
    }

    /** A melee blow: a mob's bite or swing, or a player's swing this tick. Techniques, arrows and spells are not. */
    static boolean meleeBlow(DamageSource source, Level level) {
        if (source.is(DamageTypes.MOB_ATTACK) || source.is(DamageTypes.MOB_ATTACK_NO_AGGRO)) return true;
        if (!source.is(DamageTypes.PLAYER_ATTACK) || !(source.getEntity() instanceof Player p)) return false;
        Long at = SWINGS.get(p.getUUID());
        return at != null && at == level.getGameTime();
    }

    /**
     * Keeps a boss bar's audience to the players among {@code seen} who are in the fight: in range, with line of
     * interest, and sensing the mob ({@link com.bleachmod.entity.bossbar.BossBarRules#wants}). Also keeps the bar's
     * name (which tells the client the boss's style) current. Call about once a second.
     */
    static void syncBar(ServerBossEvent bar, LivingEntity mob, Collection<ServerPlayer> seen) {
        com.bleachmod.entity.bossbar.BossBarRules.refreshName(bar, mob);
        com.bleachmod.entity.bossbar.BossBarRules.sync(bar, mob, seen);
    }

    // ------------------------------------------------------------------ events (NeoForge bus)

    /** Hooks every listener of this class (called from {@link EntityInit#init}). Gates run early so nothing reacts first. */
    static void register() {
        SpiritPressure.contact = SpiritSense::contact;
        SpiritPressure.perceives = SpiritSense::perceives;
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, SpiritSense::onChangeTarget);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGHEST, SpiritSense::onIncomingDamage);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGHEST, SpiritSense::onAttack);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, SpiritSense::onEffectApplicable);
        NeoForge.EVENT_BUS.addListener(SpiritSense::onDetonate);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, SpiritSense::onProjectileImpact);
        NeoForge.EVENT_BUS.addListener(SpiritSense::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(SpiritSense::onLogout);
    }

    /**
     * Targeting, whoever sets it (goals, retaliation, pack calls, tides, encounters, pits, summons, decoys): a Hollow
     * never takes a player it cannot sense (or a Crown wearer it spares, or one beyond its notice range it has not
     * fought); a pet never takes a spirit its owner cannot sense.
     */
    static void onChangeTarget(LivingChangeTargetEvent event) {
        LivingEntity mob = event.getEntity();
        LivingEntity target = event.getNewAboutToBeSetTarget();
        if (mob.level().isClientSide() || target == null) return;
        if (isSpirit(target) && !isSpirit(mob) && !contact(mob, target)) {
            event.setCanceled(true); // a pet or summon of a player who cannot sense it
            return;
        }
        if (!isHollow(mob) || !(target instanceof Player p)) return;
        if (!senses(mob, p) || crownSpares(mob, p)) {
            event.setCanceled(true);
        } else if (mob instanceof Mob m && m.getTarget() != p && m.getLastHurtByMob() != p && !withinNotice(m, p)) {
            event.setCanceled(true);
        }
    }

    /** Damage of any kind, attributed through projectiles, pets, summons and clouds to whoever answers for it. */
    static void onIncomingDamage(LivingIncomingDamageEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim.level().isClientSide()) return;
        DamageSource source = event.getSource();
        Entity attacker = responsible(source.getEntity() != null ? source.getEntity() : source.getDirectEntity());
        if (attacker == null) return;
        if (!contact(attacker, victim) || (victim instanceof Player p && isHollow(attacker) && crownSpares(attacker, p))) {
            event.setCanceled(true);
        }
    }

    /** A melee swing at a spirit the player cannot sense passes through: no damage, knockback, sweep, sound or wear. */
    static void onAttack(AttackEntityEvent event) {
        Player player = event.getEntity();
        if (isSpirit(event.getTarget()) && !senses(event.getTarget(), player)) {
            event.setCanceled(true);
            return;
        }
        if (!player.level().isClientSide()) SWINGS.put(player.getUUID(), player.level().getGameTime());
    }

    /** Status effects (Wither aura, poison, slowness, leech, roar) never pass between a spirit and an unaware player. */
    static void onEffectApplicable(MobEffectEvent.Applicable event) {
        Entity from = event.getEffectSource();
        if (from != null && !event.getEntity().level().isClientSide() && !contact(from, event.getEntity())) {
            event.setResult(MobEffectEvent.Applicable.Result.DO_NOT_APPLY);
        }
    }

    /** Blasts (Espada lances and discs, Cero craters, an unaware player's TNT or technique): no damage and no push. */
    static void onDetonate(ExplosionEvent.Detonate event) {
        if (event.getLevel().isClientSide()) return;
        ServerExplosion explosion = event.getExplosion();
        Entity by = explosion.getIndirectSourceEntity() != null ? explosion.getIndirectSourceEntity() : explosion.getDirectSourceEntity();
        if (by != null) event.getAffectedEntities().removeIf(e -> !contact(by, e));
    }

    /**
     * Fireball-like projectiles (vanilla, pack mods) fly on through a spirit or player they cannot touch. Arrows and
     * throwables are left to the damage gate: cancelling them here would stall them in the hitbox.
     */
    static void onProjectileImpact(ProjectileImpactEvent event) {
        if (event.getProjectile() instanceof AbstractHurtingProjectile shot && !shot.level().isClientSide()
                && event.getRayTraceResult() instanceof EntityHitResult hit && !contact(shot, hit.getEntity())) {
            event.setCanceled(true);
        }
    }

    /**
     * Once a second: when a player's sight changes (latent Reiatsu reaching 5, awakening, Creative on or off), the
     * server re-decides at once which spirits around them they are sent, so Hollows appear or vanish without a relog.
     */
    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % SIGHT_CHECK_TICKS != 0) return;
        boolean sees = player.isCreative() || player.isSpectator() || aware(player);
        Boolean before = SIGHT.put(player.getUUID(), sees);
        if (before != null && before != sees) player.level().getChunkSource().move(player);
    }

    static void onLogout(net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedOutEvent event) {
        SWINGS.remove(event.getEntity().getUUID());
        SIGHT.remove(event.getEntity().getUUID());
    }
}
