#include "surfer_engine.hpp"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <random>
#include <vector>

namespace {

constexpr float LANE_WIDTH = 2.75f;
constexpr float LANE_X[3] = {-LANE_WIDTH, 0.0f, LANE_WIDTH};

constexpr float GRAVITY = -48.0f;
constexpr float JUMP_VEL = 17.4f;
constexpr float SUPER_JUMP_VEL = 24.6f;
constexpr float FAST_FALL_VEL = -42.0f;

constexpr float TRAIN_ROOF_Y = 3.12f;
constexpr float JETPACK_ALTITUDE = 10.6f;

constexpr int MAX_INSTANCES = 4096;
constexpr int MAX_PARTICLES = 3072;

inline float clampf(float v, float lo, float hi) {
    return v < lo ? lo : (v > hi ? hi : v);
}

inline float lerpf(float a, float b, float t) {
    return a + (b - a) * clampf(t, 0.0f, 1.0f);
}

inline float dampf(float a, float b, float lambda, float dt) {
    return lerpf(a, b, 1.0f - std::exp(-lambda * dt));
}

enum ObstacleKind : int {
    OBS_TRAIN_PASSENGER = 0,
    OBS_TRAIN_MOVING    = 1,
    OBS_TRAIN_FREIGHT   = 2,
    OBS_CARGO_CRATE     = 3,
    OBS_TRAIN_RAMP      = 4,
    OBS_BARRIER_LOW     = 5,
    OBS_BARRIER_HIGH    = 6,
    OBS_SIGNAL_PILLAR   = 7,
    OBS_ARCH_PILLARS    = 8   // Overhead landmark archway spanning tracks (side pillars outside lanes)
};

struct Obstacle {
    ObstacleKind kind;
    int lane;               // 0, 1, 2 (or 1 for full-span archways)
    float x;
    float z;                // Center Z in player-relative space (ahead is negative Z)
    float half_w;
    float half_len;
    float bottom_y;         // >0 for roll-under barriers
    float top_y;
    float move_speed;       // >0 for oncoming trains moving toward +Z faster than world
    int variant;
    bool horn_played;
    bool near_miss_awarded;
    bool active;
};

struct Collectible {
    int mesh_type;          // MESH_COIN, MESH_POWER_*, MESH_PICKUP_KEY
    int lane;
    float x, y, z;
    float base_y;
    float phase;
    bool magnetized;
    bool active;
};

struct SceneryProp {
    int mesh_type;
    float x, y, z;
    float sx, sy, sz;
    float yaw, pitch, roll;
    float r, g, b;
    float metallic, roughness, emissive;
    float variant;
};

struct Particle {
    float x, y, z;
    float vx, vy, vz;
    float r, g, b, a;
    float size;
    float age;
    float life;
    float gravity_scale;
    float kind;
};

class SurferEngine {
public:
    EngineTelemetry tel{};
    std::vector<RenderInstance> instances;
    std::vector<RenderParticle> render_particles;

    std::vector<Obstacle> obstacles;
    std::vector<Collectible> collectibles;
    std::vector<SceneryProp> scenery;
    std::vector<Particle> particles;

    std::mt19937 rng;

    // Upgrade configurations
    int32_t cfg_base_mult = 1;
    float cfg_jetpack_dur = 8.5f;
    float cfg_magnet_dur = 10.0f;
    float cfg_sneakers_dur = 10.0f;
    float cfg_mult_dur = 10.0f;
    float cfg_board_dur = 14.0f;

    // Internal simulation state
    float lane_vel_x = 0.0f;
    float jump_buffer = 0.0f;
    float roll_buffer = 0.0f;
    float coyote_timer = 0.0f;
    float roll_timer = 0.0f;
    float roll_duration = 0.56f;
    bool fast_fall_pending_roll = false;

    float coin_combo_timer = 0.0f;
    float step_dust_timer = 0.0f;
    float jetpack_trail_timer = 0.0f;
    float next_chunk_z = -40.0f;
    float next_scenery_z = 24.0f;
    float next_sleeper_z = 26.0f;
    int chunk_counter = 0;
    int next_milestone = 1000;
    double exact_distance = 0.0;
    double exact_score = 0.0;

    SurferEngine() : rng(20261206u) {
        instances.resize(MAX_INSTANCES);
        render_particles.resize(MAX_PARTICLES);
        obstacles.reserve(256);
        collectibles.reserve(768);
        scenery.reserve(1024);
        particles.reserve(MAX_PARTICLES);

        tel.biome = BIOME_SUNSET_CANYON;
        tel.base_multiplier = 1;
        tel.effective_multiplier = 1;
        reset_to_menu();
    }

    void emit_particle(
        float x, float y, float z,
        float vx, float vy, float vz,
        float r, float g, float b, float a,
        float size, float life, float grav = 1.0f, float kind = 0.0f
    ) {
        if ((int)particles.size() >= MAX_PARTICLES) return;
        Particle p{};
        p.x = x; p.y = y; p.z = z;
        p.vx = vx; p.vy = vy; p.vz = vz;
        p.r = r; p.g = g; p.b = b; p.a = a;
        p.size = size;
        p.age = 0.0f;
        p.life = std::max(0.05f, life);
        p.gravity_scale = grav;
        p.kind = kind;
        particles.push_back(p);
    }

    float rand_range(float lo, float hi) {
        std::uniform_real_distribution<float> dist(lo, hi);
        return dist(rng);
    }

    int rand_int(int lo, int hi) {
        std::uniform_int_distribution<int> dist(lo, hi);
        return dist(rng);
    }

    void spawn_burst(float x, float y, float z, int count, float r, float g, float b, float speed, float size, float kind = 0.0f) {
        for (int i = 0; i < count; ++i) {
            float ang = rand_range(0.0f, 6.2831853f);
            float elev = rand_range(-0.35f, 1.15f);
            float spd = speed * rand_range(0.4f, 1.25f);
            emit_particle(
                x + rand_range(-0.15f, 0.15f),
                y + rand_range(-0.1f, 0.2f),
                z + rand_range(-0.15f, 0.15f),
                std::cos(ang) * spd,
                 std::abs(elev) * spd + 1.5f,
                std::sin(ang) * spd,
                r, g, b, 1.0f,
                size * rand_range(0.75f, 1.35f),
                rand_range(0.28f, 0.65f),
                0.65f,
                kind
            );
        }
    }

    void clear_world_entities() {
        obstacles.clear();
        collectibles.clear();
        scenery.clear();
        particles.clear();
    }

    // Populates the iconic opening vista inspired directly by the Subway Surfers canyon screenshot!
    void build_opening_vista() {
        clear_world_entities();
        chunk_counter = 0;

        // 1. Railroad sleepers from Z = +26 to Z = -230
        next_sleeper_z = 26.0f;
        while (next_sleeper_z > -230.0f) {
            spawn_sleeper_row(next_sleeper_z);
            next_sleeper_z -= 1.65f;
        }

        // 2. Scenery canyon cliffs, cacti, buildings, spotlights from Z = +24 to Z = -230
        next_scenery_z = 24.0f;
        while (next_scenery_z > -230.0f) {
            spawn_scenery_slice(next_scenery_z, (next_scenery_z > -62.0f && next_scenery_z < -18.0f));
            next_scenery_z -= 12.0f;
        }

        // 3. Foreground signature setpiece (matches screenshot!)
        // Center lane: sleek passenger car directly under the runner so you start perched/running on top!
        add_obstacle(OBS_TRAIN_PASSENGER, 1, -3.5f, 15.0f, 0.0f, 0);
        // Left lane: parallel passenger car slightly offset with gleaming coin at front
        add_obstacle(OBS_TRAIN_PASSENGER, 0, 1.5f, 13.0f, 0.0f, 0);
        add_coin(0, LANE_X[0], TRAIN_ROOF_Y + 0.72f, -3.8f);

        // Right lane: maroon freight car + timber cargo crate right ahead with 3 roof coins!
        add_obstacle(OBS_TRAIN_FREIGHT, 2, 2.2f, 10.5f, 0.0f, 1);
        add_obstacle(OBS_CARGO_CRATE, 2, -10.5f, 12.5f, 0.0f, 0);
        add_coin(2, LANE_X[2], TRAIN_ROOF_Y + 0.72f, -6.5f);
        add_coin(2, LANE_X[2], TRAIN_ROOF_Y + 0.72f, -10.5f);
        add_coin(2, LANE_X[2], TRAIN_ROOF_Y + 0.72f, -14.5f);

        // Iconic Landmark Archway ("SALOON" / Biome Arch) at Z = -36!
        add_obstacle(OBS_ARCH_PILLARS, 1, -36.0f, 4.5f, 0.0f, 0);
        // Two low red/white striped barriers flanking left & right lanes under the Saloon gate!
        add_obstacle(OBS_BARRIER_LOW, 0, -35.0f, 1.1f, 0.0f, 0);
        add_obstacle(OBS_BARRIER_LOW, 2, -35.0f, 1.1f, 0.0f, 0);

        // Signature S-curve trail of gold coins snaking down the center track through the Saloon gate!
        for (int i = 0; i < 11; ++i) {
            float cz = -19.5f - i * 2.5f;
            float cx = std::sin(i * 0.42f) * 0.65f;
            float cy = (i < 2) ? lerpf(TRAIN_ROOF_Y + 0.6f, 0.78f, i * 0.5f) : 0.78f;
            add_coin(1, cx, cy, cz);
        }

        // Signature "TRADE" storefront on the right & Watchtower on the left near Z = -32
        add_landmark_pair(-32.0f);

        // Stream procedural gameplay chunks ahead from Z = -56 to Z = -225
        next_chunk_z = -56.0f;
        while (next_chunk_z > -225.0f) {
            spawn_next_track_chunk();
        }
    }

