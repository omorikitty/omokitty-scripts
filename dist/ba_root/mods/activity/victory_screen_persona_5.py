import datetime
from typing import List, Optional, override

import bascenev1 as bs
from bascenev1lib.actor.text import Text
from bascenev1lib.actor.image import Image
from bascenev1lib.activity.multiteamscore import MultiTeamScoreScreenActivity
import random
import math


class P5DayTransition(MultiTeamScoreScreenActivity):
    """Persona 5 Calendar Effect"""

    def __init__(self, settings: dict):
        super().__init__(settings=settings)
        self.weekdays = [
            "MONDAY",
            "TUESDAY",
            "WEDNESDAY",
            "THURSDAY",
            "FRIDAY",
            "SATURDAY",
            "SUNDAY",
        ]
        self.weekdays_nodes: List[tuple[bs.Node, bs.Node]] = []
        self.offset_x = 170
        self._weekday_offset_y = -10
        self._day_offset_y = 25
        self.day = 0
        self.animation_running = False
        self.transition_time = 0.5

    @override
    def on_begin(self) -> None:
        super().on_begin()
        self.calendar(offset_x=self.offset_x)

    def calc_date_weekday(self, offset_day, days):
        today = datetime.date.today()
        return today + datetime.timedelta(days=offset_day + days)

    def get_weekday(self, date):
        return self.weekdays[date.weekday()]

    def calendar(self, offset_x: int = 200):

        # mmm..
        for offset_day in range(-3, 4):

            date = self.calc_date_weekday(offset_day=offset_day, days=self.day)
            weekday = self.get_weekday(date)
            date_day, date_weekday = (date.day, weekday)

            x_offset_weekdays = offset_day * offset_x
            curve_offset = self.get_curve(x_offset=x_offset_weekdays)
            y_day, y_weekday = (
                self._day_offset_y + curve_offset,
                self._weekday_offset_y + curve_offset,
            )

            scale = 2.0 if offset_day != 1 else 2.7

            if weekday == 'SATURDAY':
                color = (0, 1, 1, 2)
            elif weekday == 'SUNDAY':
                color = (1, 0.2, 0.3, 2)
            else:
                color = (0.6, 0.6, 0.7, 1)
            # day
            day_node = self._text(
                str(date_day),
                x=x_offset_weekdays,
                y=y_day + scale,
                scale=scale,
                angle=-5,
                color=color,
            )

            # weekday
            weekday_node = self._text(
                date_weekday,
                x=x_offset_weekdays,
                y=y_weekday,
                scale=0.8,
                angle=10,
                color=(0.5, 0.5, 0.5, 1),
            )
            self.weekdays_nodes.append((day_node, weekday_node))

        self.day += 1

        self.next_day()

        bs.timer(3, self.moveleft)

    def get_curve(
        self,
        x_offset,
        amplitude: int = 60,
    ):
        """Calcula el offset de la curva para una posición X"""

        return -amplitude * math.cos(x_offset)

    def moveleft(self):
        if self.animation_running:
            return
        self.animation_running = True
        for day_node, wk_node in list(self.weekdays_nodes):
            for node in (day_node, wk_node):
                x, y = node.position
                x_offset = x - self.offset_x
                bs.animate_array(
                    node,
                    "position",
                    2,
                    {0.0: (x, y), 0.08: (x_offset, y + self.get_curve(x_offset))},
                )
                if x_offset < (-self.offset_x * 3):
                    self.remove_weekday(node)

        self.animation_running = False

    def remove_weekday(self, node):
        bs.animate(node, "scale", {0.0: 2.0, 0.35: 0})
        bs.animate(node, "rotate", {0.0: 0.0, 0.5: 360.0})
        bs.animate(node, "opacity", {0.0: 1.0, 0.55: 0})
        bs.timer(0.6, node.delete)
        self.weekdays_nodes.pop(0)

    def next_day(self):
        x_pos = 4 * self.offset_x
        curve = self.get_curve(x_pos)
        y_pos = (curve + self._day_offset_y, curve + self._weekday_offset_y)
        next_weekday = self.calc_date_weekday(offset_day=3, days=self.day)

        next_weekday_day_text = self._text(
            str(next_weekday.day),
            x=x_pos,
            y=y_pos[0],
            scale=2.0,
            color=(0.5, 0.5, 0.5, 1),
            angle=-5,
        )
        next_weekday_text = self._text(
            self.get_weekday(next_weekday),
            x=x_pos,
            y=y_pos[1],
            scale=0.7,
            angle=10,
            color=(0.5, 0.5, 0.5, 1),
        )
        self.weekdays_nodes.append((next_weekday_day_text, next_weekday_text))

    def _text(
        self,
        text: str,
        x: float,
        y: float,
        scale: float,
        color: tuple,
        fade_delay: float = 0.0,
        angle: float = 0,
    ):
        """Crear texto con fade in"""
        n = bs.newnode(
            'text',
            attrs={
                'text': text,
                'scale': scale,
                'position': (x, y),
                'h_align': 'center',
                'shadow': 0,
                'flatness': 1,
                'maxwidth': 100,
                'v_align': 'center',
                'rotate': angle,
                'color': (1.0, 1.0, 1.0, 0.0),
            },
        )
        bs.animate(n, 'scale', {0.0: scale / 2, scale * 0.02: scale})
        bs.animate_array(
            n, 'color', size=4, keys={fade_delay: (1.0, 1.0, 1.0, 0.0), fade_delay + 0.5: color}
        )
        return n
