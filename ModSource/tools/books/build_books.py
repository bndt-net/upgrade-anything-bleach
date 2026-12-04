#!/usr/bin/env python3
"""Build the lore books from the Markdown files beside this script.

    python tools/books/build_books.py          (from ModSource)

Writes
  data/bleachmod/loot_table/books/<id>.json   one written book per source, styled pages, own icon, name and lore line
  data/bleachmod/loot_table/books/random.json, random_quincy.json   the pick tables the chests use
  tools/lang/books.json                       lang keys (merge with tools/build_lang.py)
  assets/bleachmod/handbook/lore.json         the Soul Reaper's Handbook index (same texts, plain, one key per
                                              source page: lore.bleachmod.<id>.title | author | kind | page<n>)
and first rebuilds the bleachmod:lore font (lore_font.py).

Source format (plain Markdown, readable as is)
  # Title                         first line
  author: Seireitei Archives      front matter, one "key: value" per line, up to the first ---
  house: archive                    house style, see house_styles.py
  emblem: flame                     title-page emblem (lore_font EMBLEMS)
  kind: A record of the Court       subtitle on the title page and the item's lore line
  volume: 2/3                       optional: "Volume II of III" on the title page and the item
  motto: ...                        optional: one italic line on the title page
  ---                             a page break; every section between two --- is one book page
  ## Heading                      chapter heading; the next paragraph opens with the house lead (drop capital...)
  ### Day 4                       dated entry heading (journals)
  > text                          quoted passage, set in with a bar
  note: text                      marginal note / aside, set in with the house note mark
  ***                             divider ornament (the house rule)
  plain lines                     a paragraph; a blank line starts a new one
  inline: **bold**  *italic*  __underline__  ~~struck~~  "speech" (curly quotes, speech colour)  :glyph: (a mark)

Fails the build when a title is over 32 characters, a line would be wider than the 114 px page, a page needs
more than 14 lines, a character has no known width, or a glyph or house is unknown.

Formats checked against References/ModdingDocs/minecraft-sources-26.3:
  world/item/component/WrittenBookContent.java   title (<= 32), author, generation 0..3, pages: text components
                                                 (flatRestrictedCodec 32767), resolved
  client/gui/screens/inventory/BookViewScreen.java  font.split(page, 114); min(128 / 9, lines) = 14 lines shown;
                                                 default page style: black, no shadow
  client/StringSplitter.java                     breaks at '\\n' and only wraps when width > 114
  network/chat/Style.java                        color, bold, italic, underlined, strikethrough, font (an id)
  network/chat/contents/TranslatableContents.java  translate, fallback, with
  core/component/DataComponents.java             custom_name, lore (ItemLore, <= 256 lines), item_model (an id
                                                 of assets/<ns>/items/<path>.json, client/resources/model/
                                                 ClientItemInfoLoader.java), written_book_content
  world/item/ItemStack.java                      a custom_name is drawn italic unless the component says otherwise
  world/level/storage/loot/functions/SetComponentsFunction.java  "minecraft:set_components", "components"
  world/level/storage/loot/entries/NestedLootTable.java          "minecraft:loot_table", "value"
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import glyph_metrics  # noqa: E402
import lore_font  # noqa: E402
from house_styles import HOUSES, PAGE_WIDTH, PAGE_LINES  # noqa: E402

OUT = HERE.parent.parent / "src/main/resources/data/bleachmod/loot_table/books"
NS = "bleachmod"
FONT = f"{NS}:lore"
TITLE_MAX = 32
MIN_PAGES, MAX_PAGES = 6, 14          # source pages (handbook keys); the written book adds a title page

QUINCY_FULLBRING = {"the_quincy_and_the_great_purge", "fullbring_the_soul_of_things"}
LANG_OUT = HERE.parent / "lang" / "books.json"
LORE_INDEX = HERE.parent.parent / "src/main/resources/assets/bleachmod/handbook/lore.json"
GROUP_ORDER = ["souls", "soul_society", "hueco_mundo", "quincy", "other", "expedition"]
GROUPS = {
    "on_souls_and_hollows": "souls", "the_balance_of_souls": "souls", "the_menos_classes": "souls",
    "asauchi_and_the_naming_of_swords": "souls", "shikai_and_bankai": "souls",
    "founding_of_the_gotei_13": "soul_society", "the_thirteen_divisions": "soul_society",
    "kido_the_demon_arts": "soul_society", "the_royal_guard": "soul_society", "the_soul_king": "soul_society",
    "the_shiba_clan_and_the_cannon": "soul_society", "the_dangai": "soul_society",
    "hueco_mundo_and_las_noches": "hueco_mundo", "the_arrancar_and_the_espada": "hueco_mundo",
    "the_quincy_and_the_great_purge": "quincy",
    "the_visored": "other", "fullbring_the_soul_of_things": "other", "urahara_field_notes": "other",
    "expedition_journal_1": "expedition", "expedition_journal_2": "expedition", "expedition_journal_3": "expedition",
}
QUINCY_POOL = ["the_quincy_and_the_great_purge", "the_balance_of_souls", "on_souls_and_hollows"]
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

GLYPHS = {}          # name -> {"char", "advance", "painted", ...}; filled in main()
BY_CHAR = {}


def fail(msg):
    sys.exit("build_books: ERROR: " + msg)


# ============================================================ text atoms
# A styled character: (ch, style) where style is a tuple of (key, value) pairs, hashable and comparable.

def st(**kw):
    return tuple(sorted((k, v) for k, v in kw.items() if v not in (None, False)))


def restyle(style, **kw):
    d = dict(style)
    d.update(kw)
    return st(**d)


def sget(style, key):
    for k, v in style:
        if k == key:
            return v
    return None


def width_of(ch, style):
    if sget(style, "font") == FONT:
        g = BY_CHAR.get(ch)
        if g is None:
            fail(f"U+{ord(ch):04X} is not a bleachmod:lore glyph")
        return g["advance"] + (1 if sget(style, "bold") else 0)
    try:
        return glyph_metrics.char_width(ch, bool(sget(style, "bold")))
    except KeyError as e:
        fail(str(e))


def width(atoms):
    return sum(width_of(c, s) for c, s in atoms)


def glyph(name, color):
    g = GLYPHS.get(name)
    if g is None:
        fail(f"unknown glyph '{name}'")
    return (g["char"], st(font=FONT, color="#FFFFFF" if g["painted"] else color))


def pad(px):
    """Exact horizontal space from the lore font's space glyphs."""
    out = []
    px = int(px)
    while px >= 64:
        out.append(glyph("sp64", None))
        px -= 64
    while px >= 32:
        out.append(glyph("sp32", None))
        px -= 32
    if px > 0:
        out.append(glyph(f"sp{px}", None))
    return out


