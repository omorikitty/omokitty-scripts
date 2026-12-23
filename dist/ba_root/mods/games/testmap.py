# Released under the MIT License. See LICENSE for details.
#
"""Elimination mini-game."""

# ba_meta require api 9
# (see https://ballistica.net/wiki/meta-tag-system)


import random
from typing import Any, List, override

import bascenev1 as bs
import _bascenev1
import babase
import myassets


class Player(bs.Player['Team']):
    """Our player type for this game."""


class Team(bs.Team[Player]):
    """Our team type for this game."""


# ba_meta export bascenev1.GameActivity
class TestGame(bs.TeamGameActivity[Player, Team]):

    name = ''
    description = ''

    def __init__(self, settings: dict):
        super().__init__(settings)
        self.slow_motion = True
        self.inherits_slow_motion = False
        self.inherits_music = False
        #self.soundtrack = myassets.audio.jackdafunk.get()
        self.ost: bs.Node | None = None
        self.default_music = None
        self.time_limit = 2

    @override
    def on_begin(self) -> None:
        super().on_begin()
        self.setup_standard_time_limit(duration=self.time_limit * 60)

    @override
    def on_transition_in(self) -> None:
        super().on_transition_in()
        #ost = random.choice(self.soundtrack)
        # self.ost = bs.newnode(
        #     'sound',
        #     attrs={
        #         'sound': self.soundtrack,
        #         'positional': False,
        #         'music': True,
        #         'volume': 2.0,
        #         'loop': True,
        #     },
        # )

    def end_game(self) -> None:
        results = bs.GameResults()
        for team in self.teams:
            results.set_team_score(team, 0)
        self.end(results=results, force=True)

    @override
    @classmethod
    def supports_session_type(cls, sessiontype: type[bs.Session]) -> bool:
        return issubclass(sessiontype, bs.DualTeamSession) or issubclass(
            sessiontype, bs.FreeForAllSession
        )

    @override
    @classmethod
    def get_supported_maps(cls, sessiontype: type[bs.Session]) -> list[str]:
        # (Pylint Bug?) pylint: disable=missing-function-docstring
        return ['Football Stadium']

    @override
    def handlemessage(self, msg: Any) -> Any:
        # (Pylint Bug?) pylint: disable=missing-function-docstring

        if isinstance(msg, bs.PlayerDiedMessage):
            super().handlemessage(msg)  # Augment standard.
            self.respawn_player(msg.getplayer(Player))
        else:
            super().handlemessage(msg)
