package com.bleachmod.devtest;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.UUID;

import org.slf4j.Logger;

import com.bleachmod.BleachMod;
import com.mojang.authlib.GameProfile;
import com.mojang.logging.LogUtils;

import io.netty.channel.embedded.EmbeddedChannel;
import net.minecraft.commands.CommandSource;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.Connection;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * Dev-only command checker. Does nothing unless the JVM is started with -Dbleachmod.cmdcheck=&lt;file&gt;.
 * Puts a stand-in operator player in the world, runs each line of the file as that player, records every reply,
 * writes the results next to the input as &lt;file&gt;.results.tsv and stops the server.
 * Lines: a command (leading slash optional); "#wait N" waits N ticks; "#console" / "#player" switch the source;
 * any other line starting with # is a header copied to the results.
 */
@EventBusSubscriber(modid = BleachMod.MODID)
public final class CommandCheck {
    private static final Logger LOG = LogUtils.getLogger();
    private static final int GAP_TICKS = 10;

    private static Path input;
    private static final Deque<String> queue = new ArrayDeque<>();
    private static final List<String> results = new ArrayList<>();
    private static ServerPlayer player;
    private static boolean asConsole;
    private static int wait = 100;
    private static boolean running;
    private static int count;

    private CommandCheck() {}

    @SubscribeEvent
    public static void started(ServerStartedEvent event) {
        String file = System.getProperty("bleachmod.cmdcheck");
        if (file == null || file.isBlank()) return;
        input = Path.of(file);
        try {
            queue.addAll(Files.readAllLines(input, StandardCharsets.UTF_8));
        } catch (IOException e) {
            LOG.error("[CMDCHECK] cannot read {}", input, e);
            return;
        }
        results.add("status\tcommand\tresult\tmessages");
        running = true;
        LOG.info("[CMDCHECK] {} lines queued", queue.size());
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post event) {
        if (!running) return;
        MinecraftServer server = event.getServer();
        if (player == null) player = makePlayer(server);
        // A real client's connection ticks its player and reports each move; this stand-in has no such connection, so
        // do both here, or the chunks around it never run their entities.
        player.doTick();
        player.level().getChunkSource().move(player);
        if (--wait > 0) return;
        wait = GAP_TICKS;
        while (!queue.isEmpty()) {
            String line = queue.poll().strip();
            if (line.isEmpty()) continue;
            if (line.startsWith("#wait")) {
                wait = Integer.parseInt(line.substring(5).strip());
                return;
            }
            if (line.equals("#console")) { asConsole = true; continue; }
            if (line.equals("#player")) { asConsole = false; continue; }
            if (line.startsWith("#")) { results.add("HEADER\t" + line + "\t\t"); continue; }
            run(server, line);
            return;
        }
        finish(server);
    }

    private static ServerPlayer makePlayer(MinecraftServer server) {
        ServerLevel level = server.overworld();
        GameProfile profile = new GameProfile(UUID.nameUUIDFromBytes("cmdcheck".getBytes(StandardCharsets.UTF_8)), "CmdCheck");
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(profile, false);
        ServerPlayer p = new ServerPlayer(server, level, profile, cookie.clientInformation()) {
            @Override
            public void sendSystemMessage(Component message) {
                CURRENT.add("[chat] " + message.getString());
                super.sendSystemMessage(message);
            }

            @Override
            public void sendSystemMessage(Component message, boolean overlay) {
                CURRENT.add((overlay ? "[bar] " : "[chat] ") + message.getString());
                LOG.info("[CMDCHECK] {} {}", overlay ? "bar" : "chat", message.getString());
                super.sendSystemMessage(message, overlay);
            }
        };
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        // Act as a fully compatible NeoForge client, so other mods may send it their payloads on join.
        net.neoforged.neoforge.network.registration.NetworkRegistry.configureMockConnection(connection);
        server.getPlayerList().placeNewPlayer(connection, p, cookie);
        server.getPlayerList().op(new net.minecraft.server.players.NameAndId(profile));
        p.setGameMode(GameType.CREATIVE);
        int y = level.getChunk(0, 0).getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, 0, 0) + 1;
        p.teleportTo(level, 0.5, y, 0.5, java.util.Set.of(), 0f, 0f, true);
        LOG.info("[CMDCHECK] stand-in player {} placed at {}", p.getName().getString(), p.blockPosition());
        return p;
    }

    private static final List<String> CURRENT = new ArrayList<>();

    private static void run(MinecraftServer server, String line) {
        String command = line.startsWith("/") ? line.substring(1) : line;
        CURRENT.clear();
        boolean[] done = {false, false};
        int[] value = {0};
        CommandSource recorder = new CommandSource() {
            @Override public void sendSystemMessage(Component message) { CURRENT.add(message.getString()); }
            @Override public boolean acceptsSuccess() { return true; }
            @Override public boolean acceptsFailure() { return true; }
            @Override public boolean shouldInformAdmins() { return false; }
        };
        CommandSourceStack base = server.createCommandSourceStack().withSource(recorder);
        CommandSourceStack source = asConsole ? base
            : base.withEntity(player).withLevel(player.level()).withPosition(player.position())
                .withRotation(player.getRotationVector());
        source = source.withCallback((success, result) -> { done[0] = true; done[1] = success; value[0] = result; });
        LOG.info("[CMDCHECK] >>> /{}", command);
        String status;
        try {
            server.getCommands().performPrefixedCommand(source, command);
            status = !done[0] ? "NO_RESULT" : done[1] ? "OK" : "FAIL";
        } catch (Throwable t) {
            LOG.error("[CMDCHECK] /{} threw", command, t);
            CURRENT.add("THREW " + t);
            status = "EXCEPTION";
        }
        for (String m : CURRENT) {
            String low = m.toLowerCase();
            if (low.contains("unknown or incomplete command") || low.contains("incorrect argument")
                || low.contains("an unexpected error") || low.contains("unknown command")) {
                status = status.equals("OK") ? "OK?" : "ERROR";
            }
        }
        count++;
        results.add(status + "\t/" + command + "\t" + value[0] + "\t" + String.join(" | ", CURRENT).replace('\n', ' ').replace('\t', ' '));
        LOG.info("[CMDCHECK] <<< {} {}", status, String.join(" | ", CURRENT));
        if (player.isRemoved() || player.isDeadOrDying()) {
            player.setHealth(player.getMaxHealth());
        }    }

    private static void finish(MinecraftServer server) {
        running = false;
        Path out = input.resolveSibling(input.getFileName() + ".results.tsv");
        try {
            Files.write(out, results, StandardCharsets.UTF_8);
        } catch (IOException e) {
            LOG.error("[CMDCHECK] cannot write {}", out, e);
        }
        LOG.info("[CMDCHECK] DONE {} commands, results in {}", count, out);
        server.halt(false);
    }
}
