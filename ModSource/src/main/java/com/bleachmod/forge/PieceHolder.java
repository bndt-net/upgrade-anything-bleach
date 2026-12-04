package com.bleachmod.forge;

import net.minecraft.world.item.ItemStack;

/** A station that holds one workpiece and shows it ({@code forge.client.PieceRenderer}). */
public interface PieceHolder {
    ItemStack piece();

    /** Draw the piece glowing (full bright). */
    boolean pieceGlowing();

    /** Height of the piece above the block's floor, in blocks. */
    float pieceHeight();
}
