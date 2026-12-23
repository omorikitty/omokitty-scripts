import asyncio
from datetime import datetime, timezone
import threading
from typing import List, override

import babase
import _bascenev1
from bascenev1._activitytypes import ScoreScreenActivity
from bascenev1._player import EmptyPlayer
from models.stats import PlayerStats
from models.inventory import Inventory
import bascenev1 as bs
from bascenev1._music import MusicType, setmusic
from boostrap import Bootstrapper
from database import Repositories


class CustomScoreScreen(ScoreScreenActivity):

    transition_time = 0.5
    inherits_tint = True
    inherits_vr_camera_offset = True
    use_fixed_vr_overlay = True

    default_music: MusicType | None = MusicType.SCORES

    def __init__(self, settings: dict):
        super().__init__(settings)
        self._ending = False
        self._background = None

    def on_transition_in(self) -> None:
        from bascenev1lib.actor.tipstext import TipsText
        from bascenev1lib.actor.background import Background
        from activity.date_text import Persona5StyleDate

        super().on_transition_in()

        with self.context:
            self._background = bs.newnode(
                "image",
                attrs={
                    "texture": bs.gettexture("white"),
                    "color": (0, 0, 0),
                    "fill_screen": True,
                    "tilt_translate": -0.3,
                    "has_alpha_channel": True,
                },
            )
            bs.animate(self._background, "opacity", {0.0: 0.5, 0.3: 1.0})

        gnode = self.globalsnode
        gnode.tint = (0.8, 0.1, 0.3)
        gnode.camera_mode = "rotate"

        self.date = Persona5StyleDate().autoretain()

    def on_begin(self) -> None:
        super().on_begin()
        mesh = bs.getmesh("thePadLevel")
        cmesh = bs.getcollisionmesh("thePadLevelCollide")
        bottom_mesh = bs.getmesh("thePadLevelBottom")
        color_texture = bs.gettexture("thePadLevelColor")
        bgtex = bs.gettexture("menuBG")
        bgmesh = bs.getmesh("thePadBG")

        self.bottom = bs.NodeActor(
            bs.newnode(
                "terrain",
                attrs={
                    "mesh": bottom_mesh,
                    "lighting": False,
                    "reflection": "soft",
                    "reflection_scale": [0.45],
                    "color_texture": color_texture,
                },
            )
        )
        self.terrain = bs.NodeActor(
            bs.newnode(
                "terrain",
                attrs={
                    "mesh": mesh,
                    "collision_mesh": cmesh,
                    "color_texture": color_texture,
                    "reflection": "soft",
                    "reflection_scale": [0.3],
                },
            )
        )
        self.bgterrain = bs.NodeActor(
            bs.newnode(
                "terrain",
                attrs={
                    "mesh": bgmesh,
                    "color": (0.92, 0.91, 0.9),
                    "lighting": False,
                    "background": True,
                    "color_texture": bgtex,
                },
            )
        )
        records = self.stats.get_records()
        preload_stats = self.preload_stats_data(records)
        self.update_stats(preload_stats)

        self.fade_backgroun()

    def fade_backgroun(self):
        bs.animate(self._background, "opacity", {5: 0})

    def _player_press(self) -> None:
        # If server-mode is handling this, don't do anything ourself.
        if self._server_transitioning is True:
            return
        # from bascenev1lib.actor.background import Background

        interval = 0.3
        # self._background = Background(fade_time=interval, start_faded=False, show_logo=False)
        self._ending = True

        def end():
            self.end()

        bs.timer(interval + 0.15, end)

    def preload_stats_data(self, records):
        bulk_data = []
        seen = set()
        for entry in records.values():
            account_id = entry.player.get_account_id()
            if not account_id or account_id in seen:
                continue
            seen.add(account_id)
            bulk_data.append(
                PlayerStats(
                    _id=account_id,
                    kills=entry.accum_kill_count,
                    score=entry.accumscore,
                    deaths=entry.accum_killed_count,
                    matches=1,
                    name=entry.name_full,
                    last_time=datetime.now(timezone.utc).isoformat(),
                )
            )
        return bulk_data

    def update_stats(self, batch_data: List[PlayerStats]):
        if not batch_data:
            return
        threading.Thread(
            target=Repositories.stats.batch, args=(batch_data,), daemon=True
        ).start()
        print(f"Total Stats Updates: {len(batch_data)}")


@Bootstrapper.mod
def init():
    bs.ScoreScreenActivity = CustomScoreScreen
    # print(f'stats players succes')
