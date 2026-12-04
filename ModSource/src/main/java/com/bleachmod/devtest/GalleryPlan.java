package com.bleachmod.devtest;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.function.Function;

import org.jspecify.annotations.Nullable;

import com.bleachmod.BleachMod;
import com.bleachmod.entity.BleachAnimatable;
import com.bleachmod.structure.SiteTest;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.Vec3i;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestInfo;
import net.minecraft.gametest.framework.GameTestInstance;
import net.minecraft.gametest.framework.GameTestRunner;
import net.minecraft.gametest.framework.GameTestTicker;
import net.minecraft.gametest.framework.RetryOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.decoration.ItemFrame;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.TestInstanceBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.phys.AABB;

/**
 * Lays out the gallery and turns it into {@link Steps}. Layout, in the player's frame ({@link Frame}): a spawn pad, then
 * one row per section going forward. Each row has a walkway along its front (joined by a central avenue) and its
 * exhibits behind the walkway, running to the right; every label faces the walkway.
 */
final class GalleryPlan {
    static final String SPAWN = "spawn";
    /** Section names in the order their rows go forward. Structures last: they are the biggest. */
    static final List<String> SECTIONS = List.of("mobs", "items", "blocks", "vfx", "structures");
    /** Blocks between the player and the spawn pad. */
    static final int DISTANCE = 24;
    /** Cero colours the VFX pads show (red, green, black). */
    static final int[] CERO_COLORS = {0xE0162B, 0x3CFF6A, 0x14080F};

    private static final BlockState AIR = Blocks.AIR.defaultBlockState();
    private static final BlockState FLOOR = Blocks.SMOOTH_STONE.defaultBlockState();
    private static final BlockState WALK = Blocks.POLISHED_ANDESITE.defaultBlockState();
    private static final BlockState AVENUE = Blocks.DEEPSLATE_TILES.defaultBlockState();
    private static final BlockState LIGHT = Blocks.SEA_LANTERN.defaultBlockState();
    private static final BlockState PEDESTAL = Blocks.SMOOTH_QUARTZ.defaultBlockState();
    private static final BlockState WALL = Blocks.POLISHED_DEEPSLATE.defaultBlockState();
    private static final BlockState PILLAR = Blocks.POLISHED_BLACKSTONE.defaultBlockState();
    private static final BlockState PAD = Blocks.POLISHED_DEEPSLATE.defaultBlockState();

    /** The structure game test a gallery job started and is waiting for, if any. */
    private static @Nullable GameTestInfo running;

    final ServerLevel level;
    final Frame frame;
    final Map<String, Layout> layouts = new LinkedHashMap<>();
    /** Sections to build now. */
    final List<String> build;
    /** Sections of the player's old gallery to clear first; {@link #replaceAll} drops the whole old gallery. */
    final List<String> clear;
    final boolean replaceAll;

    private GalleryPlan(ServerLevel level, Frame frame, List<String> build, List<String> clear, boolean replaceAll) {
        this.level = level;
        this.frame = frame;
        this.build = build;
        this.clear = clear;
        this.replaceAll = replaceAll;
    }

    /**
     * Plans a build. {@code wanted} empty means everything. A single section reuses the existing gallery's frame (and
     * replaces that section); a full build replaces the whole old gallery at a new spot in front of the player.
     */
    static GalleryPlan create(ServerLevel level, BlockPos playerPos, Direction facing, GalleryData.@Nullable Gallery old,
            List<String> wanted) {
        boolean all = wanted.isEmpty();
        boolean reuse = !all && old != null && old.dimension().equals(level.dimension());
        Frame frame = reuse ? new Frame(old.origin(), old.forward()) : new Frame(playerPos.relative(facing, DISTANCE), facing);
        List<String> build = new ArrayList<>();
        if (all || !reuse || !old.sections().containsKey(SPAWN)) {
            build.add(SPAWN);
        }
        build.addAll(all ? SECTIONS : wanted);
        List<String> clear = new ArrayList<>();
        if (old != null && !reuse) {
            clear.addAll(old.sections().keySet());
        }
        GalleryPlan plan = new GalleryPlan(level, frame, build, clear, old != null && !reuse);
        plan.measure();
        if (reuse) {
            for (GalleryData.Section s : old.sections().values()) {
                boolean rebuilt = build.contains(s.name());
                boolean overlaps = s.boxes().stream().anyMatch(b -> build.stream().anyMatch(n -> plan.layouts.get(n).boxes().stream().anyMatch(b::intersects)));
                if (rebuilt || overlaps) {
                    clear.add(s.name());
                }
            }
        }
        return plan;
    }

    private void measure() {
        this.layouts.put(SPAWN, new SpawnLayout());
        this.layouts.put("mobs", new MobsLayout());
        this.layouts.put("items", new ItemsLayout());
        this.layouts.put("blocks", new BlocksLayout());
        this.layouts.put("vfx", new VfxLayout());
        this.layouts.put("structures", new StructuresLayout(this.build.contains("structures")));
        int a = 0;
        for (Layout l : this.layouts.values()) {
            l.aS = a;
            l.measure();
            a = l.aE() + 1;
        }
    }

    /** Everything the build will replace. */
    BoundingBox area() {
        BoundingBox out = null;
        for (String name : this.build) {
            for (BoundingBox b : this.layouts.get(name).boxes()) {
                out = out == null ? copy(b) : out.encapsulate(b);
            }
        }
        return out;
    }

