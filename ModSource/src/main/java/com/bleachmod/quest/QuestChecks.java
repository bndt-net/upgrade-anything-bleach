package com.bleachmod.quest;

import java.util.HashMap;
import java.util.HashSet;

import java.util.Map;
import java.util.Set;
import java.util.function.Predicate;

import com.bleachmod.BleachMod;
import com.bleachmod.charm.Charms;
import com.google.gson.JsonElement;
import com.mojang.serialization.Codec;
import com.mojang.serialization.JsonOps;

import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Inventory;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import net.minecraft.world.level.levelgen.structure.Structure;
import org.jspecify.annotations.Nullable;

/**
 * The states the quest lane measures itself once a second, for open objectives only: items held, charms worn, riding,
 * standing in a structure. Server only.
 *
 * <p>Item specs (HAVE_ITEM, CHARM targets): {@code path} or {@code ns:path} (an item; count = how many),
 * {@code #tag} (a bleachmod item tag; count = how many different items of it), {@code *} (any item; count = how many
 * different items), each optionally followed by {@code @component>=n} or {@code @component.field>=n} (an integer data
 * component, or an integer field of one, read through the component's codec, so no other lane's class is imported).
 * Progress never falls: an objective remembers the most it has ever measured.
 */
final class QuestChecks {
    private static final Map<String, Spec> SPECS = new HashMap<>();

    static void run(ServerPlayer player) {
        Quests.observe(player, QuestEvent.HAVE_ITEM, o -> held(player, spec(o.target())));
        Quests.observe(player, QuestEvent.CHARM, o -> worn(player, spec(o.target())));
        Quests.observe(player, QuestEvent.RIDE, o -> riding(player, o.target()));
        // TRADE is counted per completed trade by the trader itself (Quests.trigger), not by an open trade screen.
        Quests.observe(player, QuestEvent.VISIT, o -> inside(player, o.target()));
    }

    /** "" matches anything; "abc*" matches by prefix; otherwise exact. */
    static boolean matches(String pattern, String value) {
        if (pattern.isEmpty()) {
            return true;
        }
        if (pattern.endsWith("*")) {
            return value.startsWith(pattern.substring(0, pattern.length() - 1));
        }
        return pattern.equals(value);
    }

    // ------------------------------------------------------------------ items

    private static int held(ServerPlayer player, Spec spec) {
        Inventory inv = player.getInventory();
        Set<Item> kinds = new HashSet<>();
        int total = 0;
        for (int i = 0; i < inv.getContainerSize(); i++) {
            total += tally(inv.getItem(i), spec, kinds);
        }
        total += tally(player.containerMenu.getCarried(), spec, kinds);
        for (ItemStack stack : Charms.equipped(player)) {
            total += tally(stack, spec, kinds);
        }
        return spec.distinct() ? kinds.size() : total;
    }

    private static int worn(ServerPlayer player, Spec spec) {
        Set<Item> kinds = new HashSet<>();
        for (ItemStack stack : Charms.equipped(player)) {
            if (spec.test(stack)) {
                kinds.add(stack.getItem());
            }
        }
        return kinds.size();
    }

    private static int tally(ItemStack stack, Spec spec, Set<Item> kinds) {
        if (stack.isEmpty() || !spec.test(stack)) {
            return 0;
        }
        kinds.add(stack.getItem());
        return stack.getCount();
    }

    private static Spec spec(String target) {
        return SPECS.computeIfAbsent(target, Spec::parse);
    }

    /**
     * A parsed item spec.
     *
     * @param item      the item id, or null for a tag or any item
     * @param tag       the item tag, or null
     * @param component the integer component to compare, or null for none
     * @param field     the field of that component, or null if the component itself is an integer
     */
    record Spec(@Nullable Identifier item, @Nullable TagKey<Item> tag, @Nullable Identifier component, @Nullable String field, int min) {
        static Spec parse(String s) {
            String selector = s;
            Identifier component = null;
            String field = null;
            int min = 0;
            int at = s.indexOf('@');
            if (at >= 0) {
                selector = s.substring(0, at);
                String cond = s.substring(at + 1);
                int ge = cond.indexOf(">=");
                String name = ge >= 0 ? cond.substring(0, ge) : cond;
                min = ge >= 0 ? Integer.parseInt(cond.substring(ge + 2).trim()) : Integer.MIN_VALUE;
                int dot = name.indexOf('.');
                if (dot >= 0) {
                    field = name.substring(dot + 1);
                    name = name.substring(0, dot);
                }
                component = id(name);
            }
            if (selector.equals("*")) {
                return new Spec(null, null, component, field, min);
            }
            if (selector.startsWith("#")) {
                return new Spec(null, TagKey.create(Registries.ITEM, id(selector.substring(1))), component, field, min);
            }
            return new Spec(id(selector), null, component, field, min);
        }

