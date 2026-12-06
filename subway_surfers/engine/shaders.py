"""GLSL 410 Core Shader Suite: Procedural Micro-Bump PBR, Soft PCF Shadows, Curved World & HDR Bloom."""

CURVE_GLSL = """
uniform float u_curve_x;
uniform float u_curve_y;

vec3 apply_world_curve(vec3 wp) {
    float dz = max(0.0, -wp.z - 7.5);
    float dz2 = dz * dz;
    wp.x += u_curve_x * dz2;
    wp.y += u_curve_y * dz2;
    return wp;
}

mat3 rotation_yxz(float yaw, float pitch, float roll_ang) {
    float cy = cos(yaw), sy = sin(yaw);
    float cp = cos(pitch), sp = sin(pitch);
    float cr = cos(roll_ang), sr = sin(roll_ang);

    mat3 ry = mat3(
         cy, 0.0, -sy,
        0.0, 1.0, 0.0,
         sy, 0.0,  cy
    );
    mat3 rx = mat3(
        1.0, 0.0, 0.0,
        0.0,  cp,  sp,
        0.0, -sp,  cp
    );
    mat3 rz = mat3(
         cr,  sr, 0.0,
        -sr,  cr, 0.0,
        0.0, 0.0, 1.0
    );
    return ry * rx * rz;
}
"""

# ---------------------------------------------------------------------------
# 1. SHADOW DEPTH PASS (Instanced & Single Mesh)
# ---------------------------------------------------------------------------
SHADOW_INSTANCED_VERT = (
    "#version 410 core\n"
    + CURVE_GLSL
    + """
layout(location = 0) in vec3 in_pos;
layout(location = 4) in vec4 i_pos_yaw;
layout(location = 5) in vec4 i_scale_pitch;
layout(location = 6) in vec4 i_col_roll;

uniform mat4 u_light_vp;

void main() {
    mat3 rot = rotation_yxz(i_pos_yaw.w, i_scale_pitch.w, i_col_roll.w);
    vec3 local_scaled = in_pos * i_scale_pitch.xyz;
    vec3 world_pos = rot * local_scaled + i_pos_yaw.xyz;
    vec3 curved_pos = apply_world_curve(world_pos);
    gl_Position = u_light_vp * vec4(curved_pos, 1.0);
}
"""
)

SHADOW_SINGLE_VERT = (
    "#version 410 core\n"
    + CURVE_GLSL
    + """
layout(location = 0) in vec3 in_pos;

uniform mat4 u_model;
uniform mat4 u_light_vp;

void main() {
    vec4 wp = u_model * vec4(in_pos, 1.0);
    vec3 curved_pos = apply_world_curve(wp.xyz);
    gl_Position = u_light_vp * vec4(curved_pos, 1.0);
}
"""
)

SHADOW_FRAG = """
#version 410 core
void main() {
    // Hardware depth write only
}
"""

# ---------------------------------------------------------------------------
# 2. MAIN PBR + PROCEDURAL MICRO-BUMP + SOFT PCF SHADOWS + DYNAMIC LIGHTS
# ---------------------------------------------------------------------------
PBR_INSTANCED_VERT = (
    "#version 410 core\n"
    + CURVE_GLSL
    + """
layout(location = 0) in vec3 in_pos;
layout(location = 1) in vec3 in_norm;
layout(location = 2) in vec3 in_color;
layout(location = 3) in vec3 in_uv_ao;     // u, v, baked_ao

layout(location = 4) in vec4 i_pos_yaw;     // x, y, z, yaw
layout(location = 5) in vec4 i_scale_pitch; // sx, sy, sz, pitch
layout(location = 6) in vec4 i_col_roll;    // r, g, b, roll
layout(location = 7) in vec4 i_mat;         // metallic, roughness, emissive, mat_class

uniform mat4 u_vp;
uniform mat4 u_light_vp;

out vec3 v_world_pos;
out vec3 v_obj_pos;
out vec3 v_normal;
out vec3 v_color;
out vec2 v_uv;
out float v_ao;
out vec4 v_mat;
out vec4 v_shadow_coord;

void main() {
    mat3 rot = rotation_yxz(i_pos_yaw.w, i_scale_pitch.w, i_col_roll.w);
    vec3 scaled = in_pos * i_scale_pitch.xyz;
    vec3 raw_wp = rot * scaled + i_pos_yaw.xyz;
    vec3 curved_wp = apply_world_curve(raw_wp);

    vec3 inv_s = 1.0 / max(abs(i_scale_pitch.xyz), vec3(0.001));
    v_normal = normalize(rot * (in_norm * inv_s));
    v_world_pos = curved_wp;
    v_obj_pos = scaled;
    v_color = in_color * i_col_roll.rgb;
    v_uv = in_uv_ao.xy;
    v_ao = in_uv_ao.z;
    v_mat = i_mat;
    v_shadow_coord = u_light_vp * vec4(curved_wp + v_normal * 0.042, 1.0);

    gl_Position = u_vp * vec4(curved_wp, 1.0);
}
"""
)

