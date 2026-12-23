import functools
import babase
import bascenev1 as bs
import myassets
from bascenev1lib.actor.spazappearance import Appearance
from bascenev1._lobby import ChangeMessage

# ba_meta require api 9


def register_character():
    uitex = myassets.textures
    chars = myassets.characters

    a = Appearance('Paige')
    a.character = chars.paige
    a.icon_texture = uitex.paige_icon_texture
    a.icon_mask_texture = uitex.paige_icon_mask
    a.default_color = (0.5, 0.0, 0.5)
    a.default_highlight = (1, 1, 1)


def _cycle(original):
    @functools.wraps(original)
    def handle(self, msg):
        if getattr(msg, 'what', None) == 'character':
            self._cloud_icon = None
            self._cloud_spaz_def = None
            self._cloud_made_look = None
            self._character_names = sorted(babase.app.classic.spaz_appearances, key=str.lower)
            self._click_sound.play()
            self._character_index = (self._character_index + msg.value) % len(self._character_names)
            self._update_text()
            self._update_icon()
            return None
        return original(self, msg)

    return handle


# ba_meta export babase.Plugin
class profiles(babase.Plugin):
    def on_app_running(self):
        register_character()
        bs.Chooser.handlemessage = _cycle(bs.Chooser.handlemessage)
