package com.bleachmod.entity;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * The surviving Soul Reaper of a lost expedition camp (Design/Expansion.md 21.2), placed by the Structure lane by id
 * {@code bleachmod:expedition_survivor}. Cannot be hurt. Trades water and food for Soul Society goods, and the first
 * time each player talks to him he hands over a note with the coordinates of Las Noches.
 */
public class SurvivorEntity extends TraderEntity {
    public static final String ID = "expedition_survivor";
    public static final float WIDTH = 0.6f, HEIGHT = 1.9f;

    /** Water and food in, Soul Society goods out. Bare ids are bleachmod:. */
    public static final List<Trade> TRADES = List.of(
            Trade.of("water_jug", 1, "spirit_thread", 3, 6),
            Trade.of("onigiri", 2, "bandage", 3, 6),
            Trade.of("minecraft:bread", 3, "bandage", 2, 6),
            Trade.of("bento", 1, "healing_salve", 1, 3),
            Trade.of("miso_soup", 1, "spirit_paper", 4, 4),
            Trade.of("minecraft:cooked_beef", 2, "soul_candy", 1, 4),
            Trade.of("water_jug", 2, "minecraft:bread", 2, "reishi_crystal", 2, 3),
            Trade.of("sake_gourd", 1, "recall_talisman", 1, 1));

    /** Players who already got the Las Noches note. */
    private final Set<UUID> noted = new HashSet<>();

    public SurvivorEntity(EntityType<? extends SurvivorEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected List<Trade> trades() {
        return TRADES;
    }

    @Override
    protected boolean onTalk(ServerPlayer player) {
        if (this.noted.add(player.getUUID()) && level() instanceof ServerLevel level) {
            BlockPos castle = Notes.locate(level, "las_noches", blockPosition());
            player.sendSystemMessage(Component.translatable("message.bleachmod.survivor.greet").withStyle(ChatFormatting.GRAY));
            if (castle != null) {
                ItemStack note = Notes.note(Component.translatable("item.bleachmod.las_noches_note"),
                        Component.translatable("item.bleachmod.las_noches_note.line", castle.getX(), castle.getZ()),
                        Component.translatable("item.bleachmod.las_noches_note.signed"));
                if (!player.getInventory().add(note) && !note.isEmpty()) player.spawnAtLocation(level, note);
            } else {
                player.sendSystemMessage(Component.translatable("message.bleachmod.survivor.lost").withStyle(ChatFormatting.GRAY));
            }
        }
        return true;
    }

    @Override
    public String modelKey() {
        return ID;
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.store("bleachmod_noted", UUIDUtil.CODEC_SET, this.noted);
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.noted.clear();
        input.read("bleachmod_noted", UUIDUtil.CODEC_SET).ifPresent(this.noted::addAll);
    }
}