    void reset_to_menu() {
        int32_t keep_biome = tel.biome;
        std::memset(&tel, 0, sizeof(tel));
        tel.biome = keep_biome;
        tel.state = STATE_MENU;
        tel.base_multiplier = std::max(1, cfg_base_mult);
        tel.effective_multiplier = tel.base_multiplier;

        tel.current_lane = 1;
        tel.prev_lane = 1;
        tel.player_x = 0.0f;
        tel.player_y = TRAIN_ROOF_Y;
        tel.player_z = 0.0f;
        tel.support_y = TRAIN_ROOF_Y;
        tel.is_grounded = 1;
        tel.is_on_roof = 1;

        tel.chaser_x = -0.8f;
        tel.chaser_y = TRAIN_ROOF_Y;
        tel.chaser_z = 3.4f;
        tel.chaser_active = 0.65f;

        tel.speed = 0.0f;
        exact_distance = 0.0;
        exact_score = 0.0;
        next_milestone = 1000;

        // Stylish low-angle hero showcase camera on Menu!
        tel.cam_x = 2.15f;
        tel.cam_y = 4.55f;
        tel.cam_z = 5.45f;
        tel.look_x = -0.15f;
        tel.look_y = 3.85f;
        tel.look_z = -20.0f;
        tel.cam_fov = 56.0f;

        lane_vel_x = 0.0f;
        jump_buffer = 0.0f;
        roll_buffer = 0.0f;
        coyote_timer = 0.0f;
        roll_timer = 0.0f;
        fast_fall_pending_roll = false;

        build_opening_vista();
        pack_render_buffers();
    }

    void start_run() {
        build_opening_vista();
        tel.state = STATE_RUNNING;
        tel.events |= EVT_RUN_START;
        tel.base_multiplier = std::max(1, cfg_base_mult);
        tel.effective_multiplier = tel.base_multiplier;

        tel.current_lane = 1;
        tel.prev_lane = 1;
        tel.player_x = 0.0f;
        tel.player_y = TRAIN_ROOF_Y;
        tel.player_z = 0.0f;
        tel.player_vy = 0.0f;
        tel.player_tilt_z = 0.0f;
        tel.player_pitch_x = 0.0f;
        tel.player_yaw_y = 0.0f;
        tel.support_y = TRAIN_ROOF_Y;
        tel.is_grounded = 1;
        tel.is_on_roof = 1;
        tel.is_rolling = 0;
        tel.stumble_timer = 0.0f;

        // Inspector starts behind you; surges into frame on stumbles without blocking runner!
        tel.chaser_x = 0.0f;
        tel.chaser_y = TRAIN_ROOF_Y;
        tel.chaser_z = 3.95f;
        tel.chaser_active = 0.85f;

        tel.cam_x = 0.0f;
        tel.cam_y = TRAIN_ROOF_Y + 3.45f;
        tel.cam_z = 5.95f;
        tel.look_x = 0.0f;
        tel.look_y = TRAIN_ROOF_Y + 1.55f;
        tel.look_z = -22.0f;
        tel.cam_fov = 59.0f;

        tel.speed = 20.5f;
        exact_distance = 0.0;
        exact_score = 0.0;
        tel.score = 0;
        tel.run_coins = 0;
        tel.run_keys = 0;
        tel.coin_combo = 0;
        tel.revives_used = 0;
        next_milestone = 1000;

        tel.jetpack_time = 0.0f; tel.jetpack_ratio = 0.0f;
        tel.magnet_time = 0.0f; tel.magnet_ratio = 0.0f;
        tel.sneakers_time = 0.0f; tel.sneakers_ratio = 0.0f;
        tel.mult_time = 0.0f; tel.mult_ratio = 0.0f;
        tel.hoverboard_time = 0.0f; tel.hoverboard_ratio = 0.0f;
        tel.hoverboard_cooldown = 0.0f;
        tel.hoverboard_active = 0;
        tel.invuln_timer = 0.8f;

        lane_vel_x = 0.0f;
        jump_buffer = 0.0f;
        roll_buffer = 0.0f;
        coyote_timer = 0.0f;
        roll_timer = 0.0f;
        fast_fall_pending_roll = false;

        pack_render_buffers();
    }

    void revive_run() {
        if (tel.state != STATE_SAVE_ME && tel.state != STATE_GAME_OVER) return;
        tel.state = STATE_RUNNING;
        tel.revives_used += 1;
        tel.invuln_timer = 2.6f;
        tel.stumble_timer = 0.0f;
        tel.chaser_z = 8.5f;
        tel.chaser_active = 0.25f;
        tel.player_y = std::max(tel.player_y, 0.0f);
        tel.player_vy = 8.0f;
        tel.screen_shake = 0.45f;
        tel.events |= EVT_HOVERBOARD_BREAK;
        clear_nearby_obstacles(42.0f);
    }

    void clear_nearby_obstacles(float radius_z) {
        for (auto& obs : obstacles) {
            if (!obs.active) continue;
            if (obs.z > -radius_z && obs.z < 14.0f) {
                if (obs.kind != OBS_ARCH_PILLARS) {
                    spawn_burst(obs.x, 1.8f, obs.z, 14, 1.0f, 0.65f, 0.2f, 11.0f, 0.34f, 1.0f);
                    obs.active = false;
                }
            }
        }
    }

    void add_obstacle(ObstacleKind kind, int lane, float z_center, float length, float move_spd = 0.0f, int variant = 0) {
        Obstacle o{};
        o.kind = kind;
        o.lane = clampf(lane, 0, 2);
        o.x = (kind == OBS_ARCH_PILLARS) ? 0.0f : LANE_X[o.lane];
        o.z = z_center;
        o.half_len = length * 0.5f;
        o.move_speed = move_spd;
        o.variant = variant;
        o.horn_played = false;
        o.near_miss_awarded = false;
        o.active = true;

        switch (kind) {
            case OBS_TRAIN_PASSENGER:
            case OBS_TRAIN_MOVING:
            case OBS_TRAIN_FREIGHT:
            case OBS_CARGO_CRATE:
                o.half_w = 1.08f;
                o.bottom_y = 0.0f;
                o.top_y = TRAIN_ROOF_Y;
                break;
            case OBS_TRAIN_RAMP:
                o.half_w = 1.08f;
                o.bottom_y = 0.0f;
                o.top_y = TRAIN_ROOF_Y;
                break;
            case OBS_BARRIER_LOW:
                o.half_w = 1.04f;
                o.bottom_y = 0.0f;
                o.top_y = 1.18f;
                break;
            case OBS_BARRIER_HIGH:
                o.half_w = 1.06f;
                o.bottom_y = 1.32f; // Roll cleanly underneath!
                o.top_y = 2.85f;
                break;
            case OBS_SIGNAL_PILLAR:
                o.half_w = 0.58f;
                o.bottom_y = 0.0f;
                o.top_y = 3.55f;
                break;
            case OBS_ARCH_PILLARS:
                o.half_w = 5.5f;    // Purely visual landmark spanning outside the 3 lanes
                o.bottom_y = 5.4f;
                o.top_y = 8.6f;
                break;
        }
        obstacles.push_back(o);
    }

    void add_coin(int lane, float x, float y, float z) {
        Collectible c{};
        c.mesh_type = MESH_COIN;
        c.lane = lane;
        c.x = x;
        c.y = y;
        c.base_y = y;
        c.z = z;
        c.phase = z * 0.22f + lane * 0.9f;
        c.magnetized = false;
        c.active = true;
        collectibles.push_back(c);
    }

    void add_coin_line(int lane, float y, float z_start, int count, float spacing = 2.45f) {
        for (int i = 0; i < count; ++i) {
            add_coin(lane, LANE_X[lane], y, z_start - i * spacing);
        }
    }

    void add_coin_jump_arc(int lane, float base_y, float z_center, float peak_add = 2.35f, int count = 7, float span = 11.5f) {
        for (int i = 0; i < count; ++i) {
            float u = (count == 1) ? 0.0f : ((float)i / (float)(count - 1)) * 2.0f - 1.0f; // -1..+1
            float y = base_y + 0.75f + peak_add * (1.0f - u * u);
            float z = z_center - u * (span * 0.5f);
            add_coin(lane, LANE_X[lane], y, z);
        }
    }

    void add_powerup(int lane, float y, float z) {
        int roll = rand_int(0, 99);
        int mtype = MESH_POWER_MAGNET;
        if (roll < 26) mtype = MESH_POWER_MAGNET;
        else if (roll < 50) mtype = MESH_POWER_JETPACK;
        else if (roll < 74) mtype = MESH_POWER_SNEAKERS;
        else if (roll < 92) mtype = MESH_POWER_MULTIPLIER;
        else mtype = MESH_PICKUP_KEY;

        Collectible c{};
        c.mesh_type = mtype;
        c.lane = lane;
        c.x = LANE_X[lane];
        c.y = y;
        c.base_y = y;
        c.z = z;
        c.phase = 0.0f;
        c.magnetized = false;
        c.active = true;
        collectibles.push_back(c);
    }

    void spawn_sleeper_row(float z) {
        SceneryProp p{};
        p.mesh_type = MESH_PROP_SLEEPER;
        p.x = 0.0f; p.y = 0.0f; p.z = z;
        p.sx = 1.0f; p.sy = 1.0f; p.sz = 1.0f;
        p.r = 1.0f; p.g = 1.0f; p.b = 1.0f;
        p.metallic = 0.25f; p.roughness = 0.72f; p.emissive = 0.0f;
        scenery.push_back(p);
    }

