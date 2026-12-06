package com.bleachmod.structure;

import java.util.function.Consumer;

import com.bleachmod.core.ModKeys;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * A locator talisman for one of the three one-per-world sites ({@link UniqueSites}): used in the site's own dimension it
 * names the way there in the action bar (distance, compass point, and for the Royal Palace the height) and draws a short
 * trail of coloured dust toward it, seen only by the holder; anywhere else it says where it stirs and does nothing. Not
 * used up; a short cooldown ({@link #COOLDOWN_TICKS}). Everything is worked out on the server from the fixed site
 * positions, so it costs no structure search.
 */
public class SiteTalismanItem extends Item {
    /** Cooldown after a reading: 2 seconds. */
    static final int COOLDOWN_TICKS = 40;
    /** Length of the dust trail in blocks, and dust specks per block. */
    static final int TRAIL_BLOCKS = 10, TRAIL_PER_BLOCK = 3;
    /** Below this height (Y) a visitor is not on the Royal Palace, however close they stand under it. */
    static final int PALACE_BAND_Y = 230;
    private static final String[] DIRECTIONS = {"s", "sw", "w", "nw", "n", "ne", "e", "se"};

    /** The site a talisman leads to: its id (lang key {@code structure.bleachmod.<id>}), dimension, dust colour and size. */
    public enum Target {
        SEIREITEI("seireitei", 0xE8742A, 120),
        ROYAL_PALACE("royal_palace", 0xF2C94C, 120),
        LAS_NOCHES("las_noches", 0x58D8C8, 100);

        public final String site;
        final int color;
        /** Within this many blocks (horizontally) of the middle the holder is already there. */
        final int there;

        Target(String site, int color, int there) {
            this.site = site;
            this.color = color;
            this.there = there;
        }

        public ResourceKey<Level> dimension() {
            return UniqueSites.dimensionOf(site);
        }

        /** The point the talisman leads to: the site's middle, or the palace landing (Y matters only for the palace). */
        BlockPos goal() {
            return switch (this) {
                case SEIREITEI -> UniqueSites.SEIREITEI;
                case ROYAL_PALACE -> UniqueSites.PALACE_LANDING;
                case LAS_NOCHES -> UniqueSites.LAS_NOCHES;
            };
        }
    }

    final Target target;

    public SiteTalismanItem(Target target, Properties properties) {
        super(properties);
        this.target = target;
    }

    /**
     * Null when the talisman works in {@code here}; otherwise the action-bar refusal ("This talisman stirs only in Soul
     * Society."). Public for the game test.
     */
    public static Component refusal(Target target, ResourceKey<Level> here) {
        if (here == target.dimension()) return null;
        return Component.translatable("message.bleachmod.talisman.elsewhere", dimensionName(target.dimension()));
    }

    static Component dimensionName(ResourceKey<Level> dimension) {
        return Component.translatable(dimension == ModKeys.HUECO_MUNDO ? "message.bleachmod.talisman.dim.hueco_mundo"
                : "message.bleachmod.talisman.dim.soul_society");
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(level instanceof ServerLevel server) || !(player instanceof ServerPlayer holder)) return InteractionResult.SUCCESS;
        ItemStack stack = player.getItemInHand(hand);
        Component name = Component.translatable("structure.bleachmod." + target.site);
        Component refused = refusal(target, server.dimension());
        if (refused != null) {
            holder.sendOverlayMessage(refused.copy().withStyle(ChatFormatting.GRAY));
            return InteractionResult.FAIL;
        }
        player.getCooldowns().addCooldown(stack, COOLDOWN_TICKS);
        BlockPos goal = target.goal();
        Vec3 flat = new Vec3(goal.getX() + 0.5 - player.getX(), 0, goal.getZ() + 0.5 - player.getZ());
        int distance = (int) Math.round(flat.length());
        boolean palace = target == Target.ROYAL_PALACE;
        int up = palace ? (int) Math.round(goal.getY() - player.getY()) : 0;
        if (distance <= target.there && (!palace || player.getY() >= PALACE_BAND_Y)) {
            holder.sendOverlayMessage(Component.translatable("message.bleachmod.talisman.here", name));
            level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, player.getSoundSource(), 0.8f, 1.2f);
            return InteractionResult.SUCCESS_SERVER;
        }
        Component dir = Component.translatable("message.bleachmod.talisman.dir." + direction(flat));
        Component text = palace && up > 0
                ? Component.translatable("message.bleachmod.talisman.found_up", name, distance, dir, up)
                : Component.translatable("message.bleachmod.talisman.found", name, distance, dir);
        holder.sendOverlayMessage(text);
        Vec3 toward = palace ? new Vec3(flat.x, goal.getY() - player.getEyeY(), flat.z) : flat;
        if (toward.lengthSqr() > 1.0E-4) trail(server, holder, toward, target.color);
        level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, player.getSoundSource(), 0.8f, 0.7f);
        return InteractionResult.SUCCESS_SERVER;
    }

    /** Eight-way compass point of a horizontal offset (Minecraft: +z is south). */
    static String direction(Vec3 to) {
        double angle = Math.toDegrees(Math.atan2(-to.x, to.z));
        int index = (int) Math.floorMod(Math.round(angle / 45.0), 8);
        return DIRECTIONS[index];
    }

    /** A drifting line of the site's colour from the holder's chest toward the site, seen only by the holder. */
    private static void trail(ServerLevel level, ServerPlayer player, Vec3 toward, int color) {
        Vec3 dir = toward.normalize();
        DustParticleOptions dust = new DustParticleOptions(color, 1.1f);
        Vec3 start = player.position().add(0, 1.2, 0);
        for (int i = 1; i <= TRAIL_BLOCKS * TRAIL_PER_BLOCK; i++) {
            double t = i / (double) TRAIL_PER_BLOCK;
            Vec3 at = start.add(dir.scale(t)).add(0, Math.sin(t * 1.1) * 0.2, 0);
            level.sendParticles(player, dust, true, false, at.x, at.y, at.z, 1, 0, 0, 0, 0);
        }
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        super.appendHoverText(stack, context, display, builder, flag);
        builder.accept(Component.translatable("item.bleachmod.site_talisman.tooltip", Component.translatable("structure.bleachmod." + target.site),
                dimensionName(target.dimension())).withStyle(ChatFormatting.GRAY));
    }
}