PBR_SINGLE_VERT = (
    "#version 410 core\n"
    + CURVE_GLSL
    + """
layout(location = 0) in vec3 in_pos;
layout(location = 1) in vec3 in_norm;
layout(location = 2) in vec3 in_color;
layout(location = 3) in vec3 in_uv_ao;

uniform mat4 u_model;
uniform mat4 u_vp;
uniform mat4 u_light_vp;
uniform vec3 u_tint;
uniform vec4 u_mat_params; // metallic, roughness, emissive, mat_class

out vec3 v_world_pos;
out vec3 v_obj_pos;
out vec3 v_normal;
out vec3 v_color;
out vec2 v_uv;
out float v_ao;
out vec4 v_mat;
out vec4 v_shadow_coord;

void main() {
    vec4 wp = u_model * vec4(in_pos, 1.0);
    vec3 curved_wp = apply_world_curve(wp.xyz);
    mat3 nmat = transpose(inverse(mat3(u_model)));

    v_normal = normalize(nmat * in_norm);
    v_world_pos = curved_wp;
    v_obj_pos = in_pos;
    v_color = in_color * u_tint;
    v_uv = in_uv_ao.xy;
    v_ao = in_uv_ao.z;
    v_mat = u_mat_params;
    v_shadow_coord = u_light_vp * vec4(curved_wp + v_normal * 0.032, 1.0);

    gl_Position = u_vp * vec4(curved_wp, 1.0);
}
"""
)

