package com.bleachmod.devtest;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;

import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Relative;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.storage.LevelData;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/**
 * The showcase gallery command, game masters only. Registered as {@code /bleachtest} and merged into vanilla's
 * {@code /test} node (Brigadier merges same-name literals: vanilla's GameTest subcommands stay, bare {@code /test}
 * gains our gallery, and our subcommand names do not collide with vanilla's).
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class GalleryCommand {
    /** Builds closer than this to world spawn need {@code /test here confirm}. */
    private static final int SPAWN_SAFE_RADIUS = 64;
    private static final int CONFIRM_TICKS = 30 * 20;
    private static final int SHULKER_SLOTS = 27;

    private record Pending(GalleryPlan plan, long expires, boolean nearSpawn) {
    }

    private static final Map<UUID, Pending> PENDING = new HashMap<>();

    @SubscribeEvent
    public static void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(tree("bleachtest"));
        event.getDispatcher().register(tree("test"));
    }

    private static LiteralArgumentBuilder<CommandSourceStack> tree(String name) {
        LiteralArgumentBuilder<CommandSourceStack> root = Commands.literal(name)
                .requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .executes(ctx -> build(ctx, List.of()));
        for (String section : GalleryPlan.SECTIONS) {
            root.then(gm(section).executes(ctx -> build(ctx, List.of(section))));
        }
        return root
                .then(gm("clear").executes(GalleryCommand::clear))
                .then(gm("confirm").executes(ctx -> confirm(ctx, false)))
                .then(gm("here").then(gm("confirm").executes(ctx -> confirm(ctx, true))))
                .then(gm("tp").then(Commands.argument("section", StringArgumentType.word())
                        .suggests((c, b) -> SharedSuggestionProvider.suggest(sectionNames(), b))
                        .executes(GalleryCommand::teleport)))
                .then(gm("anim")
                        .then(gm("idle").executes(GalleryCommand::animIdle))
                        .then(gm("cycle").executes(GalleryCommand::animCycle))
                        .then(gm("stop").executes(GalleryCommand::animStop))
                        .then(Commands.argument("name", StringArgumentType.word())
                                .suggests((c, b) -> SharedSuggestionProvider.suggest(
                                        GalleryJobs.allAnimations(c.getSource().getServer(), playerId(c.getSource())), b))
                                .executes(GalleryCommand::animPlay)))
                .then(gm("vfx")
                        .then(gm("all").executes(GalleryCommand::vfxAll))
                        .then(gm("stop").executes(GalleryCommand::vfxStop))
                        .then(Commands.argument("kind", StringArgumentType.word())
                                .suggests((c, b) -> SharedSuggestionProvider.suggest(kindNames(), b))
                                .executes(GalleryCommand::vfxOne)))
                .then(gm("kit").executes(GalleryCommand::kit))
                .then(gm("player").then(Commands.argument("stage", IntegerArgumentType.integer(Stage.HUMAN, Stage.VISORED))
                        .then(Commands.argument("level", IntegerArgumentType.integer(0, Progression.MAX_LEVEL))
                                .executes(GalleryCommand::player))));
    }

    private static LiteralArgumentBuilder<CommandSourceStack> gm(String literal) {
        return Commands.literal(literal).requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS));
    }

    private static UUID playerId(CommandSourceStack source) {
        Entity e = source.getEntity();
        return e == null ? new UUID(0, 0) : e.getUUID();
    }

    private static List<String> sectionNames() {
        List<String> out = new ArrayList<>();
        out.add(GalleryPlan.SPAWN);
        out.addAll(GalleryPlan.SECTIONS);
        return out;
    }

    private static List<String> kindNames() {
        List<String> out = new ArrayList<>();
        for (VfxKind k : VfxKind.values()) {
            out.add(k.name().toLowerCase(Locale.ROOT));
        }
        return out;
    }

    private static net.minecraft.network.chat.MutableComponent msg(String key, Object... args) {
        return Component.translatable("message.bleachmod.devtest." + key, args);
    }

    // ------------------------------------------------------------------ build, confirm, clear

    private static int build(CommandContext<CommandSourceStack> ctx, List<String> sections) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        if (GalleryJobs.busy(player.getUUID())) {
            ctx.getSource().sendFailure(msg("busy"));
            return 0;
        }
        ServerLevel level = player.level();
        GalleryData data = GalleryData.get(ctx.getSource().getServer());
        GalleryPlan plan = GalleryPlan.create(level, player.blockPosition(), player.getDirection(), data.gallery(player.getUUID()), sections);
        BoundingBox area = plan.area();
        boolean nearSpawn = nearSpawn(level, area);
        player.sendSystemMessage(msg("warn_box", corner(area.minX(), area.minY(), area.minZ()), corner(area.maxX(), area.maxY(), area.maxZ()),
                area.getXSpan() + "x" + area.getYSpan() + "x" + area.getZSpan()).withStyle(ChatFormatting.GOLD));
        if (nearSpawn || !data.hasConfirmed(player.getUUID())) {
            PENDING.put(player.getUUID(), new Pending(plan, ctx.getSource().getServer().getTickCount() + CONFIRM_TICKS, nearSpawn));
            player.sendSystemMessage(msg(nearSpawn ? "spawn_needed" : "confirm_needed", SPAWN_SAFE_RADIUS).withStyle(ChatFormatting.YELLOW));
            return 1;
        }
        execute(player, plan);
        return 1;
    }

    private static String corner(int x, int y, int z) {
        return x + " " + y + " " + z;
    }

    private static boolean nearSpawn(ServerLevel level, BoundingBox area) {
        LevelData.RespawnData spawn = level.getRespawnData();
        if (!spawn.globalPos().dimension().equals(level.dimension())) {
            return false;
        }
        BlockPos s = spawn.globalPos().pos();
        int dx = Math.max(0, Math.max(area.minX() - s.getX(), s.getX() - area.maxX()));
        int dz = Math.max(0, Math.max(area.minZ() - s.getZ(), s.getZ() - area.maxZ()));
        return dx * dx + dz * dz < SPAWN_SAFE_RADIUS * SPAWN_SAFE_RADIUS;
    }

    private static int confirm(CommandContext<CommandSourceStack> ctx, boolean here) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        Pending pending = PENDING.get(player.getUUID());
        if (pending == null || ctx.getSource().getServer().getTickCount() > pending.expires()) {
            PENDING.remove(player.getUUID());
            ctx.getSource().sendFailure(msg("no_pending"));
            return 0;
        }
        if (pending.nearSpawn() && !here) {
            ctx.getSource().sendFailure(msg("pending_spawn"));
            return 0;
        }
        if (GalleryJobs.busy(player.getUUID())) {
            ctx.getSource().sendFailure(msg("busy"));
            return 0;
        }
        PENDING.remove(player.getUUID());
        GalleryData.get(ctx.getSource().getServer()).confirm(player.getUUID());
        execute(player, pending.plan());
        return 1;
    }

    /** Records the sections in saved data first (so their entities count as live), then queues clear and build steps. */
    private static void execute(ServerPlayer player, GalleryPlan plan) {
        GalleryData data = GalleryData.get(player.level().getServer());
        UUID id = player.getUUID();
        GalleryData.Gallery old = data.gallery(id);
        List<Steps.Task> tasks = new ArrayList<>();

        if (old != null) {
            Steps clearing = new Steps().label(msg("label_clear")).in(old.dimension());
            for (String name : plan.clear) {
                GalleryData.Section s = old.sections().get(name);
                if (s != null) {
                    GalleryPlan.clear(clearing, s.boxes());
                }
            }
            tasks.addAll(clearing.tasks);
        }
        GalleryData.Gallery gallery;
        if (old == null || plan.replaceAll) {
            gallery = new GalleryData.Gallery(player.level().dimension(), plan.frame.origin(), plan.frame.forward(), Map.of());
        } else {
            gallery = old;
            plan.clear.forEach(gallery.sections()::remove);
        }
        for (String name : plan.build) {
            GalleryPlan.Layout layout = plan.layouts.get(name);
            long run = ThreadLocalRandom.current().nextLong();
            List<BoundingBox> boxes = new ArrayList<>();
            // structures record their real boxes as they are placed; the rest record their planned box
            boxes.add(GalleryPlan.copy(layout.boxes().get(0)));
            GalleryData.Section section = new GalleryData.Section(name, run, boxes, layout.anchor(), layout.yaw(), layout.pads());
            gallery.sections().put(name, section);
            Steps steps = new Steps().run(run).label(GalleryPlan.section(name));
            layout.build(steps, section);
            tasks.addAll(steps.tasks);
        }
        data.putGallery(id, gallery);
        List<String> names = plan.build;
        player.sendSystemMessage(msg("started", tasks.size(), String.join(", ", names)));
        GalleryJobs.start(player, player.level().dimension(), tasks, msg("done", String.join(", ", names)));
    }

    private static int clear(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        GalleryData data = GalleryData.get(ctx.getSource().getServer());
        GalleryData.Gallery g = data.gallery(player.getUUID());
        if (g == null) {
            ctx.getSource().sendFailure(msg("no_gallery"));
            return 0;
        }
        GalleryJobs.cancel(player.getUUID());
        Steps steps = new Steps().label(msg("label_clear"));
        for (GalleryData.Section s : g.sections().values()) {
            GalleryPlan.clear(steps, s.boxes());
        }
        data.removeGallery(player.getUUID());
        GalleryJobs.start(player, g.dimension(), steps.tasks, msg("cleared"));
        player.sendSystemMessage(msg("clear_start"));
        return 1;
    }

    // ------------------------------------------------------------------ tp

    private static int teleport(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        String name = StringArgumentType.getString(ctx, "section");
        GalleryData.Gallery g = GalleryData.get(ctx.getSource().getServer()).gallery(player.getUUID());
        GalleryData.Section s = g == null ? null : g.sections().get(name);
        ServerLevel level = g == null ? null : ctx.getSource().getServer().getLevel(g.dimension());
        if (s == null || level == null) {
            ctx.getSource().sendFailure(msg("no_section", name));
            return 0;
        }
        BlockPos a = s.anchor();
        player.teleportTo(level, a.getX() + 0.5, a.getY(), a.getZ() + 0.5, Set.<Relative>of(), s.yaw(), 10f, true);
        ctx.getSource().sendSuccess(() -> msg("tp", GalleryPlan.section(name)), false);
        return 1;
    }

    // ------------------------------------------------------------------ vfx

    private static GalleryData.Gallery vfxGallery(CommandContext<CommandSourceStack> ctx, ServerPlayer player) {
        GalleryData.Gallery g = GalleryData.get(ctx.getSource().getServer()).gallery(player.getUUID());
        return g != null && g.sections().containsKey("vfx") ? g : null;
    }

    private static int vfxOne(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        String kindName = StringArgumentType.getString(ctx, "kind").toUpperCase(Locale.ROOT);
        VfxKind kind;
        try {
            kind = VfxKind.valueOf(kindName);
        } catch (IllegalArgumentException e) {
            ctx.getSource().sendFailure(msg("unknown_kind", kindName.toLowerCase(Locale.ROOT)));
            return 0;
        }
        GalleryData.Gallery g = vfxGallery(ctx, player);
        int played = 0;
        if (g != null) {
            ServerLevel level = ctx.getSource().getServer().getLevel(g.dimension());
            for (GalleryData.Pad pad : g.sections().get("vfx").pads()) {
                if (pad.kind().equals(kind.name()) && level != null && GalleryJobs.play(level, pad, g.forward())) {
                    played++;
                }
            }
        }
        if (played == 0) {
            // no gallery pad: play it three blocks in front of the player
            Vec3 look = Vec3.directionFromRotation(0, player.getYRot());
            Vec3 at = player.position().add(look.scale(3)).add(0, 1.5, 0);
            Vfx.play(player.level(), at, kind, look, 1f, kind.name().startsWith("CERO") ? GalleryPlan.CERO_COLORS[0] : Vfx.DEFAULT_COLOR);
        }
        ctx.getSource().sendSuccess(() -> msg("vfx_play", kind.name().toLowerCase(Locale.ROOT)), false);
        return 1;
    }

    private static int vfxAll(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        if (vfxGallery(ctx, player) == null) {
            ctx.getSource().sendFailure(msg("no_section", "vfx"));
            return 0;
        }
        GalleryJobs.startVfxLoop(player.getUUID());
        ctx.getSource().sendSuccess(() -> msg("vfx_loop_on", GalleryJobs.VFX_INTERVAL / 20), false);
        return 1;
    }

    private static int vfxStop(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        GalleryJobs.stopVfxLoop(player.getUUID());
        ctx.getSource().sendSuccess(() -> msg("vfx_loop_off"), false);
        return 1;
    }

    // ------------------------------------------------------------------ anim

    private static int animPlay(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        String anim = StringArgumentType.getString(ctx, "name");
        GalleryJobs.stopAnimLoop(player.getUUID());
        List<Entity> mobs = GalleryJobs.galleryMobs(ctx.getSource().getServer(), player.getUUID());
        if (mobs.isEmpty()) {
            ctx.getSource().sendFailure(msg("no_section", "mobs"));
            return 0;
        }
        int played = 0;
        for (Entity mob : mobs) {
            if (GalleryJobs.showcase(mob, anim)) {
                played++;
            }
        }
        if (played == 0) {
            ctx.getSource().sendFailure(msg("anim_none"));
            return 0;
        }
        int n = played;
        ctx.getSource().sendSuccess(() -> msg("anim_play", n, anim), false);
        return n;
    }

    private static int animIdle(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        GalleryJobs.stopAnimLoop(player.getUUID());
        int n = 0;
        for (Entity mob : GalleryJobs.galleryMobs(ctx.getSource().getServer(), player.getUUID())) {
            if (GalleryJobs.showcase(mob, "")) {
                n++;
            }
        }
        int played = n;
        ctx.getSource().sendSuccess(() -> msg("anim_play", played, "idle"), false);
        return n;
    }

    private static int animCycle(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        if (GalleryJobs.galleryMobs(ctx.getSource().getServer(), player.getUUID()).stream().noneMatch(GalleryJobs::hasShowcase)) {
            ctx.getSource().sendFailure(msg("anim_none"));
            return 0;
        }
        GalleryJobs.startAnimLoop(player.getUUID());
        ctx.getSource().sendSuccess(() -> msg("anim_cycle_on", GalleryJobs.ANIM_INTERVAL / 20), false);
        return 1;
    }

    private static int animStop(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        GalleryJobs.stopAnimLoop(player.getUUID());
        ctx.getSource().sendSuccess(() -> msg("anim_cycle_off"), false);
        return 1;
    }

    // ------------------------------------------------------------------ kit and player

    private static int kit(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        int items = 0;
        int boxes = 0;
        for (Map.Entry<GalleryContent.Group, List<Item>> group : GalleryContent.grouped().entrySet()) {
            List<Item> list = group.getValue();
            for (int from = 0; from < list.size(); from += SHULKER_SLOTS) {
                List<ItemStack> contents = new ArrayList<>();
                for (Item item : list.subList(from, Math.min(list.size(), from + SHULKER_SLOTS))) {
                    contents.add(new ItemStack(item));
                }
                ItemStack box = new ItemStack(Items.SHULKER_BOX);
                box.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(contents));
                box.set(DataComponents.CUSTOM_NAME, Component.translatable("message.bleachmod.devtest.kit_box",
                        Component.translatable("gui.bleachmod.devtest.group." + group.getKey().key), from / SHULKER_SLOTS + 1));
                if (!player.getInventory().add(box)) {
                    player.level().addFreshEntity(new ItemEntity(player.level(), player.getX(), player.getY(), player.getZ(), box));
                }
                items += contents.size();
                boxes++;
            }
        }
        int i = items;
        int b = boxes;
        ctx.getSource().sendSuccess(() -> msg("kit_given", i, b), false);
        return items;
    }

    /** Same rules as {@code /bleach stage}: the level and flags a stage normally needs, via Progression's public hooks. */
    private static int player(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerPlayer player = ctx.getSource().getPlayerOrException();
        int stage = IntegerArgumentType.getInteger(ctx, "stage");
        int level = IntegerArgumentType.getInteger(ctx, "level");
        SoulData data = Progression.get(player);
        if (stage == Stage.HUMAN) {
            data = SoulData.DEFAULT.withLevel(level);
        } else {
            if (data.isUndecided() && stage > Stage.SOUL_REAPER) {
                data = data.withPath(SoulData.PATH_SOUL_REAPER); // as /bleach stage: no discipline yet stops at stage 1
            }
            data = data.withStage(stage).withLevel(Math.max(level, Stage.LEVEL_REQUIRED[stage])).withXp(0);
            if (stage >= Stage.SHIKAI) {
                data = data.withFlag(SoulData.FLAG_JINZEN);
            }
            if (stage >= Stage.BANKAI) {
                data = data.withFlag(SoulData.FLAG_VASTO_SLAIN);
            }
            if (stage >= Stage.VISORED) {
                data = data.withFlag(SoulData.FLAG_INNER_HOLLOW);
            }
            if (stage < Stage.BANKAI && data.release() == 2 || stage < Stage.SHIKAI) {
                data = data.withRelease(0);
            }
            if (stage < Stage.VISORED) {
                data = data.withMasked(false);
            }
        }
        data = data.withReiatsu(Progression.maxReiatsu(data));
        Progression.set(player, data);
        Progression.applyAttributes(player, data);
        SoulData d = data;
        ctx.getSource().sendSuccess(() -> msg("player_set", Component.translatable(Stage.key(d.stage())), d.level()), false);
        return 1;
    }

    private GalleryCommand() {
    }
}
