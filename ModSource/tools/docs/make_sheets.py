"""Draws the shareable PNG sheets: the feature list and the rate tables.

    python ModSource/tools/docs/make_sheets.py

Output: Design/sheets/*.png. Drop and chest rates are read from the loot tables in the mod's data, and names from
the built lang file, so the sheets cannot drift from the game. Progression numbers are copied from
Design/Progression.md (which follows progression/Progression.java and combat/CombatStats.java): update PROGRESSION
below when those change.
"""
import glob
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RES = os.path.join(ROOT, "ModSource", "src", "main", "resources")
LOOT = os.path.join(RES, "data", "bleachmod", "loot_table")
OUT = os.path.join(ROOT, "Design", "sheets")
LANG = json.load(open(os.path.join(RES, "assets", "bleachmod", "lang", "en_us.json"), encoding="utf-8"))

BG, PANEL, LINE = (16, 17, 24), (26, 28, 38), (52, 56, 72)
TEXT, DIM, ACCENT, GOLD = (232, 233, 240), (150, 154, 172), (120, 190, 255), (240, 196, 96)
FONTS = "C:/Windows/Fonts/"


def font(size, bold=False):
    return ImageFont.truetype(FONTS + ("segoeuib.ttf" if bold else "segoeui.ttf"), size)


F_TITLE, F_H, F_B, F_S = font(40, True), font(22, True), font(17), font(14)


# ---------------------------------------------------------------- names and loot parsing

def name_of(item_id):
    ns, _, path = item_id.partition(":")
    for kind in ("item", "block", "entity"):
        key = f"{kind}.{ns}.{path}"
        if key in LANG:
            return LANG[key]
    return path.replace("_", " ").title()


def chance_in(condition):
    """Product of every random_chance found in a condition (or list / all_of of conditions)."""
    if condition is None:
        return 1.0
    if isinstance(condition, list):
        c = 1.0
        for x in condition:
            c *= chance_in(x)
        return c
    c = 1.0
    if condition.get("type") == "minecraft:random_chance":
        ch = condition.get("chance", 1.0)
        c *= ch if isinstance(ch, (int, float)) else 1.0
    for term in condition.get("terms", []):
        c *= chance_in(term)
    return c


def number(v):
    if isinstance(v, (int, float)):
        return v, v
    return v.get("min", 1), v.get("max", 1)


def count_of(entry):
    mods = entry.get("modifier") or entry.get("functions") or []
    if isinstance(mods, dict):
        mods = [mods]
    for m in mods:
        if m.get("type", m.get("function")) == "minecraft:set_count":
            lo, hi = number(m["count"])
            return f"{int(lo)}" if lo == hi else f"{int(lo)}-{int(hi)}"
    return "1"


def entry_name(entry):
    t = entry.get("type")
    if t == "minecraft:item":
        return name_of(entry["name"])
    if t == "minecraft:loot_table":
        ref = entry["value"].split(":")[-1]
        if ref == "books/random":
            return "A random history book"
        if ref.startswith("books/"):
            return "Book: " + ref[6:].replace("_", " ").title()
        return "Loot: " + ref.replace("_", " ")
    return None


def rows_of(table_path):
    """[(name, percent, count)] for one loot table: the chance that the item shows up at least once."""
    data = json.load(open(table_path, encoding="utf-8"))
    rows = []
    for pool in data.get("pools", []):
        pool_chance = chance_in(pool.get("condition") or pool.get("conditions"))
        lo, hi = number(pool.get("rolls", 1))
        rolls = (lo + hi) / 2
        entries = [e for e in pool.get("entries", []) if entry_name(e)]
        total = sum(e.get("weight", 1) for e in pool.get("entries", [])) or 1
        for e in entries:
            per_roll = e.get("weight", 1) / total * chance_in(e.get("condition") or e.get("conditions"))
            chance = pool_chance * (1 - (1 - per_roll) ** rolls)
            rows.append((entry_name(e), 100 * chance, count_of(e)))
    merged = {}
    for n, p, c in rows:
        if n in merged:  # same item in two pools: chance of at least one
            q = merged[n][0]
            merged[n] = (100 * (1 - (1 - q / 100) * (1 - p / 100)), merged[n][1])
        else:
            merged[n] = (p, c)
    return sorted(((n, p, c) for n, (p, c) in merged.items()), key=lambda r: (-r[1], r[0]))


