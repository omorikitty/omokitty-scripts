import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

import bascenev1 as bs
from bascenev1lib.gameutils import SharedObjects


class Cantoya(bs.Actor):

    def __init__(
        self,
        position: Sequence[float],
        scale: float = 1.0,
        float_speed: float = 0.5,
        sway_amount: float = 0.3,
        float_height: float = 0.15,
        phase_offset: float = 0.0,
    ) -> None:
        super().__init__()

        shared = SharedObjects.get()
        self.material = bs.Material()
        self.material.add_actions(
            actions=(
                ('modify_part_collision', 'collide', False),
                ('modify_part_collision', 'physical', False),
            )
        )

        # Posición inicial
        # Posición inicial
        self.start_position = position
        self.float_speed = float_speed
        self.sway_amount = sway_amount
        self.float_height = float_height
        self.phase = phase_offset
        self.scale = scale

        self.node = bs.newnode(
            'prop',
            delegate=self,
            attrs={
                'body': 'box',
                'position': position,
                'mesh': bs.getmesh('powerup'),
                'light_mesh': bs.getmesh('powerupSimple'),
                'shadow_size': 0.0,
                'color_texture': bs.gettexture('null'),
                'reflection': 'powerup',
                'reflection_scale': [0],
                'gravity_scale': 0,
                'mesh_scale': 0.2333 * scale,
                'materials': (self.material,),
            },
        )

        self.animations()

        self.autoretain()

    def animations(self) -> None:
        # Duración de la animación
        duration = 3.0 / self.float_speed
        num_keys = 30

        # 1. ANIMACIÓN DE POSICIÓN - CORREGIDA
        position_keys: Dict[float, Sequence[float]] = {}

        # Usar multiplicadores enteros para asegurar ciclos completos
        # float_height: ciclo 1 (entero)
        # sway_x: ciclo 2 (entero)
        # sway_z: ciclo 2 (entero)
        for i in range(num_keys + 1):
            t = i / num_keys * duration

            # Calcular el ángulo base para este tiempo
            angle = t * 2 * math.pi / duration

            # Movimiento vertical: 1 ciclo completo
            float_offset = math.sin(angle + self.phase) * self.float_height * 2.0

            # Movimiento horizontal X: 2 ciclos completos
            sway_x = math.sin(angle * 2 + self.phase * 0.7) * self.sway_amount * 0.3

            # Movimiento horizontal Z: 2 ciclos completos (desfasado)
            sway_z = math.cos(angle * 2 + self.phase * 0.5) * self.sway_amount * 0.3

            x = self.start_position[0] + sway_x
            y = self.start_position[1] + float_offset
            z = self.start_position[2] + sway_z

            position_keys[t] = (x, y, z)

        # Asegurar continuidad (el último punto debe ser igual al primero)
        position_keys[duration] = position_keys[0.0]

        bs.animate_array(self.node, 'position', 3, position_keys, loop=True, offset=0)

        # 5. ANIMACIÓN DE ESCALA
        base_scale = 0.2333 * self.scale
        scale_keys: Dict[float, float] = {}

        for i in range(num_keys + 1):
            t = i / num_keys * duration
            angle = t * 2 * math.pi / duration
            breathe = 1.0 + math.sin(angle * 2 + self.phase * 1.1) * 0.06
            scale_keys[t] = base_scale * breathe

        scale_keys[duration] = scale_keys[0.0]

        bs.animate(self.node, 'mesh_scale', scale_keys, loop=True, offset=0)

    def handlemessage(self, msg: Any) -> Any:
        if isinstance(msg, bs.OutOfBoundsMessage):
            if self.node:
                fade_keys: Dict[float, float] = {
                    0.0: self.node.mesh_scale,
                    0.5: self.node.mesh_scale * 0.5,
                    1.0: 0.0,
                }

                bs.animate(self.node, 'mesh_scale', fade_keys, loop=False)

                bs.timer(1.1, self.node.delete)
            return None
        return super().handlemessage(msg)


