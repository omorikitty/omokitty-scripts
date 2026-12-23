"""BakudoBall: pelota teledirigida con parry, spike y remate.

Mejoras de game feel respecto a la versión anterior:
  1. Hit stop real (congela la lógica, no solo la velocidad).
  2. Luz, temblor de cámara y partículas escalan con la velocidad (ratio).
  3. Parry perfecto: golpear con la pelota muy cerca da más velocidad.
  4. Marcador pulsante sobre el jugador objetivo.
  5. Saque automático si nadie toca la pelota.
  6. Cámara lenta breve en el remate.
  7. Menos partículas por tick (menos carga de red).

Los valores para ajustar están al inicio de la clase (constantes _NOMBRE).
"""

import math
import random
import traceback
from typing import Any, List, Sequence, override

import babase
import bascenev1 as bs
from bascenev1lib.actor.playerspaz import PlayerSpaz
from bascenev1lib.actor.popuptext import PopupText
from bascenev1lib.actor.spazfactory import SpazFactory
from bascenev1lib.gameutils import SharedObjects


class ParryMessage:
    def __init__(self, kicker: bs.Player) -> None:
        self.kicker = kicker


def _set_slow_motion(node: bs.Node, value: bool) -> None:
    if node.exists():
        node.slow_motion = value