PBR_FRAG = """
#version 410 core

in vec3 v_world_pos;
in vec3 v_obj_pos;
in vec3 v_normal;
in vec3 v_color;
in vec2 v_uv;
in float v_ao;
in vec4 v_mat;          // metallic, roughness, emissive, mat_class
in vec4 v_shadow_coord;

uniform sampler2D u_shadow_map;
uniform sampler2D u_atlas;
uniform vec3 u_cam_pos;
uniform vec3 u_sun_dir;
uniform vec3 u_sun_color;
uniform vec3 u_sky_zenith;
uniform vec3 u_sky_horizon;
uniform vec3 u_ground_bounce;
uniform vec3 u_fog_color;
uniform float u_fog_density;

// Dynamic lights: oncoming train headlights + player aura
uniform vec4 u_headlight_0; // xyz, active
uniform vec4 u_headlight_1; // xyz, active
uniform vec4 u_aura_pos;    // xyz, radius
uniform vec3 u_aura_color;

out vec4 frag_color;

const float PI = 3.14159265359;

// Fast value 3D noise & 3-octave FBM for organic tactile surface micro-detail
float hash31(vec3 p) {
    p = fract(p * 0.1031);
    p += dot(p, p.yzx + 33.33);
    return fract((p.x + p.y) * p.z);
}

float vnoise(vec3 p) {
    vec3 i = floor(p);
    vec3 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(mix(hash31(i + vec3(0,0,0)), hash31(i + vec3(1,0,0)), f.x),
            mix(hash31(i + vec3(0,1,0)), hash31(i + vec3(1,1,0)), f.x), f.y),
        mix(mix(hash31(i + vec3(0,0,1)), hash31(i + vec3(1,0,1)), f.x),
            mix(hash31(i + vec3(0,1,1)), hash31(i + vec3(1,1,1)), f.x), f.y),
        f.z
    );
}

float fbm3(vec3 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 3; ++i) {
        v += a * vnoise(p);
        p = p * 2.07 + vec3(13.1, 7.7, 5.3);
        a *= 0.5;
    }
    return v;
}

// Mikkelsen unparametrized screen-space derivative normal perturbation
vec3 perturb_normal(vec3 N, vec3 wp, float height_val, float strength) {
    vec3 dpdx = dFdx(wp);
    vec3 dpdy = dFdy(wp);
    float dhdx = dFdx(height_val);
    float dhdy = dFdy(height_val);
    vec3 r1 = cross(dpdy, N);
    vec3 r2 = cross(N, dpdx);
    float det = dot(dpdx, r1);
    if (abs(det) < 1e-7) return N;
    vec3 grad = sign(det) * (dhdx * r1 + dhdy * r2);
    return normalize(abs(det) * N - strength * grad);
}

float sample_pcf_shadow(vec4 sc, float ndotl) {
    vec3 proj = sc.xyz / max(sc.w, 0.0001);
    proj = proj * 0.5 + 0.5;
    if (proj.x < 0.002 || proj.x > 0.998 || proj.y < 0.002 || proj.y > 0.998 || proj.z > 0.999) {
        return 1.0;
    }
    float bias = max(0.0016 * (1.0 - ndotl), 0.00048);
    vec2 texel = 1.0 / vec2(textureSize(u_shadow_map, 0));

    const vec2 poisson[9] = vec2[](
        vec2( 0.0,  0.0),
        vec2(-0.85, -0.35),
        vec2( 0.78, -0.45),
        vec2(-0.42,  0.82),
        vec2( 0.52,  0.76),
        vec2(-0.92,  0.22),
        vec2( 0.91,  0.18),
        vec2(-0.18, -0.94),
        vec2( 0.22,  0.95)
    );

    float lit = 0.0;
    for (int i = 0; i < 9; ++i) {
        float d = texture(u_shadow_map, proj.xy + poisson[i] * texel * 1.4).r;
        lit += (proj.z - bias <= d) ? 1.0 : 0.0;
    }
    return lit / 9.0;
}

float D_GGX(float NdotH, float rough) {
    float a = rough * rough;
    float a2 = a * a;
    float d = (NdotH * NdotH) * (a2 - 1.0) + 1.0;
    return a2 / max(PI * d * d, 0.0001);
}

float G_Smith(float NdotV, float NdotL, float rough) {
    float r = rough + 1.0;
    float k = (r * r) / 8.0;
    float gv = NdotV / (NdotV * (1.0 - k) + k);
    float gl = NdotL / (NdotL * (1.0 - k) + k);
    return gv * gl;
}

vec3 F_Schlick(float cosTheta, vec3 F0) {
    return F0 + (1.0 - F0) * pow(clamp(1.0 - cosTheta, 0.0, 1.0), 5.0);
}

void main() {
    vec3 N_geom = normalize(v_normal);
    vec3 V = normalize(u_cam_pos - v_world_pos);
    float dist_cam = length(v_world_pos - u_cam_pos);
    float detail_fade = 1.0 - smoothstep(28.0, 85.0, dist_cam);

    vec4 tex_sample = texture(u_atlas, v_uv);
    vec3 srgb_albedo = clamp(v_color * tex_sample.rgb, 0.0, 2.2);
    vec3 albedo = pow(srgb_albedo, vec3(2.2));

    float metallic = clamp(v_mat.x, 0.0, 1.0);
    float roughness = clamp(v_mat.y, 0.08, 0.98);
    float emissive = v_mat.z;
    int mat_id = int(round(v_mat.w));
    float f0_dielectric = 0.042;
    float sss_wrap = 0.0;
    float h_bump = 0.0;
    float bump_amp = 0.0;

    // -------------------------------------------------------------------
    // PROCEDURAL TACTILE MATERIAL DETAIL (Eliminates flat plastic look!)
    // -------------------------------------------------------------------
    if (mat_id == 0) {
        // MAT_PAINTED_METAL (Trains & Rolling Stock): panel seams, roof non-slip grain & lower rail-dust weathering
        float n_fine = vnoise(v_obj_pos * 14.0);
        float panel_z = smoothstep(0.96, 1.0, abs(sin(v_obj_pos.z * 1.35)));
        float dust = 1.0 - smoothstep(0.15, 1.15, v_obj_pos.y);
        albedo = mix(albedo, albedo * vec3(0.62, 0.56, 0.52), dust * 0.42);
        albedo *= (1.0 - panel_z * 0.14);
        roughness = clamp(roughness + dust * 0.28 + (n_fine - 0.5) * 0.10, 0.14, 0.95);
        h_bump = n_fine * 0.35 - panel_z * 0.65;
        bump_amp = 0.014 * detail_fade;
    }
    else if (mat_id == 1) {
        // MAT_WOOD_TIMBER (Saloon, Crates, Ramps, Watchtower): authentic wood-grain fibers & plank grooves!
        vec3 wp_grain = vec3(v_obj_pos.x * 5.0, v_obj_pos.y * 5.0, v_obj_pos.z * 1.6);
        float fiber = sin(v_obj_pos.y * 22.0 + fbm3(wp_grain) * 5.5);
        float plank_seam = smoothstep(0.92, 0.99, abs(sin(v_obj_pos.y * 7.2)));
        albedo *= mix(0.84, 1.10, fiber * 0.5 + 0.5);
        albedo *= (1.0 - plank_seam * 0.28);
        roughness = clamp(roughness + (1.0 - fiber) * 0.08, 0.52, 0.95);
        f0_dielectric = 0.032;
        h_bump = fiber * 0.4 - plank_seam * 1.1;
        bump_amp = 0.028 * detail_fade;
    }
    else if (mat_id == 2) {
        // MAT_CANYON_ROCK (Sandstone Cliffs & Spires): rich sedimentary strata + craggy rock bump!
        float n_crag = fbm3(v_obj_pos * 4.8);
        float strata = sin(v_obj_pos.y * 11.5 + n_crag * 3.4);
        vec3 rust_band = albedo * vec3(0.72, 0.56, 0.52);
        vec3 ochre_band = albedo * vec3(1.16, 1.04, 0.88);
        albedo = mix(rust_band, ochre_band, strata * 0.5 + 0.5);
        albedo *= mix(0.76, 1.14, n_crag);
        roughness = clamp(0.86 + (1.0 - n_crag) * 0.10, 0.78, 0.98);
        f0_dielectric = 0.030;
        h_bump = n_crag * 1.2 + strata * 0.35;
        bump_amp = 0.055 * detail_fade;
    }
    else if (mat_id == 3) {
        // MAT_STUCCO_BRICK (Frontier Adobe / Urban Brick Buildings): mineral plaster grain & warm base dust
        float plaster = fbm3(v_obj_pos * 6.5);
        float base_ao = smoothstep(0.0, 1.6, v_obj_pos.y);
        albedo *= mix(0.88, 1.08, plaster) * mix(0.74, 1.0, base_ao);
        roughness = clamp(0.84 + plaster * 0.10, 0.76, 0.97);
        f0_dielectric = 0.030;
        h_bump = plaster;
        bump_amp = 0.030 * detail_fade;
    }
    else if (mat_id == 4) {
        // MAT_FOLIAGE (Cacti & Trees): organic vertical ribs + translucent sun subsurface wrap!
        float ang = atan(v_obj_pos.x, v_obj_pos.z);
        float ribs = sin(ang * 14.0) * 0.5 + 0.5;
        albedo *= mix(0.82, 1.12, ribs);
        roughness = 0.74;
        f0_dielectric = 0.028;
        sss_wrap = 0.42;
        h_bump = ribs;
        bump_amp = 0.026 * detail_fade;
    }
    else if (mat_id == 5) {
        // MAT_FABRIC_SKIN (Organic Character & Cloth): matte velvety micro-weave, low Fresnel, warm wrap!
        float weave = vnoise(v_obj_pos * 36.0);
        albedo *= mix(0.95, 1.05, weave);
        roughness = clamp(roughness, 0.72, 0.94);
        f0_dielectric = 0.024;
        sss_wrap = 0.32;
        h_bump = weave;
        bump_amp = 0.008 * detail_fade;
    }
    else if (mat_id == 6) {
        // MAT_BRUSHED_STEEL (Rails, Gold Coins, Signals): crisp metallic brushing
        float brush = vnoise(vec3(v_obj_pos.x * 28.0, v_obj_pos.y * 28.0, v_obj_pos.z * 6.0));
        roughness = clamp(roughness + (brush - 0.5) * 0.08, 0.10, 0.65);
        h_bump = brush;
        bump_amp = 0.010 * detail_fade;
    }

    vec3 N = (bump_amp > 0.0005) ? perturb_normal(N_geom, v_world_pos, h_bump, bump_amp) : N_geom;

    vec3 L = normalize(u_sun_dir);
    vec3 H = normalize(V + L);

    float raw_ndotl = dot(N, L);
    float NdotL = max(raw_ndotl, 0.0);
    float wrap_NdotL = clamp((raw_ndotl + sss_wrap) / (1.0 + sss_wrap), 0.0, 1.0);
    float NdotV = max(dot(N, V), 0.001);
    float NdotH = max(dot(N, H), 0.0);
    float HdotV = max(dot(H, V), 0.0);

    float shadow = sample_pcf_shadow(v_shadow_coord, max(dot(N_geom, L), 0.0));

    vec3 F0 = mix(vec3(f0_dielectric), albedo, metallic);
    float D = D_GGX(NdotH, roughness);
    float G = G_Smith(NdotV, max(NdotL, 0.001), roughness);
    vec3 F = F_Schlick(HdotV, F0);

    vec3 spec = (D * G * F) / max(4.0 * NdotV * max(NdotL, 0.001), 0.001) * step(0.001, NdotL);
    vec3 kD = (vec3(1.0) - F) * (1.0 - metallic);

    vec3 direct = (kD * albedo / PI * wrap_NdotL + spec * NdotL) * u_sun_color * shadow;

    // Warm Hemisphere Sky-to-Ground Bounce GI + Ground Contact Cavity AO
    float ground_contact_ao = mix(0.68, 1.0, smoothstep(0.0, 0.55, v_world_pos.y));
    float total_ao = v_ao * ground_contact_ao;

    float sky_t = clamp(N.y * 0.5 + 0.5, 0.0, 1.0);
    vec3 sky_z_lin = pow(u_sky_zenith, vec3(2.2));
    vec3 sky_h_lin = pow(u_sky_horizon, vec3(2.2));
    vec3 gnd_lin = pow(u_ground_bounce, vec3(2.2));

    vec3 hemi_irr = mix(gnd_lin, mix(sky_h_lin, sky_z_lin, sky_t), sky_t);
    vec3 ambient_diff = kD * albedo * hemi_irr * 0.72;

    vec3 R = reflect(-V, N);
    float refl_t = clamp(R.y * 0.5 + 0.5, 0.0, 1.0);
    vec3 env_col = mix(gnd_lin, mix(sky_h_lin * 1.2, sky_z_lin, refl_t), refl_t);
    vec3 F_env = F_Schlick(NdotV, F0);
    vec3 ambient_spec = env_col * F_env * (1.0 - roughness * 0.82) * 0.58;

    // Subtle Grazing Rim Backlight (toned cleanly so non-metals never look glossy-plastic)
    float rim_mask = (1.0 - roughness * 0.65) * 0.28 + sss_wrap * 0.35;
    float rim = pow(1.0 - NdotV, 4.0) * max(0.0, dot(-L, V) * 0.5 + 0.5);
    vec3 rim_light = sky_h_lin * rim * rim_mask * (0.35 + 0.65 * shadow);

    vec3 color = (ambient_diff + ambient_spec) * total_ao + direct + rim_light;

    // Dynamic Oncoming Express Train Headlight Pools!
    vec4 hlights[2] = vec4[](u_headlight_0, u_headlight_1);
    for (int i = 0; i < 2; ++i) {
        if (hlights[i].w > 0.5) {
            vec3 to_l = hlights[i].xyz - v_world_pos;
            float d2 = dot(to_l, to_l);
            if (d2 < 480.0 && to_l.z < 2.0) {
                vec3 ldir = normalize(to_l);
                float cone = smoothstep(0.65, 0.96, dot(-ldir, vec3(0.0, -0.08, 1.0)));
                float att = cone / (1.0 + d2 * 0.045);
                color += albedo * vec3(2.6, 2.2, 1.5) * max(dot(N, ldir), 0.25) * att;
            }
        }
    }

    // Dynamic Player Hoverboard / Powerup Point Light Aura!
    if (u_aura_pos.w > 0.1) {
        vec3 to_a = u_aura_pos.xyz - v_world_pos;
        float da2 = dot(to_a, to_a);
        float r2 = u_aura_pos.w * u_aura_pos.w;
        if (da2 < r2) {
            float att = pow(1.0 - da2 / r2, 2.0);
            color += (albedo * 0.65 + vec3(0.18)) * u_aura_color * att * 1.45;
        }
    }

    color += albedo * emissive * 1.75;

    // Aerial perspective distance haze
    float fog_f = 1.0 - exp(-pow(max(0.0, dist_cam - 46.0) * u_fog_density, 1.75));
    color = mix(color, pow(u_fog_color, vec3(2.2)), clamp(fog_f, 0.0, 0.86));

    frag_color = vec4(color, 1.0);
}
"""