    void add_landmark_pair(float z) {
        // Right side: "TRADE" two-story building + spotlight + cactus
        {
            SceneryProp b{};
            b.mesh_type = MESH_BLDG_TRADE;
            b.x = 9.4f; b.y = 0.0f; b.z = z;
            b.sx = 1.08f; b.sy = 1.08f; b.sz = 1.08f;
            b.yaw = -0.18f;
            b.r = 1.0f; b.g = 1.0f; b.b = 1.0f;
            b.metallic = 0.08f; b.roughness = 0.78f; b.emissive = 0.22f;
            scenery.push_back(b);
        }
        // Left side: Frontier Watchtower / Trestle Tower
        {
            SceneryProp t{};
            t.mesh_type = MESH_BLDG_WATCHTOWER;
            t.x = -9.2f; t.y = 0.0f; t.z = z - 2.5f;
            t.sx = 1.1f; t.sy = 1.15f; t.sz = 1.1f;
            t.yaw = 0.16f;
            t.r = 1.0f; t.g = 1.0f; t.b = 1.0f;
            t.metallic = 0.08f; t.roughness = 0.80f; t.emissive = 0.12f;
            scenery.push_back(t);
        }
        // Trackside floodlight + diagonal sunbeam/spotlight cone (just like top-right of screenshot!)
        {
            SceneryProp sp{};
            sp.mesh_type = MESH_PROP_SPOTLIGHT;
            sp.x = 5.35f; sp.y = 0.0f; sp.z = z + 5.0f;
            sp.sx = 1.0f; sp.sy = 1.0f; sp.sz = 1.0f;
            sp.yaw = -0.6f;
            sp.r = 1.0f; sp.g = 0.95f; sp.b = 0.85f;
            sp.metallic = 0.6f; sp.roughness = 0.35f; sp.emissive = 0.85f;
            scenery.push_back(sp);

            SceneryProp beam{};
            beam.mesh_type = MESH_PROP_LIGHTBEAM;
            beam.x = 6.5f; beam.y = 9.5f; beam.z = z - 4.0f;
            beam.sx = 5.2f; beam.sy = 14.5f; beam.sz = 4.0f;
            beam.roll = 0.58f;
            beam.r = 1.0f; beam.g = 0.88f; beam.b = 0.68f;
            beam.metallic = 0.0f; beam.roughness = 1.0f; beam.emissive = 1.0f;
            scenery.push_back(beam);
        }
    }

    void spawn_scenery_slice(float z, bool skip_foreground_buildings = false) {
        // Outer massive Canyon Mesas / Urban Highrises framing left & right skyline
        for (int side = -1; side <= 1; side += 2) {
            SceneryProp cliff{};
            cliff.mesh_type = MESH_PROP_MESA_ROCK;
            cliff.x = side * rand_range(17.5f, 24.0f);
            cliff.y = -0.4f;
            cliff.z = z + rand_range(-3.0f, 3.0f);
            cliff.sx = rand_range(5.5f, 9.5f);
            cliff.sy = rand_range(12.0f, 24.0f);
            cliff.sz = rand_range(6.5f, 10.5f);
            cliff.yaw = rand_range(-0.4f, 0.4f);
            cliff.r = rand_range(0.92f, 1.06f);
            cliff.g = rand_range(0.90f, 1.04f);
            cliff.b = rand_range(0.92f, 1.05f);
            cliff.metallic = 0.05f;
            cliff.roughness = 0.88f;
            cliff.emissive = 0.05f;
            scenery.push_back(cliff);

            // Mid-ground cacti / trees & trackside props
            if (rand_int(0, 100) < 78) {
                SceneryProp veg{};
                veg.mesh_type = MESH_PROP_CACTUS;
                veg.x = side * rand_range(5.4f, 8.2f);
                veg.y = 0.0f;
                veg.z = z + rand_range(-4.5f, 4.5f);
                float sc = rand_range(0.82f, 1.32f);
                veg.sx = sc; veg.sy = sc * rand_range(0.9f, 1.25f); veg.sz = sc;
                veg.yaw = rand_range(0.0f, 6.28f);
                veg.r = 1.0f; veg.g = 1.0f; veg.b = 1.0f;
                veg.metallic = 0.05f; veg.roughness = 0.78f; veg.emissive = 0.0f;
                scenery.push_back(veg);
            }

            if (rand_int(0, 100) < 42) {
                SceneryProp brl{};
                brl.mesh_type = MESH_PROP_TNT_BARREL;
                brl.x = side * rand_range(4.85f, 6.2f);
                brl.y = 0.0f;
                brl.z = z + rand_range(-5.0f, 5.0f);
                brl.sx = 1.0f; brl.sy = 1.0f; brl.sz = 1.0f;
                brl.yaw = rand_range(0.0f, 3.14f);
                brl.r = 1.0f; brl.g = 1.0f; brl.b = 1.0f;
                brl.metallic = 0.15f; brl.roughness = 0.68f;
                scenery.push_back(brl);
            }
        }

        // Periodic Trackside Buildings ("TRADE", Watchtowers, Spotlights, Sunbeams)
        if (!skip_foreground_buildings && rand_int(0, 100) < 55) {
            int side = (rand_int(0, 1) == 0) ? 1 : -1;
            SceneryProp b{};
            b.mesh_type = (rand_int(0, 100) < 55) ? MESH_BLDG_TRADE : MESH_BLDG_WATCHTOWER;
            b.x = side * rand_range(9.2f, 10.6f);
            b.y = 0.0f;
            b.z = z;
            float s = rand_range(0.95f, 1.15f);
            b.sx = s; b.sy = s; b.sz = s;
            b.yaw = (side > 0) ? -1.5708f * 0.12f : 3.14159f + 0.12f;
            if (side < 0 && b.mesh_type == MESH_BLDG_TRADE) b.yaw = 3.05f;
            b.r = 1.0f; b.g = 1.0f; b.b = 1.0f;
            b.metallic = 0.08f; b.roughness = 0.78f; b.emissive = 0.24f;
            scenery.push_back(b);

            if (rand_int(0, 100) < 58) {
                SceneryProp sp{};
                sp.mesh_type = MESH_PROP_SPOTLIGHT;
                sp.x = side * 5.25f;
                sp.y = 0.0f;
                sp.z = z + 4.2f;
                sp.sx = 1.0f; sp.sy = 1.0f; sp.sz = 1.0f;
                sp.yaw = (side > 0) ? -2.4f : -0.7f;
                sp.r = 1.0f; sp.g = 0.95f; sp.b = 0.85f;
                sp.metallic = 0.6f; sp.roughness = 0.35f; sp.emissive = 0.85f;
                scenery.push_back(sp);

                SceneryProp beam{};
                beam.mesh_type = MESH_PROP_LIGHTBEAM;
                beam.x = side * 5.8f;
                beam.y = 9.2f;
                beam.z = z - 2.0f;
                beam.sx = 4.8f; beam.sy = 14.0f; beam.sz = 3.8f;
                beam.roll = side * 0.56f;
                beam.r = 1.0f; beam.g = 0.88f; beam.b = 0.68f;
                beam.metallic = 0.0f; beam.roughness = 1.0f; beam.emissive = 1.0f;
                scenery.push_back(beam);
            }
        }
    }

