package com.bleachmod.client.quest;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

import com.bleachmod.BleachMod;
import com.bleachmod.client.QuestClient;
import com.bleachmod.core.ModKeys;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.quest.HandbookHooks;
import com.bleachmod.quest.MultiblockGuide;
import com.bleachmod.quest.QuestBook;
import com.bleachmod.quest.StructureGuide;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.DefaultAttributes;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;
import org.joml.Matrix3x2fStack;

/**
 * The handbook's Lore and Index tabs, drawn inside {@link QuestScreen}'s 400 x 232 canvas: a scrolling list on the
 * left, the chosen page on the right.
 * <ul>
 * <li><b>Lore</b>: every history book and journal (texts generated from tools/books), grouped. All readable from the
 * start: the books are plain written books with no id, so tracking "found" would need a new synced store.</li>
 * <li><b>Index</b>, with a search box: player-built structures ({@link MultiblockGuide}, layer diagrams from the
 * validation data), generated structures ({@link StructureGuide}), Hollows and other beings (from the entity
 * registry; a Hollow shows as "???" until met, through {@link HandbookHooks#met}), dimensions and travel, and every
 * block and item of the mod (from the item registry, with its tooltip and how it is obtained).</li>
 * </ul>
 */
final class HandbookPages {
    enum Mode {
        LORE, INDEX
    }

    private enum Kind {
        HEADING, BUILD, SITE, BEING, DIM, BLOCK, ITEM, BOOK
    }

    private record Entry(Kind kind, String id, String name, ItemStack icon, Object data) {
        float height() {
            return this.kind == Kind.HEADING ? HEAD : ROW;
        }
    }

    /** A dimension page: id and an item that stands for it. */
    private record Dim(String id, String icon) {
        String key(String part) {
            return "guide.bleachmod.dim_page." + this.id + "." + part;
        }
    }

    private static final List<Dim> DIMS = List.of(new Dim("soul_society", "bleachmod:senkaimon_lintel"),
            new Dim("hueco_mundo", "bleachmod:garganta_shard"), new Dim("dangai", "bleachmod:hell_butterfly"),
            new Dim("royal_palace", "bleachmod:reishukaku"));

    /** An item drawn at (x, y) in canvas space with a size, for tooltips. */
    record Hover(ItemStack stack, float x, float y, float size) {
    }

    private static final float SMALL = 0.75f;
    private static final float LIST_X = 6f, LIST_W = 118f, ROW = 16f, HEAD = 13f, SEARCH_H = 13f;
    private static final float DET_X = 128f, DET_W = 400f - DET_X - 6f;
    private static final float TEXT_W = 128f;
    private static final float DIA_X = DET_X + TEXT_W + 6f, DIA_W = DET_X + DET_W - DIA_X;
    private static final float BTN = 12f;
    private static final int MAX_CELL = 16;
    private static final int SEARCH_MAX = 32;

    // remembered while the game runs, per tab
    private static final String[] SELECTED = {"", ""};
    private static int layer;
    private static String search = "";

    private final Mode mode;
    private final float top, bottom;
    private final HandbookData data;
    private final Set<String> questRewards = new HashSet<>();
    private final List<Entry> all;
    private List<Entry> shown;
    private String shownFor;
    private float listScroll, textScroll, textContent;
    private final List<Hover> hovers = new ArrayList<>();

    HandbookPages(Mode mode, float top, float bottom, HandbookData data) {
        this.mode = mode;
        this.top = top;
        this.bottom = bottom;
        this.data = data;
        for (QuestBook.Quest q : QuestBook.all()) {
            for (QuestBook.Reward r : q.items()) {
                questRewards.add(r.item());
            }
        }
        this.all = mode == Mode.LORE ? loreEntries() : indexEntries();
    }

    List<Hover> hovers() {
        return this.hovers;
    }

    // ------------------------------------------------------------------ building the lists

    private static Entry heading(String key) {
        return new Entry(Kind.HEADING, "", Component.translatable(key).getString(), ItemStack.EMPTY, null);
    }