class GenerateCantoya(bs.Actor):

    def __init__(
        self,
        map: bs.Map,
        pool: int = 30,
        scale_range: Tuple[float, float] = (0.7, 1.3),
        float_speed_range: Tuple[float, float] = (0.3, 0.8),
        float_height_range: Tuple[float, float] = (0.1, 0.25),
        sway_range: Tuple[float, float] = (0.2, 0.5),
        min_distance: float = 1.5,
        use_clustering: bool = True,
        spread: float = 0.4,
    ):
        super().__init__()
        self.ballons = []
        self.bounds = map.get_def_bound_box('map_bounds')

        positions = self._generate_positions(pool, min_distance, use_clustering, spread)

        # Crear globos
        for i, pos in enumerate(positions):

            # Parámetros aleatorios
            scale = random.uniform(scale_range[0], scale_range[1])
            float_speed = random.uniform(float_speed_range[0], float_speed_range[1])
            float_height = random.uniform(float_height_range[0], float_height_range[1])
            sway = random.uniform(sway_range[0], sway_range[1])
            phase = (i / pool) * 2 * math.pi + random.uniform(-0.5, 0.5)
            # Crear globo con animación
            c = Cantoya(
                position=pos,
                scale=scale,
                float_speed=float_speed,
                sway_amount=sway,
                float_height=float_height,
                phase_offset=phase,
            )
            self.ballons.append(c)

    def _generate_positions(
        self, num_positions: int, min_distance: float, use_clustering: bool, spread: float
    ) -> List[Tuple[float, float, float]]:
        """Genera posiciones para los globos"""
        min_x, min_y, min_z, max_x, max_y, max_z = self.bounds  # type: ignore

        height_range = max_z - min_z
        min_height = min_z + height_range * 0.3
        max_height = min_z + height_range * 0.9

        if use_clustering:
            # Crear varios clusters
            num_clusters = max(2, num_positions // 8)
            cluster_centers = []

            for _ in range(num_clusters):
                center_x = random.uniform(
                    min_x + spread * (max_x - min_x), max_x - spread * (max_x - min_x)
                )
                center_y = random.uniform(
                    min_y + spread * (max_y - min_y), max_y - spread * (max_y - min_y)
                )
                cluster_centers.append((center_x, center_y))

            positions = []
            attempts = 0
            max_attempts = num_positions * 100

            while len(positions) < num_positions and attempts < max_attempts:
                attempts += 1

                # Seleccionar cluster
                cluster = random.choice(cluster_centers)
                center_x, center_y = cluster

                # Posición con distribución gaussiana
                x_range = (max_x - min_x) * spread / 3
                y_range = (max_y - min_y) * spread / 3

                x = center_x + random.gauss(0, x_range)
                y = center_y + random.gauss(0, y_range)
                z = random.uniform(min_height, max_height)

                # Asegurar dentro del mapa
                x = max(min_x, min(max_x, x))
                y = max(min_y, min(max_y, y))
                z = max(min_height, min(max_height, z))

                # Verificar distancia mínima
                too_close = False
                for pos in positions:
                    distance = math.sqrt((x - pos[0]) ** 2 + (y - pos[1]) ** 2 + (z - pos[2]) ** 2)
                    if distance < min_distance:
                        too_close = True
                        break

                if not too_close:
                    positions.append((x, y, z))

            # Completar si faltan posiciones
            while len(positions) < num_positions:
                x = random.uniform(min_x, max_x)
                y = random.uniform(min_y, max_y)
                z = random.uniform(min_height, max_height)
                positions.append((x, y, z))
        else:
            # Distribución uniforme
            positions = []
            for _ in range(num_positions):
                x = random.uniform(min_x, max_x)
                y = random.uniform(min_y, max_y)
                z = random.uniform(min_height, max_height)
                positions.append((x, y, z))

        return positions