    // Generates fair, varied, exhilarating Subway Surfers obstacle & coin chunks!
    void spawn_next_track_chunk() {
        int pattern = chunk_counter % 7;
        if (chunk_counter > 2) {
            pattern = rand_int(0, 6);
        }
        ++chunk_counter;

        float z0 = next_chunk_z;
        float chunk_len = 38.0f;

        if (pattern == 0) {
            // PATTERN 0: Ramp Convoy Roof-Surfing + Crate Hop!
            int ramp_lane = rand_int(0, 2);
            int adj_lane = (ramp_lane == 1) ? (rand_int(0, 1) * 2) : 1;
            int free_lane = 3 - ramp_lane - adj_lane;

            // Ramp at front of train!
            add_obstacle(OBS_TRAIN_RAMP, ramp_lane, z0 - 3.2f, 6.2f, 0.0f, 0);
            add_obstacle(OBS_TRAIN_PASSENGER, ramp_lane, z0 - 13.8f, 14.8f, 0.0f, 0);
            add_obstacle(OBS_TRAIN_FREIGHT, ramp_lane, z0 - 29.0f, 14.2f, 0.0f, 1);

            // Adjacent parallel cargo crates & train to leap across on the roofs!
            add_obstacle(OBS_CARGO_CRATE, adj_lane, z0 - 18.0f, 13.0f, 0.0f, 0);
            add_obstacle(OBS_TRAIN_PASSENGER, adj_lane, z0 - 33.5f, 14.5f, 0.0f, 0);

            // Ground-level barriers in the third lane for non-roof runners
            add_obstacle(OBS_BARRIER_LOW, free_lane, z0 - 10.0f, 1.1f);
            add_obstacle(OBS_BARRIER_HIGH, free_lane, z0 - 24.5f, 1.2f);
            add_coin_jump_arc(free_lane, 0.0f, z0 - 10.0f, 2.2f, 5, 9.0f);

            // Roof coin ribbon + Power-up at the end of the roof run!
            for (int i = 0; i < 4; ++i) {
                add_coin(ramp_lane, LANE_X[ramp_lane], TRAIN_ROOF_Y + 0.72f, z0 - 8.0f - i * 2.8f);
            }
            for (int i = 0; i < 5; ++i) {
                add_coin(adj_lane, LANE_X[adj_lane], TRAIN_ROOF_Y + 0.72f, z0 - 20.0f - i * 2.8f);
            }
            if (rand_int(0, 100) < 68) {
                add_powerup(adj_lane, TRAIN_ROOF_Y + 0.95f, z0 - 36.0f);
            }
            chunk_len = 45.0f;
        }
        else if (pattern == 1) {
            // PATTERN 1: Landmark Saloon / Metro Archway + Barrier Slalom
            add_obstacle(OBS_ARCH_PILLARS, 1, z0 - 16.0f, 4.5f, 0.0f, 0);
            int open_lane = rand_int(0, 2);
            for (int l = 0; l < 3; ++l) {
                if (l == open_lane) {
                    add_coin_line(l, 0.78f, z0 - 7.0f, 7, 2.4f);
                } else if (rand_int(0, 1) == 0) {
                    add_obstacle(OBS_BARRIER_LOW, l, z0 - 15.5f, 1.1f);
                    add_coin_jump_arc(l, 0.0f, z0 - 15.5f, 2.25f, 5, 9.5f);
                } else {
                    add_obstacle(OBS_BARRIER_HIGH, l, z0 - 15.5f, 1.2f);
                    add_coin_line(l, 0.55f, z0 - 12.0f, 4, 2.2f);
                }
            }
            // Staggered freight car after the archway
            int post_lane = open_lane;
            add_obstacle(OBS_CARGO_CRATE, post_lane, z0 - 30.0f, 12.5f);
            int alt_lane = (open_lane + 1) % 3;
            add_coin_line(alt_lane, 0.78f, z0 - 25.0f, 5, 2.4f);
            chunk_len = 40.0f;
        }
        else if (pattern == 2) {
            // PATTERN 2: Express Oncoming Moving Train Rush!
            int mov_lane = rand_int(0, 2);
            int safe_lane = (mov_lane + 1 + rand_int(0, 1)) % 3;
            int third_lane = 3 - mov_lane - safe_lane;

            float train_spd = 17.5f + std::min(12.0f, tel.speed * 0.35f);
            add_obstacle(OBS_TRAIN_MOVING, mov_lane, z0 - 24.0f, 16.0f, train_spd, 0);

            add_obstacle(OBS_TRAIN_FREIGHT, third_lane, z0 - 14.0f, 14.0f, 0.0f, 1);
            add_obstacle(OBS_BARRIER_LOW, safe_lane, z0 - 12.0f, 1.1f);
            add_obstacle(OBS_BARRIER_HIGH, safe_lane, z0 - 26.0f, 1.2f);

            add_coin_jump_arc(safe_lane, 0.0f, z0 - 12.0f, 2.3f, 6, 10.0f);
            add_coin_line(safe_lane, 0.58f, z0 - 23.0f, 4, 2.1f);
            if (rand_int(0, 100) < 48) {
                add_powerup(safe_lane, 0.95f, z0 - 33.0f);
            }
            chunk_len = 40.0f;
        }
        else if (pattern == 3) {
            // PATTERN 3: Triple-Blocked Yard with Boarding Ramp (True Subway Surfers Classic!)
            int ramp_lane = rand_int(0, 2);
            for (int l = 0; l < 3; ++l) {
                if (l == ramp_lane) {
                    add_obstacle(OBS_TRAIN_RAMP, l, z0 - 4.0f, 6.2f, 0.0f, 0);
                    add_obstacle(OBS_CARGO_CRATE, l, z0 - 14.0f, 13.5f, 0.0f, 0);
                    add_obstacle(OBS_TRAIN_PASSENGER, l, z0 - 30.0f, 15.0f, 0.0f, 0);
                } else {
                    ObstacleKind k = (l % 2 == 0) ? OBS_TRAIN_FREIGHT : OBS_TRAIN_PASSENGER;
                    add_obstacle(k, l, z0 - 13.5f, 14.5f, 0.0f, l);
                    add_obstacle(OBS_CARGO_CRATE, l, z0 - 31.0f, 13.5f, 0.0f, 0);
                }
            }
            // Diagonal coin ribbon across the 3 train roofs!
            for (int i = 0; i < 10; ++i) {
                float u = (float)i / 9.0f;
                float lx = lerpf(LANE_X[ramp_lane], LANE_X[(ramp_lane + 2) % 3], u);
                add_coin(1, lx, TRAIN_ROOF_Y + 0.72f, z0 - 9.0f - i * 3.0f);
            }
            add_powerup((ramp_lane + 2) % 3, TRAIN_ROOF_Y + 0.98f, z0 - 37.5f);
            chunk_len = 44.0f;
        }
        else if (pattern == 4) {
            // PATTERN 4: Fast Parkour Barrier Gymnastics (Jump -> Roll -> Signal Weave)
            for (int row = 0; row < 3; ++row) {
                float rz = z0 - 8.0f - row * 11.0f;
                int clear_or_jump = (row + chunk_counter) % 3;
                for (int l = 0; l < 3; ++l) {
                    if (l == clear_or_jump) {
                        add_obstacle(OBS_BARRIER_LOW, l, rz, 1.1f);
                        add_coin_jump_arc(l, 0.0f, rz, 2.3f, 5, 8.8f);
                    } else if (l == (clear_or_jump + 1) % 3) {
                        add_obstacle(OBS_BARRIER_HIGH, l, rz, 1.2f);
                        add_coin_line(l, 0.55f, rz + 2.2f, 3, 2.2f);
                    } else {
                        add_obstacle(OBS_SIGNAL_PILLAR, l, rz, 1.1f);
                    }
                }
            }
            chunk_len = 38.0f;
        }
        else if (pattern == 5) {
            // PATTERN 5: Dual Express Staggered Crossfire
            int l1 = rand_int(0, 2);
            int l2 = (l1 + 1) % 3;
            int safe = 3 - l1 - l2;
            float spd = 19.0f + std::min(12.0f, tel.speed * 0.3f);

            add_obstacle(OBS_TRAIN_MOVING, l1, z0 - 15.0f, 15.0f, spd, 0);
            add_obstacle(OBS_TRAIN_MOVING, l2, z0 - 34.0f, 15.0f, spd, 0);
            add_obstacle(OBS_BARRIER_LOW, safe, z0 - 18.0f, 1.1f);

            add_coin_jump_arc(safe, 0.0f, z0 - 18.0f, 2.3f, 7, 11.0f);
            add_coin_line(l1, 0.78f, z0 - 28.0f, 5, 2.3f);
            chunk_len = 42.0f;
        }
        else {
            // PATTERN 6: Freight Yard + Roof Gap Jump + Saloon Gate Finale
            int ramp_l = rand_int(0, 2);
            int other_l = (ramp_l + 1) % 3;
            add_obstacle(OBS_TRAIN_RAMP, ramp_l, z0 - 3.5f, 6.0f);
            add_obstacle(OBS_CARGO_CRATE, ramp_l, z0 - 13.0f, 12.5f);
            // Roof gap of 6.5m -> leap onto next passenger car!
            add_obstacle(OBS_TRAIN_PASSENGER, ramp_l, z0 - 32.5f, 14.0f);
            add_coin_jump_arc(ramp_l, TRAIN_ROOF_Y, z0 - 22.5f, 2.1f, 5, 8.5f);

            add_obstacle(OBS_TRAIN_FREIGHT, other_l, z0 - 20.0f, 15.0f, 0.0f, 1);
            add_obstacle(OBS_ARCH_PILLARS, 1, z0 - 42.0f, 4.5f);
            if (rand_int(0, 100) < 55) {
                add_powerup(ramp_l, TRAIN_ROOF_Y + 0.98f, z0 - 34.5f);
            }
            chunk_len = 47.0f;
        }

        // If Jetpack is active or about to be active, also sprinkle sky coins at JETPACK_ALTITUDE!
        if (tel.jetpack_time > 0.1f) {
            spawn_jetpack_sky_coins(z0, chunk_len);
        }

        next_chunk_z -= chunk_len;
    }

    void spawn_jetpack_sky_coins(float z_start, float length) {
        int steps = (int)(length / 2.6f);
        for (int i = 0; i < steps; ++i) {
            float cz = z_start - i * 2.6f;
            int lane = (int)std::round(1.0f + std::sin(cz * 0.09f));
            lane = (int)clampf((float)lane, 0.0f, 2.0f);
            add_coin(lane, LANE_X[lane], JETPACK_ALTITUDE + 0.25f, cz);
        }
    }

    void trigger_stumble(bool bounce_back_lane) {
        if (tel.invuln_timer > 0.0f || tel.jetpack_time > 0.0f) return;

        if (bounce_back_lane && tel.current_lane != tel.prev_lane) {
            int tmp = tel.current_lane;
            tel.current_lane = tel.prev_lane;
            tel.prev_lane = tmp;
        }

        // Hoverboard absorbs stumbles cleanly with spark burst
        if (tel.hoverboard_active) {
            tel.events |= EVT_STUMBLE;
            tel.screen_shake = 0.28f;
            spawn_burst(tel.player_x, tel.player_y + 0.4f, 0.0f, 14, 0.2f, 0.9f, 1.0f, 7.0f, 0.2f);
            tel.invuln_timer = 0.45f;
            return;
        }

        // Second stumble while Inspector is right on your heels -> Caught!
        if (tel.stumble_timer > 0.15f && tel.chaser_z < 3.6f) {
            trigger_crash();
            return;
        }

        tel.stumble_timer = 4.5f;
        tel.chaser_z = 2.25f;
        tel.chaser_active = 1.0f;
        tel.screen_shake = 0.42f;
        tel.invuln_timer = 0.38f;
        tel.events |= EVT_STUMBLE;
        spawn_burst(tel.player_x, tel.player_y + 0.8f, 0.0f, 12, 1.0f, 0.8f, 0.35f, 6.0f, 0.22f);
    }

    void trigger_crash() {
        if (tel.invuln_timer > 0.0f || tel.jetpack_time > 0.0f) return;

        // Hoverboard Shield Save!
        if (tel.hoverboard_active) {
            tel.hoverboard_active = 0;
            tel.hoverboard_time = 0.0f;
            tel.hoverboard_ratio = 0.0f;
            tel.hoverboard_cooldown = 4.0f;
            tel.invuln_timer = 2.0f;
            tel.player_vy = 10.5f;
            tel.screen_shake = 0.72f;
            tel.events |= EVT_HOVERBOARD_BREAK;
            spawn_burst(tel.player_x, tel.player_y + 1.0f, 0.0f, 45, 0.25f, 0.95f, 1.0f, 15.0f, 0.36f, 1.0f);
            clear_nearby_obstacles(36.0f);
            return;
        }

        tel.events |= EVT_CRASH;
        tel.screen_shake = 0.95f;
        tel.chaser_z = 1.35f;
        tel.chaser_active = 1.0f;
        spawn_burst(tel.player_x, tel.player_y + 1.1f, -0.5f, 40, 1.0f, 0.45f, 0.2f, 13.0f, 0.32f, 1.0f);

        // Enter Save-Me prompt first (or Game Over if already revived twice)
        tel.state = (tel.revives_used < 2) ? STATE_SAVE_ME : STATE_GAME_OVER;
    }

    void action_left() {
        if (tel.state != STATE_RUNNING) return;
        if (tel.current_lane > 0) {
            tel.prev_lane = tel.current_lane;
            tel.current_lane -= 1;
            tel.events |= EVT_LANE_SWITCH;
            spawn_burst(tel.player_x, tel.player_y + 0.2f, 0.0f, 6, 0.95f, 0.85f, 0.72f, 4.2f, 0.18f);
        }
    }

