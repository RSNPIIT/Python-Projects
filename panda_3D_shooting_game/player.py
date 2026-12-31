"""
player.py - High-precision FPS controller:
WASD movement with smooth wall-sliding physics, tactical spawn protection shield,
mouse look with angle clamping, weapon viewmodels, recoil springs, and raycast hit registration.
"""

import math
import random
from direct.showbase.DirectObject import DirectObject
from panda3d.core import (
    NodePath, Vec3, Vec4, WindowProperties
)
from weapons import Pistol, AssaultRifle, Shotgun, SniperRifle, PlasmaRailgun

class Player:
    def __init__(self, app, start_pos=(0, -24, 0)):
        self.app = app
        if app.camera is not None:
            self.camera = app.camera
        else:
            self.camera = app.render.attach_new_node("player_cam")
        
        # Position and Orientation
        self.pos = Vec3(start_pos)
        self.yaw = 0.0
        self.pitch = 0.0
        self.mouse_sens = 0.35
        self.sens_multiplier = 1.0
        self.last_mouse_x = None
        self.last_mouse_y = None
        
        # Camera recoil, FOV & screen shake
        self.recoil_cam_pitch = 0.0
        self.recoil_cam_yaw = 0.0
        self.camera_roll = 0.0
        self.shake_intensity = 0.0
        self.base_fov = 72.0

        # Combat Streak & Overcharge
        self.combo_count = 0
        self.combo_timer = 0.0
        self.overcharge_timer = 0.0
        self.headshots = 0
        
        # Movement speeds
        self.walk_speed = 7.5
        self.sprint_speed = 13.0
        self.crouch_speed = 4.2
        self.jump_velocity = 8.5
        self.gravity = -24.0
        
        # State
        self.vel = Vec3(0, 0, 0)
        self.is_grounded = True
        self.is_sprinting = False
        self.is_crouching = False
        self.is_moving = False
        
        # Dimensions
        self.stand_height = 1.65
        self.crouch_height = 1.05
        self.current_height = self.stand_height
        self.radius = 0.45
        
        # Health, Shield & Spawn Protection
        self.max_health = 100.0
        self.health = 100.0
        self.max_shield = 50.0
        self.shield = 50.0
        self.shield_recharge_timer = 0.0
        self.shield_recharge_delay = 4.0
        self.is_alive = True
        self.spawn_shield_timer = 3.5  # 3.5s deploy protection!
        
        # Audio cadence for footsteps
        self.footstep_timer = 0.0
        
        # Key states
        self.keys = {
            'forward': False, 'backward': False,
            'left': False, 'right': False,
            'turn_left': False, 'turn_right': False,
            'sprint': False, 'crouch': False,
            'jump': False, 'fire': False, 'ads': False
        }
        
        # Arsenal (5 distinct tactical weapons)
        self.weapons = [
            AssaultRifle(app, self.camera),
            Shotgun(app, self.camera),
            SniperRifle(app, self.camera),
            Pistol(app, self.camera),
            PlasmaRailgun(app, self.camera),
        ]
        # Configure selectable fire modes on core weapons
        self.weapons[0].fire_modes = ["AUTO", "PRECISION"]
        self.weapons[1].fire_modes = ["BUCKSHOT", "SLUG"]
        self.weapons[2].fire_modes = ["BOLT"]
        self.weapons[3].fire_modes = ["SEMI", "RAPID"]
        self.current_weapon_idx = 0
        self.input_bindings = []
        self.input_router = DirectObject()
        self.is_cleaned_up = False
        self.init_weapon_sounds()
        
        for i, w in enumerate(self.weapons):
            if i == self.current_weapon_idx:
                w.show()
            else:
                w.hide()
                
        self.setup_inputs()

    def has_spawn_shield(self):
        return self.spawn_shield_timer > 0.0

    def init_weapon_sounds(self):
        sm = self.app.sound_mgr
        if not sm:
            return
        self.weapons[0].shoot_sound = sm.get('ar')
        self.weapons[1].shoot_sound = sm.get('shotgun')
        self.weapons[2].shoot_sound = sm.get('sniper')
        self.weapons[3].shoot_sound = sm.get('pistol')
        self.weapons[4].shoot_sound = sm.get('railgun') or sm.get('sniper')
        
        for w in self.weapons:
            w.reload_sound = sm.get('reload')
            w.inspect_sound = sm.get('inspect')

    def setup_inputs(self):
        # Movement
        self.bind_input('w', self.set_key, 'forward', True)
        self.bind_input('w-up', self.set_key, 'forward', False)
        self.bind_input('s', self.set_key, 'backward', True)
        self.bind_input('s-up', self.set_key, 'backward', False)
        self.bind_input('a', self.set_key, 'left', True)
        self.bind_input('a-up', self.set_key, 'left', False)
        self.bind_input('d', self.set_key, 'right', True)
        self.bind_input('d-up', self.set_key, 'right', False)
        
        # 360-Degree Aim / Turning Keys (Arrow keys and Q/E during combat)
        self.bind_input('arrow_left', self.set_key, 'turn_left', True)
        self.bind_input('arrow_left-up', self.set_key, 'turn_left', False)
        self.bind_input('arrow_right', self.set_key, 'turn_right', True)
        self.bind_input('arrow_right-up', self.set_key, 'turn_right', False)
        self.bind_input('q', self.set_key, 'turn_left', True)
        self.bind_input('q-up', self.set_key, 'turn_left', False)
        self.bind_input('e', self.set_key, 'turn_right', True)
        self.bind_input('e-up', self.set_key, 'turn_right', False)
        
        # Actions
        self.bind_input('shift', self.set_key, 'sprint', True)
        self.bind_input('shift-up', self.set_key, 'sprint', False)
        self.bind_input('control', self.set_key, 'crouch', True)
        self.bind_input('control-up', self.set_key, 'crouch', False)
        self.bind_input('c', self.toggle_crouch)
        self.bind_input('space', self.jump)
        
        # Mouse
        self.bind_input('mouse1', self.on_mouse_down)
        self.bind_input('mouse1-up', self.set_key, 'fire', False)
        self.bind_input('mouse3', self.set_key, 'ads', True)
        self.bind_input('mouse3-up', self.set_key, 'ads', False)
        
        # Weapon switching & fire mode
        self.bind_input('1', self.switch_weapon, 0)
        self.bind_input('2', self.switch_weapon, 1)
        self.bind_input('3', self.switch_weapon, 2)
        self.bind_input('4', self.switch_weapon, 3)
        self.bind_input('5', self.switch_weapon, 4)
        self.bind_input('b', self.toggle_fire_mode)
        self.bind_input('wheel_up', self.next_weapon)
        self.bind_input('wheel_down', self.prev_weapon)
        
        # Reload, Inspect & Minimap Expand (Tab; M is global Audio Mute)
        self.bind_input('r', self.reload_weapon)
        self.bind_input('f', self.inspect_weapon)
        self.bind_input('tab', self.toggle_minimap)

    def bind_input(self, event, callback, *extra_args):
        self.input_router.accept(event, callback, list(extra_args))
        self.input_bindings.append((event, callback))

    def cleanup(self):
        if self.is_cleaned_up:
            return
        self.is_cleaned_up = True
        for event, _callback in self.input_bindings:
            self.input_router.ignore(event)
        self.input_bindings.clear()
        for weapon in self.weapons:
            if weapon.muzzle_light:
                self.app.render.clear_light(weapon.muzzle_light)
            weapon.root.remove_node()

    def on_mouse_down(self):
        if not self.app.mouse_locked:
            self.app.lock_mouse()
        self.keys['fire'] = True

    def set_key(self, key, value):
        self.keys[key] = value

    def toggle_crouch(self):
        self.is_crouching = not self.is_crouching

    def jump(self):
        if self.is_grounded:
            self.vel.z = self.jump_velocity
            self.is_grounded = False

    def switch_weapon(self, index):
        if index == self.current_weapon_idx or index < 0 or index >= len(self.weapons):
            return
        previous_weapon = self.weapons[self.current_weapon_idx]
        previous_weapon.is_aiming = False
        previous_weapon.hide()
        self.current_weapon_idx = index
        selected_weapon = self.weapons[self.current_weapon_idx]
        selected_weapon.start_draw()
        selected_weapon.show()

    def next_weapon(self):
        self.switch_weapon((self.current_weapon_idx + 1) % len(self.weapons))

    def prev_weapon(self):
        self.switch_weapon((self.current_weapon_idx - 1) % len(self.weapons))

    def add_screen_shake(self, intensity):
        self.shake_intensity = min(1.5, max(self.shake_intensity, float(intensity)))

    def toggle_fire_mode(self):
        if self.app.game_state != 'PLAYING':
            return
        w = self.get_current_weapon()
        mode = w.cycle_fire_mode()
        # Apply weapon-specific fire mode adjustments
        if w.name == "Assault Rifle":
            if mode == "PRECISION":
                w.is_automatic = False
                w.spread = 0.004
                w.damage = 34
                w.fire_rate = 0.14
            else:
                w.is_automatic = True
                w.spread = 0.018
                w.damage = 24
                w.fire_rate = 0.095
        elif w.name == "Shotgun":
            if mode == "SLUG":
                w.pellets = 1
                w.spread = 0.008
                w.damage = 92
                w.range = 120.0
            else:
                w.pellets = 8
                w.spread = 0.075
                w.damage = 18
                w.range = 45.0
        elif w.name == "Tactical Pistol":
            if mode == "RAPID":
                w.is_automatic = True
                w.fire_rate = 0.13
            else:
                w.is_automatic = False
                w.fire_rate = 0.18
        if self.app.sound_mgr and 'ui_click' in self.app.sound_mgr:
            self.app.sound_mgr['ui_click'].play()

    def reload_weapon(self):
        if self.app.game_state != 'PLAYING':
            if self.app.game_state == 'PAUSED':
                self.app.start_game(self.app.selected_map_id)
            return
        weapon = self.weapons[self.current_weapon_idx]
        weapon.start_reload()

    def inspect_weapon(self):
        if self.app.game_state != 'PLAYING':
            return
        weapon = self.weapons[self.current_weapon_idx]
        weapon.start_inspect()

    def toggle_minimap(self):
        if self.app.game_state != 'PLAYING':
            if self.app.game_state == 'PAUSED':
                self.app.return_to_menu()
            return
        if hasattr(self.app, 'minimap') and self.app.minimap:
            self.app.minimap.toggle_expand()

    def get_current_weapon(self):
        return self.weapons[self.current_weapon_idx]

    def get_pos(self):
        return self.pos

    def get_yaw(self):
        return self.yaw

    def apply_platform_motion(self, d_pos, target_ground_z):
        self.pos += d_pos
        self.pos.z = target_ground_z
        self.vel.z = 0
        self.is_grounded = True

    def take_damage(self, amount):
        if not self.is_alive or self.has_spawn_shield():
            return
            
        self.shield_recharge_timer = 0.0
        
        # Shield absorbs first
        if self.shield > 0:
            if self.shield >= amount:
                self.shield -= amount
                amount = 0
            else:
                amount -= self.shield
                self.shield = 0
                
        if amount > 0:
            self.health -= amount
            if self.health <= 0:
                self.health = 0
                self.is_alive = False
                
        self.recoil_cam_pitch += random.uniform(-1.2, 2.0)
        self.recoil_cam_yaw += random.uniform(-1.5, 1.5)
        if hasattr(self.app, 'hud') and self.app.hud:
            self.app.hud.trigger_damage_flash()

    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)

    def add_ammo(self):
        for w in self.weapons:
            w.reserve_ammo = min(w.reserve_ammo + w.mag_size * 2, w.mag_size * 5)

    def update_mouse(self):
        if not self.app.mouse_locked or self.app.win is None:
            return
            
        md = self.app.win.get_pointer(0)
        cx = self.app.win.get_x_size() // 2
        cy = self.app.win.get_y_size() // 2
        
        cur_x = md.get_x()
        cur_y = md.get_y()
        
        if self.last_mouse_x is None:
            self.last_mouse_x = cur_x
            self.last_mouse_y = cur_y
            return
            
        dx = cur_x - self.last_mouse_x
        dy = cur_y - self.last_mouse_y
        self.last_mouse_x = cur_x
        self.last_mouse_y = cur_y
        
        # Periodic re-centering when pointer drifts away from center
        if abs(cur_x - cx) > 120 or abs(cur_y - cy) > 120:
            self.app.win.move_pointer(0, cx, cy)
            self.last_mouse_x = cx
            self.last_mouse_y = cy
            
        if dx != 0 or dy != 0:
            weapon = self.get_current_weapon()
            aim_sens = self.mouse_sens * self.sens_multiplier * (0.35 if weapon.ads_progress > 0.5 else 1.0)
            if weapon.has_scope and weapon.ads_progress > 0.85:
                aim_sens *= 0.30
                
            self.yaw -= dx * aim_sens
            self.pitch -= dy * aim_sens
            self.pitch = max(-85.0, min(85.0, self.pitch))

    def update_shooting(self, current_time, map_manager, enemy_manager, particle_mgr):
        weapon = self.get_current_weapon()
        weapon.is_aiming = self.keys['ads']
        
        should_fire = False
        if weapon.is_automatic:
            should_fire = self.keys['fire']
        else:
            if self.keys['fire'] and current_time - weapon.last_fire_time >= weapon.fire_rate:
                should_fire = True
                self.keys['fire'] = False
                
        if should_fire:
            shot_info = weapon.fire(current_time)
            if shot_info:
                cam_pitch_kick, cam_yaw_kick = shot_info['cam_kick']
                self.recoil_cam_pitch += cam_pitch_kick
                self.recoil_cam_yaw += cam_yaw_kick
                
                cam_quat = self.camera.get_quat(self.app.render)
                base_forward = cam_quat.get_forward()
                cam_pos = self.camera.get_pos(self.app.render)
                
                for _ in range(shot_info['pellets']):
                    spread = shot_info['spread']
                    ray_dir = Vec3(base_forward)
                    if spread > 0.001:
                        ray_dir += Vec3(
                            random.uniform(-spread, spread),
                            random.uniform(-spread, spread),
                            random.uniform(-spread, spread)
                        )
                    ray_dir.normalize()
                    
                    self.perform_raycast(
                        cam_pos, ray_dir, shot_info['damage'], shot_info['range'],
                        map_manager, enemy_manager, particle_mgr, shot_info['muzzle_pos']
                    )

    def perform_raycast(self, origin, direction, damage, max_range, map_manager, enemy_manager, particle_mgr, muzzle_pos):
        closest_hit_dist = max_range
        hit_enemy = None
        hit_barrel = None
        hit_pos = origin + direction * max_range

        weapon = self.get_current_weapon()
        tracer_color = getattr(weapon, 'tracer_color', Vec4(1.0, 0.85, 0.3, 1.0))
        piercing = getattr(weapon, 'piercing', False)
        crit_mult = getattr(weapon, 'crit_multiplier', 2.0)
        dmg_boost = 1.5 if self.overcharge_timer > 0.0 else 1.0
        eff_damage = damage * dmg_boost

        # Collect pierced enemies if weapon is piercing, else closest enemy
        pierced_hits = []
        for enemy in enemy_manager.enemies:
            if not enemy.is_alive:
                continue
            e_pos = enemy.get_pos()
            to_enemy = e_pos - origin
            dot = to_enemy.dot(direction)
            if 0.5 < dot < closest_hit_dist:
                proj_pt = origin + direction * dot
                d_horiz = math.sqrt((proj_pt.x - e_pos.x)**2 + (proj_pt.y - e_pos.y)**2)
                d_vert = proj_pt.z - e_pos.z
                if d_horiz <= 0.65 and 0.0 <= d_vert <= 2.25:
                    is_headshot = d_vert >= 1.72 and d_horiz <= 0.38
                    if piercing:
                        pierced_hits.append((dot, enemy, proj_pt, is_headshot))
                    else:
                        closest_hit_dist = dot
                        hit_enemy = (enemy, is_headshot)
                        hit_barrel = None
                        hit_pos = proj_pt
                    
        # Ray against explosive barrels
        for barrel in map_manager.barrels:
            if barrel.is_destroyed:
                continue
            b_pos = barrel.get_pos()
            to_barrel = b_pos - origin
            dot = to_barrel.dot(direction)
            if 0.5 < dot < closest_hit_dist:
                proj_pt = origin + direction * dot
                d_horiz = math.sqrt((proj_pt.x - b_pos.x)**2 + (proj_pt.y - b_pos.y)**2)
                d_vert = proj_pt.z - b_pos.z
                if d_horiz <= 0.75 and 0.0 <= d_vert <= 1.6:
                    closest_hit_dist = dot
                    if not piercing:
                        hit_enemy = None
                    hit_barrel = barrel
                    hit_pos = proj_pt

        # Ray against ground
        if direction.z < -0.01:
            ground_t = (0.0 - origin.z) / direction.z
            if 0.0 < ground_t < closest_hit_dist:
                closest_hit_dist = ground_t
                if not piercing:
                    hit_enemy = None
                hit_barrel = None
                hit_pos = origin + direction * ground_t

        if particle_mgr:
            particle_mgr.spawn_tracer(muzzle_pos, hit_pos, color=tracer_color, speed=260.0 if piercing else 180.0)

        hits_to_apply = []
        if piercing and pierced_hits:
            pierced_hits.sort(key=lambda item: item[0])
            for _d, en, pt, is_hs in pierced_hits:
                if _d <= closest_hit_dist:
                    hits_to_apply.append((en, pt, is_hs))
        elif hit_enemy is not None:
            hits_to_apply.append((hit_enemy[0], hit_pos, hit_enemy[1]))

        if hits_to_apply:
            any_kill = False
            any_crit = False
            for en, pt, is_hs in hits_to_apply:
                is_dead_before = not en.is_alive
                final_dmg = eff_damage * (crit_mult if is_hs else 1.0)
                en.take_damage(final_dmg)
                is_kill = en.health <= 0 and not is_dead_before
                if is_hs:
                    any_crit = True
                if is_kill:
                    any_kill = True
                    enemy_manager.enemies_killed += 1
                    if is_hs:
                        self.headshots += 1
                    self.combo_count += 1
                    self.combo_timer = 4.5
                if particle_mgr:
                    spark_col = Vec4(1.0, 0.85, 0.15, 1.0) if is_hs else Vec4(1.0, 0.2, 0.1, 1.0)
                    particle_mgr.spawn_impact_sparks(pt, -direction, count=10 if is_hs else 6, color=spark_col)

            if hasattr(self.app, 'hud') and self.app.hud:
                self.app.hud.trigger_hitmarker(is_kill=any_kill, is_crit=any_crit)
            if self.app.sound_mgr:
                if any_crit and 'crit_hit' in self.app.sound_mgr:
                    self.app.sound_mgr['crit_hit'].play()
                elif 'hitmarker' in self.app.sound_mgr:
                    self.app.sound_mgr['hitmarker'].play()

        if hit_barrel:
            hit_barrel.take_damage(eff_damage, enemy_manager.enemies, self, all_barrels=map_manager.barrels)
            if particle_mgr:
                particle_mgr.spawn_impact_sparks(hit_pos, -direction, count=8, color=Vec4(1.0, 0.7, 0.1, 1.0))
        elif not hits_to_apply:
            if particle_mgr and closest_hit_dist < max_range:
                particle_mgr.spawn_impact_sparks(hit_pos, Vec3(0, 0, 1), count=5, color=Vec4(0.85, 0.85, 0.8, 1.0))

    def update(self, dt, current_time, map_manager, enemy_manager, particle_mgr):
        self.update_mouse()
        
        # Smooth keyboard 360-degree rotation support (Arrow keys or Q/E)
        turn_rate = 145.0 * dt
        if self.keys.get('turn_left'):
            self.yaw += turn_rate
        if self.keys.get('turn_right'):
            self.yaw -= turn_rate
        
        # Countdown spawn protection, combo streak & overcharge
        if self.spawn_shield_timer > 0:
            self.spawn_shield_timer -= dt
        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo_count = 0
        if self.overcharge_timer > 0:
            self.overcharge_timer = max(0.0, self.overcharge_timer - dt)
        self.shake_intensity *= math.exp(-10.0 * dt)
        if self.shake_intensity < 0.002:
            self.shake_intensity = 0.0
        
        # Shield recharge
        if self.shield < self.max_shield:
            self.shield_recharge_timer += dt
            if self.shield_recharge_timer >= self.shield_recharge_delay:
                self.shield = min(self.max_shield, self.shield + dt * 18.0)
                
        self.recoil_cam_pitch *= math.exp(-14.0 * dt)
        self.recoil_cam_yaw *= math.exp(-14.0 * dt)
        
        target_height = self.crouch_height if self.keys['crouch'] or self.is_crouching else self.stand_height
        self.current_height += (target_height - self.current_height) * min(1.0, dt * 10.0)
        
        # WASD orientation
        forward_dir = Vec3(-math.sin(math.radians(self.yaw)), math.cos(math.radians(self.yaw)), 0)
        right_dir = Vec3(math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw)), 0)
        
        move_vec = Vec3(0, 0, 0)
        if self.keys['forward']: move_vec += forward_dir
        if self.keys['backward']: move_vec -= forward_dir
        if self.keys['right']: move_vec += right_dir
        if self.keys['left']: move_vec -= right_dir
        
        self.is_moving = move_vec.length_squared() > 0.01
        self.is_sprinting = self.keys['sprint'] and self.keys['forward'] and not self.keys['ads'] and not self.is_crouching
        
        if self.is_moving:
            move_vec.normalize()
            speed = self.sprint_speed if self.is_sprinting else (self.crouch_speed if self.is_crouching else self.walk_speed)
            target_x = move_vec.x * speed
            target_y = move_vec.y * speed
            accel_blend = 1.0 - math.exp(-20.0 * dt)
            self.vel.x += (target_x - self.vel.x) * accel_blend
            self.vel.y += (target_y - self.vel.y) * accel_blend
            
            if self.is_grounded:
                self.footstep_timer += dt
                cadence = 0.28 if self.is_sprinting else 0.44
                if self.footstep_timer >= cadence:
                    self.footstep_timer = 0.0
                    if self.app.sound_mgr and 'footstep' in self.app.sound_mgr:
                        self.app.sound_mgr['footstep'].play()
        else:
            decel = math.exp(-16.0 * dt)
            self.vel.x *= decel
            self.vel.y *= decel
            self.footstep_timer = 0.0

        # Gravity
        self.vel.z += self.gravity * dt
        new_pos = self.pos + self.vel * dt
        
        if new_pos.z <= 0.0:
            new_pos.z = 0.0
            self.vel.z = 0
            self.is_grounded = True
            
        # Smooth sliding collision
        self.pos = map_manager.check_collision(self.pos, new_pos, self.radius, self.current_height)

        # Camera
        eye_pos = self.pos + Vec3(0, 0, self.current_height)
        if self.is_moving and self.is_grounded:
            bob_speed = 17.0 if self.is_sprinting else 12.0
            bob_amount = 0.032 if self.is_sprinting else 0.014
            eye_pos.z += abs(math.sin(current_time * bob_speed)) * bob_amount
            eye_pos += right_dir * (math.cos(current_time * bob_speed * 0.5) * bob_amount * 0.25)
        strafe = float(self.keys['left']) - float(self.keys['right'])
        target_roll = strafe * (2.0 if self.is_moving else 0.0)
        self.camera_roll += (target_roll - self.camera_roll) * min(1.0, dt * 8.0)
        shake_yaw = (random.uniform(-1.0, 1.0) * self.shake_intensity * 2.2) if self.shake_intensity > 0 else 0.0
        shake_pitch = (random.uniform(-1.0, 1.0) * self.shake_intensity * 1.8) if self.shake_intensity > 0 else 0.0
        self.camera.set_pos(eye_pos)
        self.camera.set_hpr(
            self.yaw + self.recoil_cam_yaw + shake_yaw,
            self.pitch + self.recoil_cam_pitch + shake_pitch,
            self.camera_roll,
        )

        # Dynamic FOV (respects user base_fov + ADS zoom + sprint FOV punch)
        weapon = self.get_current_weapon()
        if self.app.camLens is not None:
            hip_fov = self.base_fov + (6.0 if self.is_sprinting else 0.0)
            target_fov = weapon.ads_fov if weapon.ads_progress > 0.5 else hip_fov
            cur_fov = self.app.camLens.get_fov()[0]
            new_fov = cur_fov + (target_fov - cur_fov) * min(1.0, dt * 14.0)
            self.app.camLens.set_fov(new_fov)

        self.update_shooting(current_time, map_manager, enemy_manager, particle_mgr)
        weapon.update(dt, current_time, self.is_moving, self.is_sprinting)
