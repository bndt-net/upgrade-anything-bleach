package com.bleachmod.quest;

/** How a quest looks to one player. */
public enum QuestState {
    /** A prerequisite is not complete yet. */
    LOCKED,
    /** Progress counts. */
    ACTIVE,
    /** Every objective done; the reward waits for Claim. */
    COMPLETE,
    /** Reward taken. */
    CLAIMED
}
