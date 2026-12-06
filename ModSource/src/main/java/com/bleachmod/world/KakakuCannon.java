package com.bleachmod.world;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import com.bleachmod.core.ModKeys;
import com.bleachmod.progression.Progression;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.LivingFallEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Kukaku Shiba's Kakaku Cannon and the way down from the Royal Palace (Design/Dimensions.md, "The Royal Palace").
 *
 * <ul>
 * <li>Firing: a level 20+ player holding a Reishukaku and standing on a Kakaku Cannon (in Soul Society) uses the orb:
 * 50 Reiatsu, a 3 second charge, then everyone within 3 blocks holding an orb is lifted out above the cannon, rises
 * for 4 seconds on Levitation, and lands on the palace landing point ({@link #landingPoint}).</li>
 * <li>Coming down: a palace visitor below Y 255 who is not standing on anything is moved above the cannon that fired
 * them (within 24 blocks), gets Slow Falling and takes no fall damage until they land.</li>
 * <li>The White Bone Hell spring ({@code healing_spring}): heals 2 per second and clears harmful effects.</li>
 * </ul>
 * Charges and flights are kept in memory only: a restart mid-charge simply cancels it.
 *
 * <p>Public API for other lanes: {@link #inHealingSpring(Player)} (Reiatsu triple regeneration),
 * {@link #landingPoint(BlockPos)} (the palace placement rule).
 */
public final class KakakuCannon {
    private record Charge(ServerLevel level, BlockPos cannon, List<UUID> riders, int[] age) {
    }

    private record Flight(ServerLevel level, BlockPos cannon, int[] left) {
    }

    private static final Map<UUID, Charge> CHARGES = new HashMap<>();
    private static final Map<UUID, Flight> FLIGHTS = new HashMap<>();

    /** True while the player stands in a White Bone Hell spring. For the Reiatsu triple regeneration (another lane). */
    public static boolean inHealingSpring(Player player) {
        Level level = player.level();
        return level.getBlockState(BlockPos.containing(player.getX(), player.getY() + 0.1, player.getZ())).is(WorldBlocks.HEALING_SPRING.get())
                || level.getBlockState(player.blockPosition()).is(WorldBlocks.HEALING_SPRING.get());
    }

    /**
     * Where every cannon delivers its passengers (feet position): the one Royal Palace of the world hangs over the centre
     * of the 1024 x 1024 region at the origin, (512, 262, 512), wherever the cannon stands. The Structure lane builds the
     * palace's landing disc so that its floor is at Y 261 exactly there (structure/UniqueSites.PALACE_LANDING). See
     * {@link WorldRules#PALACE_GRID}. {@code cannon} is kept for callers; the answer no longer depends on it.
     */
    public static BlockPos landingPoint(BlockPos cannon) {
        return new BlockPos(WorldRules.palaceCentre(0), WorldRules.PALACE_LANDING_Y, WorldRules.palaceCentre(0));
    }

    static boolean standsOnCannon(Player player) {
        return cannonUnder(player) != null;
    }

    private static BlockPos cannonUnder(Player player) {
        BlockPos below = BlockPos.containing(player.getX(), player.getY() - 0.2, player.getZ());
        return player.level().getBlockState(below).is(WorldBlocks.KAKAKU_CANNON.get()) ? below : null;
    }

    private static boolean holdsOrb(Player player) {
        return player.getMainHandItem().is(WorldBlocks.REISHUKAKU.get()) || player.getOffhandItem().is(WorldBlocks.REISHUKAKU.get());
    }

    // ------------------------------------------------------------------ firing

    /** The orb was used. Returns true if a charge started (or is already running for this player). */
    static boolean tryCharge(ServerPlayer player) {
        if (CHARGES.containsKey(player.getUUID()) || FLIGHTS.containsKey(player.getUUID())) {
            return true;
        }
        BlockPos cannon = cannonUnder(player);
        if (cannon == null) {
            return false;
        }
        ServerLevel level = player.level();
        if (level.dimension() != ModKeys.SOUL_SOCIETY) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.cannon_wrong_world"));
            return false;
        }
        if (Progression.get(player).level() < WorldRules.CANNON_MIN_LEVEL) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.cannon_too_weak"));
            return false;
        }
        if (!Progression.spend(player, WorldRules.CANNON_REIATSU_COST)) {
            return false;
        }
        List<UUID> riders = new ArrayList<>();
        riders.add(player.getUUID());
        for (ServerPlayer other : level.getPlayers(p -> p != player && p.isAlive() && !p.isSpectator()
                && p.distanceTo(player) <= WorldRules.CANNON_PASSENGER_RANGE && holdsOrb(p))) {
            riders.add(other.getUUID());
        }
        CHARGES.put(player.getUUID(), new Charge(level, cannon, riders, new int[1]));
        level.playSound(null, cannon, SoundEvents.WARDEN_SONIC_CHARGE, SoundSource.PLAYERS, 1.5f, 0.6f);
        level.playSound(null, cannon, SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 1f, 0.8f);
        for (UUID id : riders) {
            ServerPlayer rider = level.getServer().getPlayerList().getPlayer(id);
            if (rider != null) {
                rider.sendOverlayMessage(Component.translatable("message.bleachmod.cannon_incantation"));
                Vfx.play(level, rider.position(), VfxKind.AURA, new Vec3(0, 1, 0), 1.5f, WorldRules.CANNON_GLOW_COLOR);
            }
        }
        return true;
    }

    static void onServerTick(ServerTickEvent.Post event) {
        tickCharges(event);
        tickFlights(event);
    }

    private static void tickCharges(ServerTickEvent.Post event) {
        Iterator<Map.Entry<UUID, Charge>> it = CHARGES.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, Charge> entry = it.next();
            Charge charge = entry.getValue();
            ServerPlayer firer = event.getServer().getPlayerList().getPlayer(entry.getKey());
            if (firer == null || !firer.isAlive() || firer.level() != charge.level()) {
                it.remove();
                continue;
            }
            int age = ++charge.age()[0];
            List<ServerPlayer> riders = riders(charge);
            if (age % 4 == 0) {
                DustParticleOptions glow = new DustParticleOptions(WorldRules.CANNON_GLOW_COLOR, 1.5f);
                for (ServerPlayer rider : riders) {
                    charge.level().sendParticles(glow, rider.getX(), rider.getY() + 1, rider.getZ(), 12, 0.9, 1.1, 0.9, 0.0);
                }
            }
            if (age % 20 == 0 && age < WorldRules.CANNON_CHARGE_TICKS) {
                charge.level().playSound(null, charge.cannon(), SoundEvents.BEACON_POWER_SELECT, SoundSource.PLAYERS, 1f, 0.5f + age / 60f);
            }
            if (age >= WorldRules.CANNON_CHARGE_TICKS) {
                it.remove();
                fire(charge, riders);
            }
        }
    }

    private static List<ServerPlayer> riders(Charge charge) {
        List<ServerPlayer> riders = new ArrayList<>();
        for (UUID id : charge.riders()) {
            ServerPlayer rider = charge.level().getServer().getPlayerList().getPlayer(id);
            if (rider != null && rider.isAlive() && rider.level() == charge.level()
                    && rider.blockPosition().closerThan(charge.cannon(), WorldRules.CANNON_PASSENGER_RANGE + 2)) {
                riders.add(rider);
            }
        }
        return riders;
    }

    /** Lifts every rider out above the cannon (through the barrel and the roof) and starts the 4 second climb. */
    private static void fire(Charge charge, List<ServerPlayer> riders) {
        ServerLevel level = charge.level();
        BlockPos cannon = charge.cannon();
        int top = Math.max(level.getHeight(Heightmap.Types.MOTION_BLOCKING, cannon.getX(), cannon.getZ()), cannon.getY() + 1);
        level.playSound(null, cannon, SoundEvents.FIREWORK_ROCKET_LAUNCH, SoundSource.PLAYERS, 2f, 0.5f);
        level.playSound(null, cannon.getX() + 0.5, cannon.getY() + 1.0, cannon.getZ() + 0.5, SoundEvents.GENERIC_EXPLODE, SoundSource.PLAYERS, 1.5f, 0.7f);
        level.sendParticles(ParticleTypes.EXPLOSION, cannon.getX() + 0.5, cannon.getY() + 1.5, cannon.getZ() + 0.5, 3, 0.5, 0.5, 0.5, 0.0);
        for (int i = 0; i < riders.size(); i++) {
            ServerPlayer rider = riders.get(i);
            double angle = i * Math.PI * 2 / Math.max(1, riders.size());
            double spread = riders.size() > 1 ? 1.2 : 0;
            Vec3 out = new Vec3(cannon.getX() + 0.5 + Math.cos(angle) * spread, top + 1, cannon.getZ() + 0.5 + Math.sin(angle) * spread);
            rider.teleport(new TeleportTransition(level, out, Vec3.ZERO, rider.getYRot(), -60f, TeleportTransition.DO_NOTHING));
            rider.addEffect(new MobEffectInstance(MobEffects.LEVITATION, WorldRules.CANNON_FLIGHT_TICKS + 5, WorldRules.CANNON_FLIGHT_LEVITATION,
                    false, false, false));
            Vfx.play(level, rider.position(), VfxKind.AURA, new Vec3(0, 1, 0), 2f, WorldRules.CANNON_GLOW_COLOR);
            FLIGHTS.put(rider.getUUID(), new Flight(level, cannon, new int[] {WorldRules.CANNON_FLIGHT_TICKS}));
        }
    }

    private static void tickFlights(ServerTickEvent.Post event) {
        Iterator<Map.Entry<UUID, Flight>> it = FLIGHTS.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, Flight> entry = it.next();
            Flight flight = entry.getValue();
            ServerPlayer rider = event.getServer().getPlayerList().getPlayer(entry.getKey());
            if (rider == null || !rider.isAlive() || rider.level() != flight.level()) {
                it.remove();
                continue;
            }
            rider.resetFallDistance();
            flight.level().sendParticles(new DustParticleOptions(WorldRules.CANNON_GLOW_COLOR, 2f), rider.getX(), rider.getY() + 1, rider.getZ(),
                    6, 0.7, 0.9, 0.7, 0.0);
            flight.level().sendParticles(ParticleTypes.FIREWORK, rider.getX(), rider.getY(), rider.getZ(), 3, 0.2, 0.1, 0.2, 0.02);
            if (--flight.left()[0] <= 0) {
                it.remove();
                arrive(rider, flight);
            }
        }
    }

    /** Puts the rider on the palace landing point, building a stand-in platform if the palace is not there yet. */
    private static void arrive(ServerPlayer rider, Flight flight) {
        ServerLevel level = flight.level();
        BlockPos landing = landingPoint(flight.cannon());
        level.getChunk(landing.getX() >> 4, landing.getZ() >> 4);
        BlockPos floor = landing.below();
        if (!level.getBlockState(floor).isFaceSturdy(level, floor, Direction.UP)) {
            buildPlatform(level, landing);
        }
        BlockPos feet = landing;
        for (int dy = 0; dy <= 16; dy++) {
            BlockPos candidate = landing.above(dy);
            if (Travel.isSafe(level, candidate)) {
                feet = candidate;
                break;
            }
        }
        rider.removeEffect(MobEffects.LEVITATION);
        rider.resetFallDistance();
        rider.setData(WorldAttachments.PALACE_TRIP, new WorldAttachments.PalaceTrip(true, flight.cannon(), false));
        rider.teleport(new TeleportTransition(level, Vec3.atBottomCenterOf(feet), Vec3.ZERO, rider.getYRot(), 0f, TeleportTransition.DO_NOTHING));
        level.playSound(null, feet, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.PLAYERS, 1.5f, 0.7f);
        rider.sendOverlayMessage(Component.translatable("message.bleachmod.palace_arrive"));
    }

    /** A 9 x 9 Seireitei Floor disc stand-in under the landing point, with room to stand above it. */
    private static void buildPlatform(ServerLevel level, BlockPos landing) {
        int half = WorldRules.PALACE_PLATFORM_SIZE / 2;
        BlockState floor = WorldBlocks.SEIREITEI_FLOOR.get().defaultBlockState();
        for (int dx = -half; dx <= half; dx++) {
            for (int dz = -half; dz <= half; dz++) {
                level.setBlock(landing.offset(dx, -1, dz), floor, Block.UPDATE_ALL);
                for (int dy = 0; dy <= 1; dy++) {
                    BlockPos above = landing.offset(dx, dy, dz);
                    if (!level.getBlockState(above).isAir()) {
                        level.setBlock(above, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                    }
                }
            }
        }
    }

    // ------------------------------------------------------------------ coming down, and the spring

    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.isSpectator()) {
            return;
        }
        if (player.tickCount % WorldRules.SPRING_HEAL_INTERVAL == 0 && inHealingSpring(player)) {
            tickSpring(player);
        }
        if (player.level().dimension() == ModKeys.SOUL_SOCIETY && !FLIGHTS.containsKey(player.getUUID())) {
            tickPalaceFall(player);
        }
    }

    /** White Bone Hell: heal 2, clear every harmful effect. */
    static void tickSpring(ServerPlayer player) {
        if (player.getHealth() < player.getMaxHealth()) {
            player.heal(WorldRules.SPRING_HEAL);
        }
        List<Holder<MobEffect>> harmful = new ArrayList<>();
        for (MobEffectInstance effect : player.getActiveEffects()) {
            if (effect.getEffect().value().getCategory() == MobEffectCategory.HARMFUL) {
                harmful.add(effect.getEffect());
            }
        }
        harmful.forEach(player::removeEffect);
    }

    private static void tickPalaceFall(ServerPlayer player) {
        WorldAttachments.PalaceTrip trip = player.getData(WorldAttachments.PALACE_TRIP);
        boolean airborne = !player.onGround() && !player.getAbilities().flying && !player.isFallFlying();
        if (!trip.active()) {
            // Got up there some other way (elytra, pillar): still a safe, slow way down, without the move to the cannon.
            if (airborne && player.getY() >= WorldRules.PALACE_BAND_MIN_Y && player.getY() < WorldRules.PALACE_FALL_Y
                    && player.getDeltaMovement().y < -0.5 && nearPalace(player)) {
                player.setData(WorldAttachments.PALACE_TRIP, new WorldAttachments.PalaceTrip(true, player.blockPosition(), true));
                slowFall(player);
            }
            return;
        }
        if (trip.falling()) {
            if (player.onGround() || player.isInWater()) {
                player.removeData(WorldAttachments.PALACE_TRIP);
                player.removeEffect(MobEffects.SLOW_FALLING);
                player.resetFallDistance();
            } else {
                slowFall(player);
            }
            return;
        }
        if (airborne && player.getY() < WorldRules.PALACE_FALL_Y) {
            // Stepped off a disc: move above the cannon (same height) and float down near the Shiba House.
            BlockPos cannon = trip.cannon();
            int r = WorldRules.PALACE_FALL_LAND_RADIUS * 2 / 3;
            double x = cannon.getX() + 0.5 + player.getRandom().nextIntBetweenInclusive(-r, r);
            double z = cannon.getZ() + 0.5 + player.getRandom().nextIntBetweenInclusive(-r, r);
            player.setData(WorldAttachments.PALACE_TRIP, new WorldAttachments.PalaceTrip(true, cannon, true));
            player.teleport(new TeleportTransition(player.level(), new Vec3(x, player.getY(), z), Vec3.ZERO, player.getYRot(), player.getXRot(),
                    TeleportTransition.DO_NOTHING));
            slowFall(player);
            player.sendOverlayMessage(Component.translatable("message.bleachmod.palace_fall"));
        } else if (player.onGround() && player.getY() < WorldRules.PALACE_BAND_MIN_Y) {
            player.removeData(WorldAttachments.PALACE_TRIP); // back on the ground some other way (death, gate)
        }
    }

    private static boolean nearPalace(Player player) {
        BlockPos landing = landingPoint(player.blockPosition());
        double dx = player.getX() - landing.getX();
        double dz = player.getZ() - landing.getZ();
        return dx * dx + dz * dz < 128 * 128;
    }

    private static void slowFall(ServerPlayer player) {
        player.resetFallDistance();
        MobEffectInstance current = player.getEffect(MobEffects.SLOW_FALLING);
        if (current == null || current.getDuration() < WorldRules.PALACE_SLOW_FALL_TICKS / 2) {
            player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, WorldRules.PALACE_SLOW_FALL_TICKS, 0, false, false, true));
        }
    }

    /** No fall damage while climbing in the sphere or floating down from the palace. */
    static void onFall(LivingFallEvent event) {
        if (event.getEntity() instanceof ServerPlayer player
                && (FLIGHTS.containsKey(player.getUUID()) || player.getData(WorldAttachments.PALACE_TRIP).falling())) {
            event.setCanceled(true);
        }
    }

    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        CHARGES.remove(event.getEntity().getUUID());
        Flight flight = FLIGHTS.remove(event.getEntity().getUUID());
        if (flight != null) {
            // Logged out mid-climb: on return they float down near the cannon instead of dropping.
            event.getEntity().removeEffect(MobEffects.LEVITATION);
            event.getEntity().setData(WorldAttachments.PALACE_TRIP, new WorldAttachments.PalaceTrip(true, flight.cannon(), true));
        }
    }

    private KakakuCannon() {
    }
}
