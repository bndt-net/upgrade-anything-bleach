package com.bleachmod.skill;

import com.bleachmod.progression.SoulData;
import com.bleachmod.progression.Stage;

/**
 * The branches of the tree. The four arts (Zankensoki) share tab 0 and are open to every awakened path; each power
 * path has its own tab, open only to a player on that path (Creative: all of them). The Soul Reaper's tab follows the
 * sword's road in three sections, Asauchi, Shikai and Bankai, each under its own seal and waiting for its stage; from the
 * Visored stage on a fourth, Visored, appears beside them. The other path tabs follow their own road the same way
 * (Quincy: Heilig Bogen, Blut, Vollstandig; Fullbringer: Soul of Matter, Clad, Completed; Hollow: Hollow, Adjuchas,
 * Arrancar, Resurreccion). {@code sealX} is where the branch's seal sits on its tab's grid (y = -1); a branch's nodes
 * sit at {@code sealX - 1} to {@code sealX + 1}. COMMON class.
 */
public enum SkillBranch {
    HOHO("hoho", 0, SoulData.PATH_NONE, 0x5AD0E6, -6),
    ZANJUTSU("zanjutsu", 0, SoulData.PATH_NONE, 0xE4574A, -2),
    HAKUDA("hakuda", 0, SoulData.PATH_NONE, 0xE8A23C, 2),
    KIDO("kido", 0, SoulData.PATH_NONE, 0x9A7CFF, 6),
    /** The nameless sword (stage 1): Jinzen, the bond that grows it, the sealed blade's own blows. */
    ASAUCHI("asauchi", 1, SoulData.PATH_SOUL_REAPER, 0xB4BECC, -4),
    /** The first release (Shikai stage): upkeep, the technique while in Shikai, Shunpo with the sword released. */
    SHIKAI("shikai", 1, SoulData.PATH_SOUL_REAPER, 0x7FB6F0, 0),
    /** The final release (Bankai stage): upkeep, the technique and the body in Bankai, Bankai Burst. */
    BANKAI("bankai", 1, SoulData.PATH_SOUL_REAPER, 0xF0D27A, 4),
    /**
     * The Visored's inner Hollow (the id stays "hollow"; ranks are saved by node id). Hidden until the Visored stage: a
     * Soul Reaper touches Hollow power only after the Horned Hollow (owner report 2026-12-05).
     */
    HOLLOW("hollow", 1, SoulData.PATH_SOUL_REAPER, 0xE6DCC8, 8),
    /** Quincy, stage 1: Heilig Bogen, the bow and its holy arrows (the id stays "quincy"). */
    QUINCY("quincy", 2, SoulData.PATH_QUINCY, 0x8EC4FF, -4),
    /** Quincy, from Ginrei Kojaku (stage 2): Blut Vene and Blut Arterie, the blood that hardens or strikes. */
    BLUT("blut", 2, SoulData.PATH_QUINCY, 0xD04A5A, 0),
    /** Quincy, stage 3: Vollstandig, and Letzt Stil's Sklaverei at stage 4. */
    VOLLSTANDIG("vollstandig", 2, SoulData.PATH_QUINCY, 0xF4F0D0, 4),
    /** Fullbringer, stage 1: the soul of matter, Bringer Light and the basics (the id stays "fullbring"). */
    FULLBRING("fullbring", 3, SoulData.PATH_FULLBRINGER, 0x6CDB7A, -4),
    /** Fullbringer, stage 2: Clad Fullbring and the player's own Fullbring. */
    CLAD("clad", 3, SoulData.PATH_FULLBRINGER, 0xB8E05A, 0),
    /** Fullbringer, stage 3: Completed Fullbring, and True Fullbring at stage 4. */
    COMPLETED("completed", 3, SoulData.PATH_FULLBRINGER, 0x3FB58A, 4),
    /** Hollow path, stage 1: the beast that hunts and devours. Cero red: it colours the Hollow tab. */
    BEAST("beast", 4, SoulData.PATH_HOLLOW, 0xE0162B, -6),
    /** Hollow path, stage 2: Adjuchas, the Cero. */
    ADJUCHAS("adjuchas", 4, SoulData.PATH_HOLLOW, 0xB0703A, -2),
    /** Hollow path, stage 3: Arrancar, Hierro, Bala, Descorrer (the id stays "arrancar"). Not {@link #HOLLOW}: that is the Visored's. */
    ARRANCAR("arrancar", 4, SoulData.PATH_HOLLOW, 0xF2EEE6, 2),
    /** Hollow path, stage 4: Resurreccion and Gran Rey Cero. */
    RESURRECCION("resurreccion", 4, SoulData.PATH_HOLLOW, 0x8A3BE0, 6);

    /** Number of tabs: Zankensoki, Soul Reaper (Asauchi, Shikai, Bankai, then Visored), Quincy, Fullbring, Hollow. */
    public static final int TABS = 5;

    public final String id;
    public final int tab;
    /** Path a player must be on (SoulData.PATH_ constant), or PATH_NONE for any awakened path. */
    public final int path;
    public final int color;
    public final int sealX;

    SkillBranch(String id, int tab, int path, int color, int sealX) {
        this.id = id;
        this.tab = tab;
        this.path = path;
        this.color = color;
        this.sealX = sealX;
    }

    /** True if a player on {@code effectivePath} may learn and use this branch. */
    public boolean openTo(int effectivePath) {
        return path == SoulData.PATH_NONE || path == effectivePath;
    }

    /** The stage from which the branch is shown and sold at all ({@link Stage}); Creative sees it always. */
    public int shownFrom() {
        return this == HOLLOW ? Stage.VISORED : Stage.HUMAN;
    }

    /** True if the branch shows for a player at {@code stage} (Creative: {@code creative} true shows everything). */
    public boolean shownAt(int stage, boolean creative) {
        return creative || stage >= shownFrom();
    }

    /** How many branches share {@code tab} (tab 0: the four arts; each path tab: three or four sections). */
    public static int branchesOn(int tab) {
        int n = 0;
        for (SkillBranch b : values()) {
            if (b.tab == tab) {
                n++;
            }
        }
        return n;
    }

    /**
     * The first branch of a path tab (its path names the tab), or null for tab 0. A tab with one branch shows that
     * branch's seal on its root; a tab with several shows one seal per branch, as tab 0 does.
     */
    public static SkillBranch pathBranch(int tab) {
        for (SkillBranch b : values()) {
            if (b.tab == tab && b.path != SoulData.PATH_NONE) {
                return b;
            }
        }
        return null;
    }

    /** Lang key of the branch name, e.g. {@code skill.bleachmod.branch.hoho}. */
    public String nameKey() {
        return "skill.bleachmod.branch." + id;
    }
}
