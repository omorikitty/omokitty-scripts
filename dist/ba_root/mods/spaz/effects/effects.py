import random
import weakref

import babase
from spaz.effects.pet import Pet
from actor.jojo_kanji import Jojos
from bascenev1lib.actor.playerspaz import PlayerSpaz
from spaz.effects.register import effect
from models.effect_player import Effect
import bascenev1 as bs


@effect("tag")
class Tag(Effect):
    def __init__(self, custom: dict, spaz: PlayerSpaz):
        super().__init__(custom, spaz)

    def apply(self):
        custom = self._custom
        tag = custom.get("tag", "TEST")
        animate_array = custom.get(
            "animate_array", {0.0: (1, 1, 1), 0.3: (0, 0, 0), 0.5: (1, 1, 1)}
        )
        c = tuple(custom.get("color", (1, 1, 1, 1)))
        m = bs.newnode(
            "math", owner=self.node, attrs={"input1": (0, 1.55, 0), "operation": "add"}
        )
        self.node.connectattr("torso_position", m, "input2")
        self.prefix = bs.newnode(
            "text",
            owner=self.node,
            attrs={
                "text": tag,
                "in_world": True,
                "shadow": 0.7,
                "flatness": 1.0,
                "color": (c[0], c[1], c[2], 1),
                "scale": 0.01,
                "h_align": "center",
                "v_align": "center",
                "maxwidth": 100,
            },
        )
        m.connectattr("output", self.prefix, "position")

    def update(self, custom):
        assert self.prefix is not None
        print(custom)
        self.prefix.text = custom["tag"]
        self.prefix.color = custom["color"]


@effect("glitchname")
class DistortedName(Effect):
    def __init__(self, custom: dict, spaz: PlayerSpaz):
        super().__init__(custom, spaz)
        self.name = self.node.name
        self._timer: bs.Timer | None = None

    def apply(self):
        self._timer = bs.Timer(0.04, bs.CallStrict(self.distorted), repeat=True)

    def cleanup(self):
        print("effect die")
        # print(f"{self._node} died!.")
        self._timer = None

    def distorted(self):
        # print("effect apply")
        if not self.node.exists():
            self.cleanup()
            return False
        chars = "§k§l§c§r"
        distor = "".join(random.choice(chars) for c in range(3))
        self.node.name = distor + self.name + distor


@effect("colorname")
class ColorName(Effect):
    def __init__(self, custom: dict, spaz: PlayerSpaz):
        super().__init__(custom, spaz)

    def apply(self):
        self.node.name_color = self._custom.get("color", (0, 0, 1))


@effect("pet")
class PetEffect(Effect):
    def __init__(self, custom: dict, spaz: PlayerSpaz):
        super().__init__(custom, spaz)

    def apply(self):
        Pet(target_node=self.node)


@effect("jojos")
class JojoKanji(Effect):
    def __init__(self, custom: dict, spaz: PlayerSpaz):
        super().__init__(custom, spaz)

    def apply(self):
        Jojos(spaz=self.node)