def pct(p):
    if p >= 99.95:
        return "always"
    return f"{p:.0f}%" if p >= 10 else f"{p:.1f}%".replace(".0%", "%")


# ---------------------------------------------------------------- drawing

def text_w(text, f):
    return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f)


def wrap(text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(trial, f) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


class Card:
    """A titled panel: either bullet lines or a table. Measured first, drawn later."""

    def __init__(self, title, width, bullets=None, table=None, widths=None, head=None, note=None):
        self.title, self.width, self.note = title, width, note
        self.lines = []  # (kind, payload)
        inner = width - 36
        if bullets:
            for b in bullets:
                for i, ln in enumerate(wrap(b, F_B, inner - 18)):
                    self.lines.append(("bullet" if i == 0 else "cont", ln))
        if table:
            self.widths = widths
            if head:
                self.lines.append(("head", head))
            for row in table:
                cells = [wrap(str(c), F_B, int(inner * w) - 10) or [""] for c, w in zip(row, widths)]
                for i in range(max(len(c) for c in cells)):
                    self.lines.append(("row" if i == 0 else "rowc", [c[i] if i < len(c) else "" for c in cells]))
        if note:
            for ln in wrap(note, F_S, inner):
                self.lines.append(("note", ln))
        self.height = 52 + 24 * len(self.lines) + 14

    def draw(self, d, x, y):
        d.rounded_rectangle((x, y, x + self.width, y + self.height), 10, fill=PANEL, outline=LINE)
        d.text((x + 18, y + 12), self.title, font=F_H, fill=GOLD)
        yy = y + 50
        inner = self.width - 36
        for kind, p in self.lines:
            if kind in ("bullet", "cont"):
                if kind == "bullet":
                    d.ellipse((x + 20, yy + 9, x + 26, yy + 15), fill=ACCENT)
                d.text((x + 36, yy), p, font=F_B, fill=TEXT)
            elif kind == "note":
                d.text((x + 18, yy + 2), p, font=F_S, fill=DIM)
            else:
                if kind == "row":
                    d.line((x + 18, yy - 1, x + self.width - 18, yy - 1), fill=LINE)
                cx = x + 18
                for i, (cell, w) in enumerate(zip(p, self.widths)):
                    colour = DIM if kind == "head" else (TEXT if i == 0 else ACCENT if i == 1 else DIM)
                    d.text((cx, yy), cell, font=F_S if kind == "head" else F_B, fill=colour)
                    cx += int(inner * w)
            yy += 24


def sheet(filename, title, subtitle, cards, columns, col_width):
    gap, margin, top = 20, 36, 120
    heights = [0] * columns
    placed = []
    for card in cards:  # shortest column first
        c = heights.index(min(heights))
        placed.append((card, c, heights[c]))
        heights[c] += card.height + gap
    width = margin * 2 + columns * col_width + (columns - 1) * gap
    height = top + max(heights) + 60
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)
    d.text((margin, 28), title, font=F_TITLE, fill=TEXT)
    d.text((margin, 82), subtitle, font=F_B, fill=DIM)
    for card, c, y in placed:
        card.draw(d, margin + c * (col_width + gap), top + y)
    d.text((margin, height - 38), "Shonen Awakening: Bleach is an unofficial fan mod. Rates are read from the mod's loot tables.",
           font=F_S, fill=DIM)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, filename)
    img.save(path, optimize=True)
    print(os.path.relpath(path, ROOT), img.size)


# ---------------------------------------------------------------- content

