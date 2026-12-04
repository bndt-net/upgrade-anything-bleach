package com.bleachmod.skill;

import com.bleachmod.progression.SoulData;

/**
 * The branches of the tree. The four arts (Zankensoki) and the cross-art nodes share tab 0 and are open to every
 * awakened path; each power path has its own tab, open only to a player on that path (Creative: all of them).
 * {@code sealX} is where the branch's seal sits on its tab's grid (y = -1). COMMON class.
 */
public enum SkillBranch {
    HOHO("hoho", 0, SoulData.PATH_NONE, 0x5AD0E6, -6),
    ZANJUTSU("zanjutsu", 0, SoulData.PATH_NONE, 0xE4574A, -2),
    HAKUDA("hakuda", 0, SoulData.PATH_NONE, 0xE8A23C, 2),
    KIDO("kido", 0, SoulData.PATH_NONE, 0x9A7CFF, 6),
    CROSS("cross", 0, SoulData.PATH_NONE, 0xF2CC5A, 0),
    HOLLOW("hollow", 1, SoulData.PATH_SOUL_REAPER, 0xE6DCC8, 0),
    QUINCY("quincy", 2, SoulData.PATH_QUINCY, 0x8EC4FF, 0),
    FULLBRING("fullbring", 3, SoulData.PATH_FULLBRINGER, 0x6CDB7A, 0),
    /** The Hollow path's own tab (Design/SkillTree.md, "Hollow (Hollow path)"), Cero red. Not {@link #HOLLOW}: that is the Visored's. */
    ARRANCAR("arrancar", 4, SoulData.PATH_HOLLOW, 0xE0162B, 0);

    /** Number of tabs: Zankensoki, Hollowfication, Quincy, Fullbring, Hollow. */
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

    /** The branch that owns the seal (title) of a path tab, or null for tab 0 (which has four seals). */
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