    private List<Entry> loreEntries() {
        List<Entry> out = new ArrayList<>();
        for (String group : data.groups) {
            boolean first = true;
            for (HandbookData.Book b : data.books) {
                if (!b.group().equals(group)) {
                    continue;
                }
                if (first) {
                    out.add(heading("guide.bleachmod.ui.lore_group." + group));
                    first = false;
                }
                out.add(new Entry(Kind.BOOK, "book:" + b.id(), Component.translatable(b.key("title")).getString(),
                        QuestClient.stack("minecraft:written_book", 1), b));
            }
        }
        return out;
    }

    private List<Entry> indexEntries() {
        List<Entry> out = new ArrayList<>();
        out.add(heading("guide.bleachmod.ui.build"));
        for (MultiblockGuide g : MultiblockGuide.all()) {
            out.add(new Entry(Kind.BUILD, "build:" + g.id(), Component.translatable(g.key("name")).getString(),
                    QuestClient.stack(g.icon(), 1), g));
        }
        out.add(heading("guide.bleachmod.ui.found"));
        for (StructureGuide.Site s : StructureGuide.SITES) {
            out.add(new Entry(Kind.SITE, "site:" + s.id(), Component.translatable(s.nameKey()).getString(), QuestClient.stack(s.icon(), 1), s));
        }
        out.add(heading("guide.bleachmod.ui.beings"));
        Minecraft mc = Minecraft.getInstance();
        for (EntityType<?> type : BuiltInRegistries.ENTITY_TYPE) {
            Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
            if (!BleachMod.MODID.equals(id.getNamespace()) || type.getCategory() == MobCategory.MISC) {
                continue;
            }
            boolean met = mc.player == null || HandbookHooks.met.test(mc.player, id.getPath());
            String name = met ? type.getDescription().getString() : QuestClient.trGuide("unknown");
            ItemStack egg = met ? QuestClient.stack(id + "_spawn_egg", 1) : ItemStack.EMPTY;
            out.add(new Entry(Kind.BEING, "being:" + id.getPath(), name, egg, met ? type : null));
        }
        out.add(heading("guide.bleachmod.ui.dims"));
        for (Dim d : DIMS) {
            out.add(new Entry(Kind.DIM, "dim:" + d.id(), Component.translatable(d.key("name")).getString(), QuestClient.stack(d.icon(), 1), d));
        }
        List<Entry> blocks = new ArrayList<>();
        List<Entry> items = new ArrayList<>();
        for (Item item : BuiltInRegistries.ITEM) {
            Identifier id = BuiltInRegistries.ITEM.getKey(item);
            if (!BleachMod.MODID.equals(id.getNamespace()) || item instanceof SpawnEggItem) {
                continue;
            }
            ItemStack stack = new ItemStack(item);
            boolean block = item instanceof BlockItem;
            (block ? blocks : items).add(new Entry(block ? Kind.BLOCK : Kind.ITEM, "item:" + id.getPath(), stack.getHoverName().getString(), stack, item));
        }
        out.add(heading("guide.bleachmod.ui.items"));
        out.addAll(items);
        out.add(heading("guide.bleachmod.ui.blocks"));
        out.addAll(blocks);
        return out;
    }

    /** The list as shown: everything, or (Index) the entries whose name holds the search text, under their headings. */
    private List<Entry> shown() {
        String filter = mode == Mode.INDEX ? search.trim().toLowerCase(Locale.ROOT) : "";
        if (shown != null && filter.equals(shownFor)) {
            return shown;
        }
        List<Entry> out = new ArrayList<>();
        Entry pendingHeading = null;
        for (Entry e : all) {
            if (e.kind() == Kind.HEADING) {
                pendingHeading = e;
                continue;
            }
            if (!filter.isEmpty() && !e.name().toLowerCase(Locale.ROOT).contains(filter)) {
                continue;
            }
            if (pendingHeading != null) {
                out.add(pendingHeading);
                pendingHeading = null;
            }
            out.add(e);
        }
        shown = out;
        shownFor = filter;
        listScroll = 0;
        return out;
    }