FEATURES = [
    ("Becoming a Soul Reaper", [
        "Start as a Human with hidden latent Reiatsu; Hollows ignore you until it awakens",
        "Bind an Asauchi to awaken: Reiatsu bar, 50 spirit levels, Shunpo",
        "Four stages: own Zanpakuto, Shikai, Bankai, Visored (Hollow Mask and Cero)",
        "Spiritual pressure: stronger beings slow and weaken weaker ones nearby",
        "Gotei 13 ranks, captain duels, Sekkiseki stone that shuts powers off",
    ]),
    ("Nine Zanpakuto", [
        "Zangetsu, Hyorinmaru, Sode no Shirayuki, Senbonzakura, Zabimaru, Ryujin Jakka, Shinso, Benihime, Suzumebachi",
        "Sealed, Shikai and Bankai forms, each with its own technique and release call",
        "Your sword is chosen by how you fight with your Asauchi (Soul Affinity); a Name Slip fixes the choice",
        "One sword per player; the Ritual of Surrender returns a blank Asauchi",
        "Jinzen meditation, Konso on Plus souls, mask mastery in Hueco Mundo",
    ]),
    ("Other paths", [
        "Quincy: spirit bows, Ginto tubes with four spells, Blut Vene, Hirenkyaku, Vollstandig",
        "Fullbringer: Memento, Bringer Light, Completed Fullbring",
        "Faction gear (Kido Corps, Onmitsukido, Royal Guard and more); three charm slots with charms shown in 3D",
    ]),
    ("Hollows and other beings", [
        "20 Hollows in four classes: ordinary, Gillian (Menos), Adjuchas, Vasto Lorde",
        "The first meeting with each kind is a boss fight scaled by your pressure gap",
        "Mask trophies, relics and a bestiary; grudge Hollows rise from slain animals",
        "Captains, Espada (sealed and released), three Privaron, the exile trio, traders, Plus souls",
        "Bawabawa: a sand eel you can tame and ride; mod souls and Kon",
    ]),
    ("Worlds and travel", [
        "Soul Society: Rukongai, Seireitei, the Royal Palace; reached by Senkaimon and Hell Butterfly",
        "Hueco Mundo: endless night, Menos Forest, Las Noches and its vault, Hollow tides; reached by Garganta",
        "The Dangai between worlds, where meditation counts triple",
        "The Proving Pit (five tiers), Privaron towers, lost expedition camps",
        "Over twenty generated structures, from roadside shrines to Urahara's shop",
    ]),
    ("Forging and crafting", [
        "Soul forge, anvil, quench trough, bellows and tongs; temper I to V, fittings, quality grades",
        "The Great Forge multiblock: an endgame smith can forge an Asauchi",
        "A sword you use until it breaks may awaken as an Asauchi",
        "Summoning circle with seven offerings; Sekkiseki cuffs, dagger and buckler",
        "Four ores: Reishi, Sekkiseki, Soul Silver, Negacion; Caja Negacion; Hollow baits by class",
    ]),
    ("Home and kitchen", [
        "Crops with growth stages: rice, tea, soybeans, azuki, daikon, persimmon trees and more",
        "Drying rack, bento, mochi, dango, miso; Squad 4 medicine",
        "Tea set: boil the kettle, steep the pot, pour cups; five blends with gentle long effects",
        "Soul Society building set: black pine, shoji, tatami, lanterns, bonsai, furnishings",
        "Kan currency, Urahara's shop, the Rukongai merchant",
    ]),
    ("Looks", [
        "Full 3D armour: 14 sets with sleeves, skirts and capes that swing as you move",
        "GeckoLib models with animations for every Hollow and NPC",
        "3D held models for key swords; particles, auras, trails and release bursts",
        "All art drawn by hand for the mod; nothing ripped from the anime",
    ]),
    ("Books and guidance", [
        "Soul Reaper's Handbook with three tabs: Quests (111 in 14 chapters, paying Kan), Lore, Index",
        "Lore: 18 history books and three expedition journals, readable in the handbook",
        "Index: build guides for the four multiblocks, 23 structures, beings, items, search",
        "A /test gallery that lays out every mob, item, block and structure",
    ]),
    ("In the Shonen Awakening pack", [
        "Made for Shonen Awakening 2.5.0 (Upgrade Arsenal 1.5.0); also runs on Upgrade Anything 2.4.1 and on its own",
        "The handbook quests also show in the pack's own quest book, plus crossover steps",
        "Asauchi are found in Bleach places only, never in the pack's personal chests; pack bosses have spiritual pressure",
        "The Upgrader cannot hand out or reroll earned Bleach items",
        "Every key is unbound by default: set them under Key Binds, Shonen Awakening: Bleach",
    ]),
]