# ---------------------------------------------------------------------------
# 3. GROUND TRACKBED + BUMP-MAPPED BALLAST + DYNAMIC HEADLIGHTS
# ---------------------------------------------------------------------------
GROUND_VERT = (
    "#version 410 core\n"
    + CURVE_GLSL
    + """
layout(location = 0) in vec3 in_pos;

uniform mat4 u_vp;
uniform mat4 u_light_vp;

out vec3 v_raw_pos;
out vec3 v_world_pos;
out vec4 v_shadow_coord;

void main() {
    v_raw_pos = in_pos;
    vec3 curved = apply_world_curve(in_pos);
    v_world_pos = curved;
    v_shadow_coord = u_light_vp * vec4(curved + vec3(0.0, 0.03, 0.0), 1.0);
    gl_Position = u_vp * vec4(curved, 1.0);
}
"""
)

GROUND_FRAG = """
#version 410 core

in vec3 v_raw_pos;
in vec3 v_world_pos;
in vec4 v_shadow_coord;

uniform sampler2D u_shadow_map;
uniform vec3 u_cam_pos;
uniform vec3 u_sun_dir;
uniform vec3 u_sun_color;
uniform vec3 u_sky_horizon;
uniform vec3 u_fog_color;
uniform float u_fog_density;
uniform float u_scroll_z;
uniform int u_biome;
uniform vec4 u_headlight_0;
uniform vec4 u_headlight_1;

out vec4 frag_color;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float vnoise2(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
        f.y
    );
}

float sample_shadow_fast(vec4 sc) {
    vec3 proj = sc.xyz / max(sc.w, 0.0001);
    proj = proj * 0.5 + 0.5;
    if (proj.x < 0.002 || proj.x > 0.998 || proj.y < 0.002 || proj.y > 0.998 || proj.z > 0.999) return 1.0;
    vec2 texel = 1.0 / vec2(textureSize(u_shadow_map, 0));
    float lit = 0.0;
    for (int x = -1; x <= 1; ++x) {
        for (int y = -1; y <= 1; ++y) {
            float d = texture(u_shadow_map, proj.xy + vec2(x, y) * texel * 1.2).r;
            lit += (proj.z - 0.0012 <= d) ? 1.0 : 0.0;
        }
    }
    return lit / 9.0;
}

void main() {
    float x = v_raw_pos.x;
    float wz = v_raw_pos.z - u_scroll_z;
    float ax = abs(x);

    // Multi-scale crushed stone ballast & rippled desert sand normal relief!
    float pebbles = vnoise2(vec2(x * 18.0, wz * 18.0));
    float sand_ripples = sin(x * 3.2 + vnoise2(vec2(x * 0.8, wz * 0.8)) * 4.5) * 0.5 + 0.5;
    float macro = vnoise2(vec2(x * 0.45, wz * 0.45));

    vec3 gravel_col, bank_col, outer_col;
    if (u_biome == 0) {
        gravel_col = mix(vec3(0.32, 0.25, 0.27), vec3(0.48, 0.38, 0.40), pebbles);
        bank_col   = vec3(0.82, 0.48, 0.36);
        float oasis = smoothstep(0.32, 0.72, sin(wz * 0.05) * 0.5 + 0.5);
        vec3 sand = mix(vec3(0.78, 0.43, 0.32), vec3(0.91, 0.56, 0.42), sand_ripples * 0.6 + macro * 0.4);
        vec3 grass = mix(vec3(0.11, 0.46, 0.14), vec3(0.20, 0.62, 0.20), pebbles);
        outer_col = mix(sand, grass, oasis * smoothstep(4.8, 6.4, ax) * (1.0 - smoothstep(10.0, 13.0, ax)));
    } else if (u_biome == 1) {
        gravel_col = mix(vec3(0.22, 0.23, 0.26), vec3(0.36, 0.37, 0.40), pebbles);
        bank_col   = vec3(0.46, 0.47, 0.50);
        outer_col  = mix(vec3(0.18, 0.20, 0.23), vec3(0.26, 0.28, 0.31), macro);
    } else {
        gravel_col = mix(vec3(0.10, 0.10, 0.16), vec3(0.20, 0.18, 0.28), pebbles);
        bank_col   = vec3(0.22, 0.18, 0.34);
        outer_col  = mix(vec3(0.08, 0.09, 0.15), vec3(0.13, 0.14, 0.22), macro);
    }

    // Oil/grease center streak along each of the 3 tracks for authentic railway realism!
    float lane_dist = min(abs(x + 2.75), min(abs(x), abs(x - 2.75)));
    vec3 base = gravel_col * mix(0.68, 1.06, smoothstep(0.15, 0.95, lane_dist));

    float curb = smoothstep(4.25, 4.42, ax) * (1.0 - smoothstep(4.68, 4.85, ax));
    vec3 terrain = mix(base, outer_col, smoothstep(4.55, 5.15, ax));
    terrain = mix(terrain, bank_col * 1.08, curb);

    if (u_biome == 2 && curb > 0.15) {
        terrain += vec3(0.08, 0.78, 1.0) * curb * 0.85;
    }

    // Bump-perturbed terrain normal for crisp sunlit gravel & sand texture!
    float h_val = (ax < 4.6) ? pebbles * 0.8 : sand_ripples * 0.5;
    vec3 N = normalize(vec3(-dFdx(h_val) * 0.55, 1.0, -dFdy(h_val) * 0.55));

    vec3 lin_terrain = pow(clamp(terrain, 0.0, 1.5), vec3(2.2));
    float shadow = sample_shadow_fast(v_shadow_coord);
    float ndotl = max(dot(N, normalize(u_sun_dir)), 0.0);
    vec3 lit = lin_terrain * (pow(u_sky_horizon, vec3(2.2)) * 0.46 + u_sun_color * ndotl * shadow * 0.96);

    // Oncoming train headlight beams sweeping across the gravel & sleepers!
    vec4 hlights[2] = vec4[](u_headlight_0, u_headlight_1);
    for (int i = 0; i < 2; ++i) {
        if (hlights[i].w > 0.5) {
            vec3 to_l = hlights[i].xyz - v_world_pos;
            float d2 = dot(to_l, to_l);
            if (d2 < 520.0 && to_l.z < 1.5) {
                vec3 ldir = normalize(to_l);
                float cone = smoothstep(0.72, 0.97, dot(-ldir, vec3(0.0, -0.06, 1.0)));
                lit += lin_terrain * vec3(3.2, 2.7, 1.8) * cone / (1.0 + d2 * 0.038);
            }
        }
    }

    float dist = length(v_world_pos - u_cam_pos);
    float fog_f = 1.0 - exp(-pow(max(0.0, dist - 46.0) * u_fog_density, 1.75));
    lit = mix(lit, pow(u_fog_color, vec3(2.2)), clamp(fog_f, 0.0, 0.88));

    frag_color = vec4(lit, 1.0);
}
"""

