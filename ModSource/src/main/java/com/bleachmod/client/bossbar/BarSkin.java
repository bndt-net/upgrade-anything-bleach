package com.bleachmod.client.bossbar;

/**
 * A frame family's colours and motion, for {@link BossBarRenderer}. Generic: nothing here knows about any mod's bosses.
 * The pictures themselves live in each boss's atlas ({@link BarStyle#atlas()}); this record says how to move them.
 *
 * @param nameRgb               name text colour
 * @param outlineRgb            name outline colour
 * @param titleRgb              title line colour
 * @param ghostArgb             the delayed "damage ghost" segment
 * @param tickArgb              the 10% segment ticks over the bar
 * @param notchArgb             phase threshold notches
 * @param pipOffArgb            a phase pip not reached yet
 * @param animFps               motif animation frames per second (atlas anim rows)
 * @param animFpsReleased       the same once released (Bankai, Resurreccion, enraged)
 * @param glowPeriod            seconds per breath of the glow layer
 * @param glowMin               glow alpha at the bottom of a breath
 * @param glowMax               glow alpha at the top of a breath
 * @param patternScroll         fill pattern scroll, pixels per second (negative scrolls left)
 * @param patternScrollReleased the same once released
 * @param sheenPeriod           seconds between two sheen sweeps along the fill (0 for none)
 * @param sheenAlpha            sheen strength 0..1
 * @param damage                true when the atlas has damage rows (cracks and drips as health falls)
 */
public record BarSkin(int nameRgb, int outlineRgb, int titleRgb, int ghostArgb, int tickArgb, int notchArgb, int pipOffArgb,
        float animFps, float animFpsReleased, float glowPeriod, float glowMin, float glowMax, float patternScroll,
        float patternScrollReleased, float sheenPeriod, float sheenAlpha, boolean damage) {
}
