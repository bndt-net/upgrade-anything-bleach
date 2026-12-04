#version 330
#extension GL_ARB_separate_shader_objects : require

// Bleach: Soul Reaper - the Quincy bow's charge light (VFX lane, written for this mod; client/vfx/VfxBowLight.java).
// Runs once after the level is drawn, over the whole screen, while any Reishi bow nearby is drawn (or has just fired).
// For every pixel it rebuilds the camera-relative world position from the depth buffer and its facing from the
// position's screen derivatives, then for each archer (at most 4):
//   - lights the surfaces around the bow blue-white: a point light with a smooth falloff to zero at its radius and a
//     soft Lambert term, brightening what is there (plus a little where the scene is black),
//   - adds a halo around the bow itself along the view ray, hidden by terrain in front of it,
// and finally, for the local archer only, grades the picture: shadows lifted, colours cooled (Params.w, already scaled
// by the screen-effects option). The light is added with a screen blend, so nothing passes white and a frame with no
// light comes out exactly as it went in.

uniform sampler2D InSampler;     // copy of the scene colour
uniform sampler2D DepthSampler;  // the scene depth

layout(std140) uniform BowLight {
    mat4 InvViewProj;   // inverse of projection * view rotation: NDC -> camera-relative world
    vec4 Params;        // x: active count, y: 1 if depth is 0..1 in NDC, z: time (s), w: grade strength 0..1
    vec4 PosRadius[4];  // xyz: camera-relative light position, w: light radius (blocks)
    vec4 ColorPower[4]; // rgb: light colour, w: intensity (1 = a fully drawn Kojaku)
    vec4 Halo[4];       // x: halo size (blocks), y: halo strength
};

layout(location = 0) in vec2 texCoord;

layout(location = 0) out vec4 fragColor;

vec3 unproject(vec2 uv, float depth) {
    float z = Params.y > 0.5 ? depth : depth * 2.0 - 1.0;
    vec4 h = InvViewProj * vec4(uv * 2.0 - 1.0, z, 1.0);
    return h.xyz / h.w;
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
    for (int i = 0; i < 4; i++) {
        if (i >= count) {
            break;
        }
        vec3 src = PosRadius[i].xyz;
        float radius = max(PosRadius[i].w, 0.5);
        vec3 col = ColorPower[i].rgb;
        float power = ColorPower[i].w;
        if (!sky) {
            vec3 l = src - world;
            float d = length(l);
            float fall = 1.0 - clamp(d / radius, 0.0, 1.0);
            fall *= fall;
            float lambert = clamp(dot(n, l / max(d, 0.001)), 0.0, 1.0);
            float light = power * fall * (0.3 + 0.7 * lambert);
            add += col * light * (0.2 + 0.9 * scene);
        }
        // the halo: closest approach of this pixel's view ray to the bow, only where the bow is in front of the scene
        float t = dot(src, rd);
        if (t > 0.05 && t < sceneDist + 0.3) {
            float h = length(src - rd * t);
            float size = max(Halo[i].x, 0.02);
            float core = exp(-(h * h) / (size * size));
            float wide = exp(-h / (size * 3.5));
            add += col * Halo[i].y * (0.7 * core + 0.18 * wide);
        }
    }
    vec3 color = 1.0 - (1.0 - scene) * (1.0 - clamp(add, 0.0, 1.0));

    float g = clamp(Params.w, 0.0, 1.0);
    if (g > 0.0) {
        vec3 cool = color * vec3(0.86, 0.96, 1.08) + vec3(0.03, 0.055, 0.09);
        color = mix(color, min(cool, vec3(1.0)), g);
    }
    fragColor = vec4(color, 1.0);
}