# ---------------------------------------------------------------------------
# 4. PLAYER GROUND / TRAIN-ROOF CONTACT SHADOW DISC (Anchors runner cleanly!)
# ---------------------------------------------------------------------------
BLOB_SHADOW_VERT = (
    "#version 410 core\n"
    + CURVE_GLSL
    + """
layout(location = 0) in vec2 in_quad;

uniform mat4 u_vp;
uniform vec3 u_center;
uniform vec2 u_radii;

out vec2 v_uv;

void main() {
    vec3 wp = vec3(u_center.x + in_quad.x * u_radii.x, u_center.y, u_center.z + in_quad.y * u_radii.y);
    v_uv = in_quad;
    gl_Position = u_vp * vec4(apply_world_curve(wp), 1.0);
}
"""
)

BLOB_SHADOW_FRAG = """
#version 410 core
in vec2 v_uv;
uniform float u_strength;
out vec4 frag_color;

void main() {
    float r2 = dot(v_uv, v_uv);
    if (r2 > 1.0) discard;
    float alpha = pow(1.0 - r2, 1.85) * u_strength;
    frag_color = vec4(0.02, 0.01, 0.03, alpha);
}
"""

# ---------------------------------------------------------------------------
# 5. SKY DOME + SUN + MULTI-LAYER ATMOSPHERIC CLOUDS
# ---------------------------------------------------------------------------
SKY_VERT = """
#version 410 core
const vec2 POS[3] = vec2[](vec2(-1.0, -1.0), vec2(3.0, -1.0), vec2(-1.0, 3.0));
out vec2 v_ndc;
void main() {
    v_ndc = POS[gl_VertexID];
    gl_Position = vec4(v_ndc, 0.9999, 1.0);
}
"""

