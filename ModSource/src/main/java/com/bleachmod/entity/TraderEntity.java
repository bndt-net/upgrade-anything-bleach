package com.bleachmod.entity;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import com.bleachmod.BleachMod;
import com.bleachmod.quest.QuestEvent;
import com.bleachmod.quest.Quests;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.animation.state.AnimationTest;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.npc.Npc;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.Merchant;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import org.jspecify.annotations.Nullable;

/**
 * A trader NPC that cannot be hurt and trades through the vanilla merchant screen: Urahara, the wandering exiles, the
 * expedition survivor and the Rukongai merchant. Each row of {@link #trades()} names its items by id (bare paths are
 * {@code bleachmod:}); a row whose item is not registered is left out. A row may cost Kan ({@link Trade#kan}) or pay Kan
 * ({@link Trade#buy}). Stock refills each Minecraft day. Offers are rebuilt for each player who opens the screen, so
 * subclasses can show per-player rows ({@link #offeredTo}) and per-player results ({@link #resultFor}).
 */
public abstract class TraderEntity extends PathfinderMob implements BleachAnimatable, Merchant, Npc {
    /** Ticks in one Minecraft day: stock refills when the overworld clock crosses into a new one. */
    public static final long DAY_TICKS = 24000L;
    /** Marker id: the cost or result is Kan (amount in the count). */
    public static final String KAN = "#kan";

    /** One row: what the trader takes (one or two stacks, or Kan), what he gives (or Kan), how many times a day. */
    public record Trade(String costA, int countA, String costB, int countB, String result, int resultCount, int perDay) {
        public static Trade of(String a, int na, String result, int nr, int perDay) {
            return new Trade(a, na, null, 0, result, nr, perDay);
        }

        public static Trade of(String a, int na, String b, int nb, String result, int nr, int perDay) {
            return new Trade(a, na, b, nb, result, nr, perDay);
        }

        /** Sells {@code result} for {@code price} Kan. */
        public static Trade kan(int price, String result, int nr, int perDay) {
            return new Trade(KAN, price, null, 0, result, nr, perDay);
        }

        /** Buys {@code count} of {@code item} for {@code kan} Kan. */
        public static Trade buy(String item, int count, int kan, int perDay) {
            return new Trade(item, count, null, 0, KAN, kan, perDay);
        }
    }

    private static final EntityDataAccessor<String> SHOWCASE = SynchedEntityData.defineId(TraderEntity.class, EntityDataSerializers.STRING);

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private @Nullable Player tradingPlayer;
    private @Nullable MerchantOffers offers;
    /** Uses of each row today (saved), and the day they belong to. */
    private int[] uses;
    private long stockDay = -1;
    protected boolean showcaseMode;

    protected TraderEntity(EntityType<? extends TraderEntity> type, Level level) {
        super(type, level);
        setPermanentlyInvulnerable(true);
        setPersistenceRequired();
        addTag(SpiritSense.SCALING_EXEMPT_TAG);
        this.uses = new int[trades().size()];
    }