    void action_right() {
        if (tel.state != STATE_RUNNING) return;
        if (tel.current_lane < 2) {
            tel.prev_lane = tel.current_lane;
            tel.current_lane += 1;
            tel.events |= EVT_LANE_SWITCH;
            spawn_burst(tel.player_x, tel.player_y + 0.2f, 0.0f, 6, 0.95f, 0.85f, 0.72f, 4.2f, 0.18f);
        }
    }

    void action_jump() {
        if (tel.state != STATE_RUNNING || tel.jetpack_time > 0.0f) return;
        jump_buffer = 0.15f;
    }

    void action_roll() {
        if (tel.state != STATE_RUNNING || tel.jetpack_time > 0.0f) return;
        roll_buffer = 0.15f;
    }

    void action_hoverboard() {
        if (tel.state != STATE_RUNNING || tel.jetpack_time > 0.0f) return;
        if (!tel.hoverboard_active && tel.hoverboard_cooldown <= 0.0f) {
            tel.hoverboard_active = 1;
            tel.hoverboard_time = cfg_board_dur;
            tel.hoverboard_ratio = 1.0f;
            tel.events |= EVT_HOVERBOARD_ON;
            spawn_burst(tel.player_x, tel.player_y + 0.3f, 0.0f, 22, 0.2f, 0.95f, 1.0f, 8.5f, 0.26f, 1.0f);
        }
    }

    // Evaluates support floor height at (px, pz = 0) and resolves obstacle collisions
    float compute_support_and_collisions(float prev_y, float dt) {
        float support = 0.0f;
        const float player_half_w = 0.48f;
        const float player_half_z = 0.45f;
        const float player_height = tel.is_rolling ? 1.02f : 2.05f;

        for (auto& obs : obstacles) {
            if (!obs.active || obs.kind == OBS_ARCH_PILLARS) continue;

            float z_min = obs.z - obs.half_len;
            float z_max = obs.z + obs.half_len;

            // Trigger oncoming express train horn when approaching!
            if (obs.kind == OBS_TRAIN_MOVING && !obs.horn_played && obs.z > -54.0f && obs.z < -20.0f) {
                obs.horn_played = true;
                tel.events |= EVT_TRAIN_HORN;
            }

            // Near-miss bonus if player dodges out of an oncoming moving train's lane right before impact!
            if (obs.kind == OBS_TRAIN_MOVING && !obs.near_miss_awarded &&
                obs.z > -11.0f && obs.z < 1.0f &&
                std::abs(tel.player_x - obs.x) > (obs.half_w + player_half_w) &&
                std::abs(tel.player_x - obs.x) < (LANE_WIDTH + 0.5f) &&
                tel.prev_lane == obs.lane) {
                obs.near_miss_awarded = true;
                exact_score += 150.0 * tel.effective_multiplier;
                tel.events |= EVT_NEAR_MISS;
            }

            bool overlap_x = std::abs(tel.player_x - obs.x) < (obs.half_w + player_half_w);
            bool overlap_z = (z_max > -player_half_z) && (z_min < player_half_z);

            if (!overlap_x || !overlap_z) continue;
            if (tel.jetpack_time > 0.0f) continue;

            // Case 1: Boarding Ramp — smoothly elevates player onto train roof!
            if (obs.kind == OBS_TRAIN_RAMP) {
                // Front of ramp (toward player at +Z) is z_max (y=0); back of ramp (toward train at -Z) is z_min (y=TRAIN_ROOF_Y)
                float t = clampf((z_max - 0.0f) / std::max(0.1f, (z_max - z_min)), 0.0f, 1.0f);
                float ramp_y = lerpf(0.0f, TRAIN_ROOF_Y, t);
                support = std::max(support, ramp_y);
                if (tel.player_y < ramp_y) {
                    tel.player_y = ramp_y;
                    if (tel.player_vy < 0.0f) tel.player_vy = 0.0f;
                }
                continue;
            }

            // Case 2: Solid Trains & Cargo Crates (walkable roofs!)
            if (obs.kind == OBS_TRAIN_PASSENGER || obs.kind == OBS_TRAIN_MOVING ||
                obs.kind == OBS_TRAIN_FREIGHT || obs.kind == OBS_CARGO_CRATE) {

                // Forgiving ledge-snap if player's feet are near or above roof height!
                float snap_threshold = obs.top_y - (tel.player_vy <= 2.0f ? 0.62f : 0.38f);
                if (prev_y >= snap_threshold || tel.player_y >= snap_threshold) {
                    support = std::max(support, obs.top_y);
                    continue;
                }

                // Side-swipe vs Frontal collision check!
                // If the front face of the train (z_max) was ALREADY past the front of the player (-player_half_z + 0.55f),
                // then the player switched lanes sideways into the side of the train -> STUMBLE & bounce back!
                float prev_z_max = z_max - (tel.speed + obs.move_speed) * dt;
                bool was_already_alongside = (prev_z_max > -player_half_z + 0.35f) && (std::abs(tel.player_x - LANE_X[tel.current_lane]) > 0.22f);
                if (was_already_alongside) {
                    trigger_stumble(true);
                } else {
                    trigger_crash();
                }
                continue;
            }

            // Case 3: Low Jump-Over Barricade
            if (obs.kind == OBS_BARRIER_LOW) {
                if (tel.player_y >= obs.top_y - 0.18f) {
                    continue; // Clean jump over!
                }
                if (tel.player_y >= obs.top_y - 0.52f) {
                    // Grazed top bar with ankles -> Stumble instead of instant death!
                    obs.active = false;
                    trigger_stumble(false);
                } else {
                    trigger_crash();
                }
                continue;
            }

            // Case 4: High Roll-Under Barricade
            if (obs.kind == OBS_BARRIER_HIGH) {
                float p_top = tel.player_y + player_height;
                if (p_top <= obs.bottom_y + 0.18f) {
                    continue; // Rolled cleanly underneath!
                }
                if (tel.player_y >= obs.top_y - 0.22f) {
                    continue; // Super-jumped completely over the top!
                }
                trigger_crash();
                continue;
            }

            // Case 5: Tall Signal Pillar
            if (obs.kind == OBS_SIGNAL_PILLAR) {
                if (tel.player_y >= obs.top_y - 0.2f) continue;
                if (std::abs(tel.player_x - obs.x) > obs.half_w + 0.15f) {
                    trigger_stumble(true);
                } else {
                    trigger_crash();
                }
            }
        }

        return support;
    }

    void update_powerups(float dt) {
        if (tel.hoverboard_cooldown > 0.0f) {
            tel.hoverboard_cooldown = std::max(0.0f, tel.hoverboard_cooldown - dt);
        }
        if (tel.invuln_timer > 0.0f) {
            tel.invuln_timer = std::max(0.0f, tel.invuln_timer - dt);
        }
        if (tel.stumble_timer > 0.0f) {
            tel.stumble_timer = std::max(0.0f, tel.stumble_timer - dt);
        }
        if (coin_combo_timer > 0.0f) {
            coin_combo_timer -= dt;
            if (coin_combo_timer <= 0.0f) tel.coin_combo = 0;
        }

        if (tel.jetpack_time > 0.0f) {
            tel.jetpack_time = std::max(0.0f, tel.jetpack_time - dt);
            tel.jetpack_ratio = tel.jetpack_time / std::max(0.1f, cfg_jetpack_dur);
            if (tel.jetpack_time <= 0.0f) {
                tel.invuln_timer = std::max(tel.invuln_timer, 1.8f); // Safe descent grace!
            }
        }
        if (tel.magnet_time > 0.0f) {
            tel.magnet_time = std::max(0.0f, tel.magnet_time - dt);
            tel.magnet_ratio = tel.magnet_time / std::max(0.1f, cfg_magnet_dur);
        }
        if (tel.sneakers_time > 0.0f) {
            tel.sneakers_time = std::max(0.0f, tel.sneakers_time - dt);
            tel.sneakers_ratio = tel.sneakers_time / std::max(0.1f, cfg_sneakers_dur);
        }
        if (tel.mult_time > 0.0f) {
            tel.mult_time = std::max(0.0f, tel.mult_time - dt);
            tel.mult_ratio = tel.mult_time / std::max(0.1f, cfg_mult_dur);
        }
        if (tel.hoverboard_active) {
            tel.hoverboard_time = std::max(0.0f, tel.hoverboard_time - dt);
            tel.hoverboard_ratio = tel.hoverboard_time / std::max(0.1f, cfg_board_dur);
            if (tel.hoverboard_time <= 0.0f) {
                tel.hoverboard_active = 0;
                tel.hoverboard_cooldown = 2.0f;
            }
        }

        tel.effective_multiplier = tel.base_multiplier * (tel.mult_time > 0.0f ? 2 : 1);
    }

