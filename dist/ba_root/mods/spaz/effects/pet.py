import math

import bascenev1 as bs
from bascenev1lib.actor.spaz import Spaz
from bascenev1lib.gameutils import SharedObjects
import babase
from babase import Vec3


def smooth_animate_position(node: bs.Node, target_pos: Vec3, duration: float = 0.15) -> None:
    """Animate position smoothly using current position as start."""
    current = Vec3(*node.position)
    keys = {0.0: current, duration: target_pos}
    bs.animate_array(node, 'position', 3, keys, loop=False)


class Pet(bs.Actor):
    """A pet that follows a target node smoothly using Vec3 and animate_array."""

    def __init__(self, target_node: bs.Node, color=(1, 1, 1), highlight=(1, 1, 1)):
        super().__init__()
        self.target_node = target_node
        self._update_timer: bs.Timer | None = None
        self.material = bs.Material()
        self.material.add_actions(
            actions=(
                ('modify_part_collision', 'collide', False),
                ('modify_part_collision', 'physical', False),
            )
        )

        self.distancia_detras = 0.7
        self.fuerza_atraccion = 40
        self.amortiguacion = 0.2

        self.node = bs.newnode(
            'prop',
            delegate=self,
            attrs={
                'body': 'landMine',
                'position': target_node.position,
                'mesh': bs.getmesh('powerup'),
                'light_mesh': bs.getmesh('powerupSimple'),
                'shadow_size': 0.5,
                'color_texture': bs.gettexture('black'),
                'reflection': 'soft',
                'reflection_scale': [0],
                'gravity_scale': 0,
                'mesh_scale': 0.2333,
                'materials': (self.material,),
            },
        )

        self.follow()

    def follow(self) -> None:
        """Start the update loop."""

        self._update_timer = bs.Timer(0.05, babase.CallPartial(self._update), repeat=True)

    def _get_behind_position(self, target_pos: Vec3, target_forward: Vec3) -> Vec3:
        """Calculate position behind target using forward and center positions."""
        dir_x = target_forward.x - target_pos.x
        dir_z = target_forward.z - target_pos.z

        magnitud = math.hypot(dir_x, dir_z)

        if magnitud == 0:

            return Vec3(target_pos.x, target_pos.y + 0.8, target_pos.z - self.distancia_detras)

        dir_x_normalizado = dir_x / magnitud
        dir_z_normalizado = dir_z / magnitud

        behind_x = target_pos.x + (dir_x_normalizado * self.distancia_detras)
        behind_z = target_pos.z + (dir_z_normalizado * self.distancia_detras)

        behind_y = target_pos.y + 0.8

        return Vec3(behind_x, behind_y, behind_z)

    def _update(self) -> None:
        """Main update loop - physics acceleration drive."""
        if not self._is_valid():
            self._update_timer = None
            self.handlemessage(bs.DieMessage())
            return

        target_pos = Vec3(*self.target_node.position_center)
        position_forward = Vec3(*self.target_node.position_forward)
        actual_pos = Vec3(*self.node.position)

        desired_pos = self._get_behind_position(target_pos, position_forward)

        dif_x = desired_pos.x - actual_pos.x
        dif_y = desired_pos.y - actual_pos.y
        dif_z = desired_pos.z - actual_pos.z

        if hasattr(self.node, 'velocity'):
            vel = self.node.velocity
            dif_x -= vel[0] * self.amortiguacion
            dif_y -= vel[1] * self.amortiguacion
            dif_z -= vel[2] * self.amortiguacion

        self.node.extra_acceleration = (
            dif_x * self.fuerza_atraccion,
            dif_y * self.fuerza_atraccion,
            dif_z * self.fuerza_atraccion,
        )

    def _is_valid(self) -> bool:
        """Check if target and self are still valid."""
        return bool(
            self.target_node and self.target_node.exists() and self.node and self.node.exists()
        )

    def handlemessage(self, msg) -> None:
        """Handle death message."""
        if isinstance(msg, bs.DieMessage):
            if self._update_timer:
                self._update_timer = None
            if self.node and self.node.exists():
                self.node.delete()

        else:
            super().handlemessage(msg)
