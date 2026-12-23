from datetime import datetime
import random
from typing import Sequence
from bascenev1lib.actor.text import Text
import bascenev1


class Persona5StyleDate(bascenev1.Actor):
    """date UI Persona5 Style"""

    def __init__(self):
        super().__init__()
        self.words = []
        self.date = datetime.now()
        alpha = 2
        overhead_texture = bascenev1.gettexture('black')
        month = self.date.month
        day = self.date.day
        dayweek = self._get_weekday_upper(self.date.weekday())

        # mmm is very simple...
        if dayweek == "SATURDAY":
            DEFAULT_COLOR = (0, 1, 1, alpha)
        elif dayweek == "SUNDAY":
            DEFAULT_COLOR = (1, 0, 0, alpha)
        else:
            DEFAULT_COLOR = (0.95, 0.92, 0.88, alpha)

        GREY_COLOR = (0.7, 0.65, 0.55)

        BASE_X = 30
        BASE_Y = -45

        self.overhead = bascenev1.newnode(
            'image',
            attrs={
                'texture': overhead_texture,
                'scale': (999999, 150),
                'color': GREY_COLOR,
                'position': (0, 40),
                'opacity': 0.15,
                'attach': 'topCenter',
            },
        )
        self.overhead.rotate = 7
        # self.overhead2 = bascenev1.newnode(
        #     'image',
        #     attrs={
        #         'texture': overhead_texture,
        #         'scale': (999999, 150),
        #         'color': GREY_COLOR,
        #         'position': (0, 210),
        #         'opacity': 0.5,
        #         'attach': 'topCenter',
        #     },
        # )
        # self.overhead2.rotate = -19

        self.bg = bascenev1.newnode(
            'image',
            attrs={
                'texture': bascenev1.gettexture('clayStroke'),
                'position': (BASE_X + 22, BASE_Y + 4),
                'opacity': 0.8,
                'color': (0, 0, 0),
                'attach': 'topLeft',
                'scale': (75, 100),
                'absolute_scale': True,
            },
        )
        self.bg.rotate = 10
        self.bg2 = bascenev1.newnode(
            'image',
            attrs={
                'texture': bascenev1.gettexture('clayStroke'),
                'position': (BASE_X + 55, BASE_Y - 18),
                'opacity': 0.8,
                'color': (0, 0, 0),
                'attach': 'topLeft',
                'scale': (110, 100),
                'absolute_scale': True,
            },
        )
        self.bg2.rotate = 10

        self.month_text = Text(
            text=str(month),
            position=(BASE_X - 20, BASE_Y + 5),
            h_align=Text.HAlign.LEFT,
            v_align=Text.VAlign.CENTER,
            h_attach=Text.HAttach.LEFT,
            v_attach=Text.VAttach.TOP,
            color=(1, 1, 1, alpha),
            maxwidth=100,
            scale=0.8,
            shadow=0,
        )
        self.month_text.node.flatness = 0.0
        self.month_text.node.rotate = -12
        self.words.append(self.month_text)

        self.separate_day_month = Text(
            text='/',
            position=(BASE_X + 4, BASE_Y - 14),
            h_align=Text.HAlign.LEFT,
            v_align=Text.VAlign.CENTER,
            h_attach=Text.HAttach.LEFT,
            v_attach=Text.VAttach.TOP,
            color=(1, 1, 1, alpha),
            maxwidth=1000,
            scale=0.8,
            shadow=0,
        )
        self.separate_day_month.node.flatness = 0.0
        self.separate_day_month.node.rotate = -210
        self.words.append(self.separate_day_month)

        self.day_text = Text(
            text=str(day),
            position=(BASE_X + 5, BASE_Y),
            h_align=Text.HAlign.LEFT,
            v_align=Text.VAlign.CENTER,
            h_attach=Text.HAttach.LEFT,
            v_attach=Text.VAttach.TOP,
            color=(1, 1, 1, alpha),
            maxwidth=1000,
            scale=1.3,
            shadow=0,
        )
        self.day_text.node.flatness = 0.0
        self.day_text.node.rotate = 3
        self.words.append(self.day_text)

        self.after_text = Text(
            text="After",
            position=(BASE_X - 20, BASE_Y - 35),
            h_align=Text.HAlign.LEFT,
            v_align=Text.VAlign.CENTER,
            h_attach=Text.HAttach.LEFT,
            v_attach=Text.VAttach.TOP,
            color=GREY_COLOR,
            scale=0.55,
            maxwidth=100,
            shadow=0.2,
        )
        self.after_text.node.rotate = 9
        self.after_text.node.flatness = 10
        self.words.append(self.after_text)

        self.school_text = Text(
            text="School",
            position=(BASE_X - 20, BASE_Y - 45),
            h_align=Text.HAlign.LEFT,
            v_align=Text.VAlign.CENTER,
            h_attach=Text.HAttach.LEFT,
            v_attach=Text.VAttach.TOP,
            color=GREY_COLOR,
            maxwidth=100,
            scale=0.55,
            shadow=0.2,
        )
        self.school_text.node.rotate = 9
        self.school_text.node.flatness = 0
        self.words.append(self.school_text)

        self.dayweek_text = Text(
            text=dayweek,
            position=(BASE_X + 13, BASE_Y - 23),
            h_align=Text.HAlign.LEFT,
            v_align=Text.VAlign.CENTER,
            h_attach=Text.HAttach.LEFT,
            v_attach=Text.VAttach.TOP,
            color=DEFAULT_COLOR,
            scale=0.65,
            maxwidth=1000,
            shadow=0,
        )
        self.dayweek_text.node.rotate = 8
        self.dayweek_text.node.flatness = 0.0
        self.words.append(self.dayweek_text)

        self.climate(BASE_X, BASE_Y)

        self.autoretain()

        self.words.append(self.overhead)

    def climate(self, base_x, base_y):
        """Añade ícono de clima según la hora"""

        hora = datetime.now().hour

        if 6 <= hora < 18:
            clima = "☀️"
        else:
            clima = "🌙"

        x, y = base_x + 43, base_y + 10
        self.climate_text = Text(
            text=clima,
            position=(x, y),
            h_align=Text.HAlign.LEFT,
            v_align=Text.VAlign.CENTER,
            h_attach=Text.HAttach.LEFT,
            v_attach=Text.VAttach.TOP,
            color=(1, 1, 1),
            maxwidth=100,
            scale=1.0,
            shadow=0,
        )
        self.climate_text.node.rotate = 0

        cmb = bascenev1.newnode('combine', owner=self.climate_text.node, attrs={'size': 2})
        cmb.connectattr('output', self.climate_text.node, 'position')

        keys_x = {}
        t = 0.0
        for _i in range(10):
            keys_x[t] = x + (random.random() - 0.5) * 0.8
            t += random.random() * 0.1
        keys_x[t] = x
        bascenev1.animate(cmb, 'input0', keys_x, loop=True)

        keys_y = {}
        t = 0.0
        for _i in range(10):
            keys_y[t] = y + (random.random() - 0.5) * 0.8
            t += random.random() * 0.1
        keys_y[t] = y
        bascenev1.animate(cmb, 'input1', keys_y, loop=True)

        self.words.append(self.bg)
        self.words.append(self.climate_text)

    def _get_weekday_upper(self, weekday):
        days = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
        return days[weekday]

    def handlemessage(self, msg):
        if isinstance(msg, bascenev1.DieMessage):

            for w in self.words:
                if w:
                    w.handlemessage(msg)
            super().handlemessage(msg)