    void update_collectibles(float dt, float world_dz) {
        for (auto& c : collectibles) {
            if (!c.active) continue;
            c.z += world_dz;
            c.phase += dt * 4.4f;

            // Coin Magnet attraction across all 3 lanes & elevations!
            bool attract = (c.mesh_type == MESH_COIN) &&
                           (tel.magnet_time > 0.0f || (tel.jetpack_time > 0.0f && std::abs(c.y - tel.player_y) < 3.5f)) &&
                           (c.z > -24.0f && c.z < 3.5f);

            if (attract) {
                c.magnetized = true;
            }
            if (c.magnetized) {
                float pull = 18.5f * dt;
                c.x = lerpf(c.x, tel.player_x, clampf(pull, 0.0f, 1.0f));
                c.y = lerpf(c.y, tel.player_y + 1.05f, clampf(pull, 0.0f, 1.0f));
                c.z = lerpf(c.z, 0.0f, clampf(pull * 0.85f, 0.0f, 1.0f));
            } else {
                c.y = c.base_y + std::sin(c.phase) * 0.10f;
            }

            // Pickup check
            float dx = c.x - tel.player_x;
            float dy = c.y - (tel.player_y + 1.0f);
            float dz = c.z - 0.0f;
            if (dx * dx + dy * dy * 0.55f + dz * dz < 1.55f) {
                c.active = false;
                if (c.mesh_type == MESH_COIN) {
                    tel.run_coins += 1;
                    tel.coin_combo = std::min(16, tel.coin_combo + 1);
                    coin_combo_timer = 0.85f;
                    exact_score += 15.0 * tel.effective_multiplier;
                    tel.events |= EVT_COIN;
                    spawn_burst(c.x, c.y, c.z, 7, 1.0f, 0.86f, 0.18f, 5.5f, 0.19f, 2.0f);
                }
                else if (c.mesh_type == MESH_POWER_JETPACK) {
                    tel.jetpack_time = cfg_jetpack_dur;
                    tel.jetpack_ratio = 1.0f;
                    tel.is_rolling = 0;
                    tel.events |= EVT_POWERUP_JETPACK;
                    spawn_burst(c.x, c.y, c.z, 26, 1.0f, 0.45f, 0.15f, 10.0f, 0.30f, 1.0f);
                    // Populate immediate sky coins ahead!
                    spawn_jetpack_sky_coins(-10.0f, 160.0f);
                }
                else if (c.mesh_type == MESH_POWER_MAGNET) {
                    tel.magnet_time = cfg_magnet_dur;
                    tel.magnet_ratio = 1.0f;
                    tel.events |= EVT_POWERUP_MAGNET;
                    spawn_burst(c.x, c.y, c.z, 20, 1.0f, 0.25f, 0.45f, 8.5f, 0.26f, 1.0f);
                }
                else if (c.mesh_type == MESH_POWER_SNEAKERS) {
                    tel.sneakers_time = cfg_sneakers_dur;
                    tel.sneakers_ratio = 1.0f;
                    tel.events |= EVT_POWERUP_SNEAKERS;
                    spawn_burst(c.x, c.y, c.z, 20, 0.25f, 1.0f, 0.35f, 8.5f, 0.26f, 1.0f);
                }
                else if (c.mesh_type == MESH_POWER_MULTIPLIER) {
                    tel.mult_time = cfg_mult_dur;
                    tel.mult_ratio = 1.0f;
                    tel.events |= EVT_POWERUP_MULT;
                    spawn_burst(c.x, c.y, c.z, 20, 1.0f, 0.85f, 0.15f, 8.5f, 0.26f, 2.0f);
                }
                else if (c.mesh_type == MESH_PICKUP_KEY) {
                    tel.run_keys += 1;
                    tel.events |= EVT_PICKUP_KEY;
                    spawn_burst(c.x, c.y, c.z, 24, 0.35f, 0.95f, 1.0f, 9.0f, 0.28f, 2.0f);
                }
            }
        }

        collectibles.erase(
            std::remove_if(collectibles.begin(), collectibles.end(),
                [](const Collectible& c) { return !c.active || c.z > 24.0f; }),
            collectibles.end()
        );
    }

    void update_particles(float dt, float world_dz) {
        for (auto& p : particles) {
            p.age += dt;
            p.x += p.vx * dt;
            p.y += p.vy * dt;
            p.z += p.vz * dt + world_dz * 0.65f;
            p.vy += (GRAVITY * 0.38f * p.gravity_scale) * dt;
        }
        particles.erase(
            std::remove_if(particles.begin(), particles.end(),
                [](const Particle& p) { return p.age >= p.life || p.z > 24.0f; }),
            particles.end()
        );
    }