SKY_FRAG = """
#version 410 core
in vec2 v_ndc;

uniform mat4 u_inv_vp;
uniform vec3 u_cam_pos;
uniform vec3 u_sun_dir;
uniform vec3 u_sky_zenith;
uniform vec3 u_sky_mid;
uniform vec3 u_sky_horizon;
uniform float u_time;
uniform int u_biome;

out vec4 frag_color;

void main() {
    vec4 far_p = u_inv_vp * vec4(v_ndc, 1.0, 1.0);
    vec3 dir = normalize(far_p.xyz / far_p.w - u_cam_pos);

    float h = clamp(dir.y, -0.15, 1.0);
    vec3 z_lin = pow(u_sky_zenith, vec3(2.2));
    vec3 m_lin = pow(u_sky_mid, vec3(2.2));
    vec3 h_lin = pow(u_sky_horizon, vec3(2.2));
    vec3 sky = mix(h_lin, m_lin, smoothstep(-0.02, 0.28, h));
    sky = mix(sky, z_lin, smoothstep(0.24, 0.80, h));

    // Sun / Moon disc & Mie atmospheric scattering
    float sun_cos = max(dot(dir, normalize(u_sun_dir)), 0.0);
    sky += h_lin * pow(sun_cos, 5.0) * 0.52;
    sky += vec3(1.45, 0.95, 0.55) * pow(sun_cos, 64.0) * 1.30;
    sky += vec3(1.9, 1.65, 1.25) * smoothstep(0.9974, 0.9993, sun_cos) * 2.1;

    // Layered sunlit cirrus & cumulus bands
    vec2 cuv = dir.xz / max(dir.y + 0.18, 0.06);
    float c1 = sin(cuv.x * 1.6 + u_time * 0.025) * cos(cuv.y * 0.9 - u_time * 0.018);
    float c2 = sin(cuv.x * 3.7 - cuv.y * 1.8 + u_time * 0.04) * 0.5;
    float cloud = smoothstep(0.15, 0.85, c1 + c2) * smoothstep(0.03, 0.20, h) * (1.0 - smoothstep(0.42, 0.72, h));
    vec3 cloud_col = mix(h_lin * 1.25, vec3(1.35, 0.92, 0.72), pow(sun_cos, 3.0) * 0.6);
    sky = mix(sky, cloud_col, cloud * 0.28);

    frag_color = vec4(sky, 1.0);
}
"""