PROGRESSION = [
    ("Stages", ["Stage", "How", "Needs"], [0.24, 0.5, 0.26], [
        ("Soul Reaper", "Use an Asauchi for the first time", "-"),
        ("Own Zanpakuto", "Asauchi Imprint reaches 1000", "-"),
        ("Shikai", "60 s of Jinzen with the sealed sword", "level 10"),
        ("Bankai", "Kill a Vasto Lorde, or a Tenshintai at level 33", "level 30"),
        ("Visored", "Kill the Horned Hollow", "level 40"),
    ], None),
    ("Spirit XP per Hollow kill", ["Class", "XP", "First kill of a kind"], [0.4, 0.25, 0.35], [
        ("Hollow", "25", "x3 more"),
        ("Gillian", "100", "x3 more"),
        ("Adjuchas", "250", "x3 more"),
        ("Vasto Lorde", "1,500", "x3 more"),
    ], "Grand Fisher, Hooleer, Runuganga x3; Horned Hollow x2; Evolving Gillian x1.5. Hueco Mundo kills x1.25; "
       "Quincy +25%; Hell Butterfly charm x1.1."),
    ("Total XP to reach a level", ["Level", "Total XP", ""], [0.4, 0.4, 0.2], [
        ("10", "1,790", ""), ("20", "12,180", ""), ("30", "39,170", ""), ("40", "90,760", ""), ("50 (max)", "174,950", ""),
    ], "Each level: +10 max Reiatsu, +0.15 Reiatsu per second, +0.1 attack damage, +0.2 health."),
    ("Asauchi Imprint (0 to 1000)", ["Source", "Imprint", ""], [0.62, 0.38, 0.0], [
        ("Hit a hostile mob (6 per target)", "+1", ""),
        ("Kill a hostile mob", "+3", ""),
        ("Kill a Hollow / Gillian / Adjuchas / Vasto", "+15 / 60 / 150 / 400", ""),
        ("Jinzen (5 Reiatsu per second)", "+1 per second", ""),
        ("Konso on a Plus soul", "+25", ""),
        ("Reishi Crystal", "+50", ""),
        ("Tempering Stone", "+400", ""),
        ("Carried on the hotbar", "+1 per minute", ""),
    ], "Spirit Thread doubles all gains for 5 minutes. Jinzen counts triple in the Dangai."),
    ("Spiritual pressure gap", ["Gap", "Effect on the weaker one", ""], [0.22, 0.78, 0.0], [
        ("15+", "Slowness I", ""),
        ("30+", "Slowness I, Weakness I", ""),
        ("50+", "Slowness II, Weakness II; weaker mobs will not start a fight", ""),
        ("70+", "Weaker mobs flee", ""),
    ], "Rating: spirit level + 5 per stage + form (Shikai 10, Bankai 25, mask 15). "
       "Hollow 8, Gillian 22, Adjuchas 36, Vasto Lorde 52."),
    ("Latent Reiatsu (before awakening, 0 to 10)", ["Source", "Gain", ""], [0.68, 0.32, 0.0], [
        ("A minute near a Plus soul or in a structure", "+1", ""),
        ("10 hostile mobs killed", "+1", ""),
        ("First time opening the Handbook", "+3", ""),
        ("Carrying an Asauchi, Quincy Cross, Memento or Badge", "set to 10", ""),
    ], "Hollows notice you from 5."),
]

