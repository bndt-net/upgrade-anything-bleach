package com.bleachmod;

import org.slf4j.Logger;

import com.bleachmod.charm.Charms;
import com.bleachmod.combat.CombatInit;
import com.bleachmod.core.BleachCommands;
import com.bleachmod.core.ModAttachments;
import com.bleachmod.core.ModTab;
import com.bleachmod.core.SpiritPressure;
import com.bleachmod.entity.EntityInit;
import com.bleachmod.forge.ForgeInit;
import com.bleachmod.goods.GoodsInit;
import com.bleachmod.net.Net;
import com.bleachmod.progression.Progression;
import com.bleachmod.quest.Quests;
import com.bleachmod.structure.StructureInit;
import com.bleachmod.vfx.Vfx;
import com.bleachmod.world.WorldInit;
import com.mojang.logging.LogUtils;

import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;

/** Common entry point. Each lane (combat, entity, world, quest) registers its own content from its Init class. */
@Mod(BleachMod.MODID)
public class BleachMod {
    public static final String MODID = "bleachmod";
    public static final Logger LOGGER = LogUtils.getLogger();

    public BleachMod(IEventBus modBus, ModContainer container) {
        ModAttachments.REGISTER.register(modBus);
        ModTab.REGISTER.register(modBus);
        modBus.addListener(Net::register);
        Charms.init(modBus);
        com.bleachmod.core.Balance.init(container);

        NeoForge.EVENT_BUS.addListener(Progression::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.LOWEST, Progression::onDeath);
        NeoForge.EVENT_BUS.addListener(BleachCommands::register);
        NeoForge.EVENT_BUS.addListener(SpiritPressure::onPlayerTick);
        NeoForge.EVENT_BUS.addListener(SpiritPressure::onChangeTarget);
        NeoForge.EVENT_BUS.addListener(SpiritPressure::onLogout);
        NeoForge.EVENT_BUS.addListener(SpiritPressure::onKill);

        CombatInit.init(modBus);
        EntityInit.init(modBus);
        WorldInit.init(modBus);
        Quests.init(modBus);
        StructureInit.init(modBus);
        Vfx.init(modBus);
        GoodsInit.init(modBus);
        ForgeInit.init(modBus);
        com.bleachmod.skill.SkillInit.init(modBus);

        // Cross-lane wiring: lanes expose hooks so they never import each other's classes.
        com.bleachmod.structure.StructureHooks.pitStarter = new com.bleachmod.structure.StructureHooks.PitStarter() {
            @Override
            public net.minecraft.network.chat.Component start(net.minecraft.server.level.ServerPlayer player,
                    net.minecraft.core.BlockPos gongPos, int tier) {
                return com.bleachmod.entity.ProvingPit.start(player, gongPos, tier);
            }

            @Override
            public int highestTier(net.minecraft.server.level.ServerPlayer player) {
                return com.bleachmod.entity.ProvingPit.nextTier(player);
            }

            @Override
            public boolean isOffering(net.minecraft.world.item.ItemStack stack) {
                return com.bleachmod.entity.Kan.unitValue(stack) > 0;
            }
        };
        com.bleachmod.entity.EntityHooks.kanMultiplier =
                (player, hollow) -> (com.bleachmod.world.WorldHooks.tideActive(player.level()) ? 2.0 : 1.0)
                        * com.bleachmod.core.Balance.kan();
        com.bleachmod.entity.EntityHooks.xpMultiplier =
                (player, hollow) -> com.bleachmod.world.WorldHooks.hollowXpMultiplier(player);
    }

    /** An id in this mod's namespace, e.g. {@code bleachmod:zangetsu}. */
    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MODID, path);
    }
}
