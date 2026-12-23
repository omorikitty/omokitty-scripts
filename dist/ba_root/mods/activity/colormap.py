from datetime import datetime

import bascenev1 as bs
from actor.bakudo import BakudoBall


def on_transition_in(func):
    def wrapper(self, *args, **kwargs):
        func(self, *args, **kwargs)
        # self.globalsnode.tint = (0.663, 0.678, 0.688)
        self.bakudo = BakudoBall(position=self.map.get_def_point('flag_default')).autoretain()

    return wrapper


from boostrap import Bootstrapper


@Bootstrapper.mod
def setup():
    bs.GameActivity.on_transition_in = on_transition_in(bs.GameActivity.on_transition_in)