def text(s, **style):
    sty = st(**style)
    return [(c, sty) for c in s]


# ============================================================ inline markup
INLINE = re.compile(r"\*\*|\*|__|~~|\"|:([a-z0-9_]+):")


def inline(s, house, color, italic=False, bold=False):
    """Markup string -> atoms. Toggles: ** bold, * italic, __ underline, ~~ strike, " speech; :name: a mark glyph."""
    atoms = []
    flags = {"bold": bold, "italic": italic, "underlined": False, "strikethrough": False, "speech": False}
    pos = 0

    def emit(chunk):
        col = house["speech"] if flags["speech"] else color
        sty = st(color=col, bold=flags["bold"], italic=flags["italic"] or (flags["speech"] and not italic),
                 underlined=flags["underlined"], strikethrough=flags["strikethrough"])
        atoms.extend((c, sty) for c in chunk)

    for m in INLINE.finditer(s):
        emit(s[pos:m.start()])
        tok = m.group(0)
        if m.group(1):
            name = m.group(1)
            if name not in GLYPHS:
                emit(tok)       # not a glyph: keep the text as written
            else:
                atoms.append(glyph(name, house["mark"]))
        elif tok == "**":
            flags["bold"] = not flags["bold"]
        elif tok == "*":
            flags["italic"] = not flags["italic"]
        elif tok == "__":
            flags["underlined"] = not flags["underlined"]
        elif tok == "~~":
            flags["strikethrough"] = not flags["strikethrough"]
        elif tok == '"':
            if not flags["speech"]:
                flags["speech"] = True
                emit("“")
            else:
                emit("”")
                flags["speech"] = False
        pos = m.end()
    emit(s[pos:])
    return atoms


