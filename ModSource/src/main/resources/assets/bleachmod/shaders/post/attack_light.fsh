#version 330
#extension GL_ARB_separate_shader_objects : require

// Bleach: Soul Reaper - attack lights (VFX pass 9, tier B; written for this mod; client/vfx/VfxLight.java).
// Runs once after the level is drawn, over the whole screen, while any attack light is live (at most 8 drawn).
// For every pixel it rebuilds the camera-relative world position from the depth buffer and its facing from the
// position's screen derivatives, then for each light adds its colour to the surfaces it reaches:
//   0 point - a sphere of light (a Cero orb, a Getsuga in flight lighting the ground under it, an impact),
//   1 cone  - light thrown along the heading with a hard edge (Hakuren, Sokatsui, a breath, Licht Regen),
//   2 ring  - a band of light running out over the ground (area moves: Senkei, Jokaku Enjo, Dirty Boots),
//   3 line  - light along a reach (Byakurai, Kamishini, El Directo, a cut).
// The falloff is crisp: a short hard edge at the radius and a few soft steps inside, never a smeared glow. A small
// hard-cored halo marks the source. The light is added with a screen blend (plus a little white where it is very
// hot), so a frame with no light comes out exactly as it went in.

uniform sampler2D InSampler;     // copy of the scene colour
uniform sampler2D DepthSampler;  // the scene depth

layout(std140) uniform AttackLight {
    mat4 InvViewProj;   // inverse of projection * view rotation: NDC -> camera-relative world
    vec4 Params;        // x: active count, y: 1 if depth is 0..1 in NDC, z: time (s), w: unused
    vec4 PosRadius[8];  // xyz: camera-relative source, w: radius (blocks)
    vec4 ColorPower[8]; // rgb: colour, w: power (envelope applied)
    vec4 DirShape[8];   // xyz: unit heading, w: shape (0 point, 1 cone, 2 ring, 3 line)
    vec4 Extra[8];      // x: halo size, y: ring progress 0..1, z: cos of the cone half-angle, w: line length
};

layout(location = 0) in vec2 texCoord;

layout(location = 0) out vec4 fragColor;

vec3 unproject(vec2 uv, float depth) {
    float z = Params.y > 0.5 ? depth : depth * 2.0 - 1.0;
    vec4 h = InvViewProj * vec4(uv * 2.0 - 1.0, z, 1.0);
    return h.xyz / h.w;
}

// crisp falloff over x = distance / radius: soft steps inside, a hard edge at the radius
float crisp(float x) {
    float f = clamp(1.0 - x, 0.0, 1.0);
    float soft = f * f;
    float steps = floor(soft * 5.0 + 0.5) / 5.0;
    return mix(soft, steps, 0.35) * (1.0 - smoothstep(0.93, 1.0, x));
}

void main() {
    int count = int(Params.x + 0.5);
    vec3 scene = texture(InSampler, texCoord).rgb;
    float depth = texture(DepthSampler, texCoord).r;
    vec3 world = unproject(texCoord, depth);
    vec3 rd = normalize(unproject(texCoord, Params.y > 0.5 ? 0.5 : 0.0));
    float sceneDist = length(world);
    bool sky = depth <= 0.0000001 || sceneDist > 900.0;
    if (sky) {
        sceneDist = 1000.0;
    }
    vec3 n = normalize(cross(dFdx(world), dFdy(world)));
    if (dot(n, world) > 0.0) {
        n = -n;
    }

    vec3 add = vec3(0.0);
    for (int i = 0; i < 8; i++) {
        if (i >= count) {
            break;
        }
        vec3 src = PosRadius[i].xyz;
        float radius = max(PosRadius[i].w, 0.5);
        vec3 col = ColorPower[i].rgb;
        float power = ColorPower[i].w;
        vec3 dir = DirShape[i].xyz;
        int shape = int(DirShape[i].w + 0.5);
        if (power <= 0.0) {
            continue;
        }
        if (!sky) {
            vec3 v = world - src;
            vec3 toLight = -v;
            float fall = 0.0;
            if (shape == 3) {
                // line: nearest point of the segment
                float len = max(Extra[i].w, 0.1);
                float t = clamp(dot(v, dir), 0.0, len);
                vec3 near = src + dir * t;
                toLight = near - world;
                float d = length(toLight);
                // a touch brighter at the source, full along the reach, a short taper at the far end
                float along = 1.0 - 0.35 * smoothstep(len * 0.7, len, t);
                fall = crisp(d / radius) * along;
            } else if (shape == 1) {
                // cone: the heading's light with a hard edge at its half-angle, plus a little round the source
                float d = length(v);
                float c = dot(v, dir) / max(d, 0.001);
                float edge = Extra[i].z;
                float inCone = smoothstep(edge, edge + (1.0 - edge) * 0.18, c);
                fall = crisp(d / radius) * inCone + crisp(d / (radius * 0.22)) * 0.6;
            } else if (shape == 2) {
                // ring: a band running out over the ground; a faint fill behind it that dies as it goes
                float ground = length(v.xz);
                float progress = Extra[i].y;
                float front = radius * progress;
                float band = max(0.6, radius * 0.16);
                float w = 1.0 - smoothstep(band * 0.55, band, abs(ground - front));
                float fill = ground < front ? 0.28 * (1.0 - progress) * crisp(ground / max(front, 0.5)) : 0.0;
                float vertical = 1.0 - smoothstep(1.5, 4.0, abs(v.y));
                fall = (w + fill) * vertical;
                toLight = vec3(-v.x, max(1.0, abs(v.y)), -v.z);
            } else {
                fall = crisp(length(v) / radius);
            }
            if (fall > 0.0) {
                float lambert = clamp(dot(n, normalize(toLight)), 0.0, 1.0);
                float light = power * fall * (0.45 + 0.75 * lambert);
                add += col * light * (0.3 + 1.2 * scene);
            }
        }
        // the halo: closest approach of this pixel's view ray to the source, hidden by terrain in front of it
        float size = Extra[i].x;
        if (size > 0.01) {
            float t = dot(src, rd);
            if (t > 0.05 && t < sceneDist + 0.3) {
                float h = length(src - rd * t);
                float core = 1.0 - smoothstep(size * 0.55, size, h);
                float wide = exp(-h / (size * 3.0));
                add += col * min(power, 1.5) * (0.75 * core + 0.16 * wide);
            }
        }
    }
    vec3 a = clamp(add, 0.0, 1.5);
    vec3 color = 1.0 - (1.0 - scene) * (1.0 - min(a, vec3(1.0)));
    // very hot light goes toward white rather than flat colour
    color += max(a - 1.0, 0.0) * 0.5;
    fragColor = vec4(min(color, vec3(1.0)), 1.0);
}
