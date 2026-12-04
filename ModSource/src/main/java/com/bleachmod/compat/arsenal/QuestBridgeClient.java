package com.bleachmod.compat.arsenal;

import com.bleachmod.BleachMod;
import com.upgradearsenal.ClientQuests;

/**
 * Client half of {@link QuestBridge}: the handbook's Quests tab opens Upgrade Arsenal's quest screen. Loaded only from
 * {@code client.QuestClient}, and only while {@code PackQuests.active()}, so never without Upgrade Arsenal.
 */
public final class QuestBridgeClient {
    private QuestBridgeClient() {
    }

    /**
     * Upgrade Arsenal's quest screen, on the handbook's path where that build can be told a path
     * ({@code ClientQuests.open(String)}, looked up by name), else on the tab it was last on. It lies on top of the
     * handbook, so closing it returns to the book.
     */
    public static void open() {
        try {
            ClientQuests.class.getMethod("open", String.class).invoke(null, ArsenalBridge.PATH);
        } catch (ReflectiveOperationException | LinkageError e) {
            BleachMod.LOGGER.debug("Upgrade Arsenal has no ClientQuests.open(path): opening its quest screen as it is");
            ClientQuests.open();
        }
    }
}
