package com.bleachmod.combat;

import java.util.function.Consumer;

import org.jspecify.annotations.Nullable;

import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.phys.Vec3;

/**
 * The grown sword in one of its three forms, for one {@link ZanpakutoSpirit}. Release swaps the held stack between the
 * forms (see {@link Abilities}), keeping every component (owner, spirit, enchantments, Jinzen time).
 */
public class ZanpakutoItem extends BladeItem {
    public static final int SEALED = 0;
    public static final int SHIKAI = 1;
    public static final int BANKAI = 2;

    /** Where on the target the slash effect is drawn: chest height, as a fraction of its height. */
    private static final double SLASH_HEIGHT = 0.65;

    private final int form;
    private final ZanpakutoSpirit spirit;

    public ZanpakutoItem(Properties properties, int form, ZanpakutoSpirit spirit) {
        super(properties);
        this.form = form;
        this.spirit = spirit;
    }

    /** 0 sealed, 1 Shikai, 2 Bankai; matches {@code SoulData.release}. */
    public int form() {
        return form;
    }

    /** The form of a sword stack, or -1 if it is not a grown Zanpakuto. */
    public static int formOf(ItemStack stack) {
        return stack.getItem() instanceof ZanpakutoItem sword ? sword.form : -1;
    }

    /**
     * The spirit of a grown sword: the one stored on the stack, else the item's own (so a sealed sword made before
     * spirits existed is Zangetsu). Null if the stack is not a grown Zanpakuto.
     */
    public static @Nullable ZanpakutoSpirit spiritOf(ItemStack stack) {
        if (!(stack.getItem() instanceof ZanpakutoItem sword)) {
            return null;
        }
        ZanpakutoSpirit stored = ZanpakutoSpirit.byId(stack.get(CombatComponents.SPIRIT.get()));
        return stored != null ? stored : sword.spirit;
    }

    @Override
    protected boolean allowsJinzen() {
        return form == SEALED;
    }

    @Override
    public void postHurtEnemy(ItemStack stack, LivingEntity mob, LivingEntity attacker) {
        super.postHurtEnemy(stack, mob, attacker);
        if (attacker instanceof ServerPlayer player) {
            FormEffects.onMeleeHit(player, mob);
            ZanpakutoSpirit s = spiritOf(stack);
            Vfx.play(player.level(), new Vec3(mob.getX(), mob.getY(SLASH_HEIGHT), mob.getZ()), VfxKind.SLASH, player.getLookAngle(), 1f,
                    s != null ? s.color() : Vfx.DEFAULT_COLOR);
        }
    }

    @Override
    @SuppressWarnings("deprecation")
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> builder, TooltipFlag flag) {
        if (form == SEALED) {
            int seconds = Math.min(stack.getOrDefault(CombatComponents.JINZEN_SECONDS.get(), 0), CombatStats.JINZEN_SECONDS_FOR_FLAG);
            builder.accept(Component.translatable("tooltip.bleachmod.jinzen_time", seconds, CombatStats.JINZEN_SECONDS_FOR_FLAG)
                    .withStyle(ChatFormatting.GRAY));
            builder.accept(Component.translatable("tooltip.bleachmod.jinzen_hint").withStyle(ChatFormatting.DARK_GRAY));
        }
        ZanpakutoSpirit s = spiritOf(stack);
        ZanpakutoSpirit.Form released = s == null ? null : s.form(form);
        if (released != null) {
            builder.accept(Component.translatable("tooltip.bleachmod.special", Component.translatable(released.special().nameKey()))
                    .withStyle(ChatFormatting.AQUA));
            if (released.sneak() != null) {
                builder.accept(Component.translatable("tooltip.bleachmod.sneak_special", Component.translatable(released.sneak().nameKey()))
                        .withStyle(ChatFormatting.AQUA));
            }
        }
        builder.accept(Component.translatable("tooltip.bleachmod.release_hint").withStyle(ChatFormatting.DARK_GRAY));
    }
}