    public static AttributeSupplier.Builder attributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 20.0)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.FOLLOW_RANGE, 12.0);
    }

    /** The rows, in display order. Must keep the same length for an entity type (today's uses are saved by row). */
    protected abstract List<Trade> trades();

    /** True if this row is shown to this player (default: always). */
    protected boolean offeredTo(Player player, int row) {
        return true;
    }

    /** The result this player gets from this row (default: the row's own). */
    protected ItemStack resultFor(Player player, int row, ItemStack base) {
        return base;
    }

    /** Today's uses of this row to show this player (default: the trader's own count). */
    protected int usesFor(Player player, int row, int stored) {
        return stored;
    }

    /** Called on the server after a trade of this row. */
    protected void onTraded(Player player, int row) {
    }

    /** Called on the server when a player opens the screen; return false to not open it (the trader already answered). */
    protected boolean onTalk(ServerPlayer player) {
        return true;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 8.0f));
        this.goalSelector.addGoal(7, new RandomLookAroundGoal(this));
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(SHOWCASE, "");
    }

    // ------------------------------------------------------------------ cannot be hurt, never moved, drops nothing

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        return source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && super.hurtServer(level, source, amount);
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    protected boolean shouldDropLoot(ServerLevel level) {
        return false;
    }

    @Override
    public boolean shouldDropExperience() {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distSqr) {
        return false;
    }

    // ------------------------------------------------------------------ trading

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (!isAlive() || this.showcaseMode || hand != InteractionHand.MAIN_HAND) return super.mobInteract(player, hand);
        if (this.tradingPlayer != null && this.tradingPlayer != player) return InteractionResult.CONSUME;
        if (player instanceof ServerPlayer sp) {
            lookAt(player, 30f, 30f);
            getNavigation().stop();
            if (!onTalk(sp)) return InteractionResult.SUCCESS_SERVER;
            restockIfNewDay();
            this.offers = buildOffers(player);
            if (this.offers.isEmpty()) return InteractionResult.CONSUME;
            setTradingPlayer(player);
            openTradingScreen(player, getDisplayName(), 0);
        }
        return InteractionResult.SUCCESS_SERVER;
    }

    @Override
    public void setTradingPlayer(@Nullable Player player) {
        this.tradingPlayer = player;
    }

    @Override
    public @Nullable Player getTradingPlayer() {
        return this.tradingPlayer;
    }

    @Override
    public MerchantOffers getOffers() {
        if (!(level() instanceof ServerLevel)) throw new IllegalStateException("Cannot load a trader's offers on the client");
        restockIfNewDay();
        if (this.offers == null) this.offers = buildOffers(this.tradingPlayer);
        return this.offers;
    }

    /** Builds the offer list for a player (null: no per-player rows), skipping rows whose items are not registered. */
    private MerchantOffers buildOffers(@Nullable Player player) {
        List<Trade> rows = trades();
        if (this.uses.length != rows.size()) this.uses = java.util.Arrays.copyOf(this.uses, rows.size());
        MerchantOffers list = new MerchantOffers();
        for (int i = 0; i < rows.size(); i++) {
            Trade t = rows.get(i);
            if (player != null && !offeredTo(player, i)) continue;
            if (player == null && !offeredTo(null, i)) continue;
            ItemCost a;
            Optional<ItemCost> b;
            if (KAN.equals(t.costA())) {
                ItemCost[] k = Kan.cost(t.countA());
                a = k[0];
                b = Kan.opt(k[1]);
            } else {
                Item ia = item(t.costA());
                if (ia == null) continue;
                a = new ItemCost(ia, t.countA());
                if (t.costB() != null) {
                    Item ib = item(t.costB());
                    if (ib == null) continue;
                    b = Optional.of(new ItemCost(ib, t.countB()));
                } else {
                    b = Optional.empty();
                }
            }
            ItemStack result;
            if (KAN.equals(t.result())) {
                result = Kan.single(t.resultCount());
            } else {
                Item ir = item(t.result());
                if (ir == null) continue;
                result = new ItemStack(ir, t.resultCount());
            }
            if (player != null) result = resultFor(player, i, result);
            if (result.isEmpty()) continue;
            int used = player == null ? this.uses[i] : usesFor(player, i, this.uses[i]);
            list.add(new RowOffer(i, a, b, result, Math.min(used, t.perDay()), t.perDay()));
        }
        return list;
    }

    /** A registered item by id ({@code bleachmod:} if no namespace), or null. */
    public static @Nullable Item item(String id) {
        if (id == null || id.startsWith("#")) return null;
        Identifier key = id.indexOf(':') >= 0 ? Identifier.tryParse(id) : BleachMod.id(id);
        if (key == null) return null;
        Item item = BuiltInRegistries.ITEM.getOptional(key).orElse(Items.AIR);
        return item == Items.AIR ? null : item;
    }

    /** Stock refills each Minecraft day. */
    private void restockIfNewDay() {
        long day = level().getOverworldClockTime() / DAY_TICKS;
        if (day == this.stockDay) return;
        this.stockDay = day;
        this.uses = new int[trades().size()];
        if (this.offers != null) this.offers.forEach(MerchantOffer::resetUses);
    }

    @Override
    protected void customServerAiStep(ServerLevel level) {
        super.customServerAiStep(level);
        if (this.tickCount % 100 == 0 && this.tradingPlayer == null) restockIfNewDay();
        if (this.tradingPlayer != null && !stillValid(this.tradingPlayer)) this.tradingPlayer = null;
        if (this.tradingPlayer != null) getNavigation().stop();
    }

    @Override
    public void overrideOffers(MerchantOffers offers) {
    }

    @Override
    public void notifyTrade(MerchantOffer offer) {
        offer.increaseUses();
        if (offer instanceof RowOffer row && row.row < this.uses.length) {
            this.uses[row.row] = offer.getUses();
            // A Kan payout is one stack in the trade slot (Kan.single rounds down, e.g. 96 shows as 10 strings = 90);
            // the rest is handed over here so the player gets the exact amount.
            Trade t = trades().get(row.row);
            if (KAN.equals(t.result()) && this.tradingPlayer instanceof ServerPlayer sp) {
                ItemStack paid = offer.getResult();
                int rest = t.resultCount() - Kan.unitValue(paid) * paid.getCount();
                if (rest > 0) Kan.give(sp, rest);
            }
            if (this.tradingPlayer != null) onTraded(this.tradingPlayer, row.row);
        }
        if (this.tradingPlayer instanceof ServerPlayer sp) {
            Quests.trigger(sp, QuestEvent.TRADE, BuiltInRegistries.ENTITY_TYPE.getKey(getType()).getPath(), 1);
        }
        playSound(getNotifyTradeSound(), 0.8f, 1.2f);
    }

    @Override
    public void notifyTradeUpdated(ItemStack itemStack) {
    }

    @Override
    public int getVillagerXp() {
        return 0;
    }

    @Override
    public void overrideXp(int xp) {
    }

    @Override
    public boolean showProgressBar() {
        return false;
    }

    @Override
    public SoundEvent getNotifyTradeSound() {
        return CreatureSoundEvents.TRADER_TRADE.get(); // coins clink: a small acknowledgement, not a villager "hrmm"
    }

    @Override
    public boolean canRestock() {
        return true;
    }

    @Override
    public boolean isClientSide() {
        return level().isClientSide();
    }

    @Override
    public boolean stillValid(Player player) {
        return this.tradingPlayer == player && isAlive() && player.isWithinEntityInteractionRange(this, 4.0);
    }

    /** An offer that remembers which row it came from, so today's uses can be saved. */
    private static final class RowOffer extends MerchantOffer {
        final int row;

        RowOffer(int row, ItemCost a, Optional<ItemCost> b, ItemStack result, int uses, int maxUses) {
            super(a, b, result, uses, maxUses, 0, 0f);
            this.row = row;
        }
    }

    // ------------------------------------------------------------------ animation, showcase

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<TraderEntity>("main", 4, this::animate));
    }

    private PlayState animate(AnimationTest<TraderEntity> test) {
        String show = this.entityData.get(SHOWCASE);
        if (!show.isEmpty()) return Anim.play(test, modelKey(), show, true);
        return Anim.play(test, modelKey(), test.isMoving() ? Anim.WALK : Anim.IDLE, true);
    }

    @Override
    public void showcase(String animation) {
        this.showcaseMode = true;
        setNoAi(true);
        getNavigation().stop();
        this.tradingPlayer = null;
        this.entityData.set(SHOWCASE, animation == null ? "" : animation);
    }

    @Override
    public List<String> showcaseAnimations() {
        return new ArrayList<>(List.of(Anim.IDLE, Anim.WALK));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CreatureSounds.trader(this).hurtSound();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CreatureSounds.trader(this).deathSound();
    }

    @Override
    public float getVoicePitch() {
        return CreatureSounds.trader(this).pitch(this);
    }

    @Override
    protected float getSoundVolume() {
        return CreatureSounds.trader(this).volume();
    }

    // ------------------------------------------------------------------ save

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putLong("bleachmod_stock_day", this.stockDay);
        output.putIntArray("bleachmod_uses", this.uses);
        output.putBoolean("bleachmod_showcase_mode", this.showcaseMode);
        output.putString("bleachmod_showcase", this.entityData.get(SHOWCASE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.stockDay = input.getLongOr("bleachmod_stock_day", -1L);
        int[] saved = input.getIntArray("bleachmod_uses").orElse(new int[0]);
        this.uses = new int[trades().size()];
        System.arraycopy(saved, 0, this.uses, 0, Math.min(saved.length, this.uses.length));
        this.offers = null;
        if (input.getBooleanOr("bleachmod_showcase_mode", false)) showcase(input.getStringOr("bleachmod_showcase", ""));
    }
}
