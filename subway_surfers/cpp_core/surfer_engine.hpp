#pragma once
#include <cstdint>

extern "C" {

// Game states
enum GameState : int32_t {
    STATE_MENU = 0,
    STATE_RUNNING = 1,
    STATE_PAUSED = 2,
    STATE_SAVE_ME = 3,
    STATE_GAME_OVER = 4
};

// Procedural PBR Material classes consumed by PBR_FRAG micro-bump & shading
enum MaterialClass : int32_t {
    MAT_PAINTED_METAL = 0,
    MAT_WOOD_TIMBER   = 1,
    MAT_CANYON_ROCK   = 2,
    MAT_STUCCO_BRICK  = 3,
    MAT_FOLIAGE       = 4,
    MAT_FABRIC_SKIN   = 5,
    MAT_BRUSHED_STEEL = 6
};

// Biomes
enum BiomeType : int32_t {
    BIOME_SUNSET_CANYON = 0,  // Saloon, Trade post, red rock mesas, cacti, sunbeams
    BIOME_URBAN_METRO   = 1,  // Brick yards, graffiti walls, steel bridges, city skyline
    BIOME_NEON_TOKYO    = 2   // Shinkansen, neon arches, sakura & cyber towers
};

// Mesh / Instance categories rendered via hardware instancing in OpenGL
enum MeshType : int32_t {
    MESH_TRAIN_PASSENGER    = 0,  // Sleek mint/teal passenger car (or biome variant)
    MESH_TRAIN_MOVING       = 1,  // Express oncoming train with bright headlights
    MESH_TRAIN_FREIGHT      = 2,  // Maroon corrugated freight boxcar
    MESH_CARGO_CRATE        = 3,  // Timber-framed cargo boxcar / crate (like right lane in ref)
    MESH_TRAIN_RAMP         = 4,  // Boarding ramp attached to front of train/crate
    MESH_BARRIER_LOW        = 5,  // Red/white chevron jump-over barricade
    MESH_BARRIER_HIGH       = 6,  // Tall red/white roll-under barricade
    MESH_SIGNAL_PILLAR      = 7,  // Center/trackside signal post or bumper
    MESH_ARCH_SALOON        = 8,  // Landmark overhead archway ("SALOON" / "METRO" / "TOKYO")
    MESH_BLDG_TRADE         = 9,  // Two-story frontier storefront ("TRADE" / station)
    MESH_BLDG_WATCHTOWER    = 10, // Wooden tower / mine trestle / urban signal tower
    MESH_PROP_CACTUS        = 11, // Saguaro cactus / metro street tree / sakura tree
    MESH_PROP_MESA_ROCK     = 12, // Towering canyon cliff / urban highrise block
    MESH_PROP_SPOTLIGHT     = 13, // Trackside floodlight / streetlamp post
    MESH_PROP_LIGHTBEAM     = 14, // Translucent additive volumetric sunbeam / spotlight cone
    MESH_PROP_SLEEPER       = 15, // Railroad wooden tie + steel rail segment
    MESH_COIN               = 16, // Spinning faceted star coin
    MESH_POWER_JETPACK      = 17, // Jetpack pickup
    MESH_POWER_MAGNET       = 18, // Coin Magnet pickup
    MESH_POWER_SNEAKERS     = 19, // Super Sneakers pickup
    MESH_POWER_MULTIPLIER   = 20, // 2x Star Multiplier pickup
    MESH_PICKUP_KEY         = 21, // Golden revival/unlock Key pickup
    MESH_PROP_TNT_BARREL    = 22, // Red TNT barrel / trackside detail crate
    MESH_COUNT              = 23
};

// Sound & UI event bitmask emitted per step so Python triggers crisp audio & snappy popups
enum EventFlags : uint32_t {
    EVT_NONE             = 0,
    EVT_COIN             = 1u << 0,
    EVT_LANE_SWITCH      = 1u << 1,
    EVT_JUMP             = 1u << 2,
    EVT_SUPER_JUMP       = 1u << 3,
    EVT_ROLL_SLAM        = 1u << 4,
    EVT_LAND_GROUND      = 1u << 5,
    EVT_LAND_ROOF        = 1u << 6,
    EVT_STUMBLE          = 1u << 7,
    EVT_CRASH            = 1u << 8,
    EVT_HOVERBOARD_ON    = 1u << 9,
    EVT_HOVERBOARD_BREAK = 1u << 10,
    EVT_POWERUP_JETPACK  = 1u << 11,
    EVT_POWERUP_MAGNET   = 1u << 12,
    EVT_POWERUP_SNEAKERS = 1u << 13,
    EVT_POWERUP_MULT     = 1u << 14,
    EVT_PICKUP_KEY       = 1u << 15,
    EVT_NEAR_MISS        = 1u << 16,
    EVT_MILESTONE        = 1u << 17,
    EVT_RUN_START        = 1u << 18,
    EVT_TRAIN_HORN       = 1u << 19
};

// GPU-ready packed instance data (16 floats = 64 bytes per instance, 16-byte aligned)
// Layout:
//   pos_x, pos_y, pos_z, yaw_rad,
//   scale_x, scale_y, scale_z, pitch_rad,
//   r, g, b, roll_rad,
//   metallic, roughness, emissive, variant_id
struct RenderInstance {
    float x, y, z, yaw;
    float sx, sy, sz, pitch;
    float r, g, b, roll;
    float metallic, roughness, emissive, variant;
};

// GPU-ready packed 3D particle data (12 floats = 48 bytes per particle)
struct RenderParticle {
    float x, y, z, size;
    float r, g, b, alpha;
    float vx, vy, vz, kind;
};

// Full telemetry snapshot read by Python renderer & UI each frame
struct EngineTelemetry {
    int32_t state;
    int32_t biome;
    uint32_t events;
    int32_t current_lane;
    int32_t prev_lane;

    // Player kinematics
    float player_x;
    float player_y;
    float player_z;
    float player_vy;
    float player_tilt_z;     // Banking roll when changing lanes
    float player_pitch_x;    // Forward lean / flip angle
    float player_yaw_y;      // Turn / hoverboard stance angle
    float support_y;         // Current floor or train roof height underneath player

    int32_t is_grounded;
    int32_t is_on_roof;
    int32_t is_rolling;
    float roll_progress;     // 0..1 during roll/slide
    float run_phase;         // Continuous stride phase (radians)
    float stumble_timer;     // >0 while recovering from stumble

    // Chaser (Inspector + Guard Dog)
    float chaser_x;
    float chaser_y;
    float chaser_z;          // >0 behind player; >16 means off-screen faded back
    float chaser_active;     // 0..1 visibility/urgency

    // Speed, Score, Economy
    float speed;             // Current forward speed (m/s)
    float distance;          // Distance run in meters
    int32_t score;
    int32_t run_coins;
    int32_t run_keys;
    int32_t base_multiplier;
    int32_t effective_multiplier;
    int32_t coin_combo;      // Rapid consecutive coin streak for rising audio pitch
    int32_t revives_used;

    // Active Powerup timers & normalized progress (0..1)
    float jetpack_time;
    float jetpack_ratio;
    float magnet_time;
    float magnet_ratio;
    float sneakers_time;
    float sneakers_ratio;
    float mult_time;
    float mult_ratio;
    float hoverboard_time;
    float hoverboard_ratio;
    float hoverboard_cooldown;
    int32_t hoverboard_active;
    float invuln_timer;

    // Camera targets computed with spring smoothing in C++
    float cam_x, cam_y, cam_z;
    float look_x, look_y, look_z;
    float cam_fov;
    float screen_shake;
    float world_time;

    // Dynamic oncoming train headlight positions (up to 2 nearest moving trains: x, y, z, intensity)
    float headlight_0[4];
    float headlight_1[4];

    // Counts in packed GPU buffers
    int32_t instance_count;
    int32_t particle_count;
    int32_t mesh_offsets[MESH_COUNT];
    int32_t mesh_counts[MESH_COUNT];
};

// Exported C API
void* engine_create();
void  engine_destroy(void* handle);
void  engine_configure_upgrades(void* handle, int32_t base_mult, float jetpack_dur, float magnet_dur, float sneakers_dur, float mult_dur, float board_dur);
void  engine_set_biome(void* handle, int32_t biome);
void  engine_reset_to_menu(void* handle);
void  engine_start_run(void* handle);
void  engine_revive_run(void* handle);
void  engine_end_run_gameover(void* handle);
void  engine_set_paused(void* handle, int32_t paused);

// Player actions (snappy input buffering included in C++!)
void  engine_action_left(void* handle);
void  engine_action_right(void* handle);
void  engine_action_jump(void* handle);
void  engine_action_roll(void* handle);
void  engine_action_hoverboard(void* handle);

// Advance simulation by dt seconds & pack sorted GPU instance buffers
void  engine_step(void* handle, float dt);

// Zero-copy buffer accessors
const EngineTelemetry* engine_get_telemetry(void* handle);
const RenderInstance*  engine_get_instances(void* handle);
const RenderParticle*  engine_get_particles(void* handle);

} // extern "C"
