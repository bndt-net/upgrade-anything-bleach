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
 * {@code /bleach rank <0-6>}, {@code /bleach path <none|soul_reaper|quincy|fullbringer|hollow|undecided>}, {@code /bleach pressure},
 * {@code /bleach spirit <id>}, {@code /bleach charms clear [targets]}, {@code /bleach skills reset [player]},
 * {@code /bleach skills bonus <points>}.
 *
 * <p>The commands that move a player between paths ({@code path}, {@code reset}, {@code stage 0}, and {@code level} or
 * {@code stage} used by a Human) go through {@link Progression#changePath}, so the path's items, forms and skill tree
 * change with it exactly as a change of role does in play.
 */
public final class BleachCommands {
    /** Highest bonus {@code /bleach skills bonus} sets (a test command; Awakening Insights have no cap). */
    private static final int MAX_BONUS_POINTS = 1000;

    public static void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("bleach")
                .requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .then(Commands.literal("info").executes(BleachCommands::info))
                .then(Commands.literal("refill").executes(ctx -> update(ctx, d -> d.withReiatsu(Float.MAX_VALUE))))
                .then(Commands.literal("reset").executes(ctx -> human(ctx, true)))
                .then(Commands.literal("level").then(Commands.argument("level", IntegerArgumentType.integer(0, Progression.MAX_LEVEL))
                        .executes(ctx -> update(awakened(ctx), d -> d.withLevel(IntegerArgumentType.getInteger(ctx, "level")).withXp(0)))))
                .then(Commands.literal("stage").then(Commands.argument("stage", IntegerArgumentType.integer(Stage.HUMAN, Stage.VISORED))
                        .executes(ctx -> stage(ctx, IntegerArgumentType.getInteger(ctx, "stage")))))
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
                                .executes(ctx -> resetSkills(ctx, EntityArgument.getPlayers(ctx, "player")))))
                        // Sets the bonus skill points (SoulData.bonusSkillPoints); a lower bonus that no longer
                        // covers the spent points wipes the tree in update(), as a lowered level does.
                        .then(Commands.literal("bonus").then(Commands.argument("points", IntegerArgumentType.integer(0, MAX_BONUS_POINTS))
                                .executes(ctx -> update(ctx, d -> d.withBonusSkillPoints(IntegerArgumentType.getInteger(ctx, "points")))))))
                .then(Commands.literal("spirit").then(Commands.argument("id", StringArgumentType.word())
                        .suggests((ctx, builder) -> SharedSuggestionProvider.suggest(SoulAffinity.spiritIds(), builder))
                        .executes(BleachCommands::spirit))));
    }

    private static LiteralArgumentBuilder<CommandSourceStack> pathCommand() {
        LiteralArgumentBuilder<CommandSourceStack> node = Commands.literal("path");
        for (int path = SoulData.PATH_NONE; path <= SoulData.MAX_PATH; path++) {
            int chosen = path;
            node.then(Commands.literal(Progression.PATH_KEYS[path]).executes(ctx -> path(ctx, chosen)));
        }
        node.then(Commands.literal("undecided").executes(BleachCommands::undecided));
        return node;
    }

    /**
     * Puts the player on a path through {@link Progression#changePath}, the one rule for a change of role: the old
     * path's items are taken, forms, sword unlocks and the skill tree go, the new path starts at stage 1 with its
     * starter; "none" makes them Human (level kept). Raise the stage afterwards with {@code /bleach stage}. Asking for
     * the path the player is already on changes nothing but hands a missing starter over again.
     */
    private static int path(CommandContext<CommandSourceStack> ctx, int path) throws CommandSyntaxException {
        Progression.changePath(ctx.getSource().getPlayerOrException(), path);
        return info(ctx);
    }

    /**
     * {@code /bleach reset} and {@code /bleach stage 0}: a Human with no path, the old path's items, forms and skill
     * tree gone as {@code /bleach path none} takes them. {@code wipe} also clears spirit level, XP and every flag.
     */
    private static int human(CommandContext<CommandSourceStack> ctx, boolean wipe) throws CommandSyntaxException {
        Progression.changePath(ctx.getSource().getPlayerOrException(), SoulData.PATH_NONE);
        return wipe ? update(ctx, d -> SoulData.DEFAULT) : info(ctx);
    }

    /**
     * Before a command raises a Human's level or stage: they become a Soul Reaper the normal way first (stage 1 and a
     * bound Asauchi), not an awakened soul with no sword. Anyone already awakened is left as they are.
     */
    private static CommandContext<CommandSourceStack> awakened(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        if (!Progression.get(player).isAwakened()) {
            Progression.changePath(player, SoulData.PATH_SOUL_REAPER);
        }
        return ctx;
    }

    private static int stage(CommandContext<CommandSourceStack> ctx, int stage) throws CommandSyntaxException {
        if (stage == Stage.HUMAN) {
            return human(ctx, true);
        }
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        if (Progression.get(player).isUndecided() && stage > Stage.SOUL_REAPER) {
            Progression.changePath(player, SoulData.PATH_SOUL_REAPER); // a stage above 1 needs a discipline
        }
        return update(awakened(ctx), d -> forStage(d, stage));
    }

    /** {@code /bleach path undecided}: {@link #undecided(SoulData)}, and what the path they leave takes with it. */
    private static int undecided(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        int old = Progression.path(player);
        int result = update(ctx, BleachCommands::undecided);
        Progression.shed(player, old);
        return result;
    }

    /**
     * Awakened with no discipline, as the pack's Awaken screen leaves a player: stage 1, no path, no forms, level kept.
     * The stored rank is kept and counts for nothing until a Soul Reaper holds it.
     */
    private static SoulData undecided(SoulData data) {
        return data.withPath(SoulData.PATH_NONE).withStage(Stage.SOUL_REAPER).withRelease(0).withMasked(false)
                .withoutFlag(SoulData.FLAG_JINZEN | SoulData.FLAG_VASTO_SLAIN).withFlag(SoulData.FLAG_UNDECIDED);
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

    /**
     * Sets a stage (1 or higher) directly for an awakened player, raising the level and flags to whatever that stage
     * normally needs. {@link #stage} has already made a Human, or an undecided player set above stage 1, a Soul Reaper.
     */
    private static SoulData forStage(SoulData data, int stage) {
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
        // A lowered level or stage earns fewer skill points than are spent: the tree is wiped (refunded), never left negative.
        if (com.bleachmod.skill.Skills.pointsFree(player) < 0) {
            com.bleachmod.skill.Skills.reset(player);
        }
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
