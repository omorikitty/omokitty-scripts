import random
from typing import Any

import bascenev1 as bs


# ゴゴゴ
# efecto bizarro :v
class Jojos(bs.Actor):
    def __init__(self, spaz: bs.Node) -> None:
        super().__init__()
        if not spaz:
            return

        self.spaz = player_node = spaz

        kanji_config = [
            {"pos": (0.3, 0.7, 0), "scale": 0.01, "text": "?"},
            {"pos": (-0.3, 0.5, 0), "scale": 0.00700, "text": "ゴ"},
            {"pos": (0.28, 0.3, 0), "scale": 0.006800, "text": "ゴ"},
            {"pos": (0, 0.1, 0), "scale": 0.006500, "text": "ゴ"},
            {"pos": (0.1, -0.2, 0), "scale": 0.00500, "text": "ゴ"},
        ]

        for i, config in enumerate(kanji_config):
            # overhead
            pos_math = bs.newnode(
                'math', owner=player_node, attrs={'input1': config["pos"], 'operation': 'add'}
            )
            player_node.connectattr('torso_position', pos_math, 'input2')

            ch = player_node.highlight

            kanji = bs.newnode(
                'text',
                owner=player_node,
                attrs={
                    'text': config["text"],
                    'in_world': True,
                    'shadow': 0.0,
                    'flatness': 1.5,
                    'color': (
                        ch[0],
                        ch[1],
                        ch[2],
                        2,
                    ),  # tuple(c * 2 for c in ch),
                    'scale': 0.0,
                    'h_align': 'center',
                    'v_align': 'center',
                    'opacity': 1.0,
                },
            )

            vib = bs.newnode('combine', owner=kanji, attrs={'size': 3})

            seed = i * 2.7
            random.seed(seed)

            vib_x = {}
            t = 0.0
            amplitude = 0.07

            for j in range(10):
                vib_x[t] = (random.random() - 0.5) * amplitude
                t += 0.03

                vib_x[t] = (random.random() - 0.5) * (amplitude * 0.2)
                t += 0.05

            vib_x[t] = 0.0
            bs.animate(vib, 'input0', vib_x, loop=True)

            vib_y = {}
            t = 0.0
            for j in range(10):
                vib_y[t] = (random.random() - 0.5) * amplitude * 0.8
                t += 0.03
                vib_y[t] = (random.random() - 0.5) * amplitude * 0.15
                t += 0.05

            vib_y[t] = 0.0
            bs.animate(vib, 'input1', vib_y, loop=True)

            vib_z = {}
            t = 0.0
            for j in range(6):
                vib_z[t] = (random.random() - 0.5) * 0.05
                t += 0.06
            vib_z[t] = 0.0
            bs.animate(vib, 'input2', vib_z, loop=True)

            final = bs.newnode('math', owner=kanji, attrs={'operation': 'add'})
            pos_math.connectattr('output', final, 'input1')
            vib.connectattr('output', final, 'input2')
            final.connectattr('output', kanji, 'position')

            delay = i * 0.04
            bs.animate(
                kanji,
                'scale',
                {
                    delay: 0.0,
                    delay + 0.05: config["scale"],
                    delay + 0.1: config["scale"],
                    delay + 0.15: config["scale"],
                    delay + 0.2: config["scale"],
                    delay + 0.3: config["scale"],
                    delay + 0.4: config["scale"],
                },
            )

    def handlemessage(self, msg: Any) -> Any:
        return super().handlemessage(msg)
