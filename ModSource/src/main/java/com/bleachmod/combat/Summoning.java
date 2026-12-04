package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Supplier;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;
import com.bleachmod.quest.MultiblockGuide;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * The summoning circle (Design/Expansion.md section 9.2), all server side. Shape: the brazier in the middle of a flat
 * 5x5, the eight blocks touching it bone blocks, a Spirit Lantern on each corner. An offering used on a complete circle
 * is consumed and, after a rising column, calls its summons 4 blocks away on safe ground. Mobs are found by id or by the
 * Hollow class tags ({@link ModKeys#hollowTier}), never by entity class. Summons are persistent and go for the summoner.
 */
final class Summoning {
    private static final Identifier SPIRIT_LANTERN = BleachMod.id("spirit_lantern");
    private static final Identifier HOLLOW_BAIT = BleachMod.id("hollow_bait");
    private static final Identifier DANGAI = BleachMod.id("dangai");
    private static final Identifier GILLIAN = BleachMod.id("gillian");
    private static final Identifier FOREST_GILLIAN = BleachMod.id("forest_gillian");
    private static final Identifier HOOLEER = BleachMod.id("hooleer");
    /** Not "ordinary" summons: bosses and NPCs that share a Hollow class tag. */
    private static final Set<String> NOT_SUMMONED = Set.of("grand_fisher", "arrancar");
    private static final String ESPADA_PREFIX = "espada_";
    private static final int COLUMN_COLOR = 0xD8F4FF;


    private enum Kind {
        HOLLOWS, GILLIAN, ADJUCHAS, VASTO, HOOLEER, PLUS_SOULS, WAVE
    }

    private record Offering(Supplier<@Nullable Item> item, int count, Kind kind) {
    }

    private static final List<Offering> OFFERINGS = List.of(
            new Offering(CombatItems.HOLLOW_FRAGMENT::get, CombatStats.OFFER_HOLLOW_FRAGMENTS, Kind.HOLLOWS),
            new Offering(CombatItems.MENOS_SHARD::get, CombatStats.OFFER_MENOS_SHARDS, Kind.GILLIAN),
            new Offering(CombatItems.ADJUCHAS_FANG::get, CombatStats.OFFER_ADJUCHAS_FANGS, Kind.ADJUCHAS),
            new Offering(CombatItems.VASTO_CORE::get, CombatStats.OFFER_VASTO_CORES, Kind.VASTO),
            new Offering(CombatItems.REISHI_CRYSTAL::get, CombatStats.OFFER_REISHI_CRYSTALS, Kind.HOOLEER),
            new Offering(CombatItems.SOUL_CANDY::get, CombatStats.OFFER_SOUL_CANDY, Kind.PLUS_SOULS),
            new Offering(() -> BuiltInRegistries.ITEM.getOptional(HOLLOW_BAIT).orElse(null), CombatStats.OFFER_HOLLOW_BAIT, Kind.WAVE));

    /** What the circle around a brazier still lacks. */
    record Missing(int bones, int lanterns) {
        boolean complete() {
            return bones == 0 && lanterns == 0;
        }
    }

    /**
     * The circle, seen from above, north at the top: {@code #} the brazier, {@code B} a bone block, {@code L} a Spirit
     * Lantern, blank: anything. The check below and the handbook's diagram ({@link #guide}) both read this.
     */
    static final String[] CIRCLE = {
            "L   L",
            " BBB ",
            " B#B ",
            " BBB ",
            "L   L"};
    private static final int CIRCLE_HALF = CIRCLE.length / 2;

    static Missing missing(net.minecraft.world.level.BlockGetter level, BlockPos centre) {
        int bones = 0;
        int lanterns = 0;
        for (int row = 0; row < CIRCLE.length; row++) {
            for (int col = 0; col < CIRCLE[row].length(); col++) {
                BlockState state = level.getBlockState(centre.offset(col - CIRCLE_HALF, 0, row - CIRCLE_HALF));
                switch (CIRCLE[row].charAt(col)) {
                    case 'L' -> {
                        if (!SPIRIT_LANTERN.equals(BuiltInRegistries.BLOCK.getKey(state.getBlock()))) {
                            lanterns++;
                        }
                    }
                    case 'B' -> {
                        if (!state.is(Blocks.BONE_BLOCK)) {
                            bones++;
                        }
                    }
                    default -> {
                    }
                }
            }
        }
        return new Missing(bones, lanterns);
    }

    /**
     * The handbook page for the circle, drawn from {@link #CIRCLE} in the order it is built (brazier, bone blocks,
     * lanterns, then an offering). The finished build must pass {@link #missing} or the page is left out.
     */
    static MultiblockGuide guide() {
        List<MultiblockGuide.Cell> brazier = new ArrayList<>();
        List<MultiblockGuide.Cell> bones = new ArrayList<>();
        List<MultiblockGuide.Cell> lanterns = new ArrayList<>();
        for (int row = 0; row < CIRCLE.length; row++) {
            for (int col = 0; col < CIRCLE[row].length(); col++) {
                int x = col - CIRCLE_HALF;
                int z = row - CIRCLE_HALF;
                switch (CIRCLE[row].charAt(col)) {
                    case '#' -> brazier.add(new MultiblockGuide.Cell(x, 0, z, MultiblockGuide.block(BleachMod.id("summoning_brazier").toString())));
                    case 'B' -> bones.add(new MultiblockGuide.Cell(x, 0, z,
                            MultiblockGuide.block(BuiltInRegistries.BLOCK.getKey(Blocks.BONE_BLOCK).toString())));
                    case 'L' -> lanterns.add(new MultiblockGuide.Cell(x, 0, z, MultiblockGuide.block(SPIRIT_LANTERN.toString())));
                    default -> {
                    }
                }
            }
        }
        Item offering = OFFERINGS.getFirst().item().get();
        String offered = offering == null ? "" : BuiltInRegistries.ITEM.getKey(offering).toString();
        return MultiblockGuide.build("summoning_circle", BleachMod.id("summoning_brazier").toString(), 20)
                .place("brazier", brazier)
                .place("bones", bones)
                .place("lanterns", lanterns)
                .use("offer", offered, brazier, List.of())
                .check(built -> missing(built, BlockPos.ZERO).complete())
                .done();
    }

    private static @Nullable Offering offeringOf(ItemStack stack) {
        for (Offering offering : OFFERINGS) {
            Item item = offering.item().get();
            if (item != null && stack.is(item)) {
                return offering;
            }
        }
        return null;
    }

    static boolean isOffering(ItemStack stack) {
        return offeringOf(stack) != null;
    }

    /** Empty-hand use: says whether the circle is complete, and what is missing or what it accepts. */
    static void describe(Level level, BlockPos pos, BlockState state, ServerPlayer player) {
        SummoningBrazierBlock.refresh(level, pos, state);
        Missing missing = missing(level, pos);
        player.sendSystemMessage(missing.complete() ? Component.translatable("message.bleachmod.summon.complete")
                : Component.translatable("message.bleachmod.summon.missing", missing.bones(), missing.lanterns()).withStyle(ChatFormatting.GRAY));
    }

    /** An offering used on the brazier. Returns true if it was accepted (and consumed). */
    static boolean offer(ServerLevel level, BlockPos pos, BlockState state, ServerPlayer player, ItemStack stack) {
        Offering offering = offeringOf(stack);
        if (offering == null) {
            return false;
        }
        if (level.dimension() == ModKeys.SOUL_SOCIETY) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.summon.seireitei"));
            return false;
        }
        if (DANGAI.equals(level.dimension().identifier())) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.summon.dangai"));
            return false;
        }
        if (!SummoningBrazierBlock.refresh(level, pos, state)) {
            describe(level, pos, state, player);
            return false;
        }
        // Cooldowns are saved on the brazier's chunk (CombatAttachments.BRAZIER_READY), so a restart does not reset them.
        LevelChunk chunk = level.getChunkAt(pos);
        String key = Long.toString(pos.asLong());
        long now = level.getGameTime();
        Long ready = chunk.getData(CombatAttachments.BRAZIER_READY).get(key);
        if (ready != null && now < ready && ready - now <= CombatStats.BRAZIER_COOLDOWN_TICKS) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.summon.cooldown", (ready - now + 19) / 20));
            return false;
        }
        if (stack.getCount() < offering.count() && !player.isCreative()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.summon.need", offering.count(), stack.getHoverName()));
            return false;
        }
        if (offering.kind() == Kind.HOOLEER && !(level.isDarkOutside() || level.dimension() == ModKeys.HUECO_MUNDO)) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.summon.day"));
            return false;
        }
        List<EntityType<?>> summons = choose(offering.kind(), level.getRandom());
        if (summons.isEmpty()) {
            player.sendOverlayMessage(Component.translatable("message.bleachmod.summon.none"));
            return false;
        }
        String offered = BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath();
        stack.consume(offering.count(), player);
        Map<String, Long> readyMap = new HashMap<>();
        chunk.getData(CombatAttachments.BRAZIER_READY).forEach((k, v) -> {
            if (v > now) {
                readyMap.put(k, v);
            }
        });
        readyMap.put(key, now + CombatStats.BRAZIER_COOLDOWN_TICKS);
        chunk.setData(CombatAttachments.BRAZIER_READY, Map.copyOf(readyMap));
        player.sendOverlayMessage(Component.translatable("message.bleachmod.summon.rising"));
        Quests.trigger(player, QuestEvent.ABILITY, "summon", 1);
        Quests.trigger(player, QuestEvent.ABILITY, "summon_" + offered, 1);
        column(level, pos);
        boolean hostile = offering.kind() != Kind.PLUS_SOULS;
        if (offering.kind() == Kind.WAVE) {
            Delayed.repeat(CombatStats.SUMMON_DELAY_TICKS, CombatStats.SUMMON_WAVE_INTERVAL, summons.size(),
                    i -> spawn(level, pos, summons.get(i), player, true));
        } else {
            Delayed.after(CombatStats.SUMMON_DELAY_TICKS, () -> {
                for (EntityType<?> type : summons) {
                    spawn(level, pos, type, player, hostile);
                }
            });
        }
        return true;
    }

    // ------------------------------------------------------------------ what comes

    private static List<EntityType<?>> choose(Kind kind, RandomSource random) {
        List<EntityType<?>> out = new ArrayList<>();
        switch (kind) {
            case HOLLOWS -> pick(out, pool(ModKeys.hollowTier(1)), CombatStats.SUMMON_HOLLOWS, random);
            case WAVE -> pick(out, pool(ModKeys.hollowTier(1)), CombatStats.SUMMON_WAVE_HOLLOWS, random);
            case GILLIAN -> {
                EntityType<?> type = byId(random.nextFloat() < CombatStats.SUMMON_FOREST_GILLIAN_CHANCE ? FOREST_GILLIAN : GILLIAN);
                if (type == null) {
                    type = byId(GILLIAN);
                }
                if (type != null) {
                    out.add(type);
                }
            }
            case ADJUCHAS -> pick(out, pool(ModKeys.hollowTier(3)), 1, random);
            case VASTO -> pick(out, pool(ModKeys.hollowTier(4)), 1, random);
            case HOOLEER -> {
                EntityType<?> type = byId(HOOLEER);
                if (type != null) {
                    out.add(type);
                }
            }
            case PLUS_SOULS -> pick(out, pool(ModKeys.PLUS_SOULS), CombatStats.SUMMON_PLUS_SOULS, random);
        }
        return out;
    }

    /** Every entity type of the tag that may be summoned (no Espada, no named bosses or NPCs). */
    private static List<EntityType<?>> pool(TagKey<EntityType<?>> tag) {
        List<EntityType<?>> pool = new ArrayList<>();
        for (Holder<EntityType<?>> holder : BuiltInRegistries.ENTITY_TYPE.getTagOrEmpty(tag)) {
            Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(holder.value());
            if (id != null && (NOT_SUMMONED.contains(id.getPath()) || id.getPath().startsWith(ESPADA_PREFIX))) {
                continue;
            }
            pool.add(holder.value());
        }
        return pool;
    }

    private static void pick(List<EntityType<?>> out, List<EntityType<?>> pool, int count, RandomSource random) {
        if (pool.isEmpty()) {
            return;
        }
        for (int i = 0; i < count; i++) {
            out.add(pool.get(random.nextInt(pool.size())));
        }
    }

    private static @Nullable EntityType<?> byId(Identifier id) {
        return BuiltInRegistries.ENTITY_TYPE.getOptional(id).orElse(null);
    }

    // ------------------------------------------------------------------ the summoning itself

    /** The rising column over the brazier while the summons gather. */
    private static void column(ServerLevel level, BlockPos pos) {
        Vec3 base = Vec3.atBottomCenterOf(pos).add(0, 1, 0);
        level.playSound(null, pos, SoundEvents.BEACON_ACTIVATE, SoundSource.BLOCKS, 1f, 0.6f);
        // Runs 60 ticks (SUMMON_DELAY_TICKS) and bursts just before the summons arrive.
        Vfx.play(level, base, VfxKind.SUMMON_COLUMN, Vec3.ZERO, 1f, COLUMN_COLOR);
    }

    private static void spawn(ServerLevel level, BlockPos centre, EntityType<?> type, ServerPlayer summoner, boolean hostile) {
        BlockPos at = spot(level, centre, type, level.getRandom());
        Entity entity = type.spawn(level, at, EntitySpawnReason.MOB_SUMMONED);
        if (entity == null) {
            return;
        }
        Vec3 where = entity.position();
        if (entity instanceof Mob mob) {
            mob.setPersistenceRequired();
            if (hostile && summoner.isAlive() && !summoner.isRemoved() && summoner.level() == level && !summoner.isCreative()
                    && !summoner.isSpectator()) {
                mob.setTarget(summoner);
            }
        }
        if (hostile) {
            Vfx.play(level, where, VfxKind.GARGANTA_OPEN, Vec3.ZERO, 1f, Vfx.DEFAULT_COLOR,
                    p -> com.bleachmod.core.SpiritPressure.perceives.test(p, entity));
            // Through the spirit's own playSound, so only players who perceive it hear the rip.
            entity.playSound(SoundEvents.WARDEN_SONIC_BOOM, 0.6f, 0.5f);
        } else {
            level.sendParticles(ParticleTypes.END_ROD, where.x, where.y + 1, where.z, 20, 0.3, 0.6, 0.3, 0.02);
            level.playSound(null, at, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 1f, 1.2f);
        }
    }

    /** A free spot about 4 blocks from the brazier with solid ground under it and room for the mob. */
    private static BlockPos spot(ServerLevel level, BlockPos centre, EntityType<?> type, RandomSource random) {
        BlockPos fallback = null;
        for (int attempt = 0; attempt < 16; attempt++) {
            double angle = random.nextDouble() * Math.PI * 2;
            int x = (int) Math.floor(centre.getX() + 0.5 + Math.cos(angle) * CombatStats.SUMMON_DISTANCE);
            int z = (int) Math.floor(centre.getZ() + 0.5 + Math.sin(angle) * CombatStats.SUMMON_DISTANCE);
            for (int dy = 3; dy >= -4; dy--) {
                BlockPos pos = new BlockPos(x, centre.getY() + dy, z);
                if (!standable(level, pos)) {
                    continue;
                }
                if (level.noCollision(type.getSpawnAABB(x + 0.5, pos.getY(), z + 0.5))) {
                    return pos;
                }
                if (fallback == null) {
                    fallback = pos;
                }
                break;
            }
        }
        return fallback != null ? fallback : centre.above();
    }

    private static boolean standable(ServerLevel level, BlockPos pos) {
        BlockPos below = pos.below();
        return level.getBlockState(below).isFaceSturdy(level, below, Direction.UP)
                && level.getBlockState(pos).getCollisionShape(level, pos).isEmpty() && level.getFluidState(pos).isEmpty()
                && level.getBlockState(pos.above()).getCollisionShape(level, pos.above()).isEmpty();
    }

    private Summoning() {
    }
}
