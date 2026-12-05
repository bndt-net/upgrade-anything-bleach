package com.bleachmod.client.devtest;

import java.util.Map;
import java.util.function.BiConsumer;

import com.bleachmod.BleachMod;
import com.mojang.blaze3d.platform.InputConstants;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;

/**
 * Development only: adds a "bkey" step to Upgrade Arsenal's screenshot harness (-Dupgradearsenal.shots), so a scripted
 * run can press a key the way a player does and photograph the screen it opens. Nothing happens without that property.
 * <pre>
 *   bkey key.keyboard.k            press the physical key K (every binding on it fires, as in play)
 *   bkey key.bleachmod.skills      press whatever key that binding is set to
 *   bkey list                      log every binding name and its key
 * </pre>
 * Reaches the harness by reflection, so this class never links Upgrade Arsenal. CLIENT class.
 */
@EventBusSubscriber(modid = BleachMod.MODID, value = Dist.CLIENT)
public final class ShotKeys {
    private ShotKeys() {}

    @SubscribeEvent
    @SuppressWarnings("unchecked")
    public static void setup(FMLClientSetupEvent event) {
        if (System.getProperty("upgradearsenal.shots") == null || !ModList.get().isLoaded("upgradearsenal")) return;
        try {
            Object extra = Class.forName("com.upgradearsenal.ClientShots").getField("EXTRA").get(null);
            ((Map<String, BiConsumer<Minecraft, String[]>>) extra).put("bkey", ShotKeys::step);
            BleachMod.LOGGER.info("SHOTS bkey step registered");
        } catch (ReflectiveOperationException | ClassCastException e) {
            BleachMod.LOGGER.warn("SHOTS bkey: Upgrade Arsenal's harness not found", e);
        }
    }

    private static void step(Minecraft mc, String[] a) {
        if (a.length == 0) return;
        if (a[0].equals("list")) {
            for (KeyMapping k : mc.options.keyMappings) {
                BleachMod.LOGGER.info("SHOTS bkey binding {} = {}", k.getName(), k.getKey().getName());
            }
            return;
        }
        InputConstants.Key key;
        if (a[0].startsWith("key.keyboard.") || a[0].startsWith("key.mouse.")) {
            key = InputConstants.getKey(a[0]);
        } else {
            key = null;
            for (KeyMapping k : mc.options.keyMappings) {
                if (k.getName().equals(a[0])) key = k.getKey();
            }
            if (key == null || key.equals(InputConstants.UNKNOWN)) {
                BleachMod.LOGGER.warn("SHOTS bkey {}: no such binding, or it has no key", a[0]);
                return;
            }
        }
        KeyMapping.click(key);
        BleachMod.LOGGER.info("SHOTS bkey pressed {} ({})", a[0], key.getName());
    }
}
