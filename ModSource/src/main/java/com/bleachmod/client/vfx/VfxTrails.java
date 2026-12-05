package com.bleachmod.client.vfx;

import java.util.ArrayList;

import com.bleachmod.combat.BleachProjectile;
import com.bleachmod.combat.ProjectileKind;
import com.bleachmod.vfx.VfxKind;

import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/**
 * Attaches a ribbon trail to every {@code bleachmod:spirit_projectile} on the client, chosen by its
 * {@link ProjectileKind} (read from the synced display item): a held trail instance that follows the projectile's
 * middle and turns with its motion, kept alive while the projectile exists. Also kicks the local shooter's FOV when one
 * of their Getsugas appears.
 */
final class VfxTrails {
    private static final class Tracked {
        final BleachProjectile projectile;
        boolean checked;
        VfxInstance trail;

        Tracked(BleachProjectile projectile) {
            this.projectile = projectile;
        }
    }

    private static final ArrayList<Tracked> TRACKED = new ArrayList<>();
    /** No more than this many projectiles get trails at once; the rest still render as their item. */
    private static final int MAX_TRACKED = 64;
    /** A trail is refreshed every tick and ends this many ticks after its projectile goes. */
    private static final int KEEP = 2;

    static void onJoin(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide() && event.getEntity() instanceof BleachProjectile projectile && TRACKED.size() < MAX_TRACKED) {
            TRACKED.add(new Tracked(projectile));
        }
    }

    static void tick(Minecraft mc) {
        if (mc.level == null) {
            TRACKED.clear();
            return;
        }
        Vec3 cam = mc.gameRenderer.mainCamera().position();
        for (int i = TRACKED.size() - 1; i >= 0; i--) {
            Tracked t = TRACKED.get(i);
            BleachProjectile p = t.projectile;
            if (p.isRemoved() || p.level() != mc.level) {
                if (p.isRemoved() && p.level() == mc.level) {
                    landed(mc, p);
                }
                int last = TRACKED.size() - 1;
                TRACKED.set(i, TRACKED.get(last));
                TRACKED.remove(last);
                continue;
            }
            ProjectileKind kind = p.kind();
            if (!t.checked) {
                // the kind (display item) arrives with the entity data just after the spawn, so check on the first tick
                t.checked = true;
                if ((kind == ProjectileKind.GETSUGA || kind == ProjectileKind.GETSUGA_BLACK) && p.tickCount < 6
                        && mc.player != null && p.getOwner() == mc.player) {
                    VfxCamera.fovKick(VfxTune.FOV_GETSUGA, VfxTune.FOV_GETSUGA_TICKS);
                    // the shooter's own cut: speed lines at the border for a third of a second
                    VfxScreen.start(VfxScreen.SPEED, kind == ProjectileKind.GETSUGA_BLACK ? VfxTune.TENSA_RED : VfxTune.SHIKAI_PALE, 0.8f, 7);
                }
                if (kind == ProjectileKind.ACID_SPIT && p.tickCount < 6
                        && p.distanceToSqr(cam) < VfxTune.CULL_DISTANCE * VfxTune.CULL_DISTANCE) {
                    // pass 12: the spray off the mouth where the gob left (the shooter's own, in first person, kept small)
                    Vec3 v = p.getDeltaMovement();
                    VfxTimeline.nextShooter = p.getOwner();
                    VfxTimeline.play(VfxKind.ACID_MUZZLE, p.xo, p.yo + p.getBbHeight() * 0.5, p.zo, (float) v.x, (float) v.y,
                            (float) v.z, 1f, -1, null);
                }
            }
            if (p.distanceToSqr(cam) > VfxTune.CULL_DISTANCE * VfxTune.CULL_DISTANCE) {
                p.trailShown = false;      // out of the trail's range: the shot shows its own sprite
                continue;
            }
            if (!VfxTimeline.running(t.trail)) {
                t.trail = start(p, kind);
            }
            if (t.trail != null) {
                VfxTimeline.keep(t.trail, KEEP);
            }
            // a tinted Cero hides its sprite only while this is true (BleachProjectile.shouldRender)
            p.trailShown = t.trail != null && VfxTimeline.running(t.trail);
        }
    }

    /** Starts the trail for a projectile kind: effect, colour (-1 = the effect's own) and scale. */
    private static VfxInstance start(BleachProjectile p, ProjectileKind kind) {
        return switch (kind) {
            case GETSUGA -> attach(p, VfxKind.GETSUGA_TRAIL, -1, 1f);
            case GETSUGA_BLACK -> attach(p, VfxKind.GETSUGA_BLACK_TRAIL, -1, 1.25f);
            // a tinted shot (a mob's Cero, Projectiles.shootCero) is the same trail in its colour
            case CERO -> attach(p, VfxKind.CERO_TRAIL, p.tint() != -1 ? p.tint() : VfxTune.CERO_RED, 1f);
            case CERO_GREEN -> attach(p, VfxKind.CERO_TRAIL, VfxTune.CERO_GREEN, 1f);
            case CERO_BLACK -> attach(p, VfxKind.CERO_TRAIL, VfxTune.CERO_BLACK, 1.2f);
            case ACID_SPIT -> attach(p, VfxKind.ACID_TRAIL, -1, 1f);
            case LEECH_BOMB -> attach(p, VfxKind.QUINCY_ARROW_TRAIL, VfxTune.LEECH, 1.6f);
            case ICE_DRAGON -> attach(p, VfxKind.ICE_DRAGON_TRAIL, -1, 1.4f);
            case RYUSENKA -> attach(p, VfxKind.RYUSENKA_TRAIL, -1, 1f);
            case FLAME_WAVE -> attach(p, VfxKind.FLAME_WAVE_TRAIL, -1, 1f);
            case NAKE -> attach(p, VfxKind.NAKE_TRAIL, -1, 1f);
            case HIKOTSU_TAIHO -> attach(p, VfxKind.HIKOTSU_TRAIL, -1, 1.3f);
            case RAIKOBEN_MISSILE -> attach(p, VfxKind.RAIKOBEN_TRAIL, -1, 1.2f);
            case HEILIG_PFEIL -> attach(p, VfxKind.QUINCY_ARROW_TRAIL, -1, 1f);
            case SEELE_SCHNEIDER -> attach(p, VfxKind.QUINCY_ARROW_TRAIL, VfxTune.QUINCY_WHITE, 1.3f);
            case GINTO -> attach(p, VfxKind.QUINCY_ARROW_TRAIL, VfxTune.SHINSO_WHITE, 0.8f);
            case BRINGER_BLAST -> attach(p, VfxKind.GETSUGA_TRAIL, VfxTune.FULLBRING_GREEN, 0.9f);
            case BRINGER_BLADE -> attach(p, VfxKind.GETSUGA_TRAIL, VfxTune.HOLLOW_BONE, 0.8f);
            case SOUL_PULL -> attach(p, VfxKind.QUINCY_ARROW_TRAIL, VfxTune.FULLBRING_GREEN, 1f);
            case BALA -> attach(p, VfxKind.BALA_TRAIL, -1, 1f);
            case LUZ_DE_LA_LUNA -> attach(p, VfxKind.GETSUGA_TRAIL, VfxTune.CERO_GREEN, 1.1f);
            case BONE_SPEAR -> attach(p, VfxKind.BONE_SPEAR_TRAIL, -1, 1f);
            case GRAN_REY_CERO -> attach(p, VfxKind.GRAN_REY_CERO_TRAIL, p.tint(), 1f);
            case SHAKKAHO -> attach(p, VfxKind.SHAKKAHO_TRAIL, -1, 1f);
            // kinds added later by the combat lane get a plain thin trail until mapped here
            default -> attach(p, VfxKind.QUINCY_ARROW_TRAIL, -1, 1f);
        };
    }

    private static VfxInstance attach(BleachProjectile p, VfxKind kind, int color, float scale) {
        Vec3 v = p.getDeltaMovement();
        // the shot's own size (synced; 1 for most, larger for a grown Cero or Gran Rey Cero) scales the trail too
        VfxInstance e = VfxTimeline.play(kind, p.getX(), p.getY() + p.getBbHeight() * 0.5, p.getZ(), (float) v.x, (float) v.y, (float) v.z,
                scale * p.size(), color, p);
        if (e != null) {
            e.hold = true;     // followMid and trackVelocity are set by play() for any non-living follow target
        }
        return e;
    }

    /**
     * Pass 6: the kinds whose server burst has no effect of its own (the Fullbring waves, the Quincy arrow) get one here,
     * when the projectile goes while touching something: a block or a living thing within one tick of flight. A shot
     * that simply runs out of range in the air shows nothing.
     */
    private static void landed(Minecraft mc, BleachProjectile p) {
        ProjectileKind kind = p.kind();
        VfxKind effect = switch (kind) {
            case BRINGER_BLAST, BRINGER_BLADE -> VfxKind.FULLBRING_IMPACT;
            case HEILIG_PFEIL -> VfxKind.REISHI_IMPACT;
            case ACID_SPIT -> VfxKind.ACID_SPLASH;      // pass 12: the server has no burst of its own for it
            default -> null;
        };
        if (effect == null || mc.level == null || p.distanceToSqr(mc.gameRenderer.mainCamera().position()) > VfxTune.CULL_DISTANCE * VfxTune.CULL_DISTANCE) {
            return;
        }
        Vec3 v = p.getDeltaMovement();
        AABB reach = p.getBoundingBox().expandTowards(v).inflate(LANDED_SLACK);
        boolean touching = !mc.level.noCollision(p, reach)
                || !mc.level.getEntities(p, reach, e -> e instanceof LivingEntity && e != p.getOwner()).isEmpty();
        if (!touching) {
            return;
        }
        int color = kind == ProjectileKind.HEILIG_PFEIL || kind == ProjectileKind.ACID_SPIT ? -1
                : kind == ProjectileKind.BRINGER_BLADE ? VfxTune.HOLLOW_BONE : VfxTune.FULLBRING_GREEN;
        VfxTimeline.play(effect, p.getX(), p.getY() + p.getBbHeight() * 0.5, p.getZ(), (float) v.x, (float) v.y, (float) v.z,
                Math.max(0.6f, p.size()), color, null);
    }

    /** How far past the projectile's box (and one tick of flight) counts as touching when it goes. */
    private static final double LANDED_SLACK = 0.35;

    static void clear() {
        for (Tracked t : TRACKED) {
            t.projectile.trailShown = false;
        }
        TRACKED.clear();
    }

    private VfxTrails() {
    }
}