        /** Tags and "any" count different items; a single item counts its stack size. */
        boolean distinct() {
            return item == null;
        }

        boolean test(ItemStack stack) {
            if (stack.isEmpty()) {
                return false;
            }
            if (item != null && !item.equals(BuiltInRegistries.ITEM.getKey(stack.getItem()))) {
                return false;
            }
            if (tag != null && !stack.is(tag)) {
                return false;
            }
            return component == null || componentAtLeast(stack);
        }

        @SuppressWarnings("unchecked")
        private boolean componentAtLeast(ItemStack stack) {
            DataComponentType<?> type = BuiltInRegistries.DATA_COMPONENT_TYPE.getValue(component);
            if (type == null) {
                return false;
            }
            Object value = stack.get(type);
            if (value == null) {
                return false;
            }
            if (field == null && value instanceof Number n) {
                return n.intValue() >= min;
            }
            Codec<Object> codec = (Codec<Object>) (Codec<?>) type.codec();
            if (codec == null) {
                return false;
            }
            JsonElement json = codec.encodeStart(JsonOps.INSTANCE, value).result().orElse(null);
            if (json != null && field != null) {
                json = json.isJsonObject() ? json.getAsJsonObject().get(field) : null;
            }
            if (json == null || !json.isJsonPrimitive() || !json.getAsJsonPrimitive().isNumber()) {
                return false;
            }
            return json.getAsInt() >= min;
        }
    }

    /** A bare path means {@code bleachmod:}. */
    private static Identifier id(String s) {
        return s.indexOf(':') >= 0 ? Identifier.parse(s) : BleachMod.id(s);
    }

    // ------------------------------------------------------------------ world states

    private static int riding(ServerPlayer player, String target) {
        Entity vehicle = player.getVehicle();
        return vehicle != null && matches(target, BuiltInRegistries.ENTITY_TYPE.getKey(vehicle.getType()).getPath()) ? 1 : 0;
    }

    private static int inside(ServerPlayer player, String target) {
        ResourceKey<Structure> key = ResourceKey.create(Registries.STRUCTURE, id(target));
        Predicate<Holder<Structure>> is = h -> h.is(key);
        return player.level().structureManager().getStructureWithPieceAt(player.blockPosition(), is).isValid() ? 1 : 0;
    }

    // ------------------------------------------------------------------ validation

    /** Logs every id in the quest table that nothing has registered. Run once the server's registries are complete. */
    static void validate(MinecraftServer server) {
        int problems = 0;
        var structures = server.registryAccess().lookupOrThrow(Registries.STRUCTURE);
        for (QuestBook.Quest q : QuestBook.all()) {
            problems += checkItem(q, "icon", q.icon());
            for (QuestBook.Reward r : q.items()) {
                problems += checkItem(q, "reward", r.item());
            }
            for (QuestBook.Objective o : q.objectives()) {
                switch (o.type()) {
                    case HAVE_ITEM, CHARM -> {
                        Spec s = spec(o.target());
                        if (s.item() != null && !BuiltInRegistries.ITEM.containsKey(s.item())) {
                            problems += warn(q, "item", s.item().toString());
                        }
                        if (s.component() != null && !BuiltInRegistries.DATA_COMPONENT_TYPE.containsKey(s.component())) {
                            problems += warn(q, "data component", s.component().toString());
                        }
                    }
                    case RIDE, TRADE -> {
                        if (!o.target().endsWith("*") && !BuiltInRegistries.ENTITY_TYPE.containsKey(id(o.target()))) {
                            problems += warn(q, "entity", o.target());
                        }
                    }
                    case VISIT -> {
                        if (!structures.containsKey(id(o.target()))) {
                            problems += warn(q, "structure", o.target());
                        }
                    }
                    default -> {
                    }
                }
            }
        }
        BleachMod.LOGGER.info("Quest book: {} quests checked, {} missing ids", QuestBook.all().size(), problems);
    }

    private static int checkItem(QuestBook.Quest q, String what, String itemId) {
        Identifier id = Identifier.tryParse(itemId);
        return id != null && BuiltInRegistries.ITEM.containsKey(id) ? 0 : warn(q, what, itemId);
    }

    private static int warn(QuestBook.Quest q, String what, String id) {
        BleachMod.LOGGER.warn("Quest {}: {} {} is not registered", q.id(), what, id);
        return 1;
    }

    private QuestChecks() {
    }
}
