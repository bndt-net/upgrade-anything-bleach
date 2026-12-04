package com.bleachmod.structure;

import java.io.IOException;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import java.util.stream.Stream;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.MappedRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

/**
 * The offline structure preview: runs every site's layout into a modelled world (no game, no level) and writes what
 * it placed to {@code <out>/<site>.json} for {@code tools/preview/structures/render_structures.py}.
 *
 * <p>Never called by the game. {@code tools/preview/structures/PreviewLauncher.java} creates a headless FML loader
 * (no mods constructed, nothing run), bootstraps the vanilla registries and calls {@link #run} in the game layer. This
 * lane's code must not import other lanes' classes, so their blocks are not registered here: a stand-in block of the
 * right shape (stairs, slab, pillar, lantern, door, pane...) is registered under each id found in the mod's blockstate
 * files, so {@code SiteBlocks.of("bleachmod:...")} finds the real id and the renderer colours it from its texture.</p>
 *
 * <p>Arguments: {@code <resources dir> <out dir> <seed> <terrain: flat|slope> <site ids, or all>}.</p>
 */
public final class StructurePreview {
    private StructurePreview() {
    }

    /** Where a site's centre stands in the modelled world; ground (y 0 local) is the top solid block there. */
    private static final int CENTRE_Y = 80;

    public static void run(String[] args) throws IOException {
        Path resources = Path.of(args[0]);
        Path out = Path.of(args[1]);
        long seed = Long.parseLong(args[2]);
        String terrain = args[3];
        Files.createDirectories(out);
        registerStandIns(resources.resolve("assets/bleachmod/blockstates"));
        List<Site> sites = new ArrayList<>();
        for (int i = 4; i < args.length; i++) {
            if (args[i].equals("all")) sites.addAll(List.of(Site.values()));
            else {
                Site s = Site.byId(args[i]);
                if (s == null) throw new IllegalArgumentException("unknown site " + args[i]);
                sites.add(s);
            }
        }
        for (Site s : sites) {
            long t = System.currentTimeMillis();
            World w = new World(s, terrain);
            BlockPos centre = new BlockPos(0, CENTRE_Y, 0);
            BoundingBox all = null;
            try {
                for (int part = 0; part < s.parts().size(); part++) {
                    Site.Part p = s.parts().get(part);
                    BoundingBox box = new BoundingBox(p.x1(), CENTRE_Y + p.y1(), p.z1(), p.x2(), CENTRE_Y + p.y2(), p.z2());
                    all = all == null ? box : BoundingBox.encapsulatingBoxes(List.of(all, box)).orElse(all);
                    SitePiece.layout(new Builder(w, box, centre, Rotation.NONE, seed), s, part);
                }
            } catch (RuntimeException e) {
                System.out.println("preview " + s.id + " FAILED: " + e);
                e.printStackTrace(System.out);
                continue;
            }
            Path file = out.resolve(s.id + ".json");
            w.write(file, all, seed, terrain);
            System.out.println("preview " + s.id + " -> " + file + " (" + (System.currentTimeMillis() - t) + " ms)");
        }
    }

    // ---------------------------------------------------------------- the modelled world

    /** Terrain from a height function, with everything the layout placed laid over it. */
    static final class World implements Builder.Recorder {
        final Site site;
        final String terrain;
        final Map<Long, BlockState> placed = new HashMap<>();
        final List<String[]> marks = new ArrayList<>();
        final BlockState top, sub, deep;
        /** Local y of the ground at the centre (a den is dug below it, a cavern far below it). */
        final int base;

        World(Site site, String terrain) {
            this.site = site;
            this.terrain = terrain;
            String dim = dimension(site);
            if (dim.equals("hueco_mundo")) {
                top = SiteBlocks.huecoSand();
                sub = SiteBlocks.huecoSand();
                deep = SiteBlocks.huecoRock();
            } else if (dim.equals("soul_society")) {
                top = SiteBlocks.soulGrass();
                sub = SiteBlocks.soulDirt();
                deep = Blocks.STONE.defaultBlockState();
            } else {
                top = Blocks.GRASS_BLOCK.defaultBlockState();
                sub = Blocks.DIRT.defaultBlockState();
                deep = Blocks.STONE.defaultBlockState();
            }
            base = switch (site.placement) {
                case DEN -> Site.DEN_DEPTH;
                case CAVERN -> Site.CAVERN_COVER + Site.CAVERN_HEIGHT + 6;
                default -> 0;
            };
        }

        /** World y of the ground's top block in this column, before the layout touched it. */
        int ground(int x, int z) {
            if (site.placement == Site.Placement.PALACE) return Integer.MIN_VALUE / 2;
            int g = CENTRE_Y + base;
            if (terrain.equals("slope") && (site.placement == Site.Placement.SURFACE)) {
                // the steepest plot the site accepts: its full 'steep' rise across the sampled half-reach square
                double s = site.steep / (double) Math.max(8, site.reach);
                g += (int) Math.floor(x * s + z * s * 0.35);
            }
            return g;
        }

