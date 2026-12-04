package com.bleachmod.combat;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.function.Consumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.phys.Vec3;

/**
 * Reiraku Compass (Design/Expansion.md section 9.3). Sneak + use cycles the structure it seeks among the
 * {@code #bleachmod:sites} that can generate in the current dimension. Use: a ribbon of particles toward the nearest one
 * and its distance; 30 s cooldown. The search radius is kept small ({@link CombatStats#COMPASS_SEARCH_CHUNKS}). In Hueco
 * Mundo it can also seek the nearest Reishi geode in loaded chunks. A Hooleer eye crafted onto it doubles both radii.
 */
public class ReirakuCompassItem extends ArtifactItem {
    private static final TagKey<Structure> SITES = TagKey.create(Registries.STRUCTURE, BleachMod.id("sites"));
    private static final int RIBBON_COLOR = 0xFF4A5A;
    private static final String[] DIRECTIONS = {"s", "sw", "w", "nw", "n", "ne", "e", "se"};
    /** The Reishi geode (World lane block), a pseudo-target offered in Hueco Mundo. Named by lang key structure.bleachmod.reishi_geode. */
    private static final Identifier GEODE = BleachMod.id("reishi_geode");

    public ReirakuCompassItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(level instanceof ServerLevel server) || !(player instanceof ServerPlayer serverPlayer)) {
            return InteractionResult.SUCCESS;
        }
        List<Identifier> here = targetsHere(server);
        if (here.isEmpty()) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.compass.nothing_here"));
            return InteractionResult.FAIL;
        }
        Identifier current = current(stack, here);
        if (player.isShiftKeyDown()) {
            int index = current == null ? -1 : here.indexOf(current);
            Identifier next = here.get((index + 1) % here.size());
            stack.set(CombatComponents.COMPASS_TARGET.get(), next.toString());
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.compass.target", name(next)));
            level.playSound(null, player.blockPosition(), SoundEvents.UI_CARTOGRAPHY_TABLE_TAKE_RESULT, player.getSoundSource(), 0.6f, 1.4f);
            return InteractionResult.SUCCESS_SERVER;
        }
        if (current == null) {
            current = here.get(0);
            stack.set(CombatComponents.COMPASS_TARGET.get(), current.toString());
        }
        player.getCooldowns().addCooldown(stack, CombatStats.COMPASS_COOLDOWN_TICKS);
        Component name = name(current);
        int reach = upgraded(stack) ? CombatStats.COMPASS_UPGRADE_MULTIPLIER : 1;
        BlockPos found;
        if (GEODE.equals(current)) {
            found = nearestGeode(server, player.blockPosition(), CombatStats.COMPASS_GEODE_RADIUS * reach);
        } else {
            Holder<Structure> structure = structure(server, current);
            found = structure == null ? null
                    : server.findNearestMapStructure(HolderSet.direct(structure), player.blockPosition(), CombatStats.COMPASS_SEARCH_CHUNKS * reach, false);
        }
        if (found == null) {
            serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.compass.not_found", name).withStyle(ChatFormatting.GRAY));
            return InteractionResult.SUCCESS_SERVER;
        }
        Vec3 to = new Vec3(found.getX() + 0.5 - player.getX(), 0, found.getZ() + 0.5 - player.getZ());
        int distance = (int) Math.round(to.length());
        if (to.lengthSqr() > 1.0E-4) {
            ribbon(server, serverPlayer, to);
        }
        serverPlayer.sendOverlayMessage(Component.translatable("message.bleachmod.compass.found", name, distance,
                Component.translatable("message.bleachmod.compass.dir." + direction(to))));
        level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, player.getSoundSource(), 0.8f, 0.8f);
        return InteractionResult.SUCCESS_SERVER;
    }

    static boolean upgraded(ItemStack stack) {
        return stack.getOrDefault(CombatComponents.COMPASS_UPGRADED.get(), false);
    }

    /** Everything the compass can seek here: the sites with a placement in this dimension (tag order), then in Hueco Mundo the Reishi geode. */
    private static List<Identifier> targetsHere(ServerLevel level) {
        List<Identifier> out = new ArrayList<>();
        for (Holder<Structure> holder : sitesHere(level)) {
            out.add(idOf(holder));
        }
        if (level.dimension() == ModKeys.HUECO_MUNDO && BuiltInRegistries.BLOCK.getValue(GEODE) != Blocks.AIR) {
            out.add(GEODE);
        }
        return out;
    }

    /** The sites that can generate in this dimension (they have a placement here), in tag order. */
    private static List<Holder<Structure>> sitesHere(ServerLevel level) {
        List<Holder<Structure>> out = new ArrayList<>();
        Optional<HolderSet.Named<Structure>> tag = level.registryAccess().lookupOrThrow(Registries.STRUCTURE).get(SITES);
        if (tag.isEmpty()) {
            return out;
        }
        for (Holder<Structure> holder : tag.get()) {
            if (!level.getChunkSource().getGeneratorState().getPlacementsForStructure(holder).isEmpty()) {
                out.add(holder);
            }
        }
        return out;
    }

    private static @Nullable Holder<Structure> structure(ServerLevel level, Identifier id) {
        for (Holder<Structure> holder : sitesHere(level)) {
            if (idOf(holder).equals(id)) {
                return holder;
            }
        }
        return null;
    }

    private static @Nullable Identifier current(ItemStack stack, List<Identifier> here) {
        String id = stack.get(CombatComponents.COMPASS_TARGET.get());
        if (id == null) {
            return null;
        }
        for (Identifier target : here) {
            if (target.toString().equals(id)) {
                return target;
            }
        }
        return null;
    }

    /**
     * The nearest Reishi geode block within {@code r} blocks in loaded chunks, or null. Chunk sections that cannot hold
     * the block ({@code maybeHas}) are skipped, so only the few sections with a geode are walked block by block.
     */
    private static @Nullable BlockPos nearestGeode(ServerLevel level, BlockPos center, int r) {
        Block geode = BuiltInRegistries.BLOCK.getValue(GEODE);
        if (geode == Blocks.AIR) {
            return null;
        }
        int minY = Math.max(center.getY() - r, level.getMinY());
        int maxY = Math.min(center.getY() + r, level.getMaxY());
        BlockPos best = null;
        long bestDist = (long) r * r + 1;
        for (int sx = (center.getX() - r) >> 4; sx <= (center.getX() + r) >> 4; sx++) {
            for (int sz = (center.getZ() - r) >> 4; sz <= (center.getZ() + r) >> 4; sz++) {
                if (!level.hasChunk(sx, sz)) {
                    continue;
                }
                LevelChunk chunk = level.getChunk(sx, sz);
                for (int sy = minY >> 4; sy <= maxY >> 4; sy++) {
                    LevelChunkSection section = chunk.getSection(level.getSectionIndexFromSectionY(sy));
                    if (section.hasOnlyAir() || !section.maybeHas(state -> state.is(geode))) {
                        continue;
                    }
                    int x0 = Math.max(center.getX() - r, sx << 4), x1 = Math.min(center.getX() + r, (sx << 4) + 15);
                    int y0 = Math.max(minY, sy << 4), y1 = Math.min(maxY, (sy << 4) + 15);
                    int z0 = Math.max(center.getZ() - r, sz << 4), z1 = Math.min(center.getZ() + r, (sz << 4) + 15);
                    for (int x = x0; x <= x1; x++) {
                        for (int y = y0; y <= y1; y++) {
                            for (int z = z0; z <= z1; z++) {
                                long dx = x - center.getX(), dy = y - center.getY(), dz = z - center.getZ();
                                long d = dx * dx + dy * dy + dz * dz;
                                if (d < bestDist && section.getBlockState(x & 15, y & 15, z & 15).is(geode)) {
                                    bestDist = d;
                                    best = new BlockPos(x, y, z);
                                }
                            }
                        }
                    }
                }
            }
        }
        return best;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        super.appendHoverText(stack, context, display, builder, flag);
        if (upgraded(stack)) {
            builder.accept(Component.translatable("item.bleachmod.reiraku_compass.upgraded").withStyle(ChatFormatting.DARK_AQUA));
        }
    }

    private static Identifier idOf(Holder<Structure> holder) {
        return holder.unwrapKey().map(ResourceKey::identifier).orElse(BleachMod.id("unknown"));
    }

    /** Lang key {@code structure.<namespace>.<path>}; falls back to the id written out. */
    static Component name(Identifier id) {
        String path = id.getPath();
        StringBuilder words = new StringBuilder();
        for (String word : path.split("_")) {
            if (!word.isEmpty()) {
                words.append(words.isEmpty() ? "" : " ").append(Character.toUpperCase(word.charAt(0))).append(word.substring(1));
            }
        }
        return Component.translatableWithFallback("structure." + id.getNamespace() + "." + path, words.toString());
    }

    /** Eight-way compass point of a horizontal offset (Minecraft: +z is south). */
    private static String direction(Vec3 to) {
        double angle = Math.toDegrees(Math.atan2(-to.x, to.z));
        int index = (int) Math.floorMod(Math.round(angle / 45.0), 8);
        return DIRECTIONS[index];
    }

    /** A red ribbon (the Reiraku) from the player's chest toward the target, seen only by the holder. */
    private static void ribbon(ServerLevel level, ServerPlayer player, Vec3 to) {
        Vec3 dir = to.normalize();
        DustParticleOptions dust = new DustParticleOptions(RIBBON_COLOR, 1.2f);
        Vec3 start = player.position().add(0, 1.1, 0);
        for (int i = 1; i <= CombatStats.COMPASS_RIBBON_LENGTH * 3; i++) {
            double t = i / 3.0;
            Vec3 at = start.add(dir.scale(t)).add(0, Math.sin(t * 1.3) * 0.25, 0);
            level.sendParticles(player, dust, true, false, at.x, at.y, at.z, 1, 0, 0, 0, 0);
        }
    }
}
