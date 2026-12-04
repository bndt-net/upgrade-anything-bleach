package com.bleachmod.compat.arsenal;

import java.util.List;
import java.util.Set;

import com.bleachmod.BleachMod;
import com.bleachmod.progression.Progression;
import com.bleachmod.progression.SoulData;
import com.bleachmod.quest.QuestBook;
import com.bleachmod.quest.QuestData;
import com.bleachmod.quest.StructureGuide;
import com.upgradearsenal.QuestPath;
import com.upgradearsenal.Quests;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.BabyEntitySpawnEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/**
 * Shows bleachmod's quest book inside Upgrade Arsenal's quest screen (the pack's own quest system), as one extra path.
 * The ONLY package allowed to import Upgrade Arsenal (approved exception); {@code compat.PackCompat} calls {@link #init}
 * only when Upgrade Arsenal is loaded, so no class here is ever loaded without it.
 *
 * <p>The path is generated from {@link QuestBook} at setup, on both sides, so it can never drift from the handbook: one
 * chapter per handbook chapter, one step per quest, one goal per objective, using the handbook's own text keys. bleachmod
 * stays the source of truth: each goal is an Upgrade Arsenal {@code Goal.value} that reads the player's bleachmod
 * progress live on the server, and every step is optional and opens when the quests it needs are done, exactly like the
 * handbook. The steps carry no rewards (bleachmod already pays them; a step without rewards is claimed automatically), so
 * nothing is paid twice. Upgrade Arsenal only re-reads goals on its own updates, so the bridge pokes it (a zero
 * {@code Quests.count}) whenever bleachmod progress changes and at login.
 *
 * <p>Two extra chapters exist only here: "Places of the Soul" (stand inside each bleachmod structure, Upgrade Arsenal's own
 * {@code visited} goal) and "Two Worlds" (crossover steps between the two mods, paid in Kan by Upgrade Arsenal's claim).
 */
public final class ArsenalBridge {
    /** Path id: step ids are "bleachmod/&lt;quest id&gt;". */
    public static final String PATH = "bleachmod";
    /** Tab colour (Reiatsu blue) and sort order (after the pack's own paths, so its tracker keeps following those). */
    static final int COLOR = 0x5FB8E8;
    static final int ORDER = 900;
    static final String ICON = "bleachmod:soul_handbook";
    /** Lang keys of this lane (tools/lang/compat.json). */
    static final String KEY = "quest.bleachmod.arsenal.";
    /** Counter poked to make Upgrade Arsenal re-read the goals; it never counts anything. */
    static final String SYNC = "bleachmod.sync";

    // Crossover counters (Quests.count ids) and their tunable inputs.
    static final String TITAN_RELEASED = "bleachmod.titan_released";
    static final String CURSE_AWAKENED = "bleachmod.curse_awakened";
    static final String KING_MASKED = "bleachmod.king_masked";
    static final String PACK_BRED = "bleachmod.pack_bred";
    /** Entity id prefixes (path part, Upgrade Arsenal namespace) of the Titans that count; not a player's own Titan form. */
    static final List<String> TITAN_PREFIXES = List.of("titan_", "shifter_");
    static final String PLAYER_TITAN_FORM = "titan_form_";
    static final Set<String> CURSE_BOSSES = Set.of("jogo", "hanami", "dagon", "mahito", "mahito_spirit",
            "sukuna_vessel", "sukuna_awakened", "sukuna_heian");
    static final Set<String> KING = Set.of("sukuna_vessel", "sukuna_awakened", "sukuna_heian");
    /** Upgrade Arsenal 1.5.0 (Hunter x Hunter): Meruem; killing him in Bankai counts. Absent in 1.4.1. */
    static final String ANT_KING_ID = "upgradearsenal:hxh_meruem";
    static final String KING_ANT_BANKAI = "bleachmod.king_ant_bankai";
    /** Mods whose animals count for "breed a pack animal". */
    static final Set<String> PACK_ANIMAL_MODS = Set.of("naturalist", "ecologics", "friendsandfoes", "untitledduckmod", "upgradearsenal");