    void step(float raw_dt) {
        tel.events = EVT_NONE;
        float dt = clampf(raw_dt, 0.0005f, 0.05f);
        tel.world_time += dt;

        if (tel.state == STATE_PAUSED) {
            pack_render_buffers();
            return;
        }

        if (tel.state == STATE_MENU) {
            // Subtle idle groove & slow coin bobbing on the live 3D Title Screen!
            tel.run_phase += dt * 3.2f;
            for (auto& c : collectibles) {
                c.phase += dt * 3.2f;
                c.y = c.base_y + std::sin(c.phase) * 0.10f;
            }
            float orbit = std::sin(tel.world_time * 0.45f);
            tel.cam_x = dampf(tel.cam_x, 2.05f + orbit * 0.45f, 4.0f, dt);
            tel.cam_y = dampf(tel.cam_y, 4.55f + std::cos(tel.world_time * 0.35f) * 0.15f, 4.0f, dt);
            tel.cam_z = dampf(tel.cam_z, 5.55f, 4.0f, dt);
            tel.look_x = dampf(tel.look_x, -0.20f, 4.0f, dt);
            tel.look_y = dampf(tel.look_y, 3.80f, 4.0f, dt);
            tel.look_z = dampf(tel.look_z, -22.0f, 4.0f, dt);
            tel.cam_fov = dampf(tel.cam_fov, 56.0f, 4.0f, dt);
            update_particles(dt, 0.0f);
            pack_render_buffers();
            return;
        }

        if (tel.state == STATE_SAVE_ME || tel.state == STATE_GAME_OVER) {
            tel.screen_shake = dampf(tel.screen_shake, 0.0f, 7.0f, dt);
            tel.cam_x = dampf(tel.cam_x, tel.player_x * 0.65f + 0.9f, 5.0f, dt);
            tel.cam_y = dampf(tel.cam_y, tel.player_y + 4.2f, 5.0f, dt);
            tel.cam_z = dampf(tel.cam_z, 7.8f, 5.0f, dt);
            update_particles(dt, 0.0f);
            pack_render_buffers();
            return;
        }

        // === ACTIVE GAMEPLAY (STATE_RUNNING) ===
        update_powerups(dt);

        // Smooth speed ramp (20.5 m/s -> 38.5 m/s, plus +35% rush during Jetpack!)
        float base_spd = std::min(38.5f, 20.5f + (float)(exact_distance * 0.0042));
        float target_spd = (tel.jetpack_time > 0.0f) ? (base_spd * 1.38f) : base_spd;
        tel.speed = dampf(tel.speed, target_spd, 4.5f, dt);

        float world_dz = tel.speed * dt;
        exact_distance += world_dz;
        exact_score += world_dz * 1.45 * tel.effective_multiplier;
        tel.distance = (float)exact_distance;
        tel.score = (int32_t)exact_score;

        if (tel.score >= next_milestone) {
            tel.events |= EVT_MILESTONE;
            next_milestone += 2500;
        }

        // Advance world obstacles, sleepers, scenery
        for (auto& obs : obstacles) {
            if (!obs.active) continue;
            obs.z += (tel.speed + obs.move_speed) * dt;
        }
        obstacles.erase(
            std::remove_if(obstacles.begin(), obstacles.end(),
                [](const Obstacle& o) { return !o.active || o.z - o.half_len > 26.0f; }),
            obstacles.end()
        );

        for (auto& sc : scenery) {
            sc.z += world_dz;
        }
        scenery.erase(
            std::remove_if(scenery.begin(), scenery.end(),
                [](const SceneryProp& s) { return s.z > 28.0f; }),
            scenery.end()
        );

        next_chunk_z += world_dz;
        while (next_chunk_z > -225.0f) {
            spawn_next_track_chunk();
        }

        next_sleeper_z += world_dz;
        while (next_sleeper_z > -230.0f) {
            spawn_sleeper_row(next_sleeper_z);
            next_sleeper_z -= 1.65f;
        }

        next_scenery_z += world_dz;
        while (next_scenery_z > -230.0f) {
            spawn_scenery_slice(next_scenery_z, false);
            next_scenery_z -= 12.0f;
        }

        // === SNAPPY LATERAL LANE SWITCHING ===
        float target_x = LANE_X[tel.current_lane];
        float dx = target_x - tel.player_x;
        // Critically damped high-omega spring for ultra-crisp ~115ms lane snap!
        float omega = 24.5f;
        float accel_x = omega * omega * dx - 2.0f * omega * lane_vel_x;
        lane_vel_x += accel_x * dt;
        tel.player_x += lane_vel_x * dt;
        if (std::abs(target_x - tel.player_x) < 0.008f && std::abs(lane_vel_x) < 0.08f) {
            tel.player_x = target_x;
            lane_vel_x = 0.0f;
        }
        tel.player_tilt_z = dampf(tel.player_tilt_z, clampf(-lane_vel_x * 0.032f, -0.42f, 0.42f), 18.0f, dt);

        // === VERTICAL KINEMATICS, JUMP BUFFER, ROLLSLAM & ROOF SURFING ===
        if (jump_buffer > 0.0f) jump_buffer = std::max(0.0f, jump_buffer - dt);
        if (roll_buffer > 0.0f) roll_buffer = std::max(0.0f, roll_buffer - dt);

        float prev_y = tel.player_y;

        if (tel.jetpack_time > 0.0f) {
            // Superhero Jetpack flight!
            tel.is_grounded = 0;
            tel.is_on_roof = 0;
            tel.is_rolling = 0;
            tel.player_vy = 0.0f;
            tel.player_y = dampf(tel.player_y, JETPACK_ALTITUDE + std::sin(tel.world_time * 5.0f) * 0.22f, 6.5f, dt);
            tel.player_pitch_x = dampf(tel.player_pitch_x, 1.18f, 10.0f, dt);
            tel.player_yaw_y = dampf(tel.player_yaw_y, 0.0f, 10.0f, dt);
            tel.support_y = 0.0f;

            jetpack_trail_timer += dt;
            if (jetpack_trail_timer >= 0.016f) {
                jetpack_trail_timer = 0.0f;
                // Dual neon paint/fire exhaust plumes!
                emit_particle(tel.player_x - 0.22f, tel.player_y + 0.65f, 0.65f,
                    rand_range(-0.6f, 0.6f), rand_range(-1.2f, 0.4f), 9.0f,
                    1.0f, 0.42f, 0.12f, 0.95f, 0.34f, 0.42f, 0.0f, 1.0f);
                emit_particle(tel.player_x + 0.22f, tel.player_y + 0.65f, 0.65f,
                    rand_range(-0.6f, 0.6f), rand_range(-1.2f, 0.4f), 9.0f,
                    0.20f, 0.88f, 1.0f, 0.95f, 0.34f, 0.42f, 0.0f, 1.0f);
            }
        } else {
            // Apply Roll / Fast-Fall input buffer
            if (roll_buffer > 0.0f) {
                roll_buffer = 0.0f;
                if (!tel.is_grounded) {
                    tel.player_vy = FAST_FALL_VEL;
                    fast_fall_pending_roll = true;
                    tel.events |= EVT_ROLL_SLAM;
                } else {
                    tel.is_rolling = 1;
                    roll_timer = roll_duration;
                    tel.events |= EVT_ROLL_SLAM;
                    spawn_burst(tel.player_x, tel.player_y + 0.15f, 0.0f, 8, 0.92f, 0.82f, 0.68f, 4.5f, 0.20f);
                }
            }

            // Apply Jump input buffer (allows jumping out of roll & coyote-time roof jumps!)
            if (jump_buffer > 0.0f && (tel.is_grounded || coyote_timer > 0.0f)) {
                jump_buffer = 0.0f;
                coyote_timer = 0.0f;
                tel.is_grounded = 0;
                tel.is_rolling = 0;
                fast_fall_pending_roll = false;
                bool super_j = (tel.sneakers_time > 0.0f);
                tel.player_vy = super_j ? SUPER_JUMP_VEL : JUMP_VEL;
                tel.events |= super_j ? EVT_SUPER_JUMP : EVT_JUMP;
                spawn_burst(tel.player_x, tel.player_y + 0.1f, 0.0f, super_j ? 16 : 9,
                    super_j ? 0.35f : 0.95f, super_j ? 1.0f : 0.86f, super_j ? 0.45f : 0.72f,
                    5.5f, 0.22f);
            }

            // Integrate gravity
            tel.player_vy += GRAVITY * dt;
            tel.player_y += tel.player_vy * dt;

            // Compute support height (ground or train roof/ramp) & resolve collisions!
            float support = compute_support_and_collisions(prev_y, dt);
            tel.support_y = support;

            if (tel.state == STATE_RUNNING) {
                if (tel.player_y <= support + 0.02f && tel.player_vy <= 0.0f) {
                    bool was_airborne = (tel.is_grounded == 0);
                    tel.player_y = support;
                    tel.player_vy = 0.0f;
                    tel.is_grounded = 1;
                    tel.is_on_roof = (support > 1.5f) ? 1 : 0;
                    coyote_timer = 0.11f;

                    if (was_airborne) {
                        tel.events |= tel.is_on_roof ? EVT_LAND_ROOF : EVT_LAND_GROUND;
                        if (fast_fall_pending_roll) {
                            fast_fall_pending_roll = false;
                            tel.is_rolling = 1;
                            roll_timer = roll_duration;
                            tel.screen_shake = std::max(tel.screen_shake, 0.24f);
                            spawn_burst(tel.player_x, tel.player_y + 0.12f, 0.0f, 14, 0.98f, 0.85f, 0.65f, 6.8f, 0.24f);
                        } else {
                            spawn_burst(tel.player_x, tel.player_y + 0.1f, 0.0f, 6, 0.92f, 0.82f, 0.70f, 3.8f, 0.17f);
                        }
                    }
                } else {
                    tel.is_grounded = 0;
                    tel.is_on_roof = 0;
                    if (coyote_timer > 0.0f) coyote_timer = std::max(0.0f, coyote_timer - dt);
                }

                // Update parkour roll timer
                if (tel.is_rolling) {
                    roll_timer -= dt;
                    tel.roll_progress = 1.0f - clampf(roll_timer / roll_duration, 0.0f, 1.0f);
                    if (roll_timer <= 0.0f) {
                        tel.is_rolling = 0;
                        tel.roll_progress = 0.0f;
                    }
                } else {
                    tel.roll_progress = 0.0f;
                }

                // Dynamic stride phase, pitch & hoverboard stance
                tel.run_phase += dt * (tel.speed * 0.68f);
                float target_pitch = tel.is_grounded ? 0.10f : clampf(-tel.player_vy * 0.018f, -0.35f, 0.35f);
                tel.player_pitch_x = dampf(tel.player_pitch_x, target_pitch, 12.0f, dt);
                float target_yaw = tel.hoverboard_active ? 0.52f : (lane_vel_x * -0.014f);
                tel.player_yaw_y = dampf(tel.player_yaw_y, target_yaw, 14.0f, dt);

                // Footstep dust or hoverboard plasma trail
                step_dust_timer += dt;
                if (tel.is_grounded && step_dust_timer >= 0.085f) {
                    step_dust_timer = 0.0f;
                    if (tel.hoverboard_active) {
                        emit_particle(tel.player_x + rand_range(-0.22f, 0.22f), tel.player_y + 0.14f, 0.45f,
                            rand_range(-0.6f, 0.6f), rand_range(0.1f, 0.7f), 4.5f,
                            0.2f, 0.95f, 1.0f, 0.85f, 0.22f, 0.30f, 0.0f, 1.0f);
                    } else if (!tel.is_on_roof) {
                        emit_particle(tel.player_x + rand_range(-0.18f, 0.18f), 0.10f, 0.35f,
                            rand_range(-0.7f, 0.7f), rand_range(0.6f, 1.6f), 2.8f,
                            0.88f, 0.74f, 0.58f, 0.58f, 0.17f, 0.36f, 0.2f, 0.0f);
                    }
                }
            }
        }

        // Subtle sunlit atmospheric dust motes drifting across the tracks
        if (rand_int(0, 100) < 28) {
            emit_particle(
                rand_range(-7.5f, 7.5f), rand_range(0.8f, 7.5f), rand_range(-42.0f, -6.0f),
                rand_range(-0.4f, 0.4f), rand_range(-0.15f, 0.35f), rand_range(-1.0f, 1.0f),
                1.0f, 0.92f, 0.72f, 0.42f, rand_range(0.06f, 0.13f), rand_range(0.9f, 1.8f), 0.0f, 1.0f
            );
        }

        // === UPDATE CHASER (Inspector & Guard Dog) ===
        float target_chaser_z = (tel.stumble_timer > 0.0f) ? 2.65f : ((exact_distance < 45.0) ? 4.15f : 16.5f);
        tel.chaser_z = dampf(tel.chaser_z, target_chaser_z, (target_chaser_z < tel.chaser_z) ? 9.0f : 1.15f, dt);
        tel.chaser_x = dampf(tel.chaser_x, tel.player_x - 0.35f, 8.5f, dt);
        tel.chaser_y = dampf(tel.chaser_y, tel.support_y, 10.0f, dt);
        tel.chaser_active = clampf((13.0f - tel.chaser_z) / 10.5f, 0.0f, 1.0f);

        // === UPDATE COLLECTIBLES & PARTICLES ===
        update_collectibles(dt, world_dz);
        update_particles(dt, world_dz);

        // === DYNAMIC SUBWAY SURFERS CAMERA RIG ===
        tel.screen_shake = dampf(tel.screen_shake, 0.0f, 9.5f, dt);
        float shake_x = (tel.screen_shake > 0.005f) ? std::sin(tel.world_time * 57.0f) * tel.screen_shake * 0.38f : 0.0f;
        float shake_y = (tel.screen_shake > 0.005f) ? std::cos(tel.world_time * 69.0f) * tel.screen_shake * 0.32f : 0.0f;

        float cam_target_x = tel.player_x * 0.65f + shake_x;
        float cam_base_y = (tel.jetpack_time > 0.0f) ? (tel.player_y + 3.2f)
                         : (lerpf(tel.support_y, tel.player_y, 0.45f) + 3.55f);
        float cam_target_y = cam_base_y + shake_y;
        float cam_target_z = (tel.jetpack_time > 0.0f) ? 7.8f : 5.95f;

        tel.cam_x = dampf(tel.cam_x, cam_target_x, 11.0f, dt);
        tel.cam_y = dampf(tel.cam_y, cam_target_y, 8.2f, dt);
        tel.cam_z = dampf(tel.cam_z, cam_target_z, 7.5f, dt);

        tel.look_x = dampf(tel.look_x, tel.player_x * 0.38f, 11.5f, dt);
        tel.look_y = dampf(tel.look_y, (tel.jetpack_time > 0.0f ? tel.player_y - 0.6f : tel.support_y + 1.55f), 8.8f, dt);
        tel.look_z = dampf(tel.look_z, -22.0f, 8.5f, dt);

        float speed_fov = 59.0f + clampf((tel.speed - 20.5f) * 0.42f, 0.0f, 9.0f) + (tel.jetpack_time > 0.0f ? 6.5f : 0.0f);
        tel.cam_fov = dampf(tel.cam_fov, speed_fov, 5.5f, dt);

        pack_render_buffers();
    }

