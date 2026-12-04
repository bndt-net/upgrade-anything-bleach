package com.bleachmod.quest;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.entity.player.Player;

/**
 * Quest state of one player. Saved with the player, copied on death, synced only to that player (see {@link QuestRegistry#DATA}).
 * Mutable; only the server changes it, then calls {@link Quests#sync}. COMMON class.
 */
public final class QuestData {
    /** Progress per objective, keyed "questId#index". */
    final Map<String, Integer> progress;
    final Set<String> completed;
    final Set<String> claimed;
    /** Quest shown on the HUD tracker, "" for none. */
    String pinned;
    /** The handbook has been handed out once. */
    boolean bookGiven;

    public QuestData() {
        this(Map.of(), List.of(), List.of(), "", false);
    }

    private QuestData(Map<String, Integer> progress, List<String> completed, List<String> claimed, String pinned, boolean bookGiven) {
        this.progress = new HashMap<>(progress);
        this.completed = new LinkedHashSet<>(completed);
        this.claimed = new LinkedHashSet<>(claimed);
        this.pinned = pinned;
        this.bookGiven = bookGiven;
    }

    public static final MapCodec<QuestData> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.unboundedMap(Codec.STRING, Codec.INT).optionalFieldOf("progress", Map.of()).forGetter(d -> d.progress),
            Codec.STRING.listOf().optionalFieldOf("completed", List.of()).forGetter(d -> List.copyOf(d.completed)),
            Codec.STRING.listOf().optionalFieldOf("claimed", List.of()).forGetter(d -> List.copyOf(d.claimed)),
            Codec.STRING.optionalFieldOf("pinned", "").forGetter(d -> d.pinned),
            Codec.BOOL.optionalFieldOf("book_given", false).forGetter(d -> d.bookGiven)
    ).apply(i, QuestData::new));

    public static final StreamCodec<ByteBuf, QuestData> STREAM_CODEC = new StreamCodec<>() {
        @Override
        public QuestData decode(ByteBuf b) {
            int n = ByteBufCodecs.VAR_INT.decode(b);
            Map<String, Integer> progress = new HashMap<>();
            for (int i = 0; i < n; i++) {
                progress.put(ByteBufCodecs.STRING_UTF8.decode(b), ByteBufCodecs.VAR_INT.decode(b));
            }
            List<String> completed = names(b);
            List<String> claimed = names(b);
            String pinned = ByteBufCodecs.STRING_UTF8.decode(b);
            boolean given = b.readBoolean();
            return new QuestData(progress, completed, claimed, pinned, given);
        }

        @Override
        public void encode(ByteBuf b, QuestData d) {
            ByteBufCodecs.VAR_INT.encode(b, d.progress.size());
            d.progress.forEach((k, v) -> {
                ByteBufCodecs.STRING_UTF8.encode(b, k);
                ByteBufCodecs.VAR_INT.encode(b, v);
            });
            names(b, d.completed);
            names(b, d.claimed);
            ByteBufCodecs.STRING_UTF8.encode(b, d.pinned);
            b.writeBoolean(d.bookGiven);
        }

        private static List<String> names(ByteBuf b) {
            int n = ByteBufCodecs.VAR_INT.decode(b);
            List<String> out = new ArrayList<>(n);
            for (int i = 0; i < n; i++) {
                out.add(ByteBufCodecs.STRING_UTF8.decode(b));
            }
            return out;
        }

        private static void names(ByteBuf b, Set<String> names) {
            ByteBufCodecs.VAR_INT.encode(b, names.size());
            for (String s : names) {
                ByteBufCodecs.STRING_UTF8.encode(b, s);
            }
        }
    };

    public static QuestData get(Player player) {
        return player.getData(QuestRegistry.DATA);
    }

    // ------------------------------------------------------------------ read access (client and server)

    public int progress(String questId, int objective) {
        return progress.getOrDefault(questId + "#" + objective, 0);
    }

    public boolean isCompleted(String questId) {
        return completed.contains(questId);
    }

    public boolean isClaimed(String questId) {
        return claimed.contains(questId);
    }

    public String pinned() {
        return pinned;
    }

    /** Every prerequisite is complete. */
    public boolean isUnlocked(QuestBook.Quest quest) {
        for (String r : quest.requires()) {
            if (!completed.contains(r)) {
                return false;
            }
        }
        return true;
    }

    /** Unlocked and not yet complete: the only state in which progress counts. */
    public boolean isActive(QuestBook.Quest quest) {
        return isUnlocked(quest) && !completed.contains(quest.id());
    }

    public QuestState state(QuestBook.Quest quest) {
        if (claimed.contains(quest.id())) {
            return QuestState.CLAIMED;
        }
        if (completed.contains(quest.id())) {
            return QuestState.COMPLETE;
        }
        return isUnlocked(quest) ? QuestState.ACTIVE : QuestState.LOCKED;
    }

    // ------------------------------------------------------------------ server-side changes

    void setProgress(String questId, int objective, int value) {
        progress.put(questId + "#" + objective, value);
    }
}
