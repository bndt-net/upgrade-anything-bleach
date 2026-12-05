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

uniform sampler2D InSampler;     // copy of the scene colour
uniform sampler2D DepthSampler;  // the scene depth

layout(std140) uniform BigMoment {
    mat4 InvViewProj;   // inverse of projection * view rotation: NDC -> camera-relative world
    vec4 Params;        // x: active count, y: 1 if depth is 0..1 in NDC, z: time (s), w: 1 = reduced motion
    vec4 PosAge[4];     // xyz: camera-relative source, w: age (s)
    vec4 Body[4];       // rgb: body colour, w: shape (1 pillar, 2 sphere, 3 crescent, 4 portal)
    vec4 Rim[4];        // rgb: rim and ring colour, w: length (s)
    vec4 Shape[4];      // x: radius, y: height, z: yaw (rad, the effect's direction), w: flags (1 dim, 2 white-out, 4 split, 8 rings)
    vec4 Screen[4];     // pass 9: xy the source's place on the screen (0..1), z 1 if in front of the camera, w distance (blocks)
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
    vec3 scene;
    if (split > 0.0 || dot(rip, rip) > 0.0) {
        vec2 c = texCoord - 0.5;
        vec2 off = c * dot(c, c) * 0.09 * split + rip;
        scene = vec3(texture(InSampler, texCoord + off).r, texture(InSampler, texCoord + rip * 0.5).g, texture(InSampler, texCoord - off).b);
    } else {
        scene = texture(InSampler, texCoord).rgb;
    }

    // The middle of the view is protected (VFX pass 4): 0 inside the central 60 % of the screen, 1 at the border.
    // Dimming, white-out and a shape the camera stands inside are multiplied by it, so they frame the view instead of
    // covering it. The one exception is a white-out's first tenth of a second, capped at 0.22.
    vec2 fromCentre = abs(texCoord * 2.0 - 1.0);
    float edgeMask = smoothstep(0.6, 0.97, max(fromCentre.x, fromCentre.y));

    vec3 color = scene;
    vec3 add = shockCol;
    float white = 0.0;
    vec3 flashCol = vec3(0.0);
    float flash = 0.0;
    float desat = 0.0;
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
            desat = max(desat, env * 0.7 * (1.0 - lit) * (sky ? 0.8 : 1.0));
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

        // --- the shape: ray march from the camera, stopped by the terrain
        float cy = cos(yaw), sy = sin(yaw);
        // forward (sin-free form of the yaw): F = (-sin, 0, cos), side S = (-cos, 0, -sin)
        vec3 fwd = vec3(-sy, 0.0, cy);
        vec3 side = vec3(-cy, 0.0, -sy);
        float r = radius * sizeOf(age, len, kind == 3 ? 0.18 : 0.3);
        if (kind == 4) {
            r = radius * smoothstep(0.0, 0.6, age / len * 3.0) * (1.0 - smoothstep(len * 0.8, len, age));
        }
        if (r > 0.01 && kind >= 1) {
            // how far inside the shape the camera stands (1 = well inside), and how closely it looms over the camera
            vec3 q0 = vec3(dot(-src, side), -src.y, dot(-src, fwd));
            float inside = 1.0 - smoothstep(-0.6, 0.4, shapeDist(kind, q0, r, height, age));
            float looming = 1.0 - smoothstep(r * 1.5, r * 4.0 + 2.0, length(src));
            // inside: the body shows only at the border. Close by: a film you can see through in the middle.
            float cover = mix(mix(1.0, mix(0.35, 1.0, edgeMask), looming), 0.8 * edgeMask, inside);
            float t = 0.0;
            float minD = 1.0e9;
            bool hit = false;
            vec3 q = vec3(0.0);
            float limit = min(sceneDist, length(src) + radius * 2.0 + height + 4.0);
            for (int s = 0; s < MAX_STEPS; s++) {
                vec3 p = rd * t - src;
                q = vec3(dot(p, side), p.y, dot(p, fwd));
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
                vec3 vq = vec3(dot(rd, side), rd.y, dot(rd, fwd));
                float edge = pow(1.0 - abs(dot(n, -vq)), 2.2);
                if (kind == 4) {
                    edge = smoothstep(r * 0.72, r, length(q.xy));
                }
                float flicker = 0.92 + 0.08 * hash(floor(q * 3.0) + floor(age * 20.0));
                vec3 surf = mix(body, rim * 1.6, edge) * flicker;
                if ((flags & 256) != 0 && (kind == 1 || kind == 3)) {
                    // pass 9: a hard white-hot core down a pillar or crescent where it faces the camera, the colour at its edge
                    surf = mix(vec3(1.0, 0.98, 0.95), surf, smoothstep(0.006, 0.02, edge));
                }
                color = mix(color, surf, env * cover);
                add *= 1.0 - env * cover * 0.5;
            } else {
                // glow from distance: brightest right at the surface, no blur needed
                float g = exp(-max(minD, 0.0) * 1.4 / max(1.0, r * 0.35));
                add += rim * g * env * ((flags & 256) != 0 ? 0.9 : 0.55) * mix(1.0, edgeMask, inside);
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
        color = mix(color, vec3(l) * vec3(0.9, 0.95, 1.06), desat);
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