    // Packs all active entities bucketed by MeshType into contiguous GPU instance array!
    void pack_render_buffers() {
        std::vector<RenderInstance> buckets[MESH_COUNT];
        for (int m = 0; m < MESH_COUNT; ++m) {
            buckets[m].reserve(128);
        }

        // 1. Scenery & Sleepers (assign physical material IDs so PBR_FRAG renders real grain & bump!)
        for (const auto& s : scenery) {
            if (s.mesh_type < 0 || s.mesh_type >= MESH_COUNT) continue;
            RenderInstance ri{};
            ri.x = s.x; ri.y = s.y; ri.z = s.z; ri.yaw = s.yaw;
            ri.sx = s.sx; ri.sy = s.sy; ri.sz = s.sz; ri.pitch = s.pitch;
            ri.r = s.r; ri.g = s.g; ri.b = s.b; ri.roll = s.roll;
            ri.metallic = s.metallic; ri.roughness = s.roughness;
            ri.emissive = s.emissive;

            float mat_cls = (float)MAT_PAINTED_METAL;
            if (s.mesh_type == MESH_PROP_MESA_ROCK) {
                mat_cls = (tel.biome == BIOME_SUNSET_CANYON) ? (float)MAT_CANYON_ROCK : (float)MAT_STUCCO_BRICK;
                ri.roughness = 0.90f; ri.metallic = 0.02f;
            } else if (s.mesh_type == MESH_BLDG_TRADE) {
                mat_cls = (float)MAT_STUCCO_BRICK;
                ri.roughness = 0.86f; ri.metallic = 0.04f;
            } else if (s.mesh_type == MESH_BLDG_WATCHTOWER) {
                mat_cls = (float)MAT_WOOD_TIMBER;
                ri.roughness = 0.84f; ri.metallic = 0.04f;
            } else if (s.mesh_type == MESH_PROP_CACTUS) {
                mat_cls = (float)MAT_FOLIAGE;
                ri.roughness = 0.76f; ri.metallic = 0.02f;
            } else if (s.mesh_type == MESH_PROP_SLEEPER) {
                mat_cls = (float)MAT_BRUSHED_STEEL;
                ri.roughness = 0.38f; ri.metallic = 0.52f;
            } else if (s.mesh_type == MESH_PROP_TNT_BARREL) {
                mat_cls = (float)MAT_WOOD_TIMBER;
                ri.roughness = 0.72f;
            }
            ri.variant = mat_cls;
            buckets[s.mesh_type].push_back(ri);
        }

        // Reset oncoming train dynamic headlights
        tel.headlight_0[3] = 0.0f;
        tel.headlight_1[3] = 0.0f;
        int hl_slot = 0;

        // 2. Obstacles (Trains, Crates, Ramps, Barriers, Archways)
        for (const auto& o : obstacles) {
            if (!o.active) continue;
            RenderInstance ri{};
            ri.x = o.x; ri.y = 0.0f; ri.z = o.z; ri.yaw = 0.0f;
            ri.sx = 1.0f; ri.sy = 1.0f; ri.sz = 1.0f; ri.pitch = 0.0f;
            ri.r = 1.0f; ri.g = 1.0f; ri.b = 1.0f; ri.roll = 0.0f;
            ri.metallic = 0.25f; ri.roughness = 0.44f; ri.emissive = 0.0f;
            ri.variant = (float)MAT_PAINTED_METAL;

            int mtype = MESH_TRAIN_PASSENGER;
            switch (o.kind) {
                case OBS_TRAIN_PASSENGER:
                    mtype = MESH_TRAIN_PASSENGER;
                    ri.sz = (o.half_len * 2.0f) / 14.5f;
                    ri.metallic = 0.32f; ri.roughness = 0.38f; ri.emissive = 0.10f;
                    ri.variant = (float)MAT_PAINTED_METAL;
                    break;
                case OBS_TRAIN_MOVING:
                    mtype = MESH_TRAIN_MOVING;
                    ri.sz = (o.half_len * 2.0f) / 14.5f;
                    ri.metallic = 0.42f; ri.roughness = 0.30f; ri.emissive = 0.55f;
                    ri.variant = (float)MAT_PAINTED_METAL;
                    if (o.z > -75.0f && o.z < 8.0f && hl_slot < 2) {
                        float* dst = (hl_slot == 0) ? tel.headlight_0 : tel.headlight_1;
                        dst[0] = o.x;
                        dst[1] = 1.35f;
                        dst[2] = o.z + o.half_len + 3.2f;
                        dst[3] = 1.0f;
                        ++hl_slot;
                    }
                    break;
                case OBS_TRAIN_FREIGHT:
                    mtype = MESH_TRAIN_FREIGHT;
                    ri.sz = (o.half_len * 2.0f) / 14.0f;
                    ri.metallic = 0.38f; ri.roughness = 0.58f;
                    ri.variant = (float)MAT_PAINTED_METAL;
                    break;
                case OBS_CARGO_CRATE:
                    mtype = MESH_CARGO_CRATE;
                    ri.sz = (o.half_len * 2.0f) / 13.0f;
                    ri.metallic = 0.04f; ri.roughness = 0.82f;
                    ri.variant = (float)MAT_WOOD_TIMBER;
                    break;
                case OBS_TRAIN_RAMP:
                    mtype = MESH_TRAIN_RAMP;
                    ri.sz = (o.half_len * 2.0f) / 6.2f;
                    ri.metallic = 0.08f; ri.roughness = 0.74f;
                    ri.variant = (float)MAT_WOOD_TIMBER;
                    break;
                case OBS_BARRIER_LOW:
                    mtype = MESH_BARRIER_LOW;
                    ri.metallic = 0.14f; ri.roughness = 0.62f;
                    ri.variant = (float)MAT_WOOD_TIMBER;
                    break;
                case OBS_BARRIER_HIGH:
                    mtype = MESH_BARRIER_HIGH;
                    ri.metallic = 0.16f; ri.roughness = 0.60f;
                    ri.variant = (float)MAT_WOOD_TIMBER;
                    break;
                case OBS_SIGNAL_PILLAR:
                    mtype = MESH_SIGNAL_PILLAR;
                    ri.metallic = 0.55f; ri.roughness = 0.38f; ri.emissive = 0.45f;
                    ri.variant = (float)MAT_BRUSHED_STEEL;
                    break;
                case OBS_ARCH_PILLARS:
                    mtype = MESH_ARCH_SALOON;
                    ri.metallic = 0.05f; ri.roughness = 0.84f; ri.emissive = 0.18f;
                    ri.variant = (float)MAT_WOOD_TIMBER;
                    break;
            }
            buckets[mtype].push_back(ri);
        }

        // 3. Collectibles (Spinning Gold Coins & Power-Ups!)
        for (const auto& c : collectibles) {
            if (!c.active || c.mesh_type < 0 || c.mesh_type >= MESH_COUNT) continue;
            RenderInstance ri{};
            ri.x = c.x; ri.y = c.y; ri.z = c.z;
            ri.yaw = c.phase * 0.85f;
            ri.sx = 1.0f; ri.sy = 1.0f; ri.sz = 1.0f;
            ri.r = 1.0f; ri.g = 1.0f; ri.b = 1.0f;
            ri.variant = (float)MAT_BRUSHED_STEEL;
            if (c.mesh_type == MESH_COIN) {
                ri.metallic = 0.92f; ri.roughness = 0.18f; ri.emissive = 0.28f;
            } else {
                ri.metallic = 0.55f; ri.roughness = 0.26f; ri.emissive = 0.52f;
                ri.pitch = std::sin(c.phase * 0.7f) * 0.18f;
            }
            buckets[c.mesh_type].push_back(ri);
        }

        // Flatten into contiguous GPU instance buffer
        int cursor = 0;
        for (int m = 0; m < MESH_COUNT; ++m) {
            tel.mesh_offsets[m] = cursor;
            int cnt = 0;
            for (const auto& item : buckets[m]) {
                if (cursor >= MAX_INSTANCES) break;
                instances[cursor++] = item;
                ++cnt;
            }
            tel.mesh_counts[m] = cnt;
        }
        tel.instance_count = cursor;

        // Pack active particles
        int pcursor = 0;
        for (const auto& p : particles) {
            if (pcursor >= MAX_PARTICLES) break;
            float u = clampf(p.age / p.life, 0.0f, 1.0f);
            RenderParticle rp{};
            rp.x = p.x; rp.y = p.y; rp.z = p.z;
            rp.size = p.size * (1.0f - u * 0.55f);
            rp.r = p.r; rp.g = p.g; rp.b = p.b;
            rp.alpha = p.a * (1.0f - u * u);
            rp.vx = p.vx; rp.vy = p.vy; rp.vz = p.vz;
            rp.kind = p.kind;
            render_particles[pcursor++] = rp;
        }
        tel.particle_count = pcursor;
    }
};

} // namespace

extern "C" {

void* engine_create() {
    return new SurferEngine();
}

void engine_destroy(void* handle) {
    delete static_cast<SurferEngine*>(handle);
}

void engine_configure_upgrades(void* handle, int32_t base_mult, float jetpack_dur, float magnet_dur, float sneakers_dur, float mult_dur, float board_dur) {
    auto* eng = static_cast<SurferEngine*>(handle);
    eng->cfg_base_mult = std::max(1, base_mult);
    eng->cfg_jetpack_dur = jetpack_dur;
    eng->cfg_magnet_dur = magnet_dur;
    eng->cfg_sneakers_dur = sneakers_dur;
    eng->cfg_mult_dur = mult_dur;
    eng->cfg_board_dur = board_dur;
    eng->tel.base_multiplier = eng->cfg_base_mult;
    eng->tel.effective_multiplier = eng->cfg_base_mult * (eng->tel.mult_time > 0.0f ? 2 : 1);
}

void engine_set_biome(void* handle, int32_t biome) {
    auto* eng = static_cast<SurferEngine*>(handle);
    eng->tel.biome = (int32_t)clampf((float)biome, 0.0f, 2.0f);
    eng->pack_render_buffers();
}

void engine_reset_to_menu(void* handle) {
    static_cast<SurferEngine*>(handle)->reset_to_menu();
}

void engine_start_run(void* handle) {
    static_cast<SurferEngine*>(handle)->start_run();
}

void engine_revive_run(void* handle) {
    static_cast<SurferEngine*>(handle)->revive_run();
}

void engine_end_run_gameover(void* handle) {
    static_cast<SurferEngine*>(handle)->tel.state = STATE_GAME_OVER;
}

void engine_set_paused(void* handle, int32_t paused) {
    auto* eng = static_cast<SurferEngine*>(handle);
    if (paused && eng->tel.state == STATE_RUNNING) {
        eng->tel.state = STATE_PAUSED;
    } else if (!paused && eng->tel.state == STATE_PAUSED) {
        eng->tel.state = STATE_RUNNING;
    }
}

void engine_action_left(void* handle) {
    static_cast<SurferEngine*>(handle)->action_left();
}

void engine_action_right(void* handle) {
    static_cast<SurferEngine*>(handle)->action_right();
}

void engine_action_jump(void* handle) {
    static_cast<SurferEngine*>(handle)->action_jump();
}

void engine_action_roll(void* handle) {
    static_cast<SurferEngine*>(handle)->action_roll();
}

void engine_action_hoverboard(void* handle) {
    static_cast<SurferEngine*>(handle)->action_hoverboard();
}

void engine_step(void* handle, float dt) {
    static_cast<SurferEngine*>(handle)->step(dt);
}

const EngineTelemetry* engine_get_telemetry(void* handle) {
    return &static_cast<SurferEngine*>(handle)->tel;
}

const RenderInstance* engine_get_instances(void* handle) {
    return static_cast<SurferEngine*>(handle)->instances.data();
}

const RenderParticle* engine_get_particles(void* handle) {
    return static_cast<SurferEngine*>(handle)->render_particles.data();
}

} // extern "C"
