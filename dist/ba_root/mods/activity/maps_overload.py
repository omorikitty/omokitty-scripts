import functools


def custom(init):
    @functools.wraps(init)
    def wrapper(self, *args, **kwargs):
        init(self, *args, **kwargs)
        from .date_text import Persona5StyleDate
        from .cantoya import GenerateCantoya
        import bascenev1 as bs
        from bascenev1lib.mainmenu import MainMenuActivity

        if isinstance(self.activity, MainMenuActivity):
            return

        self.cantoyas = GenerateCantoya(
            self,
            pool=50,
            scale_range=(0.17, 0.5),
            sway_range=(0.1, 0.15),
            float_speed_range=(0.1, 0.16),
            spread=0.5,
        )

        self.date = Persona5StyleDate()

        self.take_your_heart = bs.NodeActor(
            bs.newnode(
                'text',
                attrs={
                    'v_attach': 'bottom',
                    'h_align': 'center',
                    'color': (0.5, 0.5, 0.5, 1),
                    'shadow': 0.0,
                    'flatness': 0.5,
                    'project_scale': 3,
                    'scale': 0.5,
                    'opacity': 1.0,
                    'vr_depth': -60,
                    'maxwidth': 900,
                    'text': u'𝙏𝘼𝙆𝙀 𝙔𝙊𝙐𝙍 𝙃𝙀𝘼𝙍𝙏',
                },
            )
        )

    return wrapper


from boostrap import Bootstrapper


@Bootstrapper.mod
def init():
    from bascenev1._map import Map
    import bascenev1

    bascenev1.Map.__init__ = custom(Map.__init__)