        BlockState terrainAt(int x, int y, int z) {
            int g = ground(x, z);
            if (y > g) return Builder.AIR;
            if (site.placement == Site.Placement.CAVERN) return deep;
            if (y == g) return top;
            if (y >= g - 3) return sub;
            return deep;
        }

        @Override
        public BlockState get(BlockPos p) {
            BlockState s = placed.get(p.asLong());
            return s != null ? s : terrainAt(p.getX(), p.getY(), p.getZ());
        }

        @Override
        public void put(BlockPos p, BlockState s) {
            placed.put(p.asLong(), s);
        }

        @Override
        public int surface(int x, int z) {
            for (int y = CENTRE_Y + site.above + 2; y >= CENTRE_Y - site.below - 2; y--) {
                if (!get(new BlockPos(x, y, z)).isAir()) return y;
            }
            return ground(x, z);
        }

        @Override
        public void mark(BlockPos p, String kind, String what) {
            marks.add(new String[] {kind, what, Integer.toString(p.getX()), Integer.toString(p.getY() - CENTRE_Y),
                    Integer.toString(p.getZ())});
        }

        private boolean exposed(int x, int y, int z) {
            for (Direction d : Direction.values()) {
                BlockState n = get(new BlockPos(x + d.getStepX(), y + d.getStepY(), z + d.getStepZ()));
                if (n.isAir() || !n.canOcclude()) return true;
            }
            return false;
        }

        void write(Path file, BoundingBox box, long seed, String terrainName) throws IOException {
            Map<String, Integer> palette = new LinkedHashMap<>();
            StringBuilder blocks = new StringBuilder();
            int count = 0;
            for (int x = box.minX(); x <= box.maxX(); x++)
                for (int z = box.minZ(); z <= box.maxZ(); z++)
                    for (int y = box.minY(); y <= box.maxY(); y++) {
                        BlockPos p = new BlockPos(x, y, z);
                        BlockState s = placed.get(p.asLong());
                        int flag;
                        if (s != null) {
                            if (s.isAir()) {
                                if (terrainAt(x, y, z).isAir()) continue;
                                flag = 2; // carved out of the ground
                            } else {
                                flag = 0;
                            }
                        } else {
                            s = terrainAt(x, y, z);
                            if (s.isAir() || !exposed(x, y, z)) continue;
                            flag = 1;
                        }
                        String key = describe(s);
                        int idx = palette.computeIfAbsent(key, k -> palette.size());
                        if (count++ > 0) blocks.append(',');
                        blocks.append('[').append(x).append(',').append(y - CENTRE_Y).append(',').append(z).append(',').append(idx)
                                .append(',').append(flag).append(']');
                    }
            try (Writer w = Files.newBufferedWriter(file, StandardCharsets.UTF_8)) {
                w.write("{\"site\":\"" + site.id + "\",\"dimension\":\"" + dimension(site) + "\",\"placement\":\""
                        + site.placement.name().toLowerCase() + "\",\"seed\":" + seed + ",\"terrain\":\"" + terrainName + "\",");
                w.write("\"box\":[" + box.minX() + "," + (box.minY() - CENTRE_Y) + "," + box.minZ() + "," + box.maxX() + ","
                        + (box.maxY() - CENTRE_Y) + "," + box.maxZ() + "],");
                w.write("\"palette\":[" + palette.keySet().stream().map(k -> "\"" + k + "\"").collect(Collectors.joining(",")) + "],");
                w.write("\"marks\":[" + marks.stream().map(m -> "[\"" + m[0] + "\",\"" + m[1] + "\"," + m[2] + "," + m[3] + "," + m[4] + "]")
                        .collect(Collectors.joining(",")) + "],");
                // the untouched ground's top block per column (x rows of z), so the renderer knows which unlisted
                // (buried) cells are solid
                StringBuilder ground = new StringBuilder();
                for (int x = box.minX(); x <= box.maxX(); x++) {
                    if (x > box.minX()) ground.append(',');
                    ground.append('[');
                    for (int z = box.minZ(); z <= box.maxZ(); z++) {
                        if (z > box.minZ()) ground.append(',');
                        int g = ground(x, z);
                        ground.append(g < -1000000 ? -9999 : g - CENTRE_Y);
                    }
                    ground.append(']');
                }
                w.write("\"ground\":[" + ground + "],");
                w.write("\"blocks\":[");
                w.write(blocks.toString());
                w.write("]}");
            }
        }
    }