    private Entry current(List<Entry> entries) {
        int slot = mode.ordinal();
        Entry first = null;
        for (Entry e : entries) {
            if (e.kind() == Kind.HEADING) {
                continue;
            }
            if (first == null) {
                first = e;
            }
            if (e.id().equals(SELECTED[slot])) {
                return e;
            }
        }
        // Keep the open page while a search hides it; otherwise fall back to the first entry.
        for (Entry e : all) {
            if (e.kind() != Kind.HEADING && e.id().equals(SELECTED[slot])) {
                return e;
            }
        }
        if (first != null) {
            SELECTED[slot] = first.id();
            layer = 0;
        }
        return first;
    }

    private static boolean in(float mx, float my, float x, float y, float w, float h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    private float listTop() {
        return mode == Mode.INDEX ? top + SEARCH_H + 2 : top;
    }

    // ------------------------------------------------------------------ drawing

    void draw(GuiGraphicsExtractor g, Font font, float mx, float my) {
        hovers.clear();
        List<Entry> entries = shown();
        if (mode == Mode.INDEX) {
            drawSearch(g, font);
        }
        drawList(g, font, entries, mx, my);
        Entry cur = current(entries);
        if (cur == null) {
            QuestDraw.textCentered(g, font, QuestClient.trGuide("nothing"), DET_X + DET_W / 2f, top + 60, QuestDraw.FAINT, SMALL);
            return;
        }
        switch (cur.kind()) {
            case BUILD -> drawBuild(g, font, (MultiblockGuide) cur.data(), mx, my);
            case SITE -> drawSite(g, font, (StructureGuide.Site) cur.data());
            case BEING -> drawBeing(g, font, cur, my);
            case DIM -> drawDim(g, font, (Dim) cur.data());
            case BLOCK, ITEM -> drawItem(g, font, cur);
            case BOOK -> drawBook(g, font, (HandbookData.Book) cur.data());
            default -> {
            }
        }
    }

    private void drawSearch(GuiGraphicsExtractor g, Font font) {
        QuestDraw.rect(g, LIST_X, top, LIST_W, SEARCH_H, QuestDraw.INK_DEEP);
        QuestDraw.frame(g, LIST_X, top, LIST_W, SEARCH_H, QuestDraw.withAlpha(QuestDraw.PAPER, 0.35f));
        boolean blink = (System.currentTimeMillis() / 500) % 2 == 0;
        if (search.isEmpty()) {
            QuestDraw.text(g, font, QuestClient.trGuide("search"), LIST_X + 4, top + 3.5f, QuestDraw.FAINT, SMALL);
        } else {
            String shownText = search;
            while (font.width(shownText + "_") * SMALL > LIST_W - 8 && shownText.length() > 1) {
                shownText = shownText.substring(1);
            }
            QuestDraw.text(g, font, shownText + (blink ? "_" : ""), LIST_X + 4, top + 3.5f, QuestDraw.PAPER, SMALL);
        }
    }

    private void drawList(GuiGraphicsExtractor g, Font font, List<Entry> entries, float mx, float my) {
        float lt = listTop(), h = bottom - lt;
        QuestDraw.rect(g, LIST_X, lt, LIST_W, h, QuestDraw.INK_DEEP);
        float content = 0;
        for (Entry e : entries) {
            content += e.height();
        }
        listScroll = Mth.clamp(listScroll, 0f, Math.max(0f, content - h));
        g.enableScissor(Math.round(LIST_X), Math.round(lt), Math.round(LIST_X + LIST_W), Math.round(lt + h));
        float y = lt - listScroll;
        String sel = SELECTED[mode.ordinal()];
        for (Entry e : entries) {
            float eh = e.height();
            if (y + eh >= lt && y <= lt + h) {
                if (e.kind() == Kind.HEADING) {
                    QuestDraw.text(g, font, QuestDraw.fit(font, e.name(), LIST_W - 8, SMALL), LIST_X + 4, y + 4, QuestDraw.RED, SMALL);
                    QuestDraw.rect(g, LIST_X + 3, y + eh - 2, LIST_W - 6, 1, QuestDraw.withAlpha(QuestDraw.RED, 0.5f));
                } else {
                    boolean isSel = e.id().equals(sel);
                    boolean hover = in(mx, my, LIST_X, y, LIST_W, eh) && my >= lt && my < lt + h;
                    if (isSel || hover) {
                        QuestDraw.rect(g, LIST_X + 1, y + 1, LIST_W - 2, eh - 2, isSel ? QuestDraw.INK_HOVER : QuestDraw.INK_LIGHT);
                    }
                    if (isSel) {
                        QuestDraw.rect(g, LIST_X + 1, y + 1, 2, eh - 2, QuestDraw.RED);
                    }
                    if (e.icon().isEmpty()) {
                        QuestDraw.textCentered(g, font, "?", LIST_X + 11, y + 5, QuestDraw.FAINT, SMALL);
                    } else {
                        icon(g, e.icon(), LIST_X + 5, y + 2, 0.75f);
                    }
                    QuestDraw.text(g, font, QuestDraw.fit(font, e.name(), LIST_W - 26, SMALL), LIST_X + 20, y + 5,
                            isSel ? QuestDraw.PAPER : QuestDraw.PAPER_DIM, SMALL);
                }
            }
            y += eh;
        }
        g.disableScissor();
        if (content > h) {
            float thumb = Math.max(10f, h * h / content);
            float ty = lt + (h - thumb) * (listScroll / (content - h));
            QuestDraw.rect(g, LIST_X + LIST_W - 2, ty, 2, thumb, QuestDraw.withAlpha(QuestDraw.PAPER, 0.5f));
        }
        QuestDraw.frame(g, LIST_X, lt, LIST_W, h, QuestDraw.withAlpha(QuestDraw.PAPER, 0.15f));
    }

    private void title(GuiGraphicsExtractor g, Font font, ItemStack icon, String name, String sub) {
        float tx = DET_X + 2;
        if (!icon.isEmpty()) {
            icon(g, icon, DET_X + 1, top + 1, 1f);
            tx = DET_X + 20;
        }
        QuestDraw.text(g, font, QuestDraw.fit(font, name, DET_X + DET_W - tx, 1f), tx, top + 1, QuestDraw.PAPER, 1f);
        QuestDraw.text(g, font, QuestDraw.fit(font, sub, DET_X + DET_W - tx, SMALL), tx, top + 12, QuestDraw.withAlpha(QuestDraw.RED, 0.9f), SMALL);
        QuestDraw.rect(g, DET_X, top + 19, DET_W, 1, QuestDraw.withAlpha(QuestDraw.PAPER, 0.2f));
    }

    private float bodyTop() {
        return top + 22f;
    }

    /** Opens the full-width scrolling body; returns the first line's y. Close with {@link #endBody}. */
    private float beginBody(GuiGraphicsExtractor g, float width) {
        float t = bodyTop(), h = bottom - t;
        textScroll = Mth.clamp(textScroll, 0f, Math.max(0f, textContent - h));
        g.enableScissor(Math.round(DET_X), Math.round(t), Math.round(DET_X + width), Math.round(bottom));
        return t + 1 - textScroll;
    }

    private void endBody(GuiGraphicsExtractor g, float y0, float y) {
        textContent = y - y0 + 2;
        g.disableScissor();
        float t = bodyTop(), h = bottom - t;
        if (textContent > h) {
            float thumb = Math.max(10f, h * h / textContent);
            float ty = t + (h - thumb) * (textScroll / (textContent - h));
            QuestDraw.rect(g, DET_X + DET_W - 2, ty, 2, thumb, QuestDraw.withAlpha(QuestDraw.PAPER, 0.5f));
        }
    }

    private float section(GuiGraphicsExtractor g, Font font, String label, float y) {
        QuestDraw.text(g, font, label, DET_X + 2, y, QuestDraw.RED, SMALL);
        return y + 9;
    }

    private void drawBuild(GuiGraphicsExtractor g, Font font, MultiblockGuide guide, float mx, float my) {
        title(g, font, QuestClient.stack(guide.icon(), 1), Component.translatable(guide.key("name")).getString(), QuestClient.trGuide("build_sub"));
        int layers = guide.layers().size();
        layer = Mth.clamp(layer, 0, Math.max(0, layers - 1));

        // Left column: what it does and the parts list (scrolls).
        float t = bodyTop(), b = bottom;
        float y0 = beginBody(g, TEXT_W), y = y0;
        y = paragraph(g, font, Component.translatable(guide.key("what")).getString(), DET_X + 2, y, TEXT_W - 6, QuestDraw.PAPER);
        y += 4;
        y = section(g, font, QuestClient.trGuide("parts"), y);
        for (MultiblockGuide.Part part : guide.parts()) {
            ItemStack stack = QuestClient.stack(part.key().item(), 1);
            icon(g, stack, DET_X + 2, y - 1, 0.625f);
            if (my >= t && my < b) {
                hovers.add(new Hover(stack, DET_X + 2, y - 1, 10));
            }
            String line = part.count() + " x " + label(part.key(), stack);
            for (FormattedCharSequence seq : QuestDraw.wrap(font, line, TEXT_W - 20, SMALL)) {
                QuestDraw.text(g, font, seq, DET_X + 14, y, QuestDraw.PAPER, SMALL);
                y += 8;
            }
            y += 2;
        }
        for (MultiblockGuide.Key key : guide.legend().values()) {
            if (!key.isPart()) {
                marker(g, font, key, DET_X + 3, y - 1, 8);
                QuestDraw.text(g, font, QuestDraw.fit(font, label(key, ItemStack.EMPTY), TEXT_W - 20, SMALL), DET_X + 14, y, QuestDraw.PAPER_DIM, SMALL);
                y += 10;
            }
        }
        textContent = y - y0 + 2;
        g.disableScissor();

        // Right column: layer controls and the grid, seen from above.
        float cy = t;
        arrowButton(g, font, "<", DIA_X, cy, layer > 0, mx, my);
        arrowButton(g, font, ">", DIA_X + DIA_W - BTN, cy, layer < layers - 1, mx, my);
        QuestDraw.textCentered(g, font, QuestClient.trGuide("layer", layer + 1, layers), DIA_X + DIA_W / 2f, cy + 3, QuestDraw.PAPER, SMALL);
        String where = layers <= 1 ? "" : layer == 0 ? QuestClient.trGuide("bottom") : layer == layers - 1 ? QuestClient.trGuide("top") : "";
        QuestDraw.textCentered(g, font, where, DIA_X + DIA_W / 2f, cy + 12, QuestDraw.PAPER_DIM, 0.6f);

        int gw = guide.width(), gd = guide.depth();
        int cell = Math.max(6, Math.min(MAX_CELL, (int) Math.floor((DIA_W - 4) / Math.max(1, Math.max(gw, gd)))));
        float gx = DIA_X + (DIA_W - gw * cell) / 2f;
        float gy = cy + 24;
        QuestDraw.textCentered(g, font, QuestClient.trGuide("north"), DIA_X + DIA_W / 2f, gy - 7, QuestDraw.FAINT, 0.6f);
        List<String> rows = guide.layers().get(layer);
        List<String> below = layer > 0 ? guide.layers().get(layer - 1) : null;
        for (int r = 0; r < gd; r++) {
            for (int c = 0; c < gw; c++) {
                float x = gx + c * cell, y1 = gy + r * cell;
                QuestDraw.rect(g, x, y1, cell, cell, QuestDraw.INK_LIGHT);
                QuestDraw.frame(g, x, y1, cell, cell, QuestDraw.withAlpha(QuestDraw.PAPER, 0.08f));
                MultiblockGuide.Key key = guide.legend().get(rows.get(r).charAt(c));
                if (key == null) {
                    // Nothing required here; a faint dot where the layer below has a block, to line the layers up.
                    if (below != null && guide.legend().containsKey(below.get(r).charAt(c))) {
                        QuestDraw.rect(g, x + cell / 2f - 1, y1 + cell / 2f - 1, 2, 2, QuestDraw.withAlpha(QuestDraw.PAPER, 0.2f));
                    }
                } else if (key.isPart()) {
                    ItemStack stack = QuestClient.stack(key.item(), 1);
                    icon(g, stack, x, y1, cell / 16f);
                    hovers.add(new Hover(stack, x, y1, cell));
                } else {
                    marker(g, font, key, x, y1, cell);
                }
            }
        }
        QuestDraw.frame(g, gx - 1, gy - 1, gw * cell + 2, gd * cell + 2, QuestDraw.withAlpha(QuestDraw.PAPER, 0.3f));
        float ny = gy + gd * cell + 4;
        for (FormattedCharSequence seq : QuestDraw.wrap(font, QuestClient.trGuide("above"), DIA_W, 0.6f)) {
            QuestDraw.text(g, font, seq, DIA_X, ny, QuestDraw.FAINT, 0.6f);
            ny += 6;
        }
    }

    private void drawSite(GuiGraphicsExtractor g, Font font, StructureGuide.Site site) {
        title(g, font, QuestClient.stack(site.icon(), 1), Component.translatable(site.nameKey()).getString(),
                Component.translatable(site.dimension().key()).getString());
        float w = DET_W - 8;
        float y0 = beginBody(g, DET_W), y = y0;
        y = paragraph(g, font, Component.translatable(site.key("about")).getString(), DET_X + 2, y, w, QuestDraw.PAPER) + 4;
        for (String part : new String[] {"rarity", "guards", "loot"}) {
            y = section(g, font, QuestClient.trGuide(part), y);
            y = paragraph(g, font, Component.translatable(site.key(part)).getString(), DET_X + 6, y, w - 4, QuestDraw.PAPER) + 3;
        }
        y = section(g, font, QuestClient.trGuide("locate"), y);
        QuestDraw.text(g, font, site.locate(), DET_X + 6, y, QuestDraw.GOLD, SMALL);
        y = paragraph(g, font, QuestClient.trGuide("locate_note"), DET_X + 6, y + 9, w - 4, QuestDraw.PAPER_DIM);
        endBody(g, y0, y);
    }

    private void drawBeing(GuiGraphicsExtractor g, Font font, Entry e, float my) {
        float w = DET_W - 8;
        if (!(e.data() instanceof EntityType<?> type)) {
            title(g, font, ItemStack.EMPTY, e.name(), "");
            float y0 = beginBody(g, DET_W);
            endBody(g, y0, paragraph(g, font, QuestClient.trGuide("unmet"), DET_X + 2, y0, w, QuestDraw.PAPER_DIM));
            return;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        int tier = ModKeys.tierOf(type);
        boolean plus = type.builtInRegistryHolder().is(ModKeys.PLUS_SOULS);
        String cls = QuestClient.trGuide(tier > 0 ? "class." + tier : plus ? "class.plus" : "class.other");
        title(g, font, e.icon(), e.name(), cls);
        float y0 = beginBody(g, DET_W), y = y0;
        String about = "guide.bleachmod.being." + id.getPath();
        if (Language.getInstance().has(about)) {
            y = paragraph(g, font, Component.translatable(about).getString(), DET_X + 2, y, w, QuestDraw.PAPER) + 4;
        }
        QuestDraw.text(g, font, QuestClient.trGuide("pressure", SpiritPressure.mobRating(type)), DET_X + 2, y, QuestDraw.GOLD, SMALL);
        y += 9;
        double health = health(type);
        if (health > 0) {
            QuestDraw.text(g, font, QuestClient.trGuide("health", (int) Math.round(health)), DET_X + 2, y, QuestDraw.GOLD, SMALL);
            y += 9;
        }
        List<String> drops = data.drops.getOrDefault(id.toString(), List.of());
        if (!drops.isEmpty()) {
            y = section(g, font, QuestClient.trGuide("drops"), y + 3);
            float x = DET_X + 3;
            for (String drop : drops) {
                ItemStack stack = QuestClient.stack(drop, 1);
                if (stack.isEmpty()) {
                    continue;
                }
                if (x + 18 > DET_X + DET_W - 4) {
                    x = DET_X + 3;
                    y += 19;
                }
                QuestDraw.rect(g, x - 1, y - 1, 18, 18, QuestDraw.INK_LIGHT);
                g.item(stack, Math.round(x), Math.round(y));
                if (my >= bodyTop() && my < bottom) {
                    hovers.add(new Hover(stack, x, y, 16));
                }
                x += 20;
            }
            y += 20;
        }
        endBody(g, y0, y);
    }

    @SuppressWarnings("unchecked")
    private static double health(EntityType<?> type) {
        try {
            if (DefaultAttributes.hasSupplier(type)) {
                return DefaultAttributes.getSupplier((EntityType<? extends LivingEntity>) type).getBaseValue(Attributes.MAX_HEALTH);
            }
        } catch (RuntimeException ignored) {
            // no attribute table: leave the line out
        }
        return -1;
    }

    private void drawDim(GuiGraphicsExtractor g, Font font, Dim dim) {
        title(g, font, QuestClient.stack(dim.icon(), 1), Component.translatable(dim.key("name")).getString(), QuestClient.trGuide("dim_sub"));
        float w = DET_W - 8;
        float y0 = beginBody(g, DET_W), y = y0;
        y = paragraph(g, font, Component.translatable(dim.key("about")).getString(), DET_X + 2, y, w, QuestDraw.PAPER) + 4;
        y = section(g, font, QuestClient.trGuide("travel"), y);
        y = paragraph(g, font, Component.translatable(dim.key("travel")).getString(), DET_X + 6, y, w - 4, QuestDraw.PAPER);
        endBody(g, y0, y);
    }

    private void drawItem(GuiGraphicsExtractor g, Font font, Entry e) {
        title(g, font, e.icon(), e.name(), QuestClient.trGuide(e.kind() == Kind.BLOCK ? "block_sub" : "item_sub"));
        float w = DET_W - 8;
        float y0 = beginBody(g, DET_W), y = y0;
        Minecraft mc = Minecraft.getInstance();
        List<Component> lines = mc.player == null ? List.of() : Screen.getTooltipFromItem(mc, e.icon());
        for (int i = 1; i < lines.size(); i++) {
            for (FormattedCharSequence seq : font.split(lines.get(i), Math.max(8, (int) (w / SMALL)))) {
                QuestDraw.text(g, font, seq, DET_X + 2, y, QuestDraw.PAPER, SMALL);
                y += 8;
            }
        }
        y = section(g, font, QuestClient.trGuide("obtain"), y + 4);
        String id = BleachMod.MODID + ":" + e.id().substring("item:".length());
        List<String> ways = new ArrayList<>();
        for (String way : data.obtain.getOrDefault(id, List.of())) {
            ways.add(QuestClient.trGuide("obtain." + way));
        }
        if (questRewards.contains(id)) {
            ways.add(QuestClient.trGuide("obtain.quest"));
        }
        String text = ways.isEmpty() ? QuestClient.trGuide("obtain.other") : String.join(", ", ways);
        y = paragraph(g, font, text, DET_X + 6, y, w - 4, QuestDraw.PAPER_DIM);
        endBody(g, y0, y);
    }

    private void drawBook(GuiGraphicsExtractor g, Font font, HandbookData.Book book) {
        title(g, font, QuestClient.stack("minecraft:written_book", 1), Component.translatable(book.key("title")).getString(),
                QuestClient.trGuide("by", Component.translatable(book.key("author")).getString()));
        float w = DET_W - 8;
        float y0 = beginBody(g, DET_W), y = y0;
        for (int p = 0; p < book.pages(); p++) {
            if (p > 0) {
                QuestDraw.textCentered(g, font, "- " + (p + 1) + " -", DET_X + DET_W / 2f, y, QuestDraw.FAINT, 0.6f);
                y += 8;
            }
            y = paragraph(g, font, Component.translatable(book.key("page" + p)).getString(), DET_X + 2, y, w, QuestDraw.PAPER) + 2;
        }
        endBody(g, y0, y);
    }

    private static String label(MultiblockGuide.Key key, ItemStack stack) {
        if (!key.label().isEmpty()) {
            return Component.translatable(key.label()).getString();
        }
        return stack.isEmpty() ? key.item() : stack.getHoverName().getString();
    }

    /** A cell that is not a block: an outlined "x" for "keep empty", a red seal for "stand here". */
    private static void marker(GuiGraphicsExtractor g, Font font, MultiblockGuide.Key key, float x, float y, float size) {
        if (key.equals(MultiblockGuide.STAND_HERE)) {
            QuestDraw.rect(g, x + size * 0.2f, y + size * 0.2f, size * 0.6f, size * 0.6f, QuestDraw.RED);
            QuestDraw.textCentered(g, font, "!", x + size / 2f, y + size / 2f - 3, QuestDraw.PAPER, 0.75f);
        } else {
            QuestDraw.frame(g, x + 1, y + 1, size - 2, size - 2, QuestDraw.withAlpha(QuestDraw.PAPER, 0.5f));
            QuestDraw.textCentered(g, font, "x", x + size / 2f, y + size / 2f - 3, QuestDraw.PAPER_DIM, 0.75f);
        }
    }

    private static void arrowButton(GuiGraphicsExtractor g, Font font, String s, float x, float y, boolean enabled, float mx, float my) {
        boolean hover = enabled && in(mx, my, x, y, BTN, BTN);
        QuestDraw.rect(g, x, y, BTN, BTN, hover ? QuestDraw.INK_HOVER : QuestDraw.INK_DEEP);
        QuestDraw.frame(g, x, y, BTN, BTN, enabled ? QuestDraw.RED : QuestDraw.withAlpha(QuestDraw.PAPER, 0.2f));
        QuestDraw.textCentered(g, font, s, x + BTN / 2f, y + 2, enabled ? QuestDraw.PAPER : QuestDraw.FAINT, 1f);
    }

    private static float paragraph(GuiGraphicsExtractor g, Font font, String s, float x, float y, float width, int color) {
        for (String para : s.split("\n")) {
            for (FormattedCharSequence line : QuestDraw.wrap(font, para, width, SMALL)) {
                QuestDraw.text(g, font, line, x, y, color, SMALL);
                y += 8;
            }
            y += 2;
        }
        return y;
    }

    private static void icon(GuiGraphicsExtractor g, ItemStack stack, float x, float y, float scale) {
        if (stack.isEmpty()) {
            return;
        }
        Matrix3x2fStack pose = g.pose();
        pose.pushMatrix();
        pose.translate(x, y);
        pose.scale(scale, scale);
        g.item(stack, 0, 0);
        pose.popMatrix();
    }

    // ------------------------------------------------------------------ input

    /** A left click in canvas space. Returns true if it was used; sets {@code changed[0]} when a click sound fits. */
    boolean click(float mx, float my, boolean[] changed) {
        List<Entry> entries = shown();
        float lt = listTop();
        if (in(mx, my, LIST_X, lt, LIST_W, bottom - lt)) {
            float y = lt - listScroll;
            for (Entry e : entries) {
                if (e.kind() != Kind.HEADING && my >= y && my < y + e.height() && !e.id().equals(SELECTED[mode.ordinal()])) {
                    SELECTED[mode.ordinal()] = e.id();
                    layer = 0;
                    textScroll = 0;
                    changed[0] = true;
                }
                y += e.height();
            }
            return true;
        }
        Entry cur = current(entries);
        if (cur != null && cur.data() instanceof MultiblockGuide guide) {
            float cy = bodyTop();
            if (in(mx, my, DIA_X, cy, BTN, BTN) && layer > 0) {
                layer--;
                changed[0] = true;
                return true;
            }
            if (in(mx, my, DIA_X + DIA_W - BTN, cy, BTN, BTN) && layer < guide.layers().size() - 1) {
                layer++;
                changed[0] = true;
                return true;
            }
        }
        return false;
    }

    boolean scroll(float mx, float my, float step) {
        if (in(mx, my, LIST_X, listTop(), LIST_W, bottom - listTop())) {
            listScroll += step;
            return true;
        }
        if (in(mx, my, DET_X, bodyTop(), DET_W, bottom - bodyTop())) {
            textScroll += step;
            return true;
        }
        return false;
    }

    /** Index search: a typed character. Returns true if taken. */
    boolean type(String s) {
        if (mode != Mode.INDEX || search.length() >= SEARCH_MAX) {
            return false;
        }
        search += s;
        return true;
    }

    /** Index search: backspace. Returns true if taken. */
    boolean backspace() {
        if (mode != Mode.INDEX || search.isEmpty()) {
            return false;
        }
        search = search.substring(0, search.length() - 1);
        return true;
    }
}