    static BoundingBox copy(BoundingBox b) {
        return new BoundingBox(b.minX(), b.minY(), b.minZ(), b.maxX(), b.maxY(), b.maxZ());
    }

    // ------------------------------------------------------------------ floor pattern

    /** Floor block at local (a, r) of a row starting at {@code aS}: avenue, walkway or plain, with a light grid. */
    private static BlockState floor(int a, int r, int aS) {
        int rel = a - aS;
        if (Math.abs(r) <= 2) {
            return Math.floorMod(a, 4) == 1 && r == 0 ? LIGHT : AVENUE;
        }
        if (rel >= 0 && rel <= 2) {
            return rel == 1 && Math.floorMod(r, 4) == 1 ? LIGHT : WALK;
        }
        return Math.floorMod(rel, 5) == 2 && Math.floorMod(r, 5) == 2 ? LIGHT : FLOOR;
    }

    /** Floor at y-1, air above up to the box top. */
    private void ground(Steps s, BoundingBox box, int aS) {
        int floorY = this.frame.origin().getY() - 1;
        s.fill(box, pos -> {
            if (pos.getY() != floorY) {
                return AIR;
            }
            int[] l = this.frame.local(pos);
            return floor(l[0], l[1], aS);
        });
    }

    /** Re-floors a rectangle as a pedestal (lights kept). */
    private void pedestal(Steps s, int a0, int r0, int a1, int r1, int aS) {
        s.fill(this.frame.box(a0, r0, a1, r1, -1, -1), pos -> {
            int[] l = this.frame.local(pos);
            return floor(l[0], l[1], aS) == LIGHT ? LIGHT : PEDESTAL;
        });
    }

    static Component section(String name) {
        return Component.translatable("gui.bleachmod.devtest.section." + name);
    }

    private static Component grey(String key) {
        return Component.translatable(key);
    }

    // ------------------------------------------------------------------ layouts

    abstract class Layout {
        final String name;
        int aS;
        int depth;
        int rMin = -2;
        int rMax = 12;
        int height = 6;

        Layout(String name) {
            this.name = name;
        }

        int aE() {
            return this.aS + this.depth;
        }

        abstract void measure();

        List<BoundingBox> boxes() {
            return List.of(GalleryPlan.this.frame.box(this.aS, this.rMin, aE(), this.rMax, -1, this.height));
        }

        BlockPos anchor() {
            return GalleryPlan.this.frame.at(this.aS + 1, 0, 0);
        }

        float yaw() {
            return GalleryPlan.this.frame.right().toYRot();
        }

        List<GalleryData.Pad> pads() {
            return List.of();
        }

        /** Floor and headroom, a header sign, then the exhibits. */
        void build(Steps s, GalleryData.Section section) {
            ground(s, boxes().get(0), this.aS);
            s.sign(GalleryPlan.this.frame.at(this.aS + 3, 3, 0), GalleryPlan.this.frame.yawForward(),
                    Component.literal("=========="), section(this.name), Component.literal("=========="));
            exhibits(s, section);
        }

        abstract void exhibits(Steps s, GalleryData.Section section);
    }

    /** The pad in front of the gallery: a title and a directory of the rows. */
    final class SpawnLayout extends Layout {
        SpawnLayout() {
            super(SPAWN);
        }

        @Override
        void measure() {
            this.depth = 8;
            this.rMin = -8;
            this.rMax = 8;
            this.height = 5;
        }

        @Override
        float yaw() {
            return GalleryPlan.this.frame.yawForward();
        }

        @Override
        void build(Steps s, GalleryData.Section section) {
            Frame f = GalleryPlan.this.frame;
            ground(s, boxes().get(0), -100);
            s.sign(f.at(2, 0, 0), f.yawForward(), Component.empty(), grey("sign.bleachmod.devtest.title"),
                    grey("sign.bleachmod.devtest.subtitle"));
            int row = 1;
            int[] spots = {-6, -3, 3, 6, 0};
            for (String name : SECTIONS) {
                s.sign(f.at(5, spots[row - 1], 0), f.yawForward(), section(name),
                        Component.translatable("sign.bleachmod.devtest.row", row), Component.literal("/test tp"), Component.literal(name));
                row++;
            }
        }

        @Override
        void exhibits(Steps s, GalleryData.Section section) {
        }
    }

    final class MobsLayout extends Layout {
        private final List<EntityType<?>> types = GalleryContent.livingTypes(GalleryPlan.this.level);
        private final List<Integer> cells = new ArrayList<>();

        MobsLayout() {
            super("mobs");
        }

        @Override
        void measure() {
            int r = 5;
            int maxCell = 4;
            double maxHeight = 2;
            for (EntityType<?> t : this.types) {
                int cell = Math.max(4, (int) Math.ceil(t.getWidth()) + 3);
                this.cells.add(cell);
                r += cell + 1;
                maxCell = Math.max(maxCell, cell);
                maxHeight = Math.max(maxHeight, t.getHeight());
            }
            this.depth = 4 + maxCell + 1;
            this.rMax = Math.max(12, r + 1);
            this.height = (int) Math.ceil(maxHeight) + 3;
        }

