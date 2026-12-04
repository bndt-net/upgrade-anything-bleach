package com.bleachmod.core;

import java.util.Collection;
import java.util.Comparator;
import java.util.List;

import com.bleachmod.charm.Charms;
import com.bleachmod.combat.SoulAffinity;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/**
 * Operator-only test commands:
 * {@code /bleach info}, {@code /bleach level <n>}, {@code /bleach stage <0-4>}, {@code /bleach refill}, {@code /bleach reset},
 * {@code /bleach rank <0-6>}, {@code /bleach path <none|soul_reaper|quincy|fullbringer|undecided>}, {@code /bleach pressure},
 * {@code /bleach spirit <id>}, {@code /bleach charms clear [targets]}, {@code /bleach skills reset [player]}.
 */
public final class BleachCommands {
    public static void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("bleach")
                .requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .then(Commands.literal("info").executes(BleachCommands::info))
                .then(Commands.literal("refill").executes(ctx -> update(ctx, d -> d.withReiatsu(Float.MAX_VALUE))))
                .then(Commands.literal("reset").executes(ctx -> update(ctx, d -> SoulData.DEFAULT)))
                .then(Commands.literal("level").then(Commands.argument("level", IntegerArgumentType.integer(0, Progression.MAX_LEVEL))
                        .executes(ctx -> update(ctx, d -> soulReaper(d).withLevel(IntegerArgumentType.getInteger(ctx, "level")).withXp(0)))))
                .then(Commands.literal("stage").then(Commands.argument("stage", IntegerArgumentType.integer(Stage.HUMAN, Stage.VISORED))
                        .executes(ctx -> update(ctx, d -> forStage(d, IntegerArgumentType.getInteger(ctx, "stage"))))))
                .then(Commands.literal("rank").then(Commands.argument("rank", IntegerArgumentType.integer(0, SoulData.MAX_RANK))
                        .executes(BleachCommands::rank)))
                .then(pathCommand())
                .then(Commands.literal("pressure").executes(BleachCommands::pressure))
                .then(Commands.literal("charms").then(Commands.literal("clear")
                        .executes(ctx -> clearCharms(ctx, List.of(ctx.getSource().getPlayerOrException())))
                        .then(Commands.argument("targets", EntityArgument.players())
                                .executes(ctx -> clearCharms(ctx, EntityArgument.getPlayers(ctx, "targets"))))))
                .then(Commands.literal("skills").then(Commands.literal("reset")
                        .executes(ctx -> resetSkills(ctx, List.of(ctx.getSource().getPlayerOrException())))
                        .then(Commands.argument("player", EntityArgument.players())
                                .executes(ctx -> resetSkills(ctx, EntityArgument.getPlayers(ctx, "player"))))))
                .then(Commands.literal("spirit").then(Commands.argument("id", StringArgumentType.word())
                        .suggests((ctx, builder) -> SharedSuggestionProvider.suggest(SoulAffinity.spiritIds(), builder))
                        .executes(BleachCommands::spirit))));
    }

    private static LiteralArgumentBuilder<CommandSourceStack> pathCommand() {
        LiteralArgumentBuilder<CommandSourceStack> node = Commands.literal("path");
        for (int path = SoulData.PATH_NONE; path <= SoulData.PATH_FULLBRINGER; path++) {
            int chosen = path;
            node.then(Commands.literal(Progression.PATH_KEYS[path]).executes(ctx -> update(ctx, d -> forPath(d, chosen))));
        }
        node.then(Commands.literal("undecided").executes(ctx -> update(ctx, BleachCommands::undecided)));
        return node;
    }

    /**
     * Awakened with no discipline, as the pack's Awaken screen leaves a player: stage 1, no path, no forms, level kept.
     * The stored rank is kept and counts for nothing until a Soul Reaper holds it.
     */
    private static SoulData undecided(SoulData data) {
        return data.withPath(SoulData.PATH_NONE).withStage(Stage.SOUL_REAPER).withRelease(0).withMasked(false)
                .withFlag(SoulData.FLAG_UNDECIDED);
    }

    /**
     * Puts the player on a path directly. "none" makes them human again (level kept). Changing path drops forms and rank.
     * Either way the player is no longer undecided ({@code withPath} clears it).
     */
    private static SoulData forPath(SoulData data, int path) {
        if (path == SoulData.PATH_NONE) {
            return data.withPath(path).withStage(Stage.HUMAN).withRelease(0).withMasked(false).withRank(0);
        }
        SoulData result = data.withPath(path).withStage(Math.max(data.stage(), Stage.SOUL_REAPER));
        if (Progression.effectivePath(data) != path) {
            result = result.withRelease(0).withMasked(false);
        }
        if (path != SoulData.PATH_SOUL_REAPER) {
            result = result.withRank(0);
        }
        return result.withStage(Math.min(result.stage(), Progression.maxStage(result)));
    }

    private static int rank(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        int rank = IntegerArgumentType.getInteger(ctx, "rank");
        if (!Progression.setRank(player, rank, true) && Progression.rank(player) != rank) {
            ctx.getSource().sendFailure(Component.translatable("commands.bleachmod.rank_refused"));
            return 0;
        }
        Progression.applyAttributes(player, Progression.get(player));
        return info(ctx);
    }

    private static int pressure(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        ctx.getSource().sendSuccess(() -> Component.translatable("commands.bleachmod.pressure_self",
                SpiritPressure.rating(player), SpiritPressure.pressedLevel(player),
                Component.translatable(SpiritPressure.suppressed(player) ? "commands.bleachmod.yes" : "commands.bleachmod.no")), false);
        ctx.getSource().sendSuccess(() -> Component.translatable("commands.bleachmod.pressure_sense", SpiritPressure.latent(player),
                Component.translatable(SpiritPressure.noticeable(player) ? "commands.bleachmod.yes" : "commands.bleachmod.no")), false);
        double range = SpiritPressure.LIST_RANGE;
        List<LivingEntity> near = player.level().getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range),
                        e -> e != player && e.isAlive() && player.distanceToSqr(e) <= range * range);
        if (near.isEmpty()) {
            ctx.getSource().sendSuccess(() -> Component.translatable("commands.bleachmod.pressure_none"), false);
            return 1;
        }
        near.sort(Comparator.comparingDouble(player::distanceToSqr));
        for (LivingEntity e : near) {
            ctx.getSource().sendSuccess(() -> Component.translatable("commands.bleachmod.pressure_entry",
                    e.getDisplayName(), SpiritPressure.rating(e), Math.round(Math.sqrt(player.distanceToSqr(e)))), false);
        }
        return near.size();
    }

    private static int clearCharms(CommandContext<CommandSourceStack> ctx, Collection<ServerPlayer> targets) {
        int total = 0;
        for (ServerPlayer target : targets) {
            int removed = Charms.clear(target);
            total += removed;
            ctx.getSource().sendSuccess(() -> Component.translatable("commands.bleachmod.charms_cleared", removed, target.getDisplayName()), true);
        }
        return total;
    }

    /** Wipes the targets' skill trees for free (every point refunded). */
    private static int resetSkills(CommandContext<CommandSourceStack> ctx, Collection<ServerPlayer> targets) {
        for (ServerPlayer target : targets) {
            com.bleachmod.skill.Skills.reset(target);
            ctx.getSource().sendSuccess(() -> Component.translatable("commands.bleachmod.skills_reset", target.getDisplayName()), true);
        }
        return targets.size();
    }

    private static int spirit(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        String id = StringArgumentType.getString(ctx, "id");
        if (!SoulAffinity.setSpirit(player, id)) {
            ctx.getSource().sendFailure(Component.translatable("commands.bleachmod.spirit_failed", id));
            return 0;
        }
        ctx.getSource().sendSuccess(() -> Component.translatable("commands.bleachmod.spirit_set", id), false);
        return 1;
    }

    private static SoulData soulReaper(SoulData data) {
        return data.isAwakened() ? data : data.withStage(Stage.SOUL_REAPER);
    }

    /**
     * Sets a stage directly, raising the level and flags to whatever that stage normally needs. A player with no
     * discipline yet who is set above stage 1 becomes a Soul Reaper, as a Human set to any stage always has.
     */
    private static SoulData forStage(SoulData data, int stage) {
        if (stage == Stage.HUMAN) {
            return SoulData.DEFAULT;
        }
        if (data.isUndecided() && stage > Stage.SOUL_REAPER) {
            data = data.withPath(SoulData.PATH_SOUL_REAPER);
        }
        SoulData result = data.withStage(Math.min(stage, Progression.maxStage(data))).withLevel(Math.max(data.level(), Stage.LEVEL_REQUIRED[stage]));
        if (stage >= Stage.SHIKAI) {
            result = result.withFlag(SoulData.FLAG_JINZEN);
        }
        if (stage >= Stage.BANKAI) {
            result = result.withFlag(SoulData.FLAG_VASTO_SLAIN);
        }
        if (stage >= Stage.VISORED) {
            result = result.withFlag(SoulData.FLAG_INNER_HOLLOW);
        }
        if (stage < Stage.BANKAI && result.release() == 2 || stage < Stage.SHIKAI) {
            result = result.withRelease(0);
        }
        if (stage < Stage.VISORED) {
            result = result.withMasked(false);
        }
        return result;
    }

    private interface Change {
        SoulData apply(SoulData data);
    }

    private static int update(CommandContext<CommandSourceStack> ctx, Change change) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        SoulData data = change.apply(Progression.get(player));
        float max = Progression.maxReiatsu(player, data);
        data = data.withReiatsu(Math.min(Math.max(data.reiatsu(), 0f), max));
        if (data.reiatsu() == 0f) {
            data = data.withReiatsu(max);
        }
        Progression.set(player, data);
        Progression.applyAttributes(player, data);
        return info(ctx);
    }

    private static int info(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        SoulData d = Progression.get(player);
        ctx.getSource().sendSuccess(() -> Component.translatable("commands.bleachmod.info",
                Component.translatable(Progression.pathKey(d)),
                Component.translatable(Progression.rankKey(Progression.effectiveRank(d))),
                Component.translatable(Progression.stageKey(d)), d.level(), d.xp(), Progression.xpToNext(d.level()),
                Math.round(d.reiatsu()), Math.round(Progression.maxReiatsu(player))), false);
        return 1;
    }

    private BleachCommands() {
    }
}
