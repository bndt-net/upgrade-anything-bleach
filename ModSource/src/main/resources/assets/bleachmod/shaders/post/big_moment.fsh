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
    vec4 Extra[4];      // Cero pass: x pitch (rad), y charge level 0..1, z seconds since a riding shape ended (-1 running), w 1 if it fired
};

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
        bool fired = Extra[i].w > 0.5;
        if (kind == 14 || kind == 15) {
            // a riding shape lasts as long as its effect, then fades (a fired charge snaps shut in the same time)
            env = smoothstep(0.0, 0.06, age) * (since < 0.0 ? 1.0 : 1.0 - sat(since / 0.25));
            if (kind == 14 && (flags & 4096) != 0) {
                kind = 16;
            }
        }
        if (env <= 0.0) {
            continue;
        }

        // --- the scene darkens around the source (and slightly everywhere)
        float srcDist = length(world - src);
        if ((flags & 1) != 0 && !reduced) {
            float near = 1.0 - smoothstep(radius * 4.0, radius * 4.0 + 40.0, srcDist);
            // at most 0.45 (VfxTune.BIG_DIM_MAX), and only toward the border of the screen
            float dim = env * min(0.45, 0.2 + 0.35 * near) * edgeMask;
            color *= 1.0 - dim;
        }
        // --- pass 9, flag 64: the colour drains out of the scene away from the strike (not near it)
        if ((flags & 64) != 0) {
            float lit = 1.0 - smoothstep(radius * 2.0, radius * 2.0 + 18.0, srcDist);
            float dv = env * 0.7 * (1.0 - lit) * (sky ? 0.8 : 1.0);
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
            float amount = f * near * (reduced ? 0.1 : 0.32);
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

        // --- the shape: ray march from the camera, stopped by the terrain
        float cy = cos(yaw), sy = sin(yaw);
        // forward (sin-free form of the yaw): F = (-sin, 0, cos), side S = (-cos, 0, -sin); the Cero shapes are pitched
        // too (F tilted up by Extra.x, S stays level, up = S x F; for the other shapes up is the world's)
        float pitch = kind >= 14 ? Extra[i].x : 0.0;
        vec3 fwd = vec3(-sy * cos(pitch), sin(pitch), cy * cos(pitch));
        vec3 side = vec3(-cy, 0.0, -sy);
        vec3 upv = kind >= 14 ? cross(side, fwd) : vec3(0.0, 1.0, 0.0);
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
                    float amt = env * mix(1.0, mix(0.35, 1.0, edgeMask), looming);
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
            float inside = 1.0 - smoothstep(-0.6, 0.4, shapeDist(kind, q0, r, height, age));
            float looming = 1.0 - smoothstep(r * 1.5, r * 4.0 + 2.0, length(src));
            // inside: the body shows only at the border. Close by: a film you can see through in the middle.
            float cover = mix(mix(1.0, mix(0.35, 1.0, edgeMask), looming), 0.8 * edgeMask, inside);
            if (kind == 9) {
                cover *= 0.55;      // Zanka's shell is a film of heat, not a wall
            }
            float t = 0.0;
            float minD = 1.0e9;
            bool hit = false;
            vec3 q = vec3(0.0);
            float limit = min(sceneDist, length(src) + radius * 2.0 + height + 4.0);
            for (int s = 0; s < MAX_STEPS; s++) {
                vec3 p = rd * t - src;
                q = vec3(dot(p, side), dot(p, upv), dot(p, fwd));
                float d = shapeDist(kind, q, r, height, age);
                minD = min(minD, d);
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
                // flat body with a bright rim where the surface turns away from the view
                vec2 e = vec2(0.03 * max(1.0, r * 0.1), 0.0);
                vec3 n = normalize(vec3(
                    shapeDist(kind, q + e.xyy, r, height, age) - shapeDist(kind, q - e.xyy, r, height, age),
                    shapeDist(kind, q + e.yxy, r, height, age) - shapeDist(kind, q - e.yxy, r, height, age),
                    shapeDist(kind, q + e.yyx, r, height, age) - shapeDist(kind, q - e.yyx, r, height, age)));
                vec3 vq = vec3(dot(rd, side), dot(rd, upv), dot(rd, fwd));
                float edge = pow(1.0 - abs(dot(n, -vq)), 2.2);
                if (kind == 4) {
                    edge = smoothstep(r * 0.72, r, length(q.xy));
                }
                float flicker = 0.92 + 0.08 * hash(floor(q * 3.0) + floor(age * 20.0));
                vec3 surf = mix(body, rim * 1.6, edge) * flicker;
                if ((flags & 256) != 0 && (kind == 1 || kind == 3 || kind == 6 || kind == 10 || kind == 12)) {
                    // pass 9: a hard white-hot core down a pillar or crescent where it faces the camera, the colour at its edge
                    // (and down Kageyoshi's blades, Kamishini's line and Raikoben's plating)
                    surf = mix(vec3(1.0, 0.98, 0.95), surf, smoothstep(0.006, 0.02, edge));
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
                float g = exp(-max(minD, 0.0) * 1.4 / (kind >= 5 ? 1.0 : max(1.0, r * 0.35)));
                // (the Cero beam: a tighter, weaker glow, so a bystander next to it is not washed out)
                float gs = kind == 14 || kind == 16 ? 0.3 : (flags & 256) != 0 ? 0.9 : 0.55;
                add += rim * g * env * gs * mix(1.0, edgeMask, inside);
            }
        }

        // --- white-out at the peak
        if ((flags & 2) != 0 && !reduced) {
            float w = smoothstep(0.0, 0.08, age) * (1.0 - smoothstep(0.2, len * 0.6, age));
            float near = 1.0 - smoothstep(radius * 3.0, radius * 3.0 + 48.0, length(src));
            // the border whites out for as long as before; the middle only gets a faint pulse for a tenth of a second
            float pulse = smoothstep(0.0, 0.03, age) * (1.0 - smoothstep(0.08, 0.12, age));
            white = max(white, near * (w * 0.75 * edgeMask + 0.22 * pulse));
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
