package com.bleachmod.goods;

import java.util.Locale;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.component.DataComponents;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.BlockItemStateProperties;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;

/**
 * Keyed Hollow Bait (Design/Expansion.md 23.3): plain bait keyed to one ordinary Hollow kind by its mask trophy or a
 * scent. The kind is the block state {@code kind}, carried on the item by the vanilla block-state component (set by
 * the recipes, kept by the loot table). An unkeyed one ({@code any}) calls a random ordinary Hollow.
 */
public class KeyedBaitBlock extends LureBaitBlock {
    /** The ordinary kinds (Entity lane ids). */
    public enum Kind implements StringRepresentable {
        ANY, FISHBONE_D, HEXAPODUS, ACIDWIRE, SHRIEKER, GRAND_FISHER;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    public static final EnumProperty<Kind> KIND = EnumProperty.create("kind", Kind.class);

    public KeyedBaitBlock(Properties properties) {
        super(properties, Lure.KEYED);
        registerDefaultState(this.stateDefinition.any().setValue(KIND, Kind.ANY));
    }

    @Override
    protected @Nullable EntityType<?> choose(BlockState state, RandomSource random) {
        Kind kind = state.getValue(KIND);
        if (kind == Kind.ANY) {
            return anyOrdinary(random);
        }
        EntityType<?> type = byId(kind.getSerializedName());
        return type != null ? type : anyOrdinary(random);
    }

    @Override
    protected ItemStack asItem(BlockState state) {
        ItemStack stack = new ItemStack(this);
        if (state.getValue(KIND) != Kind.ANY) {
            stack.set(DataComponents.BLOCK_STATE, BlockItemStateProperties.EMPTY.with(KIND, state));
        }
        return stack;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(KIND);
    }
}
