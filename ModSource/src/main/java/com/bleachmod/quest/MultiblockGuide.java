package com.bleachmod.quest;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/**
 * A player-built multiblock as the handbook's Structures tab shows it: layers of cells (bottom first), a legend, and the
 * parts list counted from the cells. Common code, no client classes: the screen reads it, the owning lane supplies it.
 *
 * <p>Hook: each lane builds its guide from the <b>same</b> pattern data its validation code reads, and registers a
 * supplier in its {@code <Lane>Init.init} with {@link #register}. The supplier runs on first use (after registries are
 * filled), so it may look blocks up. Text keys: {@code guide.bleachmod.build.<id>.name} and {@code .what}.
 *
 * @param id     short id, also the lang key part
 * @param icon   item id shown beside the name
 * @param order  sort order in the list
 * @param layers bottom layer first; each layer is rows from north (top) to south, each char one cell; ' ' = anything
 * @param legend what each char stands for
 */
public record MultiblockGuide(String id, String icon, int order, List<List<String>> layers, Map<Character, Key> legend) {
    /** A legend entry. {@code item} is an item id; an empty item is a marker (keep empty, stand here), not a part. */
    public record Key(String item, String label) {
        public boolean isPart() {
            return !this.item.isEmpty();
        }
    }

    /** One cell of a pattern, in block offsets from any origin. {@code key} says what goes there. */
    public record Cell(int x, int y, int z, Key key) {
    }

    /** A part with how many are needed. */
    public record Part(char symbol, Key key, int count) {
    }

    /** Marker: the space must stay empty. */
    public static final Key KEEP_EMPTY = new Key("", "guide.bleachmod.ui.keep_empty");
    /** Marker: where the player stands. */
    public static final Key STAND_HERE = new Key("", "guide.bleachmod.ui.stand_here");

    public static Key block(String itemId) {
        return new Key(itemId, "");
    }

    private static final String SYMBOLS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    private static final List<Supplier<MultiblockGuide>> SOURCES = new ArrayList<>();
    private static List<MultiblockGuide> resolved;

    /** Called by the owning lane in its init. */
    public static synchronized void register(Supplier<MultiblockGuide> source) {
        SOURCES.add(source);
        resolved = null;
    }

    /** Every registered guide, in order. A guide whose supplier fails is left out rather than breaking the book. */
    public static synchronized List<MultiblockGuide> all() {
        if (resolved == null) {
            List<MultiblockGuide> out = new ArrayList<>();
            for (Supplier<MultiblockGuide> source : SOURCES) {
                try {
                    MultiblockGuide guide = source.get();
                    if (guide != null) {
                        out.add(guide);
                    }
                } catch (RuntimeException e) {
                    com.bleachmod.BleachMod.LOGGER.warn("Multiblock guide failed to build", e);
                }
            }
            out.sort(Comparator.comparingInt(MultiblockGuide::order));
            resolved = List.copyOf(out);
        }
        return resolved;
    }

    /** Builds the layered grid from loose cells: bounds from the cells, one symbol per distinct key. */
    public static MultiblockGuide of(String id, String icon, int order, List<Cell> cells) {
        int minX = Integer.MAX_VALUE, minY = Integer.MAX_VALUE, minZ = Integer.MAX_VALUE;
        int maxX = Integer.MIN_VALUE, maxY = Integer.MIN_VALUE, maxZ = Integer.MIN_VALUE;
        for (Cell c : cells) {
            minX = Math.min(minX, c.x());
            minY = Math.min(minY, c.y());
            minZ = Math.min(minZ, c.z());
            maxX = Math.max(maxX, c.x());
            maxY = Math.max(maxY, c.y());
            maxZ = Math.max(maxZ, c.z());
        }
        Map<Key, Character> symbols = new LinkedHashMap<>();
        Map<Character, Key> legend = new LinkedHashMap<>();
        char[][][] grid = new char[maxY - minY + 1][maxZ - minZ + 1][maxX - minX + 1];
        for (char[][] layer : grid) {
            for (char[] row : layer) {
                java.util.Arrays.fill(row, ' ');
            }
        }
        for (Cell c : cells) {
            Character s = symbols.get(c.key());
            if (s == null) {
                s = SYMBOLS.charAt(Math.min(symbols.size(), SYMBOLS.length() - 1));
                symbols.put(c.key(), s);
                legend.put(s, c.key());
            }
            grid[c.y() - minY][c.z() - minZ][c.x() - minX] = s;
        }
        List<List<String>> layers = new ArrayList<>();
        for (char[][] layer : grid) {
            List<String> rows = new ArrayList<>();
            for (char[] row : layer) {
                rows.add(new String(row));
            }
            layers.add(List.copyOf(rows));
        }
        return new MultiblockGuide(id, icon, order, List.copyOf(layers), Map.copyOf(legend));
    }

    /** The parts list: each part symbol with how many cells use it, in legend order. Markers are left out. */
    public List<Part> parts() {
        Map<Character, Integer> counts = new LinkedHashMap<>();
        for (List<String> layer : this.layers) {
            for (String row : layer) {
                for (char ch : row.toCharArray()) {
                    Key key = this.legend.get(ch);
                    if (key != null && key.isPart()) {
                        counts.merge(ch, 1, Integer::sum);
                    }
                }
            }
        }
        List<Part> out = new ArrayList<>();
        counts.forEach((ch, n) -> out.add(new Part(ch, this.legend.get(ch), n)));
        return out;
    }

    /** Lang key under {@code guide.bleachmod.build.<id>.}. */
    public String key(String part) {
        return "guide.bleachmod.build." + this.id + "." + part;
    }

    public int width() {
        return this.layers.isEmpty() || this.layers.getFirst().isEmpty() ? 0 : this.layers.getFirst().getFirst().length();
    }

    public int depth() {
        return this.layers.isEmpty() ? 0 : this.layers.getFirst().size();
    }
}
