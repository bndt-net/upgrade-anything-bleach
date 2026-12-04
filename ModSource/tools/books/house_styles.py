"""House styles of the lore books: every colour and typographic choice in one table (discipline 7).

A book picks its house with `house:` in its front matter. Page colours are dark inks that stay readable on the
tan written-book page (vanilla textures/gui/book.png); `tooltip` and `kind_color` are light, because the item
tooltip is drawn on a near-black panel.

Keys
  ink, head, accent, speech, note, mark   page colours: body text, headings, lead word or date, quoted speech,
                                          marginal notes, tinted ornaments
  tooltip, kind_color                     item name and lore-line colours (tooltip)
  italic_name                             the item name in italics
  rule                                    the divider glyph (lore_font RULES)
  cap                                     drop capital set: "box", "open" or None
  lead                                    how a chapter opens: "cap" (drop capital), "word" (first word bold in
                                          accent colour) or "none"
  heading                                 "center" (with head_mark either side), "left" (head_mark, underlined) or
                                          "bar" (a bar, upper case)
  entry_mark                              glyph before a ### dated entry
  note_mark                               glyph before a note: aside
  end                                     glyph names of the end mark, centred after the last paragraph
  corners                                 corner flourishes on the title page
  title_align                             "center" or "left"; title_upper puts the title in capitals
  para_gap                                blank line between paragraphs (1) or none (0)
  jitter                                  journal wear: max extra left indent per line, in px (0 = straight)
  blot_every                              journal wear: an ink blot after the text on every n-th page (0 = none)
  generation                              written_book_content generation: 0 original, 1 copy, 2 copy of a copy
"""

