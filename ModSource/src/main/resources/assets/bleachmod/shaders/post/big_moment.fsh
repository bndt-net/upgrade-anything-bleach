#version 330
#extension GL_ARB_separate_shader_objects : require

// Bleach: Soul Reaper - the "big moment" pass (VFX lane, written for this mod).
// Runs once after the level is drawn, over the whole screen. For every pixel it rebuilds the camera-relative world
// position from the depth buffer, then for each active effect (at most 4):
//   - dims the border of the screen (never the middle) while the source is near,
//   - sweeps thin bright shock rings across the terrain by world distance,
//   - ray-marches one flat-coloured shape with a bright rim (pillar, sphere, crescent or portal), hidden by terrain;
//     a shape the camera stands inside or right beside is drawn at the border only, so it frames the view,
//   - optionally whites the border out (the middle: a faint pulse for a tenth of a second), or splits colour at the
//     screen edges on impact.
// Shape 0 draws no body: rings, border dimming and colour split only.
// Dimming, white-out and colour split are off under reduced motion (Params.w).
// Pass 6 adds flag 16 (a chromatic pressure ripple for releases) and flag 32 (an inverted frame for the darkest impacts),
// both off under reduced motion too.
// Pass 9 (the railgun look) adds: 64 desaturate the scene away from the strike, 128 a refraction shock ring running out
// from the source's place on the screen (bends the picture, a thin rim-coloured line), 256 a hard white-hot core on the
// shape's face with a stronger coloured bloom round it, 512 an afterglow that lights the surfaces round the source in
// the rim colour and fades slowly, 1024 a short flash of the rim colour over the picture. 128 is off and 1024 lowered
// under reduced motion.
// The Bankai pass gives each named Bankai its own silhouette and motion (shapes 5 to 13, each timed in seconds from the
// slot's start, at full size from the start: they grow and move by themselves): 5 Tensa Zangetsu's flat ring
// shockwave, 6 Kageyoshi's two rows of giant blades, 7 Daiguren's ice wings, 8 Hihio Zabimaru's bone serpent, 9 Zanka's
// collapsing shell, 10 Kamishini's line to the horizon, 11 Benihime Aratame's seams on the ground (no body: drawn on the
// terrain from depth), 12 Raikoben's missile, 13 Hakka's frost dome. Flag 2048 (heat): a stepped heat haze round the
// source after the strike (off under reduced motion) and a warm tint to its desaturation.
// The Cero pass adds two shapes that ride their effect every frame, turned by yaw and pitch (Extra.x): 14 a Cero in
// flight, one wide beam from where it started to a rounded comet head, white in the core and the Cero's colour at the
// edge, a thin ink outline and ink speed lines; 15 a Cero charge, a hot ball and a spinning vortex of tapering arms in
// the plane facing the aim (drawn on that plane, not ray-marched), grown and drawn in by the charge level (Extra.y). Both
// fade out when their effect ends (Extra.z: seconds since; Extra.w: 1 if a charge fired, which snaps the vortex shut).
// Flag 4096 (grand, Gran Rey Cero): jagged twisted ribbons round the beam's first stretch, and 12 vortex arms, not 8.
// (16 is used inside this shader: the grand beam.)
// The Shikai pass gives each Shikai release its own smaller silhouette (shapes 17 to 25, timed from the slot's start like
// the Bankai shapes): 17 Zangetsu's column of Reiatsu with the cleaver standing at its side, 18 Senbonzakura's blade
// coming apart into three spiralling petal streams, 19 Hyorinmaru's water dragon coiling up and freezing from the tail,
// 20 Sode no Shirayuki's moon circle drawn on the ground (terrain, from depth) with a pale wall of light rising off it,
// 21 Zabimaru's segmented blade sweeping round the wielder, 22 Ryujin Jakka's blade bursting into a pillar of flame,
// 23 Shinso's blade shooting out and back, 24 Benihime's crimson net (a hemisphere, or a whole sphere at height 0),
// 25 Suzumebachi's striped stinger and the crest flashing open at its point. The Shikai attacks: 26 Getsuga Tensho's
// crescent, 27 Senbonzakura's petal cone, 28 the ice dragon in flight, 29 an ice bloom of crystal spikes, 30 Zabimaru's
// whip along the aim, 31 Ryujin Jakka's wave of flame, 32 Nake's crimson bolt shedding rings. 26, 28, 31 and 32 ride
// their effect when it follows a shot (Extra.w + 2); played where nothing moves they stand. Shapes that name parts (the
// cleaver, the frozen dragon, the crest) report them in gPart for the shading.

uniform sampler2D InSampler;     // copy of the scene colour
uniform sampler2D DepthSampler;  // the scene depth

layout(std140) uniform BigMoment {
    mat4 InvViewProj;   // inverse of projection * view rotation: NDC -> camera-relative world
    vec4 Params;        // x: active count, y: 1 if depth is 0..1 in NDC, z: time (s), w: 1 = reduced motion
    vec4 PosAge[4];     // xyz: camera-relative source, w: age (s)
    vec4 Body[4];       // rgb: body colour, w: shape (1 pillar, 2 sphere, 3 crescent, 4 portal, 5-13 the Bankai shapes)
    vec4 Rim[4];        // rgb: rim and ring colour, w: length (s)
    vec4 Shape[4];      // x: radius, y: height, z: yaw (rad, the effect's direction), w: flags (1 dim, 2 white-out, 4 split, 8 rings, ...)
    vec4 Screen[4];     // pass 9: xy the source's place on the screen (0..1), z 1 if in front of the camera, w distance (blocks)
    vec4 Extra[4];      // Cero pass: x pitch (rad), y charge level 0..1, z seconds since a riding shape ended (-1 running), w 1 if it fired, + 2 if it rides
};

// Shikai pass: the part of a shape the last shapeDist call found nearest (0 the main body), and a tone for that part
float gPart = 0.0;
float gTone = 0.0;
// ... and whether the slot being drawn rides its effect (a riding Getsuga holds its size; a standing one widens)
bool gRides = false;
// ... and, for the petal shapes, the true distance to the nearest petal for the glow (shapeDist's own answer is held
// short inside the streams' hull so the march cannot skip a petal; glowing from that would fill the hull as a box).
// Below -1e8: unset, the glow uses shapeDist's answer
float gGlowD = -1.0e9;

layout(location = 0) in vec2 texCoord;

layout(location = 0) out vec4 fragColor;

const int MAX_STEPS = 64;

// crisp falloff over x = distance / radius (as attack_light.fsh): soft steps inside, a hard edge at the radius
float crisp(float x) {
    float f = clamp(1.0 - x, 0.0, 1.0);
    float soft = f * f;
    float steps = floor(soft * 5.0 + 0.5) / 5.0;
    return mix(soft, steps, 0.35) * (1.0 - smoothstep(0.93, 1.0, x));
}

vec3 unproject(vec2 uv, float depth) {
    float z = Params.y > 0.5 ? depth : depth * 2.0 - 1.0;
    vec4 h = InvViewProj * vec4(uv * 2.0 - 1.0, z, 1.0);
    return h.xyz / h.w;
}