    private static boolean started;
    /**
     * Set by PathBridge once AwakenPaths.register has run: from then on the stock gate (LegacyPathGate) never replaces
     * it. Kept here, not in PathBridge, so checking it never loads PathBridge on an Upgrade Arsenal without AwakenPaths.
     */
    static volatile boolean pathRegistered;
    /**
     * Upgrade Arsenal's Titans ({@code TitanMobs.isTitan}) once the "titan kills" stage has linked it; nothing before.
     * Their death event is cancelled by Upgrade Arsenal (its own three-second evaporation), so they are paid from
     * {@link #onTitanDeath} and skipped by the normal-priority listeners.
     */
    static volatile java.util.function.Predicate<Entity> titan = e -> false;

    private ArsenalBridge() {
    }

    /** Builds and registers the path, and hooks progress. Both sides; once. */
    public static synchronized void init() {
        if (started) {
            return;
        }
        started = true;
        // Each stage stands alone: a stage whose hook is absent says so at info, a stage that fails says so at error
        // (naming itself) and the next stage still runs.
        stage("quest mirror", null, () -> Quests.register(build()));
        // Grand Compendium chapters: only a patched Upgrade Arsenal (Pack/upgradearsenal/*.patch) has GuideAddons.
        stage("compendium", "Upgrade Arsenal has no GuideAddons (stock build): no Bleach chapters in its Grand Compendium", () -> {
            need("com.upgradearsenal.GuideAddons", null);
            CompendiumBridge.init();
        });
        // PvP opt-in for side effects that deal no damage: Upgrade Arsenal has had Pvp since 1.4.1 at least.
        stage("pvp", "Upgrade Arsenal has no PvP opt-in: spiritual pressure follows the pvp game rule", () -> {
            need("com.upgradearsenal.Pvp", null);
            PvpBridge.init();
        });
        // One ability path in the pack: a patched Upgrade Arsenal has AwakenPaths (switching both ways), a stock one only
        // PlayerData.path. Both set the same gate in Progression, so only one of them ever runs; once AwakenPaths.register
        // has run, a later failure is reported and never falls back to the stock gate (the card is registered already).
        boolean awakenPaths = stage("awakening paths", null, () -> {
            need("com.upgradearsenal.AwakenPaths", null);
            PathBridge.init();
        });
        if (!awakenPaths && !pathRegistered) {
            stage("legacy path gate", "Upgrade Arsenal has no PlayerData: no one-path rule", () -> {
                need("com.upgradearsenal.PlayerData", null);
                LegacyPathGate.init();
            });
        }
        // Cero craters obey the pack's block-damage switch and protected areas: Upgrade Arsenal 1.5.0 has Protect, 1.4.1 does not.
        stage("destruction", "Upgrade Arsenal has no Protect (before 1.5.0): Cero craters follow bleachmod's own rules only", () -> {
            need("com.upgradearsenal.Protect", null);
            DestructionBridge.init();
        });
        // Enemy scaling: a patched Upgrade Arsenal lets spiritual pressure count as strength (Scaling.addStrength) and hands out
        // its buff numbers (Scaling.buffAt); a stock one has Scaling without them, and bleachmod then scales its own mobs itself.
        stage("scaling", "Upgrade Arsenal has no Scaling.addStrength (stock build): bleachmod scales its own mobs itself", () -> {
            need("com.upgradearsenal.Scaling", "addStrength", String.class, java.util.function.ToDoubleFunction.class);
            ScalingBridge.init();
        });
        // Map places: a patched Upgrade Arsenal lets other mods' structures be team-map places (SquadPlaces.addSource); a stock
        // one only knows its own, and bleachmod structures then simply do not show on its map.
        stage("map places", "Upgrade Arsenal has no SquadPlaces.addSource (stock build): no bleachmod places on its map", () -> {
            need("com.upgradearsenal.SquadPlaces", "addSource", String.class, java.util.function.Function.class);
            PlacesBridge.init();
        });
        // Pack audit 2026-12-04: the newer hooks, each skipped quietly when this Upgrade Arsenal lacks it.
        List<String> linked = new java.util.ArrayList<>();
        List<String> missing = new java.util.ArrayList<>();
        if (awakenPaths) {
            stage("renown and sight", null, () -> PackHooks.awakenHooks(linked, missing));
        }
        stage("structure guard", null, () -> PackHooks.guard(linked, missing));
        stage("outside rating", "Upgrade Arsenal has no Scaling.level: players of its paths read by latent Reiatsu", () -> {
            need("com.upgradearsenal.Scaling", "level", ServerPlayer.class);
            PackHooks.outsideRating();
            linked.add("Scaling.level");
        });
        stage("titan form", "Upgrade Arsenal has no TitanShift: Bleach powers are not sealed in Titan form", () -> {
            need("com.upgradearsenal.TitanShift", "isTransformed", Player.class);
            PackHooks.titanSeal();
            linked.add("TitanShift.isTransformed");
        });
        stage("titan kills", "Upgrade Arsenal has no TitanMobs: no Titan kills to count", () -> {
            need("com.upgradearsenal.TitanMobs", "isTitan", Entity.class);
            titan = e -> com.upgradearsenal.TitanMobs.isTitan(e);
            // Before Upgrade Arsenal's own normal-priority listener cancels the death (TitanMobs.onDeath).
            NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, ArsenalBridge::onTitanDeath);
            linked.add("TitanMobs.isTitan");
        });
        // Upgrade Arsenal's powers hold no item and its artifact loadout is kept: in the pack ours are kept too.
        Progression.keepPowerOnDeath = true;
        BleachMod.LOGGER.info("Upgrade Arsenal bridge: pack hooks linked {}, missing {}", linked, missing);
        com.bleachmod.quest.Quests.addListener(ArsenalBridge::poke);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, ArsenalBridge::onLogin);
        NeoForge.EVENT_BUS.addListener(ArsenalBridge::onDeath);
        NeoForge.EVENT_BUS.addListener(PackKillXp::onDeath);
        NeoForge.EVENT_BUS.addListener(ArsenalBridge::onBreed);
        BleachMod.LOGGER.info("Upgrade Arsenal bridge: {} handbook quests mirrored into its quest screen", QuestBook.all().size());
    }

    /** Thrown by {@link #need} when this Upgrade Arsenal lacks a stage's class or method: the stage is skipped quietly. */
    private static final class Absent extends RuntimeException {
        Absent() {
            super(null, null, false, false);
        }
    }

    /** A class (and optionally a method) a stage needs; {@link Absent} when this Upgrade Arsenal build lacks it. */
    private static void need(String className, String method, Class<?>... types) {
        try {
            Class<?> c = Class.forName(className, false, ArsenalBridge.class.getClassLoader());
            if (method != null) {
                c.getMethod(method, types);
            }
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new Absent();
        }
    }

    /**
     * Runs one bridge stage. Absent hook: {@code absent} at info (if given). Any other failure: an error naming the stage.
     * Either way later stages still run. True when the stage completed.
     */
    private static boolean stage(String name, String absent, Runnable run) {
        try {
            run.run();
            return true;
        } catch (Absent e) {
            if (absent != null) {
                BleachMod.LOGGER.info(absent);
            }
        } catch (RuntimeException | LinkageError e) {
            BleachMod.LOGGER.error("Upgrade Arsenal bridge: stage \"{}\" failed and is off for this session; the other stages still run", name, e);
        }
        return false;
    }

    // ------------------------------------------------------------------ the path

    static QuestPath build() {
        QuestPath path = new QuestPath(PATH, COLOR, ORDER, ICON).title(KEY + "path");
        for (int c = 1; c <= QuestBook.CHAPTERS; c++) {
            List<QuestBook.Quest> quests = QuestBook.chapter(c);
            if (quests.isEmpty()) {
                continue;
            }
            QuestPath.Chapter chapter = path.chapter("chapter_" + c).title(QuestBook.chapterKey(c));
            for (QuestBook.Quest q : quests) {
                QuestPath.Step step = chapter.step(q.id()).text(q.key("title"), q.key("desc")).icon(q.icon()).optional();
                for (String need : q.requires()) {
                    step.opens(QuestPath.Goal.step(PATH + "/" + need));
                }
                for (int i = 0; i < q.objectives().size(); i++) {
                    final int index = i;
                    step.goal(QuestPath.Goal.value(q.key("obj" + i), q.objectives().get(i).count(), p -> progress(p, q, index)));
                }
            }
        }

        QuestPath.Chapter places = path.chapter("places").title(KEY + "places");
        for (StructureGuide.Site site : StructureGuide.SITES) {
            places.step("visit_" + site.id()).text(site.nameKey(), KEY + "place.desc").icon(site.icon()).optional()
                    .goal(QuestPath.Goal.visited(BleachMod.MODID + ":" + site.id(), site.nameKey()));
        }

        QuestPath.Chapter two = path.chapter("two_worlds").title(KEY + "two_worlds");
        crossover(two, "two_kinds_of_silver", QuestBook.Pay.EASY,
                QuestPath.Goal.own("upgradearsenal:silver_ingot", 1), QuestPath.Goal.own("bleachmod:soul_silver_ingot", 1));
        crossover(two, "ruins_and_shrines", QuestBook.Pay.EASY,
                QuestPath.Goal.visited("upgradearsenal:wayside_ruin", KEY + "ruins_and_shrines.goal0"),
                QuestPath.Goal.visited("bleachmod:roadside_shrine", KEY + "ruins_and_shrines.goal1"));
        crossover(two, "tend_the_wild", QuestBook.Pay.EASY,
                QuestPath.Goal.count(PACK_BRED, 1, KEY + "tend_the_wild.goal0"));
        crossover(two, "a_lair_of_curses", QuestBook.Pay.MODEST,
                QuestPath.Goal.any(KEY + "a_lair_of_curses.goal0",
                        lair("lair_jogo"), lair("lair_hanami"), lair("lair_dagon"), lair("lair_mahito"), lair("lair_toji")));
        crossover(two, "blade_against_a_giant", QuestBook.Pay.FAIR,
                QuestPath.Goal.count(TITAN_RELEASED, 1, KEY + "blade_against_a_giant.goal0"));
        crossover(two, "curse_and_hollow", QuestBook.Pay.HARD,
                QuestPath.Goal.count(CURSE_AWAKENED, 1, KEY + "curse_and_hollow.goal0"));
        crossover(two, "mask_against_the_king", QuestBook.Pay.LEGEND,
                QuestPath.Goal.count(KING_MASKED, 1, KEY + "mask_against_the_king.goal0"));
        // Upgrade Arsenal 1.5.0 content only: same goal kinds as above, added only when the pack has the mobs.
        if (BuiltInRegistries.ENTITY_TYPE.containsKey(Identifier.parse(ANT_KING_ID))) {
            crossover(two, "two_academies", QuestBook.Pay.MODEST,
                    QuestPath.Goal.visited("upgradearsenal:jujutsu_high", KEY + "two_academies.goal0"),
                    QuestPath.Goal.visited("bleachmod:academy_dojo", KEY + "two_academies.goal1"));
            crossover(two, "pressure_of_a_king", QuestBook.Pay.HARD,
                    QuestPath.Goal.count(KING_ANT_BANKAI, 1, KEY + "pressure_of_a_king.goal0"));
        }
        return path;
    }

    private static void crossover(QuestPath.Chapter chapter, String id, int kan, QuestPath.Goal... goals) {
        chapter.step(id).text(KEY + id, KEY + id + ".desc").icon("bleachmod:kan_coin").optional()
                .goal(goals).item("bleachmod:kan_coin", kan);
    }

    private static QuestPath.Goal lair(String structure) {
        return QuestPath.Goal.visited("upgradearsenal:" + structure, KEY + "a_lair_of_curses.goal0");
    }

    /** One objective's progress in bleachmod's own data; full once the quest is complete. Server only. */
    static int progress(ServerPlayer player, QuestBook.Quest quest, int objective) {
        QuestData data = QuestData.get(player);
        return data.isCompleted(quest.id()) ? quest.objectives().get(objective).count() : data.progress(quest.id(), objective);
    }

    // ------------------------------------------------------------------ keeping Upgrade Arsenal up to date

    /** Makes Upgrade Arsenal re-read the goals now (Quests.count updates and syncs the player). */
    static void poke(ServerPlayer player) {
        Quests.count(player, SYNC, 0);
    }

    /** Players who finished handbook quests before (or while Upgrade Arsenal was absent) see them done on login. */
    private static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            poke(player);
        }
    }

    private static void onDeath(LivingDeathEvent event) {
        if (event.getSource().getEntity() instanceof ServerPlayer player && !titan.test(event.getEntity())) {
            countKill(player, event.getEntity());
        }
    }

    /**
     * A Titan's death, at HIGH priority: Upgrade Arsenal cancels every Titan death event at normal priority and runs its
     * own evaporation (TitanMobs.onDeath: tag {@code TitanMobs.DYING_TAG}, health 1, all later damage cancelled), paying
     * renown once per Titan. The first event of a Titan without that tag is its one real death; a repeat while it
     * evaporates carries the tag, and /kill or the void (bypasses invulnerability) are not kills Upgrade Arsenal pays.
     */
    private static void onTitanDeath(LivingDeathEvent event) {
        LivingEntity dead = event.getEntity();
        if (dead.level().isClientSide() || !(dead instanceof Mob) || !titan.test(dead)
                || dead.entityTags().contains(com.upgradearsenal.TitanMobs.DYING_TAG)
                || event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)
                || !(event.getSource().getEntity() instanceof ServerPlayer player)) {
            return;
        }
        countKill(player, dead);
        PackKillXp.award(player, dead);
    }

    /** The crossover counters for one kill of an Upgrade Arsenal mob by an awakened player. */
    private static void countKill(ServerPlayer player, LivingEntity dead) {
        if (dead.level().isClientSide()) {
            return;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(dead.getType());
        if (id == null || !"upgradearsenal".equals(id.getNamespace())) {
            return;
        }
        SoulData soul = Progression.get(player);
        if (!soul.isAwakened()) {
            return;
        }
        String path = id.getPath();
        // release is every path's form: Shikai 1 / Bankai 2, Clad 1 / Completed 2, Vollständig 2, Resurrección 2. The mask
        // is the Soul Reaper's last form; the other paths' last form is their release 2 (a Fullbringer's ends at stage 3).
        boolean finalForm = soul.release() == 2;
        if (soul.release() > 0 && TITAN_PREFIXES.stream().anyMatch(path::startsWith) && !path.startsWith(PLAYER_TITAN_FORM)) {
            Quests.count(player, TITAN_RELEASED, 1);
        }
        if (CURSE_BOSSES.contains(path)) {
            Quests.count(player, CURSE_AWAKENED, 1);
        }
        if ((soul.masked() || !soul.isSoulReaper() && finalForm) && KING.contains(path)) {
            Quests.count(player, KING_MASKED, 1);
        }
        if (finalForm && id.toString().equals(ANT_KING_ID)) {
            Quests.count(player, KING_ANT_BANKAI, 1);
        }
    }

    private static void onBreed(BabyEntitySpawnEvent event) {
        Player by = event.getCausedByPlayer();
        if (!(by instanceof ServerPlayer player)) {
            return;
        }
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(event.getParentA().getType());
        if (id != null && PACK_ANIMAL_MODS.contains(id.getNamespace())) {
            Quests.count(player, PACK_BRED, 1);
        }
    }
}