def plain(s):
    """Markup string -> handbook text (no styling)."""
    s = re.sub(r":([a-z0-9_]+):", lambda m: "" if m.group(1) in GLYPHS else m.group(0), s)
    s = s.replace("**", "").replace("__", "").replace("~~", "")
    s = re.sub(r"(?<!\w)\*|\*(?!\w)", "", s)
    s = re.sub(r'"([^"]*)"', "“\\1”", s)
    return re.sub(r"\s+", " ", s).strip()


# ============================================================ wrapping
def wrap(atoms, first_width, rest_width, where):
    """Greedy wrap at spaces. first_width may be a list: the width of line 0, 1, ... (the last one repeats).
    Returns lists of atoms; a word wider than its line is an error."""
    widths = first_width if isinstance(first_width, list) else [first_width]
    widths = widths + [rest_width]

    def limit(i):
        return widths[min(i, len(widths) - 1)]

    words = []
    cur = []
    for a in atoms:
        if a[0] == " " and sget(a[1], "font") is None:
            if cur:
                words.append((cur, a))
                cur = []
        else:
            cur.append(a)
    if cur:
        words.append((cur, (" ", st())))
    lines, line, w = [], [], 0.0
    prev_space = None
    for word, space in words:
        ww = width(word)
        if line:
            sw = width_of(" ", prev_space[1])
            if w + sw + ww <= limit(len(lines)):
                line += [prev_space] + word
                w += sw + ww
                prev_space = space
                continue
            lines.append(line)
        if ww > limit(len(lines)):
            fail(f"{where}: '{''.join(c for c, _ in word)}' is wider than the page")
        line, w = list(word), ww
        prev_space = space
    if line:
        lines.append(line)
    return lines