    static String dimension(Site s) {
        return switch (s) {
            case URAHARA_SHOP, HOLLOW_DEN, ROADSIDE_SHRINE, TORII_SHRINE, SOUL_BURIAL_GROUND, ABANDONED_CLINIC, VISORED_WAREHOUSE,
                    QUINCY_RUINS, XCUTION_HIDEOUT, MENOS_RIFT -> "overworld";
            case ACADEMY_DOJO, SENKAIMON_SHRINE, RUKONGAI_VILLAGE, SEIREITEI, SHIBA_HOUSE, ROYAL_PALACE -> "soul_society";
            default -> "hueco_mundo";
        };
    }

    /** {@code namespace:path[prop=value,...]} with the properties that change a block's shape. */
    static String describe(BlockState s) {
        String id = BuiltInRegistries.BLOCK.getKey(s.getBlock()).toString();
        Set<String> keep = Set.of("facing", "half", "type", "axis", "hanging", "open", "part", "shape", "attachment", "face",
                "north", "south", "east", "west", "up", "hinge", "level");
        String props = s.getValues().filter(v -> keep.contains(v.property().getName()))
                .map(v -> v.property().getName() + "=" + v.valueName()).collect(Collectors.joining(","));
        return props.isEmpty() ? id : id + "[" + props + "]";
    }

    // ---------------------------------------------------------------- stand-ins for other lanes' blocks

    private static void registerStandIns(Path blockstates) throws IOException {
        if (!Files.isDirectory(blockstates)) return;
        MappedRegistry<Block> reg = (MappedRegistry<Block>) BuiltInRegistries.BLOCK;
        reg.unfreeze(false);
        try (Stream<Path> files = Files.list(blockstates)) {
            for (Path f : files.filter(p -> p.toString().endsWith(".json")).sorted().toList()) {
                String name = f.getFileName().toString().replace(".json", "");
                Identifier id = Identifier.fromNamespaceAndPath("bleachmod", name);
                if (BuiltInRegistries.BLOCK.containsKey(id)) continue;
                Set<String> props = properties(JsonParser.parseString(Files.readString(f)).getAsJsonObject());
                BlockBehaviour.Properties p = BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id));
                Block block = Registry.register(BuiltInRegistries.BLOCK, id, standIn(name, props, p));
                for (BlockState s : block.getStateDefinition().getPossibleStates()) s.initCache();
            }
        }
    }

    private static Set<String> properties(JsonObject json) {
        Set<String> out = new LinkedHashSet<>();
        if (json.has("variants")) {
            for (String key : json.getAsJsonObject("variants").keySet())
                for (String kv : key.split(",")) if (kv.contains("=")) out.add(kv.substring(0, kv.indexOf('=')));
        }
        if (json.has("multipart")) {
            for (JsonElement part : json.getAsJsonArray("multipart")) {
                JsonObject o = part.getAsJsonObject();
                if (o.has("when")) collect(o.get("when"), out);
            }
        }
        return out;
    }

    private static void collect(JsonElement when, Set<String> out) {
        if (!when.isJsonObject()) return;
        for (Map.Entry<String, JsonElement> e : when.getAsJsonObject().entrySet()) {
            if (e.getKey().equals("OR") || e.getKey().equals("AND")) {
                for (JsonElement c : e.getValue().getAsJsonArray()) collect(c, out);
            } else {
                out.add(e.getKey());
            }
        }
    }

    private static Block standIn(String name, Set<String> props, BlockBehaviour.Properties p) {
        // this lane's own blocks are the real classes (StructureBlocks' DeferredBlocks then bind to them by id)
        if (name.equals("pit_gong")) return new PitGongBlock(p);
        if (name.equals("vault_seal")) return new VaultSealBlock(p);
        if (props.containsAll(Set.of("facing", "half", "shape"))) return new StairBlock(Blocks.STONE.defaultBlockState(), p);
        if (props.contains("type") && props.size() <= 2) return new SlabBlock(p);
        if (props.containsAll(Set.of("facing", "half", "hinge", "open"))) return new DoorBlock(BlockSetType.OAK, p);
        if (props.containsAll(Set.of("facing", "half", "open"))) return new TrapDoorBlock(BlockSetType.OAK, p);
        if (props.contains("hanging")) return new LanternBlock(p);
        if (props.containsAll(Set.of("north", "east", "south", "west"))) {
            return name.contains("fence") ? new FenceBlock(p) : new IronBarsBlock(p);
        }
        if (props.equals(Set.of("axis"))) return new RotatedPillarBlock(p);
        if (props.equals(Set.of("facing"))) return new Facing(p);
        return new Block(p);
    }

    /** A plain block that faces a horizontal direction. */
    static final class Facing extends HorizontalDirectionalBlock {
        Facing(BlockBehaviour.Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            builder.add(FACING);
        }
    }
}