class BakudoBall(bs.Actor):
    # --- física ---
    _MAX_VELOCITY = 32
    _INITIAL_VELOCITY = 12
    _GROWTH_FACTOR = 0.35
    _DANGER_THRESHOLD = _MAX_VELOCITY * 0.7

    # --- game feel (ajusta aquí) ---
    _PERFECT_DIST = 1.2  # distancia pelota-pateador para un parry perfecto
    _PERFECT_BONUS = 1.6  # multiplicador de ganancia de velocidad en parry perfecto
    _DEBUG_PARRY = False  # True: imprime la distancia de cada parry (para calibrar)
    _AUTO_SERVE_SECONDS = 3.0  # segundos sin objetivo antes del saque automático
    _HIT_STOP_BASE = 0.01  # duración mínima del hit stop
    _HIT_STOP_EXTRA = 0.01  # extra que se suma a máxima velocidad
    _PERFECT_HIT_STOP = 0.09
    _SLOWMO_SECONDS = 0.3  # la cámara lenta dura más en tiempo real

    def __init__(self, position: Sequence[float] = (0, 2.0, 0)) -> None:
        super().__init__()
        self.spawn_pos = position
        self._spawn_pos = (position[0], position[1] + 4, position[2])
        self.current_velocity_magnitude = self._INITIAL_VELOCITY
        self.target_player: bs.Player | None = None
        self._last_kicker_player: bs.Player | None = None
        self._parried: bool = False
        self._danger: bool = False
        self._spike_mode: bool = False
        self._finish_target: bs.Player | None = None
        self._finishing: bool = False
        self._finish_applied: bool = False
        self._set_applied: bool = False
        self._curve_direction: float = 1.0

        # estado de game feel
        self._tick: int = 0
        self._frozen_until: float = 0.0
        self._idle_since: float = bs.time()
        self._danger_fx_on: bool = False
        self._pulse_anim: bs.Node | None = None

        activity = self.getactivity(doraise=True)
        self._vo_default_color = activity.globalsnode.vignette_outer

        self._whistle_sound: bs.Sound = bs.getsound('corkPop2')
        self._danger_sound: List[bs.Sound] = [
            bs.getsound('orchestraHit'),
            bs.getsound('orchestraHit2'),
            bs.getsound('orchestraHit3'),
            bs.getsound('orchestraHit4'),
        ]
        shared = SharedObjects.get()
        mat = bs.Material()

        mat.add_actions(
            conditions=('they_have_material', shared.pickup_material),
            actions=(('modify_part_collision', 'collide', False),),
        )

        mat.add_actions(
            conditions=('they_have_material', shared.player_material),
            actions=(
                ('modify_part_collision', 'physical', False),
                ('modify_part_collision', 'collide', True),
                ('modify_part_collision', 'friction', 0.0),
                ('modify_part_collision', 'bounce', 0.0),
                ('call', 'at_connect', bs.WeakCallStrict(self._on_body_impact)),
            ),
        )

        mat.add_actions(
            conditions=(
                (('we_are_younger_than', 5), 'or', ('they_are_younger_than', 50)),
                'and',
                ('they_have_material', shared.object_material),
            ),
            actions=(('modify_node_collision', 'collide', False)),
        )

        mat.add_actions(
            conditions=('they_have_material', shared.footing_material),
            actions=(
                ('modify_part_collision', 'collide', True),
                ('modify_part_collision', 'physical', True),
                ('modify_part_collision', 'bounce', 1.0),
            ),
        )
        bmats = [shared.object_material, mat]

        self.node = bs.newnode(
            'prop',
            delegate=self,
            attrs={
                'mesh': bs.getmesh('shield'),
                'color_texture': bs.gettexture('tokens4'),
                'body': 'sphere',
                'body_scale': 1.4,
                'reflection': 'soft',
                'reflection_scale': [0.0],
                'density': 1.0,
                'gravity_scale': 0.7,
                'shadow_size': 0.6,
                'is_area_of_interest': True,
                'position': self._spawn_pos,
                'damping': 0.0,
                'max_speed': 50,
                'materials': bmats,
            },
        )

        # luz de la pelota: color, radio e intensidad se actualizan cada tick
        self._light_node = bs.newnode(
            'light',
            attrs={
                'position': self.node.position,
                'color': (1.0, 1.0, 0.0),
                'radius': 0.1,
                'intensity': 0.0,
            },
        )
        self.node.connectattr('position', self._light_node, 'position')

        # marcador pulsante sobre el jugador objetivo
        self._target_light = bs.newnode(
            'light',
            attrs={
                'color': (1.0, 0.2, 0.2),
                'radius': 0.25,
                'intensity': 0.0,
                'height_attenuated': False,
            },
        )

        self._whistle_sound.play()
        bs.animate(self.node, 'mesh_scale', {0: 0, 0.2: 0.02, 0.26: 0.21})
        self._timer: bs.Timer | None = bs.Timer(
            0.016, bs.WeakCallStrict(self._redirect_towards_target), repeat=True
        )

    # ------------------------------------------------------------------
    # utilidades
    # ------------------------------------------------------------------
    @staticmethod
    def _player_pos(player: bs.Player) -> bs.Vec3:
        return bs.Vec3(player.actor.node.position)

    def _speed_ratio(self) -> float:
        return min(self.current_velocity_magnitude / self._MAX_VELOCITY, 1.0)

    def _hit_stop_duration(self) -> float:
        return self._HIT_STOP_BASE + self._HIT_STOP_EXTRA * self._speed_ratio()

    def _is_valid_target(self, p: bs.Player) -> bool:
        return p is not None and p.is_alive() and p.actor.node.invincible == False

    def aliveplayers(self) -> List[bs.Player]:
        act = self.getactivity(doraise=True)
        playable = []
        if act:
            for players in act.players:
                if self._is_valid_target(players):
                    playable.append(players)
        return playable

    def alive_ball(self):
        return self.node.exists()

    # ------------------------------------------------------------------
    # colisión con jugadores
    # ------------------------------------------------------------------
    def _on_body_impact(self):
        try:
            opposing_node = bs.getcollision().opposingnode
        except Exception:
            return

        spaz = opposing_node.getdelegate(PlayerSpaz)
        if spaz is None:
            return

        try:
            hit_player = spaz.getplayer(bs.Player)
        except bs.PlayerNotFoundError:
            return

        if hit_player is None:
            return

        if self._spike_mode:
            if hit_player == self.target_player and not self._set_applied:
                bs.getsound('laser').play(
                    volume=1.0, priority=babase.SoundPriority.HIGH, host_only=False
                )
                self._set_applied = True
                self.node.extra_acceleration = (0, 0, 0)
                self.node.velocity = (0, 5, 0)
                glow = bs.newnode(
                    'light',
                    attrs={
                        'color': (0.0, 0.5, 0.8),
                        'radius': 0.07,
                        'intensity': 0.0,
                        'height_attenuated': False,
                    },
                )
                hit_player.actor.node.connectattr('position', glow, 'position')
                bs.animate(glow, 'intensity', {0.0: 0.0, 0.1: 5.0, 0.5: 0.0})
                bs.timer(0.6, glow.delete)
            return

        if self._finishing and not self._finish_applied:
            if hit_player == self._finish_target:
                bs.getsound('bellHigh').play(
                    volume=1.0, priority=babase.SoundPriority.HIGH, host_only=False
                )
                self.finishin()
                self._finishing = False
                self._finish_applied = True
                self._prepare_next_finish()
            return

        if hit_player == self.target_player and hit_player != self._last_kicker_player:
            if self._parried:
                return
            if not self._is_valid_target(self._last_kicker_player):
                return
            self.penality(self.target_player)
            return

    # ------------------------------------------------------------------
    # feedback
    # ------------------------------------------------------------------
    def _parry_feedback(self) -> None:
        if not self.node or not self.node.exists():
            return

        ratio = self._speed_ratio()
        ball_pos = self.node.position

        flash_light = bs.newnode(
            'light',
            attrs={
                'position': ball_pos,
                'color': (1.0, 0.95, 0.7),
                'radius': 0.7,
                'intensity': 1.8,
            },
        )
        bs.animate(flash_light, 'intensity', {0.0: 1.8, 0.06: 1.0, 0.2: 0.0})
        bs.timer(0.22, flash_light.delete)

        flash = bs.newnode(
            'flash',
            attrs={'position': ball_pos, 'size': 0.6, 'color': (1.0, 0.95, 0.7)},
        )
        bs.timer(0.08, flash.delete)

        vx, vy, vz = self.node.velocity
        speed = math.sqrt(vx * vx + vy * vy + vz * vz)

        if speed > 0.01:
            dx, dy, dz = -vx / speed, -vy / speed, -vz / speed
        else:
            dx, dy, dz = 0.0, 1.0, 0.0

        bs.emitfx(
            position=ball_pos,
            velocity=(dx * 5.0, dy * 5.0 + 1.0, dz * 5.0),
            count=35,
            scale=0.5,
            spread=0.25,
            chunk_type='spark',
        )

        try:
            bs.getsound('bellHigh').play(1.5, position=ball_pos, priority=babase.SoundPriority.HIGH)
        except Exception:
            pass

        bs.camerashake(intensity=0.1 + 0.4 * ratio)
        self._apply_hit_stop(0.03)

    def _perfect_feedback(self) -> None:
        if not self.node or not self.node.exists():
            return
        p = self.node.position
        PopupText(
            'PERFECT!',
            position=(p[0], p[1] + 1.5, p[2]),
            color=(1.0, 0.9, 0.3, 1.0),
            scale=1.6,
        ).autoretain()
        self._apply_hit_stop(self._PERFECT_HIT_STOP)
        bs.camerashake(intensity=0.5)

    def _update_visuals(self, ratio: float) -> None:
        """Luz de la pelota y marcador del objetivo, según la velocidad."""
        if self._light_node.exists():
            self._light_node.color = (1.0, 1.0 - 0.8 * ratio, 0.0)  # amarillo a rojo
            self._light_node.intensity = 0.2 + 1.2 * ratio
            self._light_node.radius = 0.1 + 0.15 * ratio

        if not self._target_light.exists():
            return
        t = self.target_player
        if t is None or not self._is_valid_target(t):
            self._target_light.intensity = 0.0
            return
        self._target_light.position = t.actor.node.position
        pulse = 0.6 + 0.4 * math.sin(bs.time() * (6 + 14 * ratio))
        self._target_light.intensity = (0.4 + ratio) * pulse

    def _start_danger_fx(self) -> None:
        if self._danger_fx_on:
            return
        self._danger_fx_on = True
        self._pulse_anim = bs.animate(
            self.node, 'mesh_scale', {0.0: 0.21, 0.1: 0.25, 0.2: 0.21}, loop=True
        )

    def _stop_danger_fx(self) -> None:
        self._danger_fx_on = False
        if self._pulse_anim is not None and self._pulse_anim.exists():
            self._pulse_anim.delete()
        self._pulse_anim = None

    def _apply_hit_stop(self, duration: float) -> None:
        """Congela la lógica de la pelota; el tick la reanuda solo."""
        self._frozen_until = max(self._frozen_until, bs.time() + duration)
        self.node.velocity = (0.0, 0.0, 0.0)
        self.node.extra_acceleration = (0, 0, 0)

    # ------------------------------------------------------------------
    # remate y penalización
    # ------------------------------------------------------------------
    def _prepare_next_finish(self):
        kicker = self._last_kicker_player
        if not self._is_valid_target(kicker):
            self.reset_finishin()
            self.other_target()
            return

        players = [p for p in self.aliveplayers() if p != kicker]
        if not players:
            self.reset_finishin()
            self.other_target()
            return

        self._finish_target = random.choice(players)
        self._spike_mode = True
        self._finishing = False
        self._finish_applied = False
        self._set_applied = False
        self.target_player = kicker

    def finishin(self):
        t = self._finish_target
        if self._is_valid_target(t):
            t.actor.node.handlemessage(
                bs.HitMessage(
                    pos=t.actor.node.position,
                    velocity=(0.0, 0.0, 0.0),
                    magnitude=500,
                    velocity_magnitude=0.0,
                    radius=0.0,
                    force_direction=(0.0, 1.0, 0.0),
                    hit_type='punch',
                )
            )
            bs.camerashake(intensity=0.4)

            # cámara lenta breve en el remate

        self._finish_target = None

    def penality(self, target: bs.Player):
        if not self._is_valid_target(target):
            return
        try:
            bs.getsound('shieldDown').play(
                0.8, position=target.position, priority=babase.SoundPriority.HIGH
            )
        except Exception:
            pass
        target.actor.node.handlemessage('knockout', 300)
        bs.emitfx(
            position=target.actor.node.position,
            scale=2.0,
            count=30,
            chunk_type='sweat',
        )
        bs.camerashake(intensity=0.1)

        self._finish_target = target
        self._spike_mode = True
        self._parried = False
        self._finishing = False
        self._finish_applied = False
        self._set_applied = False

        kicker = self._last_kicker_player
        if not self._is_valid_target(kicker):
            self.reset_finishin()
            self.other_target()
            return

        self.target_player = kicker

    # ------------------------------------------------------------------
    # tick principal (cada 0.016 s)
    # ------------------------------------------------------------------
    def _redirect_towards_target(self):
        if not self.node or not self.node.exists():
            return
        self._tick += 1

        # hit stop: la pelota se queda quieta hasta que pase el tiempo
        if bs.time() < self._frozen_until:
            self.node.velocity = (0.0, 0.0, 0.0)
            return

        ratio = self._speed_ratio()
        self._update_visuals(ratio)

        alive = self.aliveplayers()
        if len(alive) < 2:
            return

        if self.target_player is not None and not self._is_valid_target(self.target_player):
            self.target_player = None
            self.reset_finishin()
            self.other_target()
            return

        if self._last_kicker_player is not None and not self._is_valid_target(
            self._last_kicker_player
        ):
            self._last_kicker_player = None
            if self._spike_mode:
                self.reset_finishin()
                self.other_target()
                return

        if self.target_player is None:
            # saque automático si nadie toca la pelota
            if bs.time() - self._idle_since > self._AUTO_SERVE_SECONDS:
                self.other_target()
            return

        if self._spike_mode and self._set_applied:
            return

        try:
            targetpos = self._player_pos(self.target_player)
            ballpos = bs.Vec3(self.node.position)
            direction = targetpos - ballpos
            distance = direction.length()

            if distance > 0.05:
                # estela: menos partículas, más intensas a más velocidad
                if self._tick % 3 == 0:
                    bs.emitfx(
                        position=self.node.position,
                        velocity=self.node.velocity,
                        scale=1.0 + ratio,
                        count=2 + int(6 * ratio),
                        chunk_type='spark' if ratio > 0.7 else 'sweat',
                        spread=0.01,
                    )

                vel = direction.normalized()

                up = bs.Vec3(0.0, 1.0, 0.0)
                side = vel.cross(up)
                if side.length() < 0.1:
                    side = vel.cross(bs.Vec3(1.0, 0.0, 0.0))
                side = side.normalized()
                velocity_limit = min(self.current_velocity_magnitude, self._MAX_VELOCITY)

                # si el pateador está muy cerca del objetivo, frena para dar tiempo
                # reaction_time = 0.15
                # kicker = self._last_kicker_player
                # if self._is_valid_target(kicker):
                #     if (targetpos - self._player_pos(kicker)).length() < 2.0:
                #         velocity_limit = min(velocity_limit, distance / reaction_time)

                if self._finishing:
                    curve_strength = 15.0 * self._curve_direction * (distance / 10.0)

                    if distance < 3.0:
                        curve_strength *= (distance / 3.0) ** 2

                    vertical_offset = 5.0 * math.sin((distance / 10.0) * math.pi)

                    base_vx = vel.x * velocity_limit
                    base_vy = vel.y * velocity_limit + vertical_offset
                    base_vz = vel.z * velocity_limit

                    final_dir = bs.Vec3(
                        base_vx + side.x * curve_strength,
                        base_vy + side.y * curve_strength,
                        base_vz + side.z * curve_strength,
                    ).normalized()
                    self.node.velocity = (
                        final_dir.x * velocity_limit,
                        final_dir.y * velocity_limit,
                        final_dir.z * velocity_limit,
                    )
                else:
                    self.node.velocity = (
                        vel.x * velocity_limit,
                        vel.y * velocity_limit,
                        vel.z * velocity_limit,
                    )

                if self.current_velocity_magnitude >= velocity_limit:
                    deficit = self.current_velocity_magnitude - velocity_limit
                    magnitude = min(deficit * 1.5, 3000.0)
                    forward = vel * magnitude
                    self.node.extra_acceleration = (forward.x, forward.y, forward.z)

        except Exception:
            # como mucho una vez por segundo, para no inundar el log
            if self._tick % 60 == 0:
                traceback.print_exc()

    # ------------------------------------------------------------------
    # estado
    # ------------------------------------------------------------------
    def resetpos(self):
        if self.node:
            self.node.flashing = False
            self._danger = False
            self._parried = False
            self.target_player = None
            self._last_kicker_player = None
            self.reset_finishin()
            self._set_applied = False
            self._frozen_until = 0.0
            self._idle_since = bs.time()
            self._stop_danger_fx()
            self.node.position = self._spawn_pos
            self.node.velocity = (0.0, 0.0, 0.0)
            self.node.extra_acceleration = (0, 0, 0)
            self.current_velocity_magnitude = self._INITIAL_VELOCITY
            try:
                act = self.getactivity(doraise=False)
                if act and act.globalsnode:
                    act.globalsnode.vignette_outer = self._vo_default_color
            except Exception:
                pass

            bs.animate(self.node, 'mesh_scale', {0.0: 0.21})
            self._whistle_sound.play()

    def reset_finishin(self):
        self._spike_mode = False
        self._finishing = False
        self._finish_applied = False
        self._finish_target = None
        self._set_applied = False

    def other_target(self) -> None:
        self.reset_finishin()
        self._parried = False
        self.target_player = None
        self._idle_since = bs.time()

        players = self.aliveplayers()

        if len(players) < 2:
            self._last_kicker_player = None
            if self.alive_ball():
                self.node.velocity = (0.0, 0.0, 0.0)
                self.node.extra_acceleration = (0, 0, 0)
            return

        candidates = players
        if self._last_kicker_player is not None:
            filtered = [p for p in players if p != self._last_kicker_player]
            if filtered:
                candidates = filtered

        self.target_player = random.choice(candidates)
        self._curve_direction = random.choice([-1.0, 1.0]) * random.uniform(0.5, 1.0)

    def impulse(self, msg):
        self.node.handlemessage(
            'impulse',
            msg.pos[0],
            msg.pos[1],
            msg.pos[2],
            msg.velocity[0],
            msg.velocity[1],
            msg.velocity[2],
            1.0 * msg.magnitude,
            1.0 * msg.velocity_magnitude,
            msg.radius,
            0,
            msg.force_direction[0],
            msg.force_direction[1],
            msg.force_direction[2],
        )

    # ------------------------------------------------------------------
    # mensajes
    # ------------------------------------------------------------------
    @override
    def handlemessage(self, msg: Any) -> Any:

        if isinstance(msg, ParryMessage):
            assert self.node
            activity = self.getactivity(doraise=False)
            self._danger = self.current_velocity_magnitude >= self._DANGER_THRESHOLD
            cooldown = 250 if self._danger else 300
            if activity:
                if self._spike_mode and msg.kicker == self.target_player:
                    if self._is_valid_target(self._finish_target):
                        self._spike_mode = False
                        self._finishing = True
                        self._finish_applied = False
                        self._set_applied = False
                        self.target_player = self._finish_target
                        self._curve_direction = random.choice([-1.0, 1.0]) * random.uniform(
                            0.5, 1.0
                        )
                    else:
                        self.reset_finishin()
                        self.other_target()
                    return

                if self.target_player is None:
                    alive_players = [p for p in self.aliveplayers() if p != msg.kicker]
                    if not alive_players:
                        self.reset_finishin()
                        self.other_target()
                        return
                    self._last_kicker_player = msg.kicker
                    self.target_player = random.choice(alive_players)
                    self._parried = False
                    return

                alive_players = [player for player in self.aliveplayers() if player != msg.kicker]
                if not alive_players:
                    return

                if self._danger and self.target_player is not None:
                    setattr(self.target_player.actor, '_punch_cooldown', cooldown)
                    random.choice(self._danger_sound).play(
                        2.0, position=self.node.position, priority=babase.SoundPriority.HIGHER
                    )
                    self._start_danger_fx()

                if msg.kicker == self.target_player:
                    setattr(msg.kicker.actor, '_punch_cooldown', 300)
                    self._parried = True

                    # parry perfecto: golpear con la pelota muy cerca da más velocidad
                    dist = (bs.Vec3(self.node.position) - self._player_pos(msg.kicker)).length()
                    if self._DEBUG_PARRY:
                        print(f'[PARRY] dist={dist:.2f}')
                    perfect = dist < self._PERFECT_DIST

                    self._parry_feedback()
                    if perfect:
                        self._perfect_feedback()

                    self._last_kicker_player = msg.kicker

                    gain = self._GROWTH_FACTOR * (self._PERFECT_BONUS if perfect else 1.0)
                    remaining = self._MAX_VELOCITY - self.current_velocity_magnitude
                    self.current_velocity_magnitude += remaining * min(gain, 1.0)

                    self.reset_finishin()
                    self.target_player = random.choice(alive_players)
                    self._parried = False
                    self._curve_direction = random.choice([-1.0, 1.0]) * random.uniform(0.5, 1.0)
                else:
                    self._parried = False
                    self._last_kicker_player = msg.kicker
                    self.other_target()
                    return
            else:
                return

        elif isinstance(msg, bs.HitMessage):
            assert self.node
            assert msg.force_direction is not None

            self.impulse(msg)

            try:
                kicker_player = msg.get_source_player(bs.Player)
                if kicker_player is not None:
                    if msg.hit_type == 'punch':
                        self._apply_hit_stop(self._hit_stop_duration())
                        bs.emitfx(
                            position=self.node.position,
                            scale=1.0,
                            count=20,
                            chunk_type='spark',
                        )
                        SpazFactory.get().punch_sound_stronger.play(
                            1.0, position=self.node.position
                        )
                        if self._danger and self._vo_default_color:
                            act = self.getactivity(doraise=False)
                            if act:
                                bs.animate_array(
                                    act.globalsnode,
                                    'vignette_outer',
                                    3,
                                    {0: (0.6, 0.4, 1.0), 0.3: self._vo_default_color},
                                )
                            bs.camerashake(intensity=0.3)

                        hurtiness = 0.22 * kicker_player.actor.node.damage * 0.003
                        punchpos = (
                            msg.pos[0] + msg.force_direction[0] * 0.02,
                            msg.pos[1] + msg.force_direction[1] * 0.02,
                            msg.pos[2] + msg.force_direction[2] * 0.02,
                        )
                        light = bs.newnode(
                            'light',
                            attrs={
                                'position': punchpos,
                                'radius': 0.57 + hurtiness * 0.12,
                                'intensity': 0.3 * (1.0 + hurtiness),
                                'height_attenuated': False,
                                'color': (1.0, 0.8, 0.4),
                            },
                        )
                        bs.timer(0.06, light.delete)

                        flash = bs.newnode(
                            'flash',
                            attrs={
                                'position': punchpos,
                                'size': 0.57 + 0.17 * hurtiness,
                                'color': kicker_player.color,
                            },
                        )
                        bs.timer(0.06, flash.delete)

                    self.handlemessage(ParryMessage(kicker=kicker_player))

            except bs.PlayerNotFoundError:
                pass

        elif isinstance(msg, bs.OutOfBoundsMessage):
            if len(self.aliveplayers()) > 1:
                self.other_target()
            else:
                self.resetpos()
            return

        elif isinstance(msg, bs.DieMessage):
            # limpieza: detener el tick, borrar luces y la propia pelota
            self._timer = None
            self._stop_danger_fx()
            for n in (self._light_node, self._target_light):
                if n.exists():
                    n.delete()
            if self.node:
                self.node.delete()
            return None

        else:
            return super().handlemessage(msg)