HOUSES = {
    # Soul Society records: formal, near-black ink, crimson headings, the division rhombus.
    "archive": dict(
        ink="#241C16", head="#8B1A1A", accent="#8B1A1A", speech="#5A2424", note="#5C4A3A", mark="#8B1A1A",
        tooltip="#E86A5E", kind_color="#C9A9A0", italic_name=False,
        rule="archive", cap="box", lead="cap", heading="center", head_mark="rhombus", entry_mark="rhombus",
        note_mark="quill", end=["dot", "rhombus", "dot"], corners=True, title_align="center", title_upper=False,
        para_gap=1, jitter=0, blot_every=0, generation=1),
    # Shin'o Academy primers: Soul Society, but the teaching hand: navy headings, a sword on the rule.
    "academy": dict(
        ink="#1E2230", head="#263F7A", accent="#263F7A", speech="#3B3B6B", note="#4A4F63", mark="#263F7A",
        tooltip="#93B4FF", kind_color="#A9B3C9", italic_name=False,
        rule="academy", cap="open", lead="cap", heading="center", head_mark="chevron", entry_mark="chevron",
        note_mark="quill", end=["dot", "rhombus_open", "dot"], corners=False, title_align="center",
        title_upper=False, para_gap=1, jitter=0, blot_every=0, generation=1),
    # Urahara's notes: casual, green and cream, doodles and asides.
    "urahara": dict(
        ink="#1F2A1D", head="#2D6A2D", accent="#2D6A2D", speech="#2D6A2D", note="#6B5418", mark="#2D6A2D",
        tooltip="#8BE08B", kind_color="#D9CFA6", italic_name=True,
        rule="urahara", cap=None, lead="word", heading="left", head_mark="hook", entry_mark="hook",
        note_mark="hat", end=["wave", "hat", "wave"], corners=False, title_align="center", title_upper=False,
        para_gap=1, jitter=0, blot_every=0, generation=0),
    # The three expedition journals: dated entries in sepia; the hand gets worse with every volume.
    "journal1": dict(
        ink="#3A2716", head="#7A3410", accent="#7A3410", speech="#5A3A1E", note="#6A4E32", mark="#6A4424",
        tooltip="#DDB27A", kind_color="#BFA88A", italic_name=False,
        rule="journal1", cap=None, lead="none", heading="left", head_mark="moon", entry_mark="candle",
        note_mark="moon", end=["moon"], corners=False, title_align="center", title_upper=False,
        para_gap=1, jitter=0, blot_every=0, generation=0),
    "journal2": dict(
        ink="#45301D", head="#7A3410", accent="#7A3410", speech="#5A3A1E", note="#6A4E32", mark="#6A4424",
        tooltip="#D2A46C", kind_color="#B39C80", italic_name=False,
        rule="journal2", cap=None, lead="none", heading="left", head_mark="moon", entry_mark="candle",
        note_mark="moon", end=["blot1"], corners=False, title_align="center", title_upper=False,
        para_gap=1, jitter=1, blot_every=3, generation=0),
    "journal3": dict(
        ink="#4E3824", head="#6E2E0E", accent="#6E2E0E", speech="#5A3A1E", note="#6A4E32", mark="#5E3C20",
        tooltip="#C4955E", kind_color="#A89276", italic_name=False,
        rule="journal3", cap=None, lead="none", heading="left", head_mark="moon", entry_mark="candle",
        note_mark="moon", end=["blot2", "blot3"], corners=False, title_align="center", title_upper=False,
        para_gap=1, jitter=3, blot_every=2, generation=0),
    # Quincy text: blue and silver, the cross.
    "quincy": dict(
        ink="#18233A", head="#1D4F9A", accent="#1D4F9A", speech="#3E5A80", note="#4E5866", mark="#1D4F9A",
        tooltip="#9CCBFF", kind_color="#C2CCD8", italic_name=False,
        rule="quincy", cap="box", lead="cap", heading="center", head_mark="star5", entry_mark="star5",
        note_mark="cross", end=["dot", "star5", "dot"], corners=True, title_align="center", title_upper=False,
        para_gap=1, jitter=0, blot_every=0, generation=0),
    # Hueco Mundo and the Arrancar: bone and dark teal, the moon and the mask.
    "hueco": dict(
        ink="#172626", head="#155A57", accent="#155A57", speech="#5E4F35", note="#5E4F35", mark="#155A57",
        tooltip="#7FE0D2", kind_color="#D8CDB4", italic_name=False,
        rule="hueco", cap="open", lead="cap", heading="center", head_mark="mask", entry_mark="moon",
        note_mark="moon", end=["dot", "moon", "dot"], corners=False, title_align="center", title_upper=False,
        para_gap=1, jitter=0, blot_every=0, generation=0),
    # Fullbring: modern, orange, flush left, no flourishes.
    "fullbring": dict(
        ink="#26211D", head="#B4500A", accent="#B4500A", speech="#8A3F0A", note="#6A5E55", mark="#B4500A",
        tooltip="#FF9F45", kind_color="#D8C3B0", italic_name=False,
        rule="fullbring", cap=None, lead="word", heading="bar", head_mark="tri", entry_mark="tri",
        note_mark="xmark", end=["bullet", "bullet", "bullet"], corners=False, title_align="left", title_upper=True,
        para_gap=1, jitter=0, blot_every=0, generation=0),
    # Soul King and Royal Guard: gold, crowns and suns, the most ornate.
    "royal": dict(
        ink="#2A1F0E", head="#8A6300", accent="#8A6300", speech="#6B4A00", note="#6B5A3A", mark="#9C7000",
        tooltip="#FFD34D", kind_color="#E6D3A0", italic_name=False,
        rule="royal", cap="box", lead="cap", heading="center", head_mark="sun", entry_mark="crown",
        note_mark="leaf", end=["leaf", "crown", "leaf"], corners=True, title_align="center", title_upper=False,
        para_gap=1, jitter=0, blot_every=0, generation=2),
}

# Book-page geometry (BookViewScreen): text area 114 px wide, 128 px tall, lines every 9 px -> 14 lines.
PAGE_WIDTH = 114
PAGE_LINES = 14