# ---------------------------------------------------------------------------
# 6. TRANSLUCENT ADDITIVE VOLUMETRIC SUNBEAMS & 3D PARTICLES
# ---------------------------------------------------------------------------
BEAM_VERT = (
    "#version 410 core\n"
    + CURVE_GLSL
    + """
layout(location = 0) in vec3 in_pos;
layout(location = 2) in vec3 in_color;
layout(location = 3) in vec3 in_uv_ao;

layout(location = 4) in vec4 i_pos_yaw;
layout(location = 5) in vec4 i_scale_pitch;
layout(location = 6) in vec4 i_col_roll;

uniform mat4 u_vp;

out vec3 v_col;
out float v_fade;

void main() {
    mat3 rot = rotation_yxz(i_pos_yaw.w, i_scale_pitch.w, i_col_roll.w);
    vec3 wp = rot * (in_pos * i_scale_pitch.xyz) + i_pos_yaw.xyz;
    vec3 curved = apply_world_curve(wp);
    v_col = in_color * i_col_roll.rgb;
    v_fade = in_uv_ao.z;
    gl_Position = u_vp * vec4(curved, 1.0);
}
"""
)

BEAM_FRAG = """
#version 410 core
in vec3 v_col;
in float v_fade;
out vec4 frag_color;
void main() {
    frag_color = vec4(v_col * v_fade * 0.20, v_fade * 0.15);
}
"""

PARTICLE_VERT = (
    "#version 410 core\n"
    + CURVE_GLSL
    + """
layout(location = 0) in vec2 in_quad;
layout(location = 1) in vec4 p_pos_size;
layout(location = 2) in vec4 p_col_alpha;
layout(location = 3) in vec4 p_vel_kind;

uniform mat4 u_vp;
uniform vec3 u_cam_right;
uniform vec3 u_cam_up;

out vec2 v_uv;
out vec4 v_col;
out float v_kind;

void main() {
    vec3 center = apply_world_curve(p_pos_size.xyz);
    float sz = p_pos_size.w;
    vec3 world = center + (u_cam_right * in_quad.x + u_cam_up * in_quad.y) * sz;
    v_uv = in_quad;
    v_col = p_col_alpha;
    v_kind = p_vel_kind.w;
    gl_Position = u_vp * vec4(world, 1.0);
}
"""
)