        @Override
        void exhibits(Steps s, GalleryData.Section section) {
            Frame f = GalleryPlan.this.frame;
            int r = 5;
            for (int i = 0; i < this.types.size(); i++) {
                EntityType<?> type = this.types.get(i);
                int cell = this.cells.get(i);
                int a0 = this.aS + 4;
                pedestal(s, a0, r, a0 + cell - 1, r + cell - 1, this.aS);
                double ca = a0 + (cell - 1) / 2.0;
                double cr = r + (cell - 1) / 2.0;
                String path = BuiltInRegistries.ENTITY_TYPE.getKey(type).getPath();
                s.sign(f.at(this.aS + 3, r + (cell - 1) / 2, 0), f.yawForward(), GalleryPlan.label("sign.bleachmod.devtest.kind.mob", path));
                float yaw = f.yawBack();
                s.spawn(level -> {
                    Entity e = type.create(level, EntitySpawnReason.COMMAND);
                    if (e == null) {
                        return null;
                    }
                    var p = f.point(ca, cr, 0);
                    e.snapTo(p.x, p.y, p.z, yaw, 0f);
                    e.setYHeadRot(yaw);
                    if (e instanceof LivingEntity living) {
                        living.setYBodyRot(yaw);
                    }
                    if (e instanceof Mob mob) {
                        mob.setNoAi(true);
                        mob.setPersistenceRequired();
                    }
                    e.setSilent(true);
                    e.setPermanentlyInvulnerable(true);
                    e.setCustomName(type.getDescription());
                    e.setCustomNameVisible(true);
                    if (e instanceof BleachAnimatable a) {
                        // freezes it in idle right away (a Kototsu outside the Dangai removes itself on its first tick otherwise)
                        a.showcase("");
                    }
                    return e;
                });
                r += cell + 1;
            }
        }
    }

    final class ItemsLayout extends Layout {
        private final Map<GalleryContent.Group, List<Item>> groups = GalleryContent.grouped();

        ItemsLayout() {
            super("items");
        }

        @Override
        void measure() {
            int r = 5;
            for (List<Item> items : this.groups.values()) {
                r += 1 + (items.size() + 1) / 2 + 1;
            }
            List<Item> armour = this.groups.getOrDefault(GalleryContent.Group.ARMOUR, List.of());
            List<Item> swords = this.groups.getOrDefault(GalleryContent.Group.SWORDS, List.of());
            r += 1 + 2 * (GalleryContent.armourSets(armour).size() + swords.size());
            this.depth = 7;
            this.rMax = Math.max(12, r + 1);
            this.height = 6;
        }

        @Override
        void exhibits(Steps s, GalleryData.Section section) {
            Frame f = GalleryPlan.this.frame;
            Direction back = f.forward().getOpposite();
            int wallA = this.aS + 6;
            int faceA = this.aS + 5;
            int r = 5;
            int wallStart = r;
            List<Runnable> later = new ArrayList<>();
            for (Map.Entry<GalleryContent.Group, List<Item>> entry : this.groups.entrySet()) {
                int header = r;
                Component name = Component.translatable("gui.bleachmod.devtest.group." + entry.getKey().key);
                later.add(() -> s.wallSign(f.at(faceA, header, 1), back, Component.literal("------"), name, Component.literal("------")));
                r++;
                List<Item> items = entry.getValue();
                for (int i = 0; i < items.size(); i += 2) {
                    int col = r;
                    Item bottom = items.get(i);
                    Item top = i + 1 < items.size() ? items.get(i + 1) : null;
                    later.add(() -> {
                        frameAt(s, f.at(faceA, col, 1), back, bottom);
                        s.wallSign(f.at(faceA, col, 0), back, GalleryPlan.label("sign.bleachmod.devtest.kind.item", GalleryContent.path(bottom)));
                        if (top != null) {
                            frameAt(s, f.at(faceA, col, 3), back, top);
                            s.wallSign(f.at(faceA, col, 2), back, GalleryPlan.label("sign.bleachmod.devtest.kind.item", GalleryContent.path(top)));
                        }
                    });
                    r++;
                }
                r++;
            }
            // the wall first, then what hangs on it
            s.fill(f.box(wallA, wallStart, wallA, r - 1, 0, 4), pos -> pos.getY() == f.origin().getY() + 4 ? LIGHT : WALL);
            later.forEach(Runnable::run);

            r++;
            float yaw = f.yawBack();
            List<Item> armour = this.groups.getOrDefault(GalleryContent.Group.ARMOUR, List.of());
            for (Map.Entry<String, List<Item>> set : GalleryContent.armourSets(armour).entrySet()) {
                List<Item> pieces = set.getValue();
                stand(s, r, yaw, "sign.bleachmod.devtest.kind.armour", set.getKey(), stand -> {
                    for (Item piece : pieces) {
                        ItemStack stack = new ItemStack(piece);
                        EquipmentSlot slot = GalleryContent.armourSlot(stack);
                        if (slot != null) {
                            stand.setItemSlot(slot, stack);
                        }
                    }
                });
                r += 2;
            }
            for (Item sword : this.groups.getOrDefault(GalleryContent.Group.SWORDS, List.of())) {
                stand(s, r, yaw, "sign.bleachmod.devtest.kind.sword", GalleryContent.path(sword),
                        stand -> stand.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(sword)));
                r += 2;
            }
        }

        private void frameAt(Steps s, BlockPos pos, Direction facing, Item item) {
            s.spawn(level -> {
                ItemFrame frame = new ItemFrame(level, pos, facing);
                frame.setItem(new ItemStack(item), false);
                frame.setPermanentlyInvulnerable(true);
                return frame;
            });
        }