ASAUCHI_BOND = ("A worn-out sword awakening", ["Rule", "Value", ""], [0.62, 0.38, 0.0], [
    ("Bond per kill / Hollow kill / 20 hits", "+1 / +3 / +1", ""),
    ("Chance when the sword breaks", "Bond / 4 %", ""),
    ("Highest chance", "90% (Bond 360)", ""),
    ("Starting Imprint", "Bond / 2, up to 300", ""),
], "Needs awakened spirit sense and no Asauchi or Zanpakuto of your own. The Great Forge can also make one at Bankai stage.")


def table_card(spec, width):
    title, head, widths, rows, note = spec
    return Card(title, width, table=rows, widths=widths, head=head, note=note)


def loot_card(path, width, title=None, only=None):
    rows = [(n, pct(p), c) for n, p, c in rows_of(path) if only is None or only(n)]
    name = title or os.path.splitext(os.path.basename(path))[0].replace("_", " ").title()
    return Card(name, width, table=rows, widths=[0.6, 0.2, 0.2], head=["Item", "Chance", "Count"])


def structure_name(file_id):
    return LANG.get("structure.bleachmod." + file_id) or LANG.get("entity.bleachmod." + file_id) \
        or file_id.replace("_", " ").title()


def main():
    sub = "Minecraft 26.3, NeoForge. Version 0.1.0."
    w = 560
    sheet("features.png", "Shonen Awakening: Bleach - feature list", sub,
          [Card(t, w, bullets=b) for t, b in FEATURES], 3, w)

    w = 520
    asauchi_rows = []
    for f in sorted(glob.glob(os.path.join(LOOT, "chests", "*.json"))):
        for n, p, c in rows_of(f):
            if n == name_of("bleachmod:asauchi"):
                asauchi_rows.append((structure_name(os.path.splitext(os.path.basename(f))[0]), p, c))
    asauchi_rows.sort(key=lambda r: (-r[1], r[0]))
    asauchi = Card("Where to find an Asauchi (chest chance)", w, table=[(n, pct(p), c) for n, p, c in asauchi_rows],
                   widths=[0.6, 0.2, 0.2], head=["Chest", "Chance", "Count"])
    cards = [asauchi, table_card(ASAUCHI_BOND, w)] + [table_card(s, w) for s in PROGRESSION]
    sheet("rates_progression.png", "Rates: progression and Asauchi", sub, cards, 3, w)

    w = 430
    order = {"fishbone_d": 0, "hexapodus": 0, "acidwire": 0, "shrieker": 0, "grand_fisher": 0, "gillian": 1,
             "forest_gillian": 1, "evolving_gillian": 1, "hooleer": 1, "runuganga": 1}
    files = sorted(glob.glob(os.path.join(LOOT, "entities", "*.json")),
                   key=lambda f: (order.get(os.path.splitext(os.path.basename(f))[0],
                                            2 if "adjuchas" in f else 3 if "vasto" in f else 4), f))
    cards = []
    for f in files:
        if rows_of(f):
            cards.append(loot_card(f, w, title=structure_name(os.path.splitext(os.path.basename(f))[0])))
    sheet("rates_drops.png", "Rates: drops from Hollows and other beings", sub + " Chance per kill by a player. The first kill of each kind also gives its mask trophy; Kan is paid on top.",
          cards, 4, w)

    cards = [loot_card(f, w, title=structure_name(os.path.splitext(os.path.basename(f))[0]))
             for f in sorted(glob.glob(os.path.join(LOOT, "chests", "*.json")))]
    half = (len(cards) + 1) // 2
    sheet("rates_chests_1.png", "Rates: structure chests (1 of 2)", sub + " Chance that a chest holds at least one.",
          cards[:half], 4, w)
    sheet("rates_chests_2.png", "Rates: structure chests (2 of 2)", sub + " Chance that a chest holds at least one.",
          cards[half:], 4, w)


if __name__ == "__main__":
    main()