PARTICLE_FRAG = """
#version 410 core
in vec2 v_uv;
in vec4 v_col;
in float v_kind;
out vec4 frag_color;

void main() {
    float r2 = dot(v_uv, v_uv);
    if (r2 > 1.0) discard;
    float soft = pow(1.0 - r2, (v_kind > 0.5) ? 2.0 : 1.3);
    float boost = (v_kind > 0.5) ? 2.0 : 0.95;
    frag_color = vec4(v_col.rgb * boost, v_col.a * soft);
}
"""

# ---------------------------------------------------------------------------
# 7. POST-PROCESSING: BLOOM EXTRACT/BLUR + ACES FILMIC + SUBTLE FILM GRAIN
# ---------------------------------------------------------------------------
POST_VERT = """
#version 410 core
const vec2 POS[3] = vec2[](vec2(-1.0, -1.0), vec2(3.0, -1.0), vec2(-1.0, 3.0));
out vec2 v_uv;
void main() {
    vec2 p = POS[gl_VertexID];
    v_uv = p * 0.5 + 0.5;
    gl_Position = vec4(p, 0.0, 1.0);
}
"""

BLOOM_FRAG = """
#version 410 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform vec2 u_dir;
uniform int u_extract;
out vec4 frag_color;

void main() {
    if (u_extract == 1) {
        vec3 c = texture(u_tex, v_uv).rgb;
        float lum = dot(c, vec3(0.2126, 0.7152, 0.0722));
        float knee = smoothstep(1.05, 1.85, lum);
        frag_color = vec4(c * knee, 1.0);
        return;
    }
    const float w[5] = float[](0.227027, 0.1945946, 0.1216216, 0.054054, 0.016216);
    vec3 sum = texture(u_tex, v_uv).rgb * w[0];
    for (int i = 1; i < 5; ++i) {
        vec2 off = u_dir * float(i) * 1.4;
        sum += texture(u_tex, v_uv + off).rgb * w[i];
        sum += texture(u_tex, v_uv - off).rgb * w[i];
    }
    frag_color = vec4(sum, 1.0);
}
"""

COMPOSITE_FRAG = """
#version 410 core
in vec2 v_uv;
uniform sampler2D u_scene;
uniform sampler2D u_bloom;
uniform float u_speed_factor;
uniform float u_damage_flash;
uniform float u_time;

out vec4 frag_color;

vec3 aces_tonemap(vec3 x) {
    const float a = 2.51;
    const float b = 0.03;
    const float c = 2.43;
    const float d = 0.59;
    const float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

void main() {
    vec3 hdr = texture(u_scene, v_uv).rgb;
    vec3 bloom = texture(u_bloom, v_uv).rgb;
    vec3 col = hdr + bloom * 0.36;

    vec2 centered = v_uv * 2.0 - 1.0;
    float rad = length(centered);
    if (u_speed_factor > 0.05 && rad > 0.74) {
        float ang = atan(centered.y, centered.x);
        float streak = smoothstep(0.88, 0.995, sin(ang * 36.0 + u_time * 24.0));
        col += vec3(1.0, 0.94, 0.82) * streak * (rad - 0.74) * u_speed_factor * 0.45;
    }

    if (u_damage_flash > 0.01) {
        col = mix(col, vec3(1.25, 0.20, 0.10), smoothstep(0.45, 1.25, rad) * u_damage_flash * 0.55);
    }

    vec3 mapped = aces_tonemap(col * 1.08);
    float vig = 1.0 - smoothstep(0.65, 1.48, rad) * 0.24;
    mapped *= vig;

    // Gamma to sRGB + 1/255 dither to prevent sky banding
    mapped = pow(max(mapped, vec3(0.0)), vec3(1.0 / 2.2));
    float dither = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);
    mapped += (dither - 0.5) / 255.0;

    frag_color = vec4(mapped, 1.0);
}
"""

# ---------------------------------------------------------------------------
# 8. SNAPPY 2D GPU UI SPRITE/QUAD COMPOSITOR SHADER
# ---------------------------------------------------------------------------
UI_VERT = """
#version 410 core
layout(location = 0) in vec2 in_unit;
layout(location = 1) in vec4 i_rect;
layout(location = 2) in vec4 i_uv_rect;
layout(location = 3) in vec4 i_tint;

uniform vec2 u_screen_size;

out vec2 v_uv;
out vec4 v_tint;

void main() {
    vec2 px = i_rect.xy + in_unit * i_rect.zw;
    vec2 ndc = vec2(
        (px.x / u_screen_size.x) * 2.0 - 1.0,
        1.0 - (px.y / u_screen_size.y) * 2.0
    );
    v_uv = mix(i_uv_rect.xy, i_uv_rect.zw, in_unit);
    v_tint = i_tint;
    gl_Position = vec4(ndc, 0.0, 1.0);
}
"""

UI_FRAG = """
#version 410 core
in vec2 v_uv;
in vec4 v_tint;
uniform sampler2D u_ui_tex;
out vec4 frag_color;

void main() {
    vec4 tex = texture(u_ui_tex, v_uv);
    frag_color = tex * v_tint;
}
"""