        private void stand(Steps s, int r, float yaw, String kind, String path, java.util.function.Consumer<ArmorStand> dress) {
            Frame f = GalleryPlan.this.frame;
            pedestal(s, this.aS + 4, r, this.aS + 4, r, this.aS);
            s.sign(f.at(this.aS + 3, r, 0), f.yawForward(), GalleryPlan.label(kind, path));
            s.spawn(level -> {
                var p = f.point(this.aS + 4, r, 0);
                ArmorStand stand = new ArmorStand(level, p.x, p.y, p.z);
                stand.snapTo(p.x, p.y, p.z, yaw, 0f);
                stand.setYHeadRot(yaw);
                stand.setYBodyRot(yaw);
                stand.setShowArms(true);
                stand.setNoBasePlate(true);
                stand.setPermanentlyInvulnerable(true);
                dress.accept(stand);
                return stand;
            });
        }
    }

    final class BlocksLayout extends Layout {
        private final List<Block> blocks = GalleryContent.blocksWithItems();

        BlocksLayout() {
            super("blocks");
        }

        @Override
        void measure() {
            this.depth = 8;
            this.rMax = Math.max(12, 5 + 2 * this.blocks.size() + 16);
            this.height = 7;
        }

        @Override
        void exhibits(Steps s, GalleryData.Section section) {
            Frame f = GalleryPlan.this.frame;
            float view = f.yawForward();
            int r = 5;
            for (Block block : this.blocks) {
                // Directional blocks face the walkway, whichever way the gallery runs.
                s.set(f.at(this.aS + 5, r, 0), with(block.defaultBlockState(), f.forward().getOpposite(), null));
                s.sign(f.at(this.aS + 4, r, 0), view, GalleryPlan.label("sign.bleachmod.devtest.kind.block", BuiltInRegistries.BLOCK.getKey(block).getPath()));
                r += 2;
            }
            senkaimon(s, r + 1);
        }

        /** A complete, unlit Senkaimon (inside 3 wide, 3 tall) with two Spirit Lanterns, a Hell Butterfly chest and a Garganta Shard chest. */
        private void senkaimon(Steps s, int rc) {
            Frame f = GalleryPlan.this.frame;
            Direction back = f.forward().getOpposite();
            Direction.Axis along = f.right().getAxis();
            int gateA = this.aS + 6;
            Optional<Block> frame = block("senkaimon_frame");
            Optional<Block> lintel = block("senkaimon_lintel");
            Optional<Block> threshold = block("senkaimon_threshold");
            Optional<Block> door = block("shoji_door");
            Optional<Block> lantern = block("spirit_lantern");
            if (frame.isPresent() && lintel.isPresent() && threshold.isPresent() && door.isPresent()) {
                for (int x = 0; x <= 4; x++) {
                    s.set(f.at(gateA, rc + x, 0), threshold.get().defaultBlockState());
                    s.set(f.at(gateA, rc + x, 4), with(lintel.get().defaultBlockState(), back, along));
                }
                for (int y = 1; y <= 3; y++) {
                    s.set(f.at(gateA, rc, y), frame.get().defaultBlockState());
                    s.set(f.at(gateA, rc + 4, y), frame.get().defaultBlockState());
                    for (int x = 1; x <= 3; x++) {
                        s.set(f.at(gateA, rc + x, y), with(door.get().defaultBlockState(), back, along));
                    }
                }
                lantern.ifPresent(l -> {
                    s.set(f.at(gateA - 1, rc - 1, 0), l.defaultBlockState());
                    s.set(f.at(gateA - 1, rc + 5, 0), l.defaultBlockState());
                });
                s.sign(f.at(this.aS + 4, rc + 2, 0), f.yawForward(), grey("sign.bleachmod.devtest.senkaimon.1"),
                        grey("sign.bleachmod.devtest.senkaimon.2"), grey("sign.bleachmod.devtest.senkaimon.3"),
                        grey("sign.bleachmod.devtest.senkaimon.4"));
            }
            chest(s, f.at(this.aS + 5, rc + 7, 0), "hell_butterfly", 1, "sign.bleachmod.devtest.chest.butterfly", rc + 7);
            s.set(f.at(this.aS + 5, rc + 10, 0), Blocks.CHISELED_QUARTZ_BLOCK.defaultBlockState());
            chest(s, f.at(this.aS + 5, rc + 10, 1), "garganta_shard", 16, "sign.bleachmod.devtest.chest.shards", rc + 10);
        }

        private void chest(Steps s, BlockPos pos, String item, int count, String signKey, int r) {
            Frame f = GalleryPlan.this.frame;
            Direction back = f.forward().getOpposite();
            s.set(pos, with(Blocks.CHEST.defaultBlockState(), back, null));
            Optional<Item> it = BuiltInRegistries.ITEM.getOptional(BleachMod.id(item));
            s.add(level -> {
                if (it.isPresent() && level.getBlockEntity(pos) instanceof Container c) {
                    c.setItem(13, new ItemStack(it.get(), count));
                }
                return true;
            });
            s.sign(f.at(this.aS + 4, r, 0), f.yawForward(), grey(signKey), Component.literal(item));
        }
    }

    private static Optional<Block> block(String path) {
        return BuiltInRegistries.BLOCK.getOptional(BleachMod.id(path));
    }

    /** Sets facing and axis where the block has them (blocks are placed by id, so their classes are not needed). */
    private static BlockState with(BlockState state, Direction facing, Direction.@Nullable Axis axis) {
        if (state.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) {
            state = state.setValue(BlockStateProperties.HORIZONTAL_FACING, facing);
        }
        if (axis != null && state.hasProperty(BlockStateProperties.HORIZONTAL_AXIS)) {
            state = state.setValue(BlockStateProperties.HORIZONTAL_AXIS, axis);
        }
        return state;
    }

    final class VfxLayout extends Layout {
        private final List<GalleryData.Pad> pads = new ArrayList<>();
        static final int SPACING = 7;

        VfxLayout() {
            super("vfx");
        }

        @Override
        void measure() {
            this.depth = 8;
            this.height = 10;
            int r = 6;
            for (VfxKind kind : VfxKind.values()) {
                int[] colors = kind.name().startsWith("CERO") ? CERO_COLORS : new int[] {Vfx.DEFAULT_COLOR};
                for (int color : colors) {
                    this.pads.add(new GalleryData.Pad(kind.name(), color, GalleryPlan.this.frame.at(this.aS + 5, r, 0)));
                    r += SPACING;
                }
            }
            this.rMax = Math.max(12, r);
        }

        @Override
        List<GalleryData.Pad> pads() {
            return this.pads;
        }

        @Override
        void exhibits(Steps s, GalleryData.Section section) {
            Frame f = GalleryPlan.this.frame;
            for (GalleryData.Pad pad : this.pads) {
                int r = f.local(pad.pos())[1];
                s.fill(f.box(this.aS + 4, r - 1, this.aS + 6, r + 1, -1, -1), pos -> pos.equals(pad.pos().below()) ? LIGHT : PAD);
                String colorName = pad.color() == Vfx.DEFAULT_COLOR ? "" : colorName(pad.color());
                s.sign(f.at(this.aS + 3, r, 0), f.yawForward(), grey("sign.bleachmod.devtest.kind.vfx"),
                        Component.literal(pad.kind().toLowerCase(java.util.Locale.ROOT)),
                        colorName.isEmpty() ? Component.empty() : grey("sign.bleachmod.devtest.color." + colorName),
                        Component.literal("/test vfx"));
            }
        }
    }

    static String colorName(int color) {
        return switch (color) {
            case 0xE0162B -> "red";
            case 0x3CFF6A -> "green";
            case 0x14080F -> "black";
            default -> "";
        };
    }

    /**
     * One structure plot: its probed size and where its bounding box sits relative to the chunk it was generated from.
     * A structure that has a game test ({@code bleachmod:site/<path>}) is spawned by a Test Instance Block instead:
     * {@code test} and the size of its box are set, and minY is the layer under that box.
     */
    private record Probe(Holder.Reference<Structure> holder, int size, int offX, int offZ, int minY, int maxY, boolean known,
            Holder.@Nullable Reference<GameTestInstance> test, @Nullable Vec3i box) {
        Probe(Holder.Reference<Structure> holder, int size, int offX, int offZ, int minY, int maxY, boolean known) {
            this(holder, size, offX, offZ, minY, maxY, known, null, null);
        }
    }

    final class StructuresLayout extends Layout {
        private static final int MARGIN = 24;
        private static final int UNKNOWN_SIZE = 64;
        private final boolean probe;
        private final List<Probe> probes = new ArrayList<>();
        private final List<Integer> starts = new ArrayList<>();

        StructuresLayout(boolean probe) {
            super("structures");
            this.probe = probe;
        }

        @Override
        void measure() {
            List<Holder.Reference<Structure>> all = GalleryContent.structures(GalleryPlan.this.level);
            int y0 = GalleryPlan.this.frame.origin().getY();
            for (Holder.Reference<Structure> h : all) {
                Probe p = testPlot(h, y0);
                if (p == null && this.probe) {
                    p = probe(h);
                }
                this.probes.add(p != null ? p : new Probe(h, UNKNOWN_SIZE, 0, 0, y0 - 24, y0 + 32, false));
            }
            // small ones first so they appear without waiting for the big ones; unknown sizes last
            this.probes.sort((x, y) -> x.known() != y.known() ? (x.known() ? -1 : 1) : Integer.compare(x.size(), y.size()));
            int r = 5;
            int deepest = 16;
            for (Probe p : this.probes) {
                this.starts.add(r);
                r += p.size() + 2;
                deepest = Math.max(deepest, p.size());
            }
            this.depth = 4 + deepest;
            this.rMax = Math.max(12, r);
            this.height = 6;
        }

        /** The plot of a structure that has a game test: its box sunk until the ground the test lays is the gallery floor. */
        private @Nullable Probe testPlot(Holder.Reference<Structure> h, int y0) {
            ServerLevel level = GalleryPlan.this.level;
            ResourceKey<GameTestInstance> key = ResourceKey.create(Registries.TEST_INSTANCE, BleachMod.id("site/" + h.key().identifier().getPath()));
            Holder.Reference<GameTestInstance> test = level.registryAccess().get(key).orElse(null);
            Vec3i box = test == null ? null : TestInstanceBlockEntity.getStructureSize(level, key).orElse(null);
            if (box == null) {
                return null;
            }
            int depth = Math.max(0, SiteTest.groundDepth(test.value()));
            return new Probe(h, Math.max(box.getX(), box.getZ()) + MARGIN, 0, 0, y0 - depth - 1, y0 - depth + box.getY() - 1, true, test, box);
        }

        private @Nullable Probe probe(Holder.Reference<Structure> h) {
            ChunkPos base = ChunkPos.containing(GalleryPlan.this.frame.origin());
            int[][] offsets = {{0, 0}, {4, 0}, {0, 4}, {-4, 0}, {0, -4}, {4, 4}, {-4, -4}, {8, 0}, {0, 8}};
            for (int[] o : offsets) {
                ChunkPos c = new ChunkPos(base.x() + o[0], base.z() + o[1]);
                StructureStart start = generate(GalleryPlan.this.level, h, c);
                if (start != null && start.isValid()) {
                    BoundingBox b = start.getBoundingBox();
                    BlockPos centre = b.getCenter();
                    int size = Math.max(b.getXSpan(), b.getZSpan()) + MARGIN;
                    return new Probe(h, size, centre.getX() - c.getMiddleBlockX(), centre.getZ() - c.getMiddleBlockZ(), b.minY(), b.maxY(), true);
                }
            }
            return null;
        }

        @Override
        List<BoundingBox> boxes() {
            Frame f = GalleryPlan.this.frame;
            List<BoundingBox> out = new ArrayList<>();
            out.add(f.box(this.aS, this.rMin, this.aS + 3, this.rMax, -1, this.height));
            for (int i = 0; i < this.probes.size(); i++) {
                Probe p = this.probes.get(i);
                int r0 = this.starts.get(i);
                BoundingBox flat = f.box(this.aS + 4, r0, this.aS + 3 + p.size(), r0 + p.size() - 1, 0, 0);
                out.add(new BoundingBox(flat.minX(), p.minY(), flat.minZ(), flat.maxX(), p.maxY(), flat.maxZ()));
            }
            return out;
        }

        @Override
        void build(Steps s, GalleryData.Section section) {
            Frame f = GalleryPlan.this.frame;
            ground(s, boxes().get(0), this.aS);
            s.sign(f.at(this.aS + 3, 3, 0), f.yawForward(), Component.literal("=========="), section(this.name), Component.literal("=========="));
            if (this.probes.stream().anyMatch(p -> p.test() != null)) {
                s.add(level -> {
                    GalleryJobs.tellCurrent(Component.translatable("message.bleachmod.devtest.structure_tests"));
                    return true;
                });
            }
            for (int i = 0; i < this.probes.size(); i++) {
                Probe p = this.probes.get(i);
                int r0 = this.starts.get(i);
                for (int y = 0; y < 3; y++) {
                    s.set(f.at(this.aS + 3, r0, y), PILLAR);
                }
                s.set(f.at(this.aS + 3, r0, 3), LIGHT);
                if (p.test() != null) {
                    BoundingBox flat = f.box(this.aS + 4, r0, this.aS + 3 + p.size(), r0 + p.size() - 1, 0, 0);
                    BlockPos corner = new BlockPos(flat.minX() + (flat.getXSpan() - p.box().getX()) / 2, p.minY() + 1,
                            flat.minZ() + (flat.getZSpan() - p.box().getZ()) / 2);
                    s.add(new PlaceTest(p, corner, f, this.aS, f.at(this.aS + 3, r0 + 1, 0), f.yawForward(), section));
                    continue;
                }
                s.add(new PlaceStructure(p, f.point(this.aS + 4 + (p.size() - 1) / 2.0, r0 + (p.size() - 1) / 2.0, 0),
                        f.at(this.aS + 3, r0 + 1, 0), f.yawForward(), section, s));
            }
        }

        @Override
        void exhibits(Steps s, GalleryData.Section section) {
        }
    }

    /** Generates a structure the way {@code /place structure} does, with any biome accepted. */
    static @Nullable StructureStart generate(ServerLevel level, Holder.Reference<Structure> holder, ChunkPos chunk) {
        try {
            ChunkGenerator generator = level.getChunkSource().getGenerator();
            RandomState random = level.getChunkSource().randomState();
            return holder.value().generate(holder, level.dimension(), level.registryAccess(), generator, generator.getBiomeSource(),
                    random.createClimateSampler(SamplerContext.EMPTY_UNCACHED), random, level.getStructureTemplateManager(),
                    level.getSeed(), chunk, 0, level, b -> true);
        } catch (RuntimeException e) {
            BleachMod.LOGGER.warn("Gallery could not generate {}", holder.key().identifier(), e);
            return null;
        }
    }

    /**
     * Places one structure over several calls: first picks a chunk so its box lands on the plot (trying neighbours if its
     * own placement rules refuse), then places it one chunk per call as {@code /place structure} does, then labels it.
     */
    private static final class PlaceStructure implements Steps.Step {
        private final Probe probe;
        private final net.minecraft.world.phys.Vec3 centre;
        private final BlockPos signPos;
        private final float view;
        private final GalleryData.Section section;
        private final Steps owner;
        private @Nullable StructureStart start;
        private List<ChunkPos> chunks;
        private int next;
        private boolean failed;
        private boolean labelled;

        PlaceStructure(Probe probe, net.minecraft.world.phys.Vec3 centre, BlockPos signPos, float view, GalleryData.Section section, Steps owner) {
            this.probe = probe;
            this.centre = centre;
            this.signPos = signPos;
            this.view = view;
            this.section = section;
            this.owner = owner;
        }

        @Override
        public boolean run(ServerLevel level) {
            if (this.start == null && !this.failed) {
                ChunkPos target = ChunkPos.containing(BlockPos.containing(this.centre.x - this.probe.offX(), 0, this.centre.z - this.probe.offZ()));
                int[][] tries = {{0, 0}, {1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {-1, -1}, {1, -1}, {-1, 1}};
                for (int[] t : tries) {
                    StructureStart s = generate(level, this.probe.holder(), new ChunkPos(target.x() + t[0], target.z() + t[1]));
                    if (s != null && s.isValid()) {
                        this.start = s;
                        break;
                    }
                }
                if (this.start == null) {
                    this.failed = true;
                    return false;
                }
                BoundingBox b = this.start.getBoundingBox();
                this.section.boxes().add(copy(b));
                GalleryData.get(level.getServer()).changed();
                ChunkPos min = new ChunkPos(b.minX() >> 4, b.minZ() >> 4);
                ChunkPos max = new ChunkPos(b.maxX() >> 4, b.maxZ() >> 4);
                this.chunks = ChunkPos.rangeClosed(min, max).toList();
                return false;
            }
            if (this.start != null && this.next < this.chunks.size()) {
                ChunkPos c = this.chunks.get(this.next++);
                level.getChunk(c.x(), c.z());
                GalleryJobs.captureRun = this.section.run();
                try {
                    this.start.placeInChunk(level, level.structureManager(), level.getChunkSource().getGenerator(), level.getRandom(),
                            new BoundingBox(c.getMinBlockX(), level.getMinY(), c.getMinBlockZ(), c.getMaxBlockX(), level.getMaxY() + 1, c.getMaxBlockZ()), c);
                } finally {
                    GalleryJobs.captureRun = null;
                }
                return false;
            }
            if (!this.labelled) {
                this.labelled = true;
                String path = this.probe.holder().key().identifier().getPath();
                List<String> lines = Steps.wrap(path, 2);
                Component size;
                if (this.start != null) {
                    BoundingBox b = this.start.getBoundingBox();
                    size = Component.literal(b.getXSpan() + "x" + b.getYSpan() + "x" + b.getZSpan() + " y" + b.minY());
                } else {
                    size = Component.translatable("sign.bleachmod.devtest.failed");
                    GalleryJobs.tellCurrent(Component.translatable("message.bleachmod.devtest.structure_failed", path));
                }
                Steps one = new Steps().run(this.section.run());
                one.sign(this.signPos, this.view, Component.translatable("sign.bleachmod.devtest.kind.structure"),
                        Component.literal(lines.get(0)), lines.size() > 1 ? Component.literal(lines.get(1)) : Component.empty(), size);
                one.tasks.forEach(t -> t.step().run(level));
            }
            return true;
        }
    }

    /**
     * Spawns one structure through a vanilla Test Instance Block: loads the plot's chunks in the background, places the
     * block and runs its game test (which builds the structure, see the structure lane's {@code SiteTest}), waits for it,
     * then mends the ground the test's barrier walls stood in and labels the plot. One structure at a time; a waiting
     * call sets {@link GalleryJobs#pause} so the job sleeps until the next tick.
     *
     * <p>The block sits at the bottom corner of its box (vanilla fixes that), which is under the floor when the box is
     * sunk; a ladder shaft at the plot's corner leads down to it. {@code /test resetthat} and {@code /test runthat}
     * work on the structure being looked at without going down.</p>
     */
    private static final class PlaceTest implements Steps.Step {
        /** Ticks to wait for chunks, or for a test that never reports back, before going on anyway. */
        private static final int PATIENCE = 1200;
        private final Probe probe;
        private final BoundingBox box;
        private final BlockPos block;
        private final Frame frame;
        private final int aS;
        private final BlockPos signPos;
        private final float view;
        private final GalleryData.Section section;
        private List<ChunkPos> chunks = List.of();
        private @Nullable GameTestInfo info;
        private int phase;
        private long since;

        PlaceTest(Probe probe, BlockPos corner, Frame frame, int aS, BlockPos signPos, float view, GalleryData.Section section) {
            this.probe = probe;
            Vec3i size = probe.box();
            this.box = new BoundingBox(corner.getX(), corner.getY(), corner.getZ(), corner.getX() + size.getX() - 1,
                    corner.getY() + size.getY() - 1, corner.getZ() + size.getZ() - 1);
            // TestInstanceBlockEntity.getStructurePos: the box starts one up and one south of the block
            this.block = corner.offset(0, -1, -1);
            this.frame = frame;
            this.aS = aS;
            this.signPos = signPos;
            this.view = view;
            this.section = section;
        }

        @Override
        public boolean run(ServerLevel level) {
            long tick = level.getServer().getTickCount();
            if (this.phase == 0) {
                BoundingBox all = new BoundingBox(this.box.minX() - 1, this.box.minY() - 1, this.box.minZ() - 1, this.box.maxX() + 1,
                        this.box.maxY(), this.box.maxZ() + 1);
                this.section.boxes().add(all);
                GalleryData.get(level.getServer()).changed();
                this.chunks = all.intersectingChunks().toList();
                // forced chunks load off the server thread; the test would otherwise load them all inside one tick
                this.chunks.forEach(c -> level.setChunkForced(c.x(), c.z(), true));
                this.since = tick;
                this.phase = 1;
            }
            if (this.phase == 1) {
                if (tick - this.since < PATIENCE && !this.chunks.stream().allMatch(level::areEntitiesActuallyLoadedAndTicking)) {
                    GalleryJobs.pause = true;
                    return false;
                }
                GameTestTicker.SINGLETON.clear();
                this.info = new GameTestInfo(this.probe.test(), Rotation.NONE, level, RetryOptions.noRetries());
                this.info.setTestBlockPos(this.block);
                running = this.info;
                GameTestRunner.Builder.fromInfo(List.of(this.info), level.getServer()).build().start();
                this.since = tick;
                this.phase = 2;
                GalleryJobs.pause = true;
                return false;
            }
            boolean lost = !(level.getBlockEntity(this.block) instanceof TestInstanceBlockEntity);
            if (!this.info.isDone() && !lost && tick - this.since < this.info.getTimeoutTicks() + PATIENCE) {
                GalleryJobs.pause = true;
                return false;
            }
            finish(level);
            return true;
        }

        private void finish(ServerLevel level) {
            boolean ok = this.info.hasSucceeded();
            if (running == this.info) {
                running = null;
            }
            if (!ok && level.getBlockEntity(this.block) instanceof TestInstanceBlockEntity test) {
                test.removeBarriers();
            }
            this.chunks.forEach(c -> level.setChunkForced(c.x(), c.z(), false));
            for (Entity e : level.getEntities((Entity) null, AABB.of(this.box).inflate(1), e -> !(e instanceof Player))) {
                e.addTag(Steps.TAG);
                e.addTag(Steps.runTag(this.section.run()));
            }
            // The test's barrier walls and floor stood one block outside the box and are air now: mend them up to the
            // gallery floor, leaving the column over the block open as a ladder shaft.
            Steps fix = new Steps().run(this.section.run());
            int floorY = this.frame.origin().getY() - 1;
            int low = this.box.minY() - 1;
            BlockState ladder = Blocks.LADDER.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.EAST);
            Function<BlockPos, BlockState> mend = pos -> {
                if (pos.getX() == this.block.getX() && pos.getZ() == this.block.getZ()) {
                    return pos.getY() == this.block.getY() ? null : ladder;
                }
                if (pos.getY() < floorY) {
                    return Blocks.STONE.defaultBlockState();
                }
                int[] l = this.frame.local(pos);
                return floor(l[0], l[1], this.aS);
            };
            if (low <= floorY) {
                int x1 = this.box.minX() - 1;
                int x2 = this.box.maxX() + 1;
                int z1 = this.box.minZ() - 1;
                int z2 = this.box.maxZ() + 1;
                fix.fill(new BoundingBox(x1, low, z1, x2, low, z2), mend);
                if (low < floorY) {
                    fix.fill(new BoundingBox(x1, low + 1, z1, x2, floorY, z1), mend);
                    fix.fill(new BoundingBox(x1, low + 1, z2, x2, floorY, z2), mend);
                    fix.fill(new BoundingBox(x1, low + 1, z1, x1, floorY, z2), mend);
                    fix.fill(new BoundingBox(x2, low + 1, z1, x2, floorY, z2), mend);
                }
            }
            String path = this.probe.holder().key().identifier().getPath();
            List<String> lines = Steps.wrap(path, 2);
            Component size;
            if (ok) {
                size = Component.literal(this.box.getXSpan() + "x" + this.box.getYSpan() + "x" + this.box.getZSpan());
            } else {
                size = Component.translatable("sign.bleachmod.devtest.failed");
                GalleryJobs.tellCurrent(Component.translatable("message.bleachmod.devtest.structure_failed", path));
            }
            fix.sign(this.signPos, this.view, Component.translatable("sign.bleachmod.devtest.kind.structure"),
                    Component.literal(lines.get(0)), lines.size() > 1 ? Component.literal(lines.get(1)) : Component.empty(), size);
            for (Steps.Task task : fix.tasks) {
                while (!task.step().run(level)) {
                    // a fill step works in batches
                }
            }
        }
    }

    static Component[] label(String kindKey, String path) {
        return Steps.label(Component.translatable(kindKey), path);
    }

    // ------------------------------------------------------------------ clearing

    /** Removes gallery entities (and loose items) in the boxes, sets every block in them to air, then sweeps again. */
    static void clear(Steps s, List<BoundingBox> boxes) {
        List<BoundingBox> copies = boxes.stream().map(GalleryPlan::copy).toList();
        Steps.Step sweep = level -> {
            GameTestInfo test = running;
            running = null;
            if (test != null && !test.isDone()) {
                GameTestTicker.SINGLETON.clear(); // a structure test of a cancelled job must not keep building here
            }
            for (BoundingBox b : copies) {
                b.intersectingChunks().forEach(c -> level.setChunkForced(c.x(), c.z(), false));
                for (Entity e : level.getEntities((Entity) null, AABB.of(b).inflate(2),
                        e -> e.entityTags().contains(Steps.TAG) || e instanceof ItemEntity)) {
                    e.discard();
                }
            }
            return true;
        };
        s.add(sweep);
        for (BoundingBox b : copies) {
            s.fill(b, pos -> AIR);
        }
        s.add(sweep);
    }

    /** Ids of every section this plan builds, in order. */
    Set<String> buildSet() {
        return new java.util.LinkedHashSet<>(this.build);
    }
}