def center(atoms, avail=PAGE_WIDTH):
    w = width(atoms)
    return pad((avail - w) // 2) + atoms


def align(atoms, how):
    return center(atoms) if how == "center" else atoms


# ============================================================ source parsing
def parse(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or not lines[0].startswith("# "):
        fail(f"{path.name}: first line must be '# Title'")
    title = lines[0][2:].strip()
    meta = {}
    i = 1
    while i < len(lines) and lines[i].strip() != "---":
        ln = lines[i].strip()
        if ln:
            if ":" not in ln:
                fail(f"{path.name}: front matter line '{ln}' is not 'key: value'")
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip()
        i += 1
    for need in ("author", "house", "emblem", "kind"):
        if need not in meta:
            fail(f"{path.name}: front matter needs '{need}:'")
    if meta["house"] not in HOUSES:
        fail(f"{path.name}: unknown house '{meta['house']}'")
    if len(title) > TITLE_MAX:
        fail(f"{path.name}: title '{title}' is {len(title)} chars (max {TITLE_MAX})")
    pages, cur = [], []
    for ln in lines[i + 1:]:
        if ln.strip() == "---":
            pages.append(cur)
            cur = []
        else:
            cur.append(ln.rstrip())
    pages.append(cur)
    pages = [blocks(p, path.name) for p in pages if "".join(p).strip()]
    if not MIN_PAGES <= len(pages) <= MAX_PAGES:
        fail(f"{path.name}: {len(pages)} pages (need {MIN_PAGES}-{MAX_PAGES})")
    return title, meta, pages


def blocks(lines, name):
    """Source lines of one page -> [(kind, text)] with kind in heading, entry, quote, note, divider, para."""
    out, para, quote = [], [], []

    def flush():
        if para:
            out.append(("para", " ".join(para)))
            para.clear()
        if quote:
            out.append(("quote", " ".join(quote)))
            quote.clear()

    for ln in lines:
        s = ln.strip()
        if not s:
            flush()
        elif s.startswith("### "):
            flush()
            out.append(("entry", s[4:].strip()))
        elif s.startswith("## "):
            flush()
            out.append(("heading", s[3:].strip()))
        elif s == "***":
            flush()
            out.append(("divider", ""))
        elif s.startswith(">"):
            if para:
                flush()
            quote.append(s[1:].strip())
        elif s.lower().startswith("note:"):
            flush()
            out.append(("note", s[5:].strip()))
        else:
            if quote:
                flush()
            para.append(s)
    flush()
    return out


# ============================================================ page layout
class Book:
    def __init__(self, ident, title, meta, pages):
        self.id = ident
        self.title = title
        self.meta = meta
        self.src_pages = pages
        self.h = HOUSES[meta["house"]]
        vol = meta.get("volume")
        self.volume = tuple(int(x) for x in vol.split("/")) if vol else None

    def where(self, n):
        return f"{self.id}.md page {n}"

    # ---------------------------------------------------- title page
    def title_page(self):
        h = self.h
        how = h["title_align"]
        L = []
        if h["corners"]:
            top = [glyph("corner_tl", h["mark"])]
            tr = [glyph("corner_tr", h["mark"])]
            L.append(top + pad(PAGE_WIDTH - width(top) - width(tr)) + tr)
        L.append(align([glyph(self.meta["emblem"], h["mark"])], how))
        L.append([])                                    # the emblem is two lines tall
        body = []
        t = self.title.upper() if h["title_upper"] else self.title
        for ln in wrap(text(t, color=h["head"], bold=True), PAGE_WIDTH - 8, PAGE_WIDTH - 8, self.where(0)):
            body.append(align(ln, how))
        body.append(align([glyph("rule_" + h["rule"], h["mark"])], how))
        for ln in wrap(inline(self.meta["kind"], h, h["note"], italic=True), PAGE_WIDTH - 8, PAGE_WIDTH - 8,
                       self.where(0)):
            body.append(align(ln, how))
        body.append([])
        for ln in wrap(text(self.meta["author"], color=h["ink"]), PAGE_WIDTH - 8, PAGE_WIDTH - 8, self.where(0)):
            body.append(align(ln, how))
        if self.volume:
            v = f"Volume {ROMAN[self.volume[0]]} of {ROMAN[self.volume[1]]}"
            body.append(align(text(v, color=h["accent"], bold=True), how))
        if self.meta.get("motto"):
            body.append([])
            for ln in wrap(inline(self.meta["motto"], h, h["note"], italic=True), PAGE_WIDTH - 12,
                           PAGE_WIDTH - 12, self.where(0)):
                body.append(align(ln, how))
        room = PAGE_LINES - len(L) - (1 if h["corners"] else 0)
        if len(body) > room:
            fail(f"{self.where(0)}: title page needs {len(body) + len(L)} lines")
        top_gap = (room - len(body)) // 2
        L += [[]] * top_gap + body
        if h["corners"]:
            L += [[]] * (PAGE_LINES - 1 - len(L))
            bl = [glyph("corner_bl", h["mark"])]
            br = [glyph("corner_br", h["mark"])]
            L.append(bl + pad(PAGE_WIDTH - width(bl) - width(br)) + br)
        return L

    # ---------------------------------------------------- body blocks
    def heading(self, s, n):
        h = self.h
        if h["heading"] == "center":
            core = inline(s, h, h["head"], bold=True)
            for name, gap in ((h["head_mark"], 4), ("dot", 3)):    # a smaller mark when the heading is long
                mk = glyph(name, h["mark"])
                full = [mk] + pad(gap) + core + pad(gap) + [mk]
                if width(full) <= PAGE_WIDTH:
                    return [center(full)]
            return [center(ln) for ln in wrap(core, PAGE_WIDTH, PAGE_WIDTH, self.where(n))]
        if h["heading"] == "bar":
            pre = [glyph(h["head_mark"], h["mark"])] + pad(3)
            core = inline(s.upper(), h, h["head"], bold=True)
        else:
            pre = [glyph(h["head_mark"], h["mark"])] + pad(3)
            core = [(c, restyle(sty, underlined=True)) for c, sty in inline(s, h, h["head"], bold=True)]
        lines = wrap(core, PAGE_WIDTH - width(pre), PAGE_WIDTH - width(pre), self.where(n))
        return [pre + lines[0]] + [pad(width(pre)) + ln for ln in lines[1:]]

    def entry(self, s, n):
        h = self.h
        pre = [glyph(h["entry_mark"], h["mark"])] + pad(3)
        core = inline(s, h, h["accent"], bold=True)
        if self.meta["house"] == "journal1":
            core = [(c, restyle(sty, underlined=True)) for c, sty in core]
        lines = wrap(core, PAGE_WIDTH - width(pre), PAGE_WIDTH - width(pre), self.where(n))
        return [pre + lines[0]] + [pad(width(pre)) + ln for ln in lines[1:]]

    def paragraph(self, s, n, lead, jitter_seed):
        h = self.h
        atoms = inline(s, h, h["ink"])
        jit = h["jitter"]

        def jitter(i):
            if not jit:
                return 0
            return (jitter_seed * 7 + i * 5 + (i * i) % 3) % (jit + 1)

        mode = h["lead"] if lead else "none"
        if mode == "cap":
            first = atoms[0][0] if atoms else ""
            if not ("A" <= first <= "Z"):
                mode = "word"
        if mode == "cap":
            cap = glyph(f"cap_{h['cap']}_{atoms[0][0]}", h["head"])
            rest = atoms[1:]
            gap = 2
            if rest and rest[0][0] == " ":
                rest = rest[1:]
                gap = 5
            indent = width([cap]) + gap
            # the capital covers two lines: the first two lines are set in by its width
            lines = wrap(rest, [PAGE_WIDTH - indent, PAGE_WIDTH - indent], PAGE_WIDTH, self.where(n))
            out = [[cap] + pad(gap) + lines[0]]
            out.append(pad(indent) + lines[1] if len(lines) > 1 else [])
            return out + lines[2:]
        if mode == "word":
            k = 0
            while k < len(atoms) and atoms[k][0] != " ":
                d = dict(atoms[k][1])
                d.update(bold=True, color=h["accent"])
                atoms[k] = (atoms[k][0], st(**d))
                k += 1
        widths = [PAGE_WIDTH - jitter(i) for i in range(PAGE_LINES)]
        lines = wrap(atoms, widths, PAGE_WIDTH - jit, self.where(n))
        return [pad(jitter(i)) + ln if jitter(i) else ln for i, ln in enumerate(lines)]

    def quote(self, s, n):
        h = self.h
        pre = pad(2) + [glyph("qbar", h["mark"])] + pad(4)
        lines = wrap(inline(s, h, h["speech"], italic=True), PAGE_WIDTH - width(pre), PAGE_WIDTH - width(pre),
                     self.where(n))
        return [pre + ln for ln in lines]

    def note(self, s, n):
        h = self.h
        pre = [glyph(h["note_mark"], h["mark"])] + pad(3)
        lines = wrap(inline(s, h, h["note"], italic=True), PAGE_WIDTH - width(pre) - 4, PAGE_WIDTH - width(pre) - 4,
                     self.where(n))
        return [pad(2) + pre + lines[0]] + [pad(2 + width(pre)) + ln for ln in lines[1:]]

    def divider(self):
        return [center([glyph("rule_" + self.h["rule"], self.h["mark"])])]

    def body_page(self, n, blocks_, first_page, last_page):
        h = self.h
        L = []
        prev = None
        lead_next = first_page
        for kind, s in blocks_:
            gap = h["para_gap"] and prev is not None and prev not in ("heading", "entry", "divider") \
                and kind not in ("divider",)
            if gap:
                L.append([])
            if kind == "heading":
                L += self.heading(s, n)
                lead_next = True
            elif kind == "entry":
                L += self.entry(s, n)
            elif kind == "para":
                L += self.paragraph(s, n, lead_next, n)
                lead_next = False
            elif kind == "quote":
                L += self.quote(s, n)
            elif kind == "note":
                L += self.note(s, n)
            elif kind == "divider":
                L += self.divider()
            prev = kind
        if h["blot_every"] and n % h["blot_every"] == 0 and not last_page and L:
            blot = [glyph("blot1" if n % 2 else "blot3", h["ink"])]
            if width(L[-1]) + 6 + width(blot) <= PAGE_WIDTH:
                L[-1] = L[-1] + pad(5) + blot
        if last_page:
            end = []
            for i, name in enumerate(h["end"]):
                if i:
                    end += pad(3)
                end.append(glyph(name, h["mark"]))
            if len(L) <= PAGE_LINES - 2:
                L += [[], center(end)]
            elif len(L) == PAGE_LINES - 1:
                L.append(center(end))
            elif width(L[-1]) + 6 + width(end) <= PAGE_WIDTH:
                L[-1] = L[-1] + pad(6) + end
            else:
                fail(f"{self.where(n)}: no room for the end mark (shorten the last page)")
        if len(L) > PAGE_LINES:
            fail(f"{self.where(n)}: needs {len(L)} lines, a book page holds {PAGE_LINES} (split it with ---)")
        for i, ln in enumerate(L):
            if width(ln) > PAGE_WIDTH:
                fail(f"{self.where(n)}: line {i + 1} is {width(ln)} px wide (max {PAGE_WIDTH})")
        return L

    def layout(self):
        """All pages as lists of lines of atoms (title page first)."""
        pages = [self.title_page()]
        for n, bl in enumerate(self.src_pages, 1):
            pages.append(self.body_page(n, bl, n == 1, n == len(self.src_pages)))
        for n, p in enumerate(pages):
            if len(p) > PAGE_LINES:
                fail(f"{self.where(n)}: {len(p)} lines (max {PAGE_LINES})")
            for i, ln in enumerate(p):
                if width(ln) > PAGE_WIDTH:
                    fail(f"{self.where(n)}: line {i + 1} is {width(ln)} px wide (max {PAGE_WIDTH})")
        return pages

    # ---------------------------------------------------- handbook text
    def plain_pages(self):
        out = []
        for bl in self.src_pages:
            parts = []
            for kind, s in bl:
                if kind == "divider":
                    continue
                if kind == "note":
                    parts.append("Note: " + plain(s))
                elif kind == "quote":
                    parts.append("“" + plain(s) + "”")
                else:
                    parts.append(plain(s))
            out.append("\n".join(parts))
        return out


# ============================================================ JSON
def runs(line_atoms):
    """Merge neighbouring atoms with the same style into text components."""
    out = []
    for c, sty in line_atoms:
        if out and out[-1][1] == sty:
            out[-1][0].append(c)
        else:
            out.append(([c], sty))
    comps = []
    for chars, sty in out:
        d = {"text": "".join(chars)}
        for k, v in sty:
            d[k] = v
        comps.append(d)
    return comps


def page_component(lines):
    extra = []
    for i, ln in enumerate(lines):
        if i:
            extra.append({"text": "\n"})
        extra += runs(ln)
    # trailing empty lines carry nothing; strip them so the page ends with its last text
    while extra and extra[-1] == {"text": "\n"}:
        extra.pop()
    return {"text": "", "extra": extra or [{"text": ""}]}


def item_table(book, pages):
    h = book.h
    lore = [{"translate": f"lore.{NS}.{book.id}.kind", "fallback": plain(book.meta["kind"]),
             "color": h["kind_color"], "italic": True}]
    if book.volume:
        lore.append({"translate": f"lore.{NS}.volume", "fallback": "Volume %s of %s",
                     "with": [ROMAN[book.volume[0]], ROMAN[book.volume[1]]], "color": h["tooltip"], "italic": False})
    return {
        "type": "minecraft:chest",
        "pools": [{
            "rolls": 1,
            "entries": [{
                "type": "minecraft:item",
                "name": "minecraft:written_book",
                "modifier": {
                    "type": "minecraft:set_components",
                    "components": {
                        "minecraft:written_book_content": {
                            "title": book.title,
                            "author": book.meta["author"],
                            "generation": int(book.meta.get("generation", h["generation"])),
                            "pages": [page_component(p) for p in pages],
                        },
                        "minecraft:custom_name": {"translate": f"lore.{NS}.{book.id}.title", "fallback": book.title,
                                                  "color": h["tooltip"], "italic": h["italic_name"]},
                        "minecraft:lore": lore,
                        "minecraft:item_model": f"{NS}:lore_book_{book.id}",
                    },
                },
            }],
        }],
    }


def pick_table(entries):
    return {
        "type": "minecraft:chest",
        "pools": [{
            "rolls": 1,
            "entries": [
                {"type": "minecraft:loot_table", "value": f"{NS}:books/{i}", "weight": w}
                for i, w in entries
            ],
        }],
    }


def write(name, obj):
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_books():
    """Parse and lay out every source; returns [(Book, pages)]. Used by preview_books.py too."""
    global GLYPHS, BY_CHAR
    GLYPHS = lore_font.build(verbose=False)
    BY_CHAR = {g["char"]: dict(g, name=n) for n, g in GLYPHS.items()}
    out = []
    for md in sorted(HERE.glob("*.md")):
        title, meta, pages = parse(md)
        b = Book(md.stem, title, meta, pages)
        out.append((b, b.layout()))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    books = load_books()
    ids, lang, index = [], {}, []
    lang[f"lore.{NS}.volume"] = "Volume %s of %s"
    for b, pages in books:
        write(b.id, item_table(b, pages))
        ids.append(b.id)
        key = f"lore.{NS}.{b.id}"
        lang[key + ".title"] = b.title
        lang[key + ".author"] = b.meta["author"]
        lang[key + ".kind"] = plain(b.meta["kind"])
        plain_pages = b.plain_pages()
        for n, page in enumerate(plain_pages):
            lang[f"{key}.page{n}"] = page
        index.append({"id": b.id, "group": GROUPS.get(b.id, "other"), "pages": len(plain_pages)})
        size = max(len(json.dumps(page_component(p))) for p in pages)
        print(f"{b.id}: '{b.title}' [{b.meta['house']}] {len(pages)} book pages, "
              f"fullest {max(len(p) for p in pages[1:])}/14 lines, largest page {size} chars")
        if size > 32767:
            fail(f"{b.id}: a page component is {size} chars (max 32767)")
    index.sort(key=lambda e: (GROUP_ORDER.index(e["group"]), e["id"]))
    LANG_OUT.write_text(json.dumps(lang, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    LORE_INDEX.parent.mkdir(parents=True, exist_ok=True)
    LORE_INDEX.write_text(json.dumps({"groups": GROUP_ORDER, "books": index}, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(lang)} lang keys to {LANG_OUT.name} and {LORE_INDEX.name}")
    write("random", pick_table([(i, 1 if i in QUINCY_FULLBRING else 4) for i in ids
                                if not i.startswith("expedition_journal_")]))  # journals: Lost Expedition camp only
    for i in QUINCY_POOL:
        if i not in ids:
            fail(f"random_quincy refers to missing book {i}")
    write("random_quincy", pick_table([(i, 1) for i in QUINCY_POOL]))
    print(f"wrote {len(ids)} books + random + random_quincy to {OUT}")


if __name__ == "__main__":
    main()