float hash(vec3 p) {
    p = fract(p * 0.3183099 + 0.1);
    p *= 17.0;
    return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float easeOutBack(float t) {
    t = clamp(t, 0.0, 1.0) - 1.0;
    return 1.0 + 2.70158 * t * t * t + 1.70158 * t * t;
}

float sat(float x) {
    return clamp(x, 0.0, 1.0);
}

float easeOut3(float t) {
    float u = 1.0 - clamp(t, 0.0, 1.0);
    return 1.0 - u * u * u;
}

// distance to a 2D box of half-size b (hard corners)
float box2(vec2 p, vec2 b) {
    vec2 d = abs(p) - b;
    return length(max(d, vec2(0.0))) + min(max(d.x, d.y), 0.0);
}

vec2 hash2(vec2 p) {
    p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
    return fract(sin(p) * 43758.5453);
}

// ---- the Bankai shapes (q: x side, y up, z forward; r the radius, height the height, age in seconds)

// 5 Tensa Zangetsu: the compressed black point snaps shut, then one flat ring (and a thinner echo) races out at waist height
float sdDisc(vec3 q, float r, float age) {
    float e = easeOut3((age - 0.05) / 0.7);
    float rho = length(q.xz);
    float d = box2(vec2(rho - 2.4 * r * e, q.y), vec2(r * mix(0.22, 0.06, e), r * 0.05));
    if (age > 0.22) {
        float e2 = easeOut3((age - 0.22) / 0.8);
        d = min(d, box2(vec2(rho - 1.7 * r * e2, q.y), vec2(r * 0.04, r * 0.03)));
    }
    float pt = 0.5 * r * (1.0 - sat(age / 0.18));
    if (pt > 0.0) {
        d = min(d, length(q) - pt);
    }
    return d;
}

// one row of n blades on a circle: broad face toward the middle, thin, a point over the top third; brk breaks it apart
float sdBladeRow(vec3 q, float a, float rho, float n, float ringR, float hgt, float r, float brk) {
    float sec = 6.2831853 / n;
    float aa = mod(a + sec * 0.5, sec) - sec * 0.5;
    vec2 lp = vec2(rho * cos(aa) - ringR, rho * sin(aa));
    float bw = r * 0.17 * (1.0 - 0.5 * brk) * sat((hgt - q.y) / (hgt * 0.35 + 0.01));
    float d = max(max(abs(lp.y) - bw, abs(lp.x) - r * 0.03), max(-q.y, q.y - hgt));
    if (brk > 0.0) {
        float seg = max(hgt / 6.0, 0.1);
        d = max(d, abs(mod(q.y, seg) - seg * 0.5) - seg * 0.5 * (1.0 - 0.75 * brk));
    }
    return d;
}

// 6 Senbonzakura Kageyoshi: two rows of giant blades rise round the wielder (inner first), stand, then come apart (0.7 s)
float sdBlades(vec3 q, float r, float height, float age) {
    float a = atan(q.z, q.x);
    float rho = length(q.xz);
    float brk = sat((age - 0.7) / 0.35);
    float h1 = height * 0.8 * easeOut3(age / 0.45);
    float h2 = height * easeOut3((age - 0.18) / 0.45);
    float d = sdBladeRow(q, a, rho, 10.0, r * (1.3 + 0.3 * brk), h1, r, brk);
    if (h2 > 0.01) {
        d = min(d, sdBladeRow(q, a + 0.2243995, rho, 14.0, r * (2.1 + 0.4 * brk), h2, r, brk));
    }
    return d;
}

// 7 Daiguren Hyorinmaru: two flat ice wings behind the back, creased into two facets, a saw of feather tips on the
// trailing edge, snapping open from folded down to raised (0.35 s)
float sdWings(vec3 q, float r, float height, float age) {
    float th = mix(-1.25, 0.5, easeOutBack(age / 0.35));
    float c = cos(th), s = sin(th);
    vec2 xy = vec2(abs(q.x) - 0.18 * r, q.y);
    float u = xy.x * c + xy.y * s;
    float v = -xy.x * s + xy.y * c;
    float span = 3.2 * r;
    float chord = height * (1.0 - 0.7 * sat(u / span));
    float saw = abs(fract(u * 5.0 / span) - 0.5) * 2.0;
    float trail = -chord + height * 0.35 * saw;
    float lead = height * 0.12 * (1.0 - sat(u / span));
    float d2 = max(max(-u, u - span), max(v - lead, (trail - v) * 0.45));
    float w = q.z + 0.3 * r + 0.3 * max(u, 0.0) - 0.22 * abs(v + height * 0.45);
    return max(d2, abs(w) - r * 0.04);
}

// 8 Hihio Zabimaru: a serpent of bone vertebrae coils up round the wielder (2.25 turns, 0.6 s), its skull at the head
float sdSerpent(vec3 q, float r, float height, float age) {
    float coil = 1.5 * r;
    float pitch = height / 2.25;
    float sMax = 6.2831853 * 2.25 * easeOut3(age / 0.6);
    float a = atan(q.z, q.x);
    if (a < 0.0) {
        a += 6.2831853;
    }
    float k = floor(q.y / pitch - a / 6.2831853 + 0.5);
    float s = clamp(a + 6.2831853 * k, 0.0, sMax);
    float seg = 0.42;
    float sb = min((floor(s / seg) + 0.5) * seg, sMax);
    vec3 cb = vec3(coil * cos(sb), pitch * sb / 6.2831853, coil * sin(sb));
    vec3 cs = vec3(coil * cos(s), pitch * s / 6.2831853, coil * sin(s));
    vec3 hq = q - vec3(coil * cos(sMax), pitch * sMax / 6.2831853 + r * 0.3, coil * sin(sMax));
    float d = min(length(q - cb) - r * 0.3, length(q - cs) - r * 0.1);
    return min(d, length(vec3(hq.x, hq.y * 1.4, hq.z)) / 1.4 - r * 0.62);
}

// 9 Zanka no Tachi: a great thin shell collapses in on the blade (0.5 s), leaving one white-hot point
float sdImplode(vec3 q, float r, float age) {
    float c = sat(age / 0.5);
    float d = abs(length(q) - 7.0 * r * (1.0 - c * c)) - r * 0.04;
    return min(d, length(q) - r * 0.16 * smoothstep(0.3, 0.5, age));
}

// 10 Kamishini no Yari: a very long thin line along the facing (out in 0.1 s), rings shed along it, widening
float sdSpear(vec3 q, float r, float height, float age) {
    float lineLen = height * easeOut3(age / 0.1);
    float d = length(vec3(q.x, q.y, q.z - clamp(q.z, 0.0, lineLen))) - r * 0.24;
    float sp = height / 8.0;
    float n = floor(lineLen / sp);
    if (n >= 1.0) {
        float zi = clamp(floor(q.z / sp + 0.5), 1.0, n);
        float g = easeOut3((age - zi * 0.02) / 0.8);
        float rr = r * (0.3 + 2.1 * g);
        d = min(d, length(vec2(length(q.xy) - rr, q.z - zi * sp)) - r * 0.06 * (1.0 - 0.6 * g));
    }
    return d;
}

// 12 Jakuho Raikoben: a heavy gold missile slams into being (0.18 s), plated in bands, four tail fins, and rises
float sdMissile(vec3 q, float r, float height, float age) {
    float rad = 0.85 * r * easeOutBack(age / 0.18);
    float y = q.y - height * 0.9 * pow(sat((age - 0.35) / 1.1), 2.0) - 0.2;
    float prof = rad * min(1.0, (height - y) / (height * 0.3)) * (0.82 + 0.18 * sat(y / (height * 0.08)));
    prof += rad * 0.08 * step(0.8, fract(y / (height / 7.0)));
    float rho = length(q.xz);
    float body = max((rho - prof) * 0.9, max(-y, y - height));
    float aa = mod(atan(q.z, q.x) + 0.7853982, 1.5707963) - 0.7853982;
    vec2 lp = vec2(rho * cos(aa), rho * sin(aa));
    float finH = height * 0.24;
    float fin = max(max(abs(lp.y) - rad * 0.07, lp.x - rad * (1.9 - 0.9 * sat(y / finH))), max(-y, y - finH));
    return min(body, fin);
}

// 13 Hakka no Togame: a cut-crystal frost dome creeps out over the ground (1.1 s, no overshoot), holds, and cracks
float sdFrost(vec3 q, float r, float age) {
    float t = sat(age / 1.1);
    float rad = 1.2 * r * (0.12 + 0.88 * (1.0 - (1.0 - t) * (1.0 - t)));
    vec3 a = abs(q);
    float poly = max(max(max(a.x, a.z), a.y * 1.15),
                     max((a.x + a.y + a.z) * 0.57735, max(max(a.x + a.z, a.x + a.y), a.y + a.z) * 0.70711));
    return max(poly - rad, -q.y);
}

// ---- the Cero shapes

// 14 a Cero in flight: one wide beam from the muzzle (z 0) to the shot (z = len), widening a little toward a big rounded
// comet head; grand: three jagged ribbons, thorny at the edges, twist round the first stretch of it
float sdBeam(vec3 q, float r, float len, float tm, bool grand) {
    float z = clamp(q.z, 0.0, len);
    float d = length(vec3(q.xy, q.z - z)) - r * (0.62 + 0.38 * z / max(len, 0.01));
    d = min(d, length(q - vec3(0.0, 0.0, len - 0.5 * r)) - 1.5 * r);
    if (grand) {
        float rl = min(len, 7.0 * r);
        float zr = clamp(q.z, 0.0, rl);
        float rho = length(q.xy);
        float sec = 2.0943951;
        float pa = mod(atan(q.y, q.x) - zr * 2.0943951 / r - tm * 5.0, sec) - sec * 0.5;
        float thorn = abs(fract(q.z * 2.2 / r) - 0.5) * 2.0;
        float hw = r * (0.3 + 0.4 * thorn) * (1.0 - zr / max(rl, 0.01));
        float band = r * (0.62 + 0.38 * zr / max(len, 0.01)) * 1.3 + 0.15 * r;
        float dr = max(max(abs(rho - band) - r * 0.05, (abs(pa) * rho - hw) * 0.5), max(-q.z, q.z - rl));
        d = min(d, dr);
    }
    return d;
}

// ---- the Shikai shapes (17-25) and the Shikai attack shapes (26-32)

// a cone-ended capsule from a (radius ra) to b (radius rb)
float sdCapsule(vec3 p, vec3 a, vec3 b, float ra, float rb) {
    vec3 pa = p - a, ba = b - a;
    float h = sat(dot(pa, ba) / max(dot(ba, ba), 1.0e-6));
    return length(pa - ba * h) - mix(ra, rb, h);
}

// petals strewn along n (at most 4) helical streams wound round an axis; p = (u, v, w), w along the axis from its start.
// A stream turns once every `pitch` along the axis at radius rad0 + radK * w and is turned by `spin`; a petal every `seg`
// radians along it, `pr` across, flat across the axis, out to wMax. gTone: the nearest petal's own shade.
float sdPetalStreams(vec3 p, float n, float pitch, float rad0, float radK, float spin, float wMax, float seg, float pr) {
    float d = 1.0e9;
    float ang = atan(p.y, p.x);
    float sMax = 6.2831853 * wMax / pitch;
    for (int j = 0; j < 4; j++) {
        if (float(j) >= n) {
            break;
        }
        float off = spin + float(j) * 6.2831853 / n;
        float aj = mod(ang - off, 6.2831853);
        float k = floor(p.z / pitch - aj / 6.2831853 + 0.5);
        float s = aj + 6.2831853 * k;
        float sc = (floor(s / seg) + 0.5) * seg;
        for (int m = 0; m < 2; m++) {
            float si = sc + (m == 0 ? 0.0 : (s > sc ? seg : -seg));
            if (si < 0.0 || si > sMax) {
                continue;
            }
            float w = pitch * si / 6.2831853;
            float jit = hash(vec3(si * 3.1, float(j), 5.0));
            float rho = rad0 + radK * w + (jit - 0.5) * 2.5 * pr;
            float a2 = si + off;
            vec3 e = p - vec3(rho * cos(a2), rho * sin(a2), w + (jit - 0.5) * 2.0 * pr);
            float dp = (length(e / vec3(pr, pr, pr * 0.4)) - 1.0) * pr * 0.4;
            if (dp < d) {
                d = dp;
                gTone = jit;
            }
        }
    }
    // never step further than the streams' hull allows (a point the stream search missed)
    float hull = max(length(p.xy) - (rad0 + radK * max(wMax, 0.0) + 2.5 * pr), max(-p.z, p.z - wMax) - 2.0 * pr);
    // the glow sees only the petals themselves (none found nearby: none, so no glow, never the hull's edge)
    gGlowD = d;
    return min(d, max(hull, 1.5 * pr));
}

// one of Zabimaru's segments: a plate along t (half-length hl) standing up n (half-height hw), thin across (ht), with a
// fang off its upper edge leaning toward the tip
float sdFang(vec3 p, vec3 t, vec3 n, float hl, float hw, float ht) {
    float x = dot(p, t), y = dot(p, n), z = dot(p, normalize(cross(t, n)));
    float plate = max(max(abs(x) - hl, abs(y) - hw), abs(z) - ht);
    float u = sat((y - hw) / (hw * 1.4));
    float fang = max(max((abs(x - hl * 0.3 - u * hl * 0.5) - hl * 0.5 * (1.0 - u)) * 0.7, hw - y), max(y - hw * 2.4, abs(z) - ht));
    return min(plate, fang);
}

// 17 Zangetsu: a blue-white column of Reiatsu bursts up round the wielder (0.2 s) in licking tongues and thins after
// 0.6 s; the cleaver stands at the wielder's side, broad face to the front, a slanted point and no guard (part 1)
float sdZangetsu(vec3 q, float r, float height, float age) {
    float rise = height * easeOut3(age / 0.2);
    float ang = atan(q.z, q.x);
    float thin = 1.0 - 0.45 * smoothstep(0.6, 1.0, age);
    float tongue = 0.16 * sin(ang * 5.0 + q.y * 1.3 - age * 14.0) + 0.08 * sin(ang * 9.0 - q.y * 2.2 - age * 21.0);
    float rc = r * (0.5 + 0.22 * sat(q.y / max(height, 0.1)) + tongue) * thin;
    float top = q.y - rise * (0.85 + 0.15 * sin(ang * 6.0 + age * 11.0));
    float col = max((length(q.xz) - rc) * 0.7, max(top, -q.y));
    float bh = height * 0.42 * easeOutBack((age - 0.06) / 0.18);
    gPart = 0.0;
    if (bh < 0.02) {
        return col;
    }
    float y0 = height * 0.12;
    float bw = 0.22 * r;
    vec3 b = q - vec3(0.95 * r, y0, 0.15 * r);
    float slab = box2(vec2(b.x, b.y - bh * 0.5), vec2(bw, bh * 0.5));
    // the point: the outer edge cut away on a slant over the top of the blade
    slab = max(slab, (b.y - (bh - (b.x + bw) * 0.9)) * 0.74);
    float blade = max(slab, abs(b.z) - 0.05 * r);
    blade = min(blade, sdCapsule(b, vec3(0.0, -0.4 * r, 0.0), vec3(0.0), 0.05 * r, 0.05 * r));
    gPart = blade < col ? 1.0 : 0.0;
    return min(col, blade);
}

// 18 Senbonzakura: the upright blade comes apart from the tip (0.2 s) into three petal streams spiralling up round the
// wielder, widening, then scattering outward after 0.75 s (part 1 the blade)
float sdSakura(vec3 q, float r, float height, float age) {
    float spread = r * (0.35 + 0.65 * easeOut3(age / 0.5)) * (1.0 + 1.6 * smoothstep(0.75, 1.3, age));
    float wMax = height * easeOut3((age - 0.04) / 0.4);
    float d = sdPetalStreams(vec3(q.x, q.z, q.y), 3.0, height * 0.5, spread * 0.6, spread * 0.4 / max(height, 0.1), age * 3.2,
                             wMax, 0.38, 0.12 * r);
    gPart = 0.0;
    float bt = height * 0.55 * (1.0 - sat(age / 0.2));
    if (bt > 0.02) {
        vec3 b = q - vec3(0.0, height * 0.2, 0.35 * r);
        float blade = max(box2(vec2(b.x, b.y - bt * 0.5), vec2(0.05 * r, bt * 0.5)), abs(b.z) - 0.012 * r);
        gGlowD = min(gGlowD, blade);
        if (blade < d) {
            gPart = 1.0;
            d = blade;
        }
    }
    return d;
}

// 19 Hyorinmaru: a dragon of water coils up round the wielder (1.25 turns in 0.45 s), spines along its back, its head
// rearing up and out at the top; it freezes from the tail to the head from 0.4 s (part 1 = frozen)
float sdDragonCoil(vec3 q, float r, float height, float age) {
    float coil = 1.3 * r;
    float pitch = height / 1.25;
    float sMax = max(6.2831853 * 1.25 * easeOut3(age / 0.45), 0.05);
    float frozen = sat((age - 0.4) / 0.35);
    float a = atan(q.z, q.x);
    if (a < 0.0) {
        a += 6.2831853;
    }
    float k = floor(q.y / pitch - a / 6.2831853 + 0.5);
    float s = clamp(a + 6.2831853 * k, 0.0, sMax);
    vec3 cs = vec3(coil * cos(s), pitch * s / 6.2831853, coil * sin(s));
    float f = s / sMax;
    float tube = r * (0.1 + 0.2 * f);
    vec3 dv = q - cs;
    float saw = abs(fract(s * 2.0) - 0.5) * 2.0;
    float d = (length(dv) - tube * (1.0 + 0.7 * sat(dv.y / tube) * (1.0 - saw))) * 0.8;
    gPart = f < frozen ? 1.0 : 0.0;
    vec3 hc = vec3(coil * cos(sMax), pitch * sMax / 6.2831853, coil * sin(sMax));
    vec3 tg = normalize(vec3(-coil * sin(sMax), pitch / 6.2831853, coil * cos(sMax)));
    vec3 hd = normalize(tg * 0.6 + vec3(0.0, 0.75, 0.0) + vec3(cos(sMax), 0.0, sin(sMax)) * 0.45);
    vec3 sd = normalize(cross(hd, vec3(0.0, 1.0, 0.0)) + vec3(1.0e-4));
    vec3 u2 = normalize(cross(sd, hd));
    vec3 hb = hc - hd * 0.1 * r + u2 * 0.18 * r;
    float head = sdCapsule(q, hc, hc + hd * 0.95 * r, 0.32 * r, 0.1 * r);
    head = min(head, sdCapsule(q, hb + sd * 0.12 * r, hb + sd * 0.32 * r - hd * 0.7 * r + u2 * 0.35 * r, 0.06 * r, 0.012 * r));
    head = min(head, sdCapsule(q, hb - sd * 0.12 * r, hb - sd * 0.32 * r - hd * 0.7 * r + u2 * 0.35 * r, 0.06 * r, 0.012 * r));
    if (head < d) {
        d = head;
        gPart = frozen >= 1.0 ? 1.0 : 0.0;
    }
    return d;
}

// 20 Sode no Shirayuki: the circle itself is drawn on the ground in main(); at 0.5 s a thin pale wall of cold light rises
// off it to `height` and thins away
float sdMoonColumn(vec3 q, float r, float height, float age) {
    float hh = height * easeOut3((age - 0.5) / 0.2);
    float w = 0.06 * r * (1.0 - 0.6 * sat((age - 0.8) / 0.6));
    float d = max(abs(length(q.xz) - r * 0.96) - w, max(-q.y, q.y - hh));
    return max(d, 0.06 - hh);
}

// 21 Zabimaru: the blade's segments, strung on their cord, lash out (0.12 s) and the tip sweeps about 290 degrees round
// the wielder at chest height (0.5 s), the chain spiralling in to the hand
float sdZabimaruSweep(vec3 q, float r, float height, float age) {
    float R = 2.3 * r * easeOutBack(age / 0.12);
    float lam = 2.4;
    float head = 0.5 + 5.0 * easeOut3((age - 0.06) / 0.5);
    float y0 = height * 0.55;
    float phi = atan(q.z, q.x);
    float dphi = mod(head - phi, 6.2831853);
    float tt = dphi > lam + (6.2831853 - lam) * 0.5 ? 1.0 : 1.0 - min(dphi, lam) / lam;
    float nSeg = 8.0;
    float idx = min(floor(tt * nSeg), nSeg - 1.0);
    float d = 1.0e9;
    for (int m = 0; m < 2; m++) {
        float ii = clamp(idx + (m == 0 ? 0.0 : (fract(tt * nSeg) > 0.5 ? 1.0 : -1.0)), 0.0, nSeg - 1.0);
        float tc = (ii + 0.5) / nSeg;
        float th = head - lam * (1.0 - tc);
        float rho = R * mix(0.3, 1.0, tc);
        vec3 c = vec3(rho * cos(th), y0 - 0.15 * r * (1.0 - tc), rho * sin(th));
        vec3 tg = normalize(vec3(0.7 * R * cos(th) - rho * lam * sin(th), 0.0, 0.7 * R * sin(th) + rho * lam * cos(th)) + vec3(1.0e-5));
        float spd = length(vec2(0.7 * R, rho * lam));
        d = min(d, sdFang(q - c, tg, vec3(0.0, 1.0, 0.0), 0.42 * spd / nSeg, 0.13 * r, 0.04 * r));
    }
    float th2 = head - lam * (1.0 - tt);
    float rho2 = R * mix(0.3, 1.0, tt);
    d = min(d, length(q - vec3(rho2 * cos(th2), y0 - 0.15 * r * (1.0 - tt), rho2 * sin(th2))) - 0.035 * r);
    return d;
}

// 22 Ryujin Jakka: the blade stands upright (part 1, only for a pillar 5 or more blocks tall: the release), then bursts
// into a pillar of licking flame (0.05 s on), narrowing and tongued at the top
float sdFlamePillar(vec3 q, float r, float height, float age) {
    float burst = easeOutBack((age - 0.05) / 0.16);
    float hgt = height * easeOut3((age - 0.03) / 0.25);
    float ang = atan(q.z, q.x);
    float flick = 0.5 * sin(ang * 5.0 + q.y * 1.7 - age * 13.0) + 0.3 * sin(ang * 3.0 - q.y * 2.9 - age * 19.0);
    float yy = sat(q.y / max(hgt, 0.1));
    float rr = r * burst * (0.8 + 0.22 * flick) * (1.0 - 0.6 * yy * yy);
    float top = q.y - hgt * (0.8 + 0.2 * sin(ang * 4.0 + age * 9.0));
    float d = max((length(q.xz) - rr) * 0.6, max(top * 0.6, -q.y));
    gPart = 0.0;
    if (height >= 5.0 && age < 0.2) {
        vec3 b = q - vec3(0.0, 0.25 * height, 0.0);
        float blade = max(box2(vec2(b.x, b.y - 0.22 * height), vec2(0.05 * r, 0.22 * height)), abs(b.z) - 0.012 * r);
        if (blade < d) {
            gPart = 1.0;
            d = blade;
        }
    }
    return d;
}

// 23 Shinso: a flat blade shoots out along the aim to `len` (0.07 s), holds, and is back by 0.36 s; a ring is thrown off
// the hilt and a smaller one rides the point on the way out
float sdExtend(vec3 q, float r, float len, float age) {
    float ext = easeOut3(age / 0.07) * (1.0 - smoothstep(0.18, 0.36, age));
    float bladeL = max(len * ext, 0.02);
    float tipL = min(0.7 * r, bladeL);
    float w = 0.1 * r * sat((bladeL - q.z) / max(tipL, 1.0e-3));
    float d = max(max(abs(q.x) - w, abs(q.y) - 0.025 * r), max(-q.z, q.z - bladeL)) * 0.8;
    float g = easeOut3(age / 0.3);
    d = min(d, length(vec2(length(q.xy) - r * (0.25 + g), q.z - 0.2 * r)) - 0.05 * r * (1.0 - g));
    float tipRing = 0.04 * r * (1.0 - sat((age - 0.08) / 0.12));
    d = min(d, length(vec2(length(q.xy) - 0.3 * r * sat(age / 0.07), q.z - bladeL)) - tipRing);
    return d;
}

// 24 Benihime: a net of crimson threads in diamond cells, thrown out round her (0.28 s); a hemisphere drawn up from the
// ground when hemi is 1 (the release), a whole sphere when 0 (a Nake hit)
float sdNet(vec3 q, float r, float hemi, float age) {
    float rad = r * easeOutBack(age / 0.28);
    float len = length(q);
    float shell = abs(len - rad) - 0.04 * r;
    float u = atan(q.z, q.x) * 1.9098593;                                   // 12 cells round
    float v = asin(clamp(q.y / max(len, 1.0e-3), -1.0, 1.0)) * 2.5464791;  // 4 from the equator to the top
    float line = min(0.5 - abs(fract(u + v) - 0.5), 0.5 - abs(fract(u - v) - 0.5)) * 0.4 * rad - 0.045 * r;
    float d = max(shell, line);
    if (hemi > 0.5) {
        d = max(d, max(-q.y, q.y - rad * 1.1 * easeOut3(age / 0.4)));
    }
    return d * 0.8;
}

// 25 Suzumebachi: a slim stinger along the aim (0.08 s), banded black and gold in the shading; at its point the crest,
// a flat four-petalled flower facing the aim, flashes open and closes again (part 1)
float sdSting(vec3 q, float r, float height, float age) {
    float stingL = height * easeOutBack(age / 0.08);
    float d = sdCapsule(q, vec3(0.0), vec3(0.0, 0.0, stingL), 0.11 * r, 0.004 * r) * 0.9;
    float open = easeOutBack((age - 0.04) / 0.14) * (1.0 - smoothstep(0.35, 0.6, age));
    vec3 c = q - vec3(0.0, 0.0, stingL);
    float ang = atan(c.y, c.x);
    float rs = r * 0.75 * open * (0.25 + 0.75 * pow(abs(cos(2.0 * ang)), 3.0));
    float crest = max((length(c.xy) - rs) * 0.6, abs(c.z) - 0.02 * r);
    crest = min(crest, length(vec2(length(c.xy) - 0.55 * r * open, c.z)) - 0.025 * r * step(0.01, open));
    gPart = crest < d ? 1.0 : 0.0;
    return min(d, crest);
}

// 26 Getsuga Tensho: a crescent across the line of flight, slanted as the swing that threw it, its tips swept back. Riding a
// shot it grows in 0.1 s and holds; played where it hits it widens by 70 % and thins out
float sdGetsuga(vec3 q, float r, float age, bool rides) {
    float g = rides ? easeOutBack(age / 0.1) : 1.0 + 0.7 * easeOut3(age / 0.3);
    float rad = max(r * g, 0.02);
    vec2 p = vec2(q.x * 0.819 - q.y * 0.574, q.x * 0.574 + q.y * 0.819);
    float a = atan(p.x, p.y);
    float span = 1.35;
    float k = sat(1.0 - abs(a) / span);
    float zz = q.z + 0.5 * rad * (a / span) * (a / span);
    float thick = 0.24 * rad * sqrt(k) * (rides ? 1.0 : 1.0 - 0.75 * sat(age / 0.4));
    float d = (length(vec2(length(p) - rad, zz * 2.5)) - thick) / 2.5;
    return max(d, (abs(a) - span) * rad * 0.5);
}

// 27 Senbonzakura's scatter: four petal streams wound round the aim, flowing out to `reach` (0.22 s)
float sdPetalCone(vec3 q, float r, float reach, float age) {
    return sdPetalStreams(q, 4.0, 2.4, 0.18 * r, 0.3, -age * 10.0, reach * easeOut3(age / 0.22), 0.45, 0.1 * r);
}

// 28 the ice dragon in flight: its head at the shot (snout along the travel, jaw open, two swept horns) and a body that
// trails `len` behind in a slithering S, spined, thinning to the tail
float sdDragonFlight(vec3 q, float r, float len, float age) {
    float z = clamp(q.z, -len, 0.0);
    float f = -z / max(len, 0.01);
    float ph = z * 1.4 / max(r, 0.1) + age * 10.0;
    vec3 c = vec3(0.5 * r * sin(ph) * f, 0.3 * r * sin(ph * 0.7 + 1.3) * f, z);
    float tube = r * mix(0.3, 0.05, f);
    vec3 dv = q - c;
    float saw = abs(fract(z * 1.8 / max(r, 0.1)) - 0.5) * 2.0;
    float d = (length(dv) - tube * (1.0 + 0.6 * sat(dv.y / tube) * (1.0 - saw))) * 0.7;
    d = min(d, sdCapsule(q, vec3(0.0, 0.04 * r, -0.2 * r), vec3(0.0, -0.04 * r, 0.8 * r), 0.34 * r, 0.1 * r));
    d = min(d, sdCapsule(q, vec3(0.0, -0.12 * r, -0.1 * r), vec3(0.0, -0.4 * r, 0.62 * r), 0.14 * r, 0.05 * r));
    vec3 qa = vec3(abs(q.x), q.y, q.z);
    return min(d, sdCapsule(qa, vec3(0.16 * r, 0.22 * r, -0.05 * r), vec3(0.4 * r, 0.62 * r, -0.8 * r), 0.07 * r, 0.012 * r));
}

// 29 an ice bloom: a faceted core and seven crystal spikes thrown out of the hit (0.12 s); it cracks from 0.35 s
const vec3 SPIKES[7] = vec3[7](vec3(0.0, 1.0, 0.0), vec3(0.8, 0.55, 0.2), vec3(-0.75, 0.6, -0.1), vec3(0.2, 0.5, 0.85),
                               vec3(-0.3, 0.45, -0.85), vec3(0.65, 0.2, -0.7), vec3(-0.6, 0.25, 0.7));

float sdIceBloom(vec3 q, float r, float age) {
    float g = easeOutBack(age / 0.12);
    float d = (abs(q.x) + abs(q.y) + abs(q.z) - 0.55 * r * g) * 0.57735;
    for (int k = 0; k < 7; k++) {
        float l = r * g * (1.2 + 0.7 * hash(vec3(float(k), 3.0, 7.0)));
        d = min(d, sdCapsule(q, vec3(0.0), normalize(SPIKES[k]) * l, 0.2 * r, 0.0) * 0.8);
    }
    return d;
}

// 30 Zabimaru's whip: the segments run out along the aim to `len` (0.12 s) in a travelling S, hold, and are drawn back
// from 0.3 s; fangs up, strung on their cord
float sdWhip(vec3 q, float r, float len, float age) {
    float ext = easeOut3(age / 0.12) * (1.0 - smoothstep(0.3, 0.5, age));
    float whipL = max(len * ext, 0.05);
    float nSeg = max(4.0, floor(whipL / (0.8 * r)));
    float seg = whipL / nSeg;
    float z = clamp(q.z, 0.0, whipL);
    float idx = min(floor(z / seg), nSeg - 1.0);
    float d = 1.0e9;
    for (int m = 0; m < 2; m++) {
        float ii = clamp(idx + (m == 0 ? 0.0 : (fract(z / seg) > 0.5 ? 1.0 : -1.0)), 0.0, nSeg - 1.0);
        float zc = (ii + 0.5) * seg;
        float amp = 0.4 * r * sin(3.1415927 * zc / whipL);
        float ph = zc * 1.3 / r - age * 18.0;
        vec3 tg = normalize(vec3(amp * 1.3 / r * cos(ph), 0.0, 1.0));
        d = min(d, sdFang(q - vec3(amp * sin(ph), 0.0, zc), tg, vec3(0.0, 1.0, 0.0), seg * 0.42, 0.13 * r, 0.04 * r));
    }
    float az = 0.4 * r * sin(3.1415927 * z / whipL);
    return min(d, length(q - vec3(az * sin(z * 1.3 / r - age * 18.0), 0.0, z)) - 0.03 * r);
}

// 31 Ryujin Jakka's flame wave: a wall of fire curved across the line of flight, tallest in the middle, its top in
// licking tongues; it stands up in 0.12 s
float sdFlameWave(vec3 q, float r, float height, float age) {
    float g = easeOutBack(age / 0.12);
    float rad = max(r * 1.1 * g, 0.02);
    vec2 p = vec2(q.x, q.z + rad);
    float a = atan(p.x, p.y);
    float span = 1.25;
    float k = sat(1.0 - abs(a) / span);
    float hTop = height * g * (0.35 + 0.65 * k) * (0.78 + 0.22 * sin(a * 9.0 + age * 17.0 + q.y * 1.5));
    float thick = 0.16 * r * (0.4 + 0.6 * k) * (1.0 - 0.5 * sat(q.y / max(hTop, 0.01)));
    float d = max(max(abs(length(p) - rad) - thick, (abs(a) - span) * rad * 0.5), max(-q.y - height * 0.35, q.y - hTop));
    return d * 0.75;
}

// 32 Nake: a crimson bolt, a long diamond pointed both ways, shedding a ring behind it every 0.12 s that widens as it
// falls back (the cry)
float sdNake(vec3 q, float r, float age) {
    float g = max(easeOutBack(age / 0.08), 0.02);
    vec3 a = abs(q - vec3(0.0, 0.0, -0.4 * r));
    float w = 0.32 * r * g, l = 0.95 * r * g;
    float d = (a.x / w + a.y / (w * 0.55) + a.z / l - 1.0) * w * 0.55 * 0.577;
    float ph = fract(age / 0.12);
    float ring = length(vec2(length(q.xy) - r * (0.3 + 0.7 * ph), q.z + 0.4 * r + ph * 2.2 * r)) - 0.05 * r * (1.0 - ph);
    return min(d, ring);
}

// the effect's growth (0..1, overshooting) and fade
float sizeOf(float age, float len, float grow) {
    return easeOutBack(age / grow) * (1.0 - smoothstep(len * 0.72, len, age));
}

// shape distance in the effect's local frame (q relative to the source; x side, y up, z forward)
float shapeDist(int kind, vec3 q, float r, float height, float age) {
    if (kind == 1) {
        // pillar: a column with a slow twist in its silhouette
        float swirl = 0.07 * r * sin(q.y * 1.1 - age * 9.0 + atan(q.z, q.x) * 3.0);
        float side = length(q.xz) - (r + swirl);
        float cap = abs(q.y - height * 0.5) - height * 0.5;
        return max(side, cap);
    }
    if (kind == 2) {
        float wob = 0.04 * r * sin(q.x * 2.1 + age * 7.0) * sin(q.y * 1.7 - age * 5.0);
        return length(q) - (r + wob);
    }
    if (kind == 3) {
        // crescent: a flattened torus segment in front, thickest in the middle, sharp at the tips
        float a = atan(q.x, q.z);
        float span = 1.25;
        float thick = 0.16 * r * max(0.0, cos(a / span * 1.5707963));
        float d = length(vec2(length(q.xz) - r, q.y * 1.6)) - thick;
        return max(d, (abs(a) - span) * r * 0.5);
    }
    if (kind == 5) {
        return sdDisc(q, r, age);
    }
    if (kind == 6) {
        return sdBlades(q, r, height, age);
    }
    if (kind == 7) {
        return sdWings(q, r, height, age);
    }
    if (kind == 8) {
        return sdSerpent(q, r, height, age);
    }
    if (kind == 9) {
        return sdImplode(q, r, age);
    }
    if (kind == 10) {
        return sdSpear(q, r, height, age);
    }
    if (kind == 12) {
        return sdMissile(q, r, height, age);
    }
    if (kind == 13) {
        return sdFrost(q, r, age);
    }
    if (kind == 14 || kind == 16) {
        // 16: the grand beam (shape 14 with flag 4096), picked in main()
        return sdBeam(q, r, height, Params.z, kind == 16);
    }
    if (kind >= 17) {
        // the Shikai pass
        if (kind == 17) {
            return sdZangetsu(q, r, height, age);
        }
        if (kind == 18) {
            return sdSakura(q, r, height, age);
        }
        if (kind == 19) {
            return sdDragonCoil(q, r, height, age);
        }
        if (kind == 20) {
            return sdMoonColumn(q, r, height, age);
        }
        if (kind == 21) {
            return sdZabimaruSweep(q, r, height, age);
        }
        if (kind == 22) {
            return sdFlamePillar(q, r, height, age);
        }
        if (kind == 23) {
            return sdExtend(q, r, height, age);
        }
        if (kind == 24) {
            return sdNet(q, r, height, age);
        }
        if (kind == 25) {
            return sdSting(q, r, height, age);
        }
        if (kind == 26) {
            return sdGetsuga(q, r, age, gRides);
        }
        if (kind == 27) {
            return sdPetalCone(q, r, height, age);
        }
        if (kind == 28) {
            return sdDragonFlight(q, r, height, age);
        }
        if (kind == 29) {
            return sdIceBloom(q, r, age);
        }
        if (kind == 30) {
            return sdWhip(q, r, height, age);
        }
        if (kind == 31) {
            return sdFlameWave(q, r, height, age);
        }
        return sdNake(q, r, age);
    }
    // portal: a thin disc facing forward
    return max(length(q.xy) - r, abs(q.z) - 0.04 * r);
}

void main() {
    int count = int(Params.x + 0.5);
    bool reduced = Params.w > 0.5;
    float depth = texture(DepthSampler, texCoord).r;
    vec3 world = unproject(texCoord, depth);
    vec3 farPoint = unproject(texCoord, Params.y > 0.5 ? 0.5 : 0.0);
    vec3 rd = normalize(farPoint);
    float sceneDist = length(world);
    bool sky = depth <= 0.0000001 || sceneDist > 900.0;
    if (sky) {
        sceneDist = 1000.0;
    }

    // The middle of the view is protected (VFX pass 4): 0 inside the central 60 % of the screen, 1 at the border.
    // Dimming, white-out and a shape the camera stands inside are multiplied by it, so they frame the view instead of
    // covering it. The one exception is a white-out's first tenth of a second, capped at 0.22.
    vec2 fromCentre = abs(texCoord * 2.0 - 1.0);
    float edgeMask = smoothstep(0.6, 0.97, max(fromCentre.x, fromCentre.y));

    // colour split at the screen edges on impact (strongest effect wins)
    float split = 0.0;
    for (int i = 0; i < 4; i++) {
        if (i >= count) {
            break;
        }
        int flags = int(Shape[i].w + 0.5);
        if ((flags & 4) != 0 && !reduced) {
            float age = PosAge[i].w;
            split = max(split, (1.0 - smoothstep(0.0, 0.55, age)) * smoothstep(0.0, 0.04, age));
        }
    }
    // pass 6, flag 16: a chromatic pressure ripple, one ring running out from the middle of the screen (releases).
    // The ring bends the picture a hair along the radius and splits red outward, blue inward, in a hard-edged band.
    vec2 rip = vec2(0.0);
    for (int i = 0; i < 4; i++) {
        if (i >= count) {
            break;
        }
        int flags = int(Shape[i].w + 0.5);
        if ((flags & 16) != 0 && !reduced) {
            float phase = PosAge[i].w / max(0.1, Rim[i].w);
            if (phase < 1.0) {
                vec2 c = texCoord - 0.5;
                float d = length(c) * 2.0;
                float ring = phase * 1.6;
                float band = 1.0 - smoothstep(0.035, 0.06, abs(d - ring));
                rip += normalize(c + vec2(1e-5)) * band * (1.0 - phase) * 0.014;
            }
        }
    }
    // pass 9, flag 128: a refraction shock ring running out from the source's place on the screen, sized by the
    // distance so it matches the rings on the terrain (speed 14 + 3 x radius blocks a second)
    vec2 px = vec2(dFdx(texCoord.x), dFdy(texCoord.y));
    float aspectRatio = abs(px.y) > 0.0 ? abs(px.y / max(abs(px.x), 1e-6)) : 1.0;
    vec3 shockCol = vec3(0.0);
    for (int i = 0; i < 4; i++) {
        if (i >= count) {
            break;
        }
        int flags = int(Shape[i].w + 0.5);
        if ((flags & 128) != 0 && !reduced && Screen[i].z > 0.5) {
            float age = PosAge[i].w;
            float life = min(Rim[i].w, 1.3);
            float phase = age / life;
            if (phase > 0.0 && phase < 1.0) {
                float worldR = age * (14.0 + Shape[i].x * 3.0);
                float ringR = worldR / (1.4 * max(Screen[i].w, 1.5));
                vec2 c = texCoord - Screen[i].xy;
                c.x *= aspectRatio;
                float d = length(c);
                float band = 1.0 - smoothstep(0.012, 0.03, abs(d - ringR));
                vec2 dirv = normalize(c + vec2(1e-5));
                dirv.x /= aspectRatio;
                rip += dirv * band * (1.0 - phase) * 0.02;
                shockCol += Rim[i].rgb * band * (1.0 - phase) * 0.35;
            }
        }
    }
    // flag 2048 (heat): after the strike the air round the source stands in hard little steps of heat haze (a source
    // behind the camera, close by, hazes the whole view); weaker in the protected middle
    for (int i = 0; i < 4; i++) {
        if (i >= count) {
            break;
        }
        int flags = int(Shape[i].w + 0.5);
        if ((flags & 2048) != 0 && !reduced) {
            float age = PosAge[i].w;
            float len = max(0.1, Rim[i].w);
            float henv = smoothstep(len * 0.2, len * 0.35, age) * (1.0 - smoothstep(len * 0.8, len, age));
            float reachW = Shape[i].x * 4.0 + 6.0;
            float fall;
            if (Screen[i].z > 0.5) {
                vec2 c = texCoord - Screen[i].xy;
                c.x *= aspectRatio;
                float rad = reachW / (1.4 * max(Screen[i].w, 1.5));
                fall = 1.0 - smoothstep(rad * 0.5, rad, length(c));
            } else {
                fall = 1.0 - smoothstep(reachW * 0.5, reachW, Screen[i].w);
            }
            if (henv * fall > 0.0) {
                float tm = Params.z;
                vec2 w = vec2(sin(texCoord.y * 95.0 - tm * 6.0 + sin(texCoord.x * 31.0 + tm) * 2.0),
                              sin(texCoord.x * 70.0 + texCoord.y * 40.0 - tm * 9.0));
                w = floor(w * 2.0 + 0.5) * 0.5;
                rip += w * vec2(0.0035, 0.006) * henv * fall * mix(0.45, 1.0, edgeMask);
            }
        }
    }
    vec3 scene;
    if (split > 0.0 || dot(rip, rip) > 0.0) {
        vec2 c = texCoord - 0.5;
        vec2 off = c * dot(c, c) * 0.09 * split + rip;
        scene = vec3(texture(InSampler, texCoord + off).r, texture(InSampler, texCoord + rip * 0.5).g, texture(InSampler, texCoord - off).b);
    } else {
        scene = texture(InSampler, texCoord).rgb;
    }

    // the caster's own first-person view (Extra.w + 4, VfxOwnView): a small clear disc round the crosshair, measured in
    // screen heights, where its own shapes are seen through
    vec2 fromCross = (texCoord - 0.5) * vec2(aspectRatio, 1.0);
    float crossClear = smoothstep(0.05, 0.22, length(fromCross));

    vec3 color = scene;
    vec3 add = shockCol;
    float white = 0.0;
    vec3 flashCol = vec3(0.0);
    float flash = 0.0;
    float desat = 0.0;
    vec3 desatTint = vec3(0.9, 0.95, 1.06);
    vec3 n = normalize(cross(dFdx(world), dFdy(world)));
    if (dot(n, world) > 0.0) {
        n = -n;
    }
    for (int i = 0; i < 4; i++) {
        if (i >= count) {
            break;
        }
        vec3 src = PosAge[i].xyz;
        float age = PosAge[i].w;
        int kind = int(Body[i].w + 0.5);
        vec3 body = Body[i].rgb;
        vec3 rim = Rim[i].rgb;
        float len = Rim[i].w;
        float radius = Shape[i].x;
        float height = Shape[i].y;
        float yaw = Shape[i].z;
        int flags = int(Shape[i].w + 0.5);
        float env = smoothstep(0.0, 0.12, age) * (1.0 - smoothstep(len * 0.75, len, age));
        float since = Extra[i].z;
        float ew = Extra[i].w;
        bool own = ew > 3.5;
        ew -= own ? 4.0 : 0.0;
        bool rides = ew > 1.5;
        bool fired = mod(ew, 2.0) > 0.5;
        // own view: its shapes at most this opaque over the crosshair
        float ownSee = own ? mix(0.3, 1.0, crossClear) : 1.0;
        gRides = rides;
        if (rides || kind == 14 || kind == 15) {
            // a riding shape lasts as long as its effect, then fades (a fired charge snaps shut in the same time)
            env = smoothstep(0.0, 0.06, age) * (since < 0.0 ? 1.0 : 1.0 - sat(since / 0.25));
            if (kind == 14 && (flags & 4096) != 0 && !own) {
                kind = 16;          // (the shooter's own view keeps the plain beam: its ribbons would wind round the eye)
            }
        }
        if (env <= 0.0) {
            continue;
        }
        // the shape's frame: forward (sin-free form of the yaw) F = (-sin, 0, cos) tilted up by the pitch (Extra.x; 0 for
        // every shape that does not aim), side S = (-cos, 0, -sin) level, up = S x F (the world's up at pitch 0)
        float cy = cos(yaw), sy = sin(yaw);
        float pitch = Extra[i].x;
        vec3 fwd = vec3(-sy * cos(pitch), sin(pitch), cy * cos(pitch));
        vec3 side = vec3(-cy, 0.0, -sy);
        vec3 upv = cross(side, fwd);

        // --- the scene darkens around the source (and slightly everywhere)
        float srcDist = length(world - src);
        if ((flags & 1) != 0 && !reduced) {
            float near = 1.0 - smoothstep(radius * 4.0, radius * 4.0 + 40.0, srcDist);
            // at most 0.45 (VfxTune.BIG_DIM_MAX), and only toward the border of the screen
            float dim = env * min(0.45, 0.2 + 0.35 * near) * edgeMask * (own ? 0.5 : 1.0);
            color *= 1.0 - dim;
        }
        // --- pass 9, flag 64: the colour drains out of the scene away from the strike (not near it)
        if ((flags & 64) != 0) {
            float lit = 1.0 - smoothstep(radius * 2.0, radius * 2.0 + 18.0, srcDist);
            float dv = env * 0.7 * (1.0 - lit) * (sky ? 0.8 : 1.0) * (own ? 0.6 : 1.0);
            if (dv > desat) {
                desat = dv;
                // flag 2048: a warm drain (Zanka's heat), else the cold one
                desatTint = (flags & 2048) != 0 ? vec3(1.12, 0.96, 0.78) : vec3(0.9, 0.95, 1.06);
            }
        }
        // --- pass 9, flag 512: the afterglow, the surfaces round the source lit in the rim colour, fading slowly
        if ((flags & 512) != 0 && !sky) {
            float glowEnv = smoothstep(0.0, 0.08, age) * (1.0 - smoothstep(len * 0.25, len, age));
            float reach = radius * 3.0 + 5.0;
            float fall = crisp(srcDist / reach);
            if (fall > 0.0) {
                float lambert = clamp(dot(n, normalize(src - world)), 0.0, 1.0);
                add += rim * glowEnv * fall * (0.3 + 0.7 * lambert) * (0.25 + 0.9 * scene) * 1.1;
            }
        }
        // --- pass 9, flag 1024: a short flash of the rim colour (lowered under reduced motion)
        if ((flags & 1024) != 0) {
            float f = smoothstep(0.0, 0.02, age) * (1.0 - smoothstep(0.04, 0.16, age));
            float near = 1.0 - smoothstep(radius * 3.0, radius * 3.0 + 48.0, length(src));
            float amount = f * near * (reduced ? 0.1 : 0.32) * (own ? 0.6 : 1.0);
            if (amount > flash) {
                flash = amount;
                flashCol = mix(rim, vec3(1.0), 0.35);
            }
        }

        // --- shock rings sweeping over the terrain, measured from the source along the ground
        if ((flags & 8) != 0 && !sky) {
            float ground = length(world.xz - src.xz);
            float fade = 1.0 - smoothstep(0.0, len, age);
            float speed = 14.0 + radius * 3.0;
            float lines = 0.0;
            for (int k = 0; k < 3; k++) {
                float wave = (age - float(k) * 0.18) * speed;
                if (wave > 0.0) {
                    float d = abs(ground - wave);
                    lines += exp(-d * 2.2) * (1.0 - float(k) * 0.3);
                }
            }
            float vertical = 1.0 - smoothstep(2.0, 10.0, abs(world.y - src.y));
            lines *= fade * vertical;
            color *= 1.0 + lines * 0.8;
            add += rim * lines * 0.9;
        }

        // --- shape 11 (Benihime Aratame, no body): crimson seams open in cells over the terrain round the source, spreading
        // out (0.45 s), then are stitched shut with pale thread; drawn on the surfaces from depth, measured from the source
        if (kind == 11 && !sky) {
            vec3 v = world - src;
            float reach = 2.4 * radius * easeOut3(age / 0.45);
            float zone = (1.0 - smoothstep(reach - 1.0, reach, length(v.xz))) * (1.0 - smoothstep(1.5, 3.5, abs(v.y)));
            if (zone > 0.0) {
                float cell = max(0.42 * radius, 0.5);
                vec2 g = v.xz / cell;
                vec2 gi = floor(g);
                vec2 gf = g - gi;
                float f1 = 9.0, f2 = 9.0;
                for (int iy = -1; iy <= 1; iy++) {
                    for (int ix = -1; ix <= 1; ix++) {
                        vec2 o = vec2(float(ix), float(iy));
                        vec2 pnt = o + 0.15 + 0.7 * hash2(gi + o) - gf;
                        float dd = dot(pnt, pnt);
                        if (dd < f1) {
                            f2 = f1;
                            f1 = dd;
                        } else if (dd < f2) {
                            f2 = dd;
                        }
                    }
                }
                float seamD = (sqrt(f2) - sqrt(f1)) * 0.5 * cell;
                float open = smoothstep(0.0, 0.3, age) * (1.0 - smoothstep(len * 0.45, len * 0.8, age));
                float w = 0.12 * cell * open;
                float slit = 1.0 - smoothstep(w * 0.85, w + 0.001, seamD);
                float lip = (1.0 - smoothstep(w, w + 0.08 * cell * open + 0.001, seamD)) * (1.0 - slit);
                float sew = smoothstep(len * 0.3, len * 0.55, age);
                float stitch = step(0.72, fract((v.x + v.z) * 3.2 / cell)) * (1.0 - step(0.1 * cell + w, seamD)) * sew;
                float amt = zone * env;
                color = mix(color, body * 0.22, slit * amt);
                add += body * 1.5 * lip * amt;
                color = mix(color, mix(rim, vec3(1.0), 0.5), stitch * amt);
            }
        }

        // --- shape 20 (Sode no Shirayuki): the moon circle drawn on the terrain round the source in one stroke from the front
        // (0.35 s), an inner ring after it, the disc inside paling, brightest when the wall of light rises at 0.5 s
        if (kind == 20 && !sky) {
            vec3 v = world - src;
            float zone = 1.0 - smoothstep(0.8, 2.0, abs(v.y));
            if (zone > 0.0) {
                float rho = length(v.xz);
                float ang = atan(dot(v, side), dot(v, fwd));
                float drawn = 6.2831853 * easeOut3(age / 0.35);
                float drawn2 = 6.2831853 * easeOut3((age - 0.12) / 0.35);
                float around = mod(ang + 6.2831853, 6.2831853);
                float line = (1.0 - smoothstep(0.05 * radius, 0.08 * radius, abs(rho - radius))) * step(around, drawn);
                line = max(line, 0.7 * (1.0 - smoothstep(0.02 * radius, 0.04 * radius, abs(rho - 0.86 * radius)))
                        * step(around, drawn2));
                float fill = (1.0 - smoothstep(radius * 0.9, radius, rho)) * (0.12 + 0.3 * smoothstep(0.45, 0.55, age))
                        * smoothstep(0.2, 0.4, age);
                float amt = zone * env;
                add += rim * line * 1.3 * amt;
                color = mix(color, mix(body, rim, 0.6), fill * amt);
            }
        }

        // --- the shape: ray march from the camera, stopped by the terrain (the frame is worked out above)
        // the Bankai shapes (5 and up) are full size from the start: they grow and move by themselves
        float r = kind >= 5 ? radius : radius * sizeOf(age, len, kind == 3 ? 0.18 : 0.3);
        if (kind == 4) {
            r = radius * smoothstep(0.0, 0.6, age / len * 3.0) * (1.0 - smoothstep(len * 0.8, len, age));
        }
        // --- shape 15, a Cero charge: drawn on the plane through the charge facing its aim (one intersection per pixel)
        if (kind == 15 && r > 0.01) {
            float denom = dot(rd, fwd);
            float tp = abs(denom) > 1.0e-4 ? dot(src, fwd) / denom : -1.0;
            if (tp > 0.0 && tp < sceneDist) {
                vec3 p = rd * tp - src;
                vec2 pl = vec2(dot(p, side), dot(p, upv));
                float rho = length(pl);
                float lvl = Extra[i].y;
                float snap = fired && since >= 0.0 ? sat(since / 0.12) : 0.0;
                float ball = r * (0.09 + 0.07 * lvl) * (1.0 - 0.6 * snap);
                // the arms reach out as the level rises, wind tighter and draw in toward the ball, and snap shut on firing
                float outer = mix(ball, r * (0.55 + 0.45 * sqrt(lvl)) * (1.0 - 0.25 * lvl), 1.0 - snap);
                if (rho < outer * 1.05 + ball * 3.0) {
                    float arms = (flags & 4096) != 0 ? 12.0 : 8.0;
                    float wind = 1.3 + 1.7 * lvl;
                    float phi = atan(pl.y, pl.x) + wind * log(max(rho, 1.0e-3) / ball) + Params.z * (2.5 + 5.0 * lvl);
                    float fa = phi * arms / 6.2831853;
                    float idx = floor(fa + 0.5);
                    float off = abs(fa - idx);
                    float tip = 1.0 - 0.3 * hash(vec3(mod(idx, arms), 7.0, 1.0));
                    float x = sat((rho - ball) / max(outer - ball, 1.0e-3)) / tip;
                    // a thin flame of an arm: widest by the ball, tapering, notched into ragged feathers toward the tip
                    float wdt = 0.42 * (1.0 - x) * (1.0 - 0.55 * step(0.55, x) * step(0.5, fract(rho * 7.0 / r + idx * 0.37)));
                    float arm = rho > ball && x < 1.0 ? 1.0 - step(wdt, off) : 0.0;
                    // only a vortex right at the camera (the shooter's own, in first person) is kept faint in the middle
                    float looming = 1.0 - smoothstep(r * 1.2, r * 3.0, length(src));
                    float amt = env * mix(1.0, mix(0.35, 1.0, edgeMask), looming) * ownSee;
                    vec3 armCol = mix(mix(rim, vec3(1.0), 0.6), rim, smoothstep(0.0, 0.45, x));
                    float coreHit = 1.0 - step(ball, rho);
                    float glowC = crisp(rho / (ball * 3.2)) * (1.0 - coreHit);
                    // a darker field behind the arms so they stand out, then the arms, the glow and the ball
                    color *= 1.0 - 0.3 * amt * (1.0 - smoothstep(outer * 0.6, outer, rho));
                    color = mix(color, armCol, arm * (1.0 - 0.6 * x) * amt);
                    add += rim * arm * (1.0 - x) * (0.3 + 0.5 * lvl) * amt;
                    add += rim * glowC * (0.5 + 0.9 * lvl) * amt;
                    color = mix(color, mix(body, rim, 0.12), coreHit * amt);
                }
            }
        }

        if (r > 0.01 && kind >= 1 && kind != 11 && kind != 15) {
            // how far inside the shape the camera stands (1 = well inside), and how closely it looms over the camera
            vec3 q0 = vec3(dot(-src, side), dot(-src, upv), dot(-src, fwd));
            gGlowD = -1.0e9;
            float d0 = shapeDist(kind, q0, r, height, age);
            float inside = 1.0 - smoothstep(-0.6, 0.4, gGlowD > -1.0e8 ? gGlowD : d0);
            float looming = 1.0 - smoothstep(r * 1.5, r * 4.0 + 2.0, length(src));
            // inside: the body shows only at the border. Close by: a film you can see through in the middle.
            float cover = mix(mix(1.0, mix(0.35, 1.0, edgeMask), looming), 0.8 * edgeMask, inside);
            if (kind == 9) {
                cover *= 0.55;      // Zanka's shell is a film of heat, not a wall
            }
            cover *= ownSee;
            float t = 0.0;
            float minD = 1.0e9;
            bool hit = false;
            vec3 q = vec3(0.0);
            float limit = min(sceneDist, length(src) + radius * 2.0 + height + 4.0);
            for (int s = 0; s < MAX_STEPS; s++) {
                vec3 p = rd * t - src;
                q = vec3(dot(p, side), dot(p, upv), dot(p, fwd));
                gGlowD = -1.0e9;
                float d = shapeDist(kind, q, r, height, age);
                minD = min(minD, gGlowD > -1.0e8 ? gGlowD : d);
                if (d < 0.02 * max(1.0, t * 0.02)) {
                    hit = true;
                    break;
                }
                t += max(d * 0.85, 0.03);
                if (t > limit) {
                    break;
                }
            }
            if (hit && t < sceneDist) {
                // flat body with a bright rim where the surface turns away from the view. The normal from four samples
                // on a tetrahedron, in a loop the compiler cannot unroll (its start is not a constant), so shapeDist is
                // inlined once for it, not six times
                float eps = 0.03 * max(1.0, r * 0.1);
                vec3 n = vec3(0.0);
                for (int k = min(count, 0); k < 4; k++) {
                    vec3 e = 0.5773 * (2.0 * vec3(float(((k + 3) >> 1) & 1), float((k >> 1) & 1), float(k & 1)) - 1.0);
                    n += e * shapeDist(kind, q + e * eps, r, height, age);
                }
                n = normalize(n + vec3(0.0, 1.0e-6, 0.0));
                // the part the ray stopped on (the normal's samples moved gPart)
                shapeDist(kind, q, r, height, age);
                float part = gPart;
                vec3 vq = vec3(dot(rd, side), dot(rd, upv), dot(rd, fwd));
                float edge = pow(1.0 - abs(dot(n, -vq)), 2.2);
                if (kind == 4) {
                    edge = smoothstep(r * 0.72, r, length(q.xy));
                }
                float flicker = 0.92 + 0.08 * hash(floor(q * 3.0) + floor(age * 20.0));
                vec3 surf = mix(body, rim * 1.6, edge) * flicker;
                if ((flags & 256) != 0 && (kind == 1 || kind == 3 || kind == 6 || kind == 10 || kind == 12
                        || (kind == 17 && part < 0.5) || kind == 22 || kind == 23 || kind == 26 || kind == 32)) {
                    // pass 9: a hard white-hot core down a pillar or crescent where it faces the camera, the colour at its edge
                    // (and down Kageyoshi's blades, Kamishini's line and Raikoben's plating; the Shikai pass: Zangetsu's
                    // column, Ryujin Jakka's flame, Shinso's blade, the Getsuga crescent and the Nake bolt)
                    surf = mix(vec3(1.0, 0.98, 0.95), surf, smoothstep(0.006, 0.02, edge));
                }
                // --- the Shikai pass: materials and parts
                if (kind == 17 && part > 0.5) {
                    // Zangetsu's cleaver: a dark steel slab against the column, its edge lit
                    surf = mix(vec3(0.07, 0.08, 0.11), rim * 1.5, smoothstep(0.25, 0.8, edge));
                } else if ((kind == 18 || kind == 22) && part > 0.5) {
                    // the sealed blade before it comes apart (Senbonzakura) or is taken by the flame (Ryujin Jakka)
                    surf = mix(vec3(0.72, 0.76, 0.84), vec3(1.0), smoothstep(0.3, 0.9, edge));
                } else if (kind == 18 || kind == 27) {
                    // each petal its own shade, from the body's pink to near white
                    surf = mix(body, vec3(1.0, 0.93, 0.96), gTone * 0.65) * flicker;
                    surf = mix(surf, rim * 1.3, edge * 0.6);
                } else if ((kind == 19 && part > 0.5) || kind == 28 || kind == 29) {
                    // ice: pale faces, the rim colour at the edges, flat facets
                    surf = mix(vec3(0.86, 0.95, 1.0), rim * 1.4, edge) * (0.88 + 0.12 * hash(floor(q * 2.5)));
                } else if (kind == 19) {
                    // water, not yet frozen: the body colour with a running sheen
                    surf *= 0.85 + 0.3 * step(0.62, fract(q.y * 2.5 - age * 3.0 + q.x * 0.7));
                } else if (kind == 22 || kind == 31) {
                    // flame: white-yellow at the root, the body colour in the middle, red-brown at the tongues' tips
                    float yy = kind == 22 ? sat(q.y / max(height, 0.1)) : sat((q.y + height * 0.35) / max(height * 1.35, 0.1));
                    vec3 fire = mix(vec3(1.0, 0.95, 0.75), body, smoothstep(0.08, 0.5, yy));
                    fire = mix(fire, body * vec3(0.75, 0.32, 0.22), smoothstep(0.6, 1.0, yy));
                    surf = mix(fire, rim * 1.5, edge * 0.7) * flicker;
                } else if (kind == 25) {
                    if (part > 0.5) {
                        // the crest: gold, outlined dark
                        surf = mix(rim * 1.25, body, smoothstep(0.35, 0.8, edge));
                    } else {
                        // the stinger: banded black and gold, lit at its edge
                        surf = mix(mix(body, rim, step(0.5, fract(q.z * 3.0 / max(radius, 0.1)))), vec3(1.0), 0.5 * smoothstep(0.5, 1.0, edge));
                    }
                } else if (kind == 20) {
                    // the wall of light off the moon circle: pale, near white
                    surf = mix(mix(body, vec3(1.0), 0.6), rim * 1.5, edge);
                }
                if (kind == 29) {
                    // the ice bloom cracks from 0.35 s
                    float crk = 1.0 - step(0.08, abs(sin(q.x * 6.0 + q.y * 4.3) + sin(q.z * 5.1 - q.y * 3.7)));
                    surf = mix(surf, rim * 0.45, crk * smoothstep(0.32, 0.4, age));
                }
                if (kind == 20) {
                    cover *= 0.6;       // a wall of light, seen through
                }
                if (kind == 9 && length(q) < r * 0.25) {
                    surf = vec3(1.0, 0.96, 0.86);       // the white-hot point at the blade
                }
                if (kind == 14 || kind == 16) {
                    // the Cero beam: white (the body colour) in the core, its colour toward the edge, a thin ink outline and
                    // ink speed lines along the edge running back from the head
                    surf = mix(body, rim * 1.15, smoothstep(0.12, 0.6, edge));
                    float lane = floor(atan(q.y, q.x) * 7.0);
                    float dash = step(0.55, fract(q.z * 0.15 + Params.z * 2.5 + hash(vec3(lane, 1.0, 2.0))));
                    float lines = step(0.78, hash(vec3(lane, 3.0, 5.0))) * dash * smoothstep(0.3, 0.45, edge);
                    surf = mix(surf, vec3(0.03, 0.03, 0.05), max(step(0.8, edge), lines * 0.85));
                }
                if (kind == 13) {
                    // Hakka's shell cracks from 1.25 s: hard dark lines over the facets
                    float crk = 1.0 - step(0.07, abs(sin(q.x * 2.3 + q.y * 1.7) + sin(q.z * 2.1 - q.y * 1.3)));
                    surf = mix(surf, rim * 0.45, crk * smoothstep(1.2, 1.3, age));
                }
                color = mix(color, surf, env * cover);
                add *= 1.0 - env * cover * 0.5;
            } else {
                // glow from distance: brightest right at the surface, no blur needed
                // (the petal shapes: a tight halo round each petal, so the cloud's gaps stay clear and its edge soft)
                bool petals = kind == 18 || kind == 27;
                float g = exp(-max(minD, 0.0) * (petals ? 6.0 : 1.4) / (kind >= 5 ? 1.0 : max(1.0, r * 0.35)));
                if (petals) {
                    g *= 0.5;
                }
                // (the Cero beam: a tighter, weaker glow, so a bystander next to it is not washed out)
                // (the Shikai shapes that ride a shot: a little more, they are small and fast)
                float gs = kind == 14 || kind == 16 ? 0.3 : rides ? 0.42 : (flags & 256) != 0 ? 0.9 : 0.55;
                add += rim * g * env * gs * mix(1.0, edgeMask, inside) * ownSee;
            }
        }

        // --- white-out at the peak
        if ((flags & 2) != 0 && !reduced) {
            float w = smoothstep(0.0, 0.08, age) * (1.0 - smoothstep(0.2, len * 0.6, age));
            float near = 1.0 - smoothstep(radius * 3.0, radius * 3.0 + 48.0, length(src));
            // the border whites out for as long as before; the middle only gets a faint pulse for a tenth of a second
            float pulse = smoothstep(0.0, 0.03, age) * (1.0 - smoothstep(0.08, 0.12, age));
            white = max(white, near * (w * 0.75 * edgeMask * (own ? 0.4 : 1.0) + 0.22 * pulse));
        }
    }
    if (desat > 0.0) {
        float l = dot(color, vec3(0.299, 0.587, 0.114));
        color = mix(color, vec3(l) * desatTint, desat);
    }
    color += add;
    color = mix(color, flashCol, flash);
    color = mix(color, vec3(1.0), white);
    // pass 6, flag 32: one or two frames of inverted colour on the darkest impacts (never white: the inverse of the scene)
    for (int i = 0; i < 4; i++) {
        if (i >= count) {
            break;
        }
        int flags = int(Shape[i].w + 0.5);
        if ((flags & 32) != 0 && !reduced) {
            float inv = 1.0 - step(0.06, PosAge[i].w);
            color = mix(color, vec3(1.0) - clamp(color, 0.0, 1.0), inv * 0.85);
        }
    }
    fragColor = vec4(color, 1.0);
}
