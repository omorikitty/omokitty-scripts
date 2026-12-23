import random
from typing import Any, List, Sequence, override

import babase
import myassets
import _bascenev1
from bascenev1 import _playlist
from bascenev1._multiteamsession import MultiTeamSession, ShuffleList
from bascenev1._player import EmptyPlayer
from bascenev1._team import EmptyTeam
from bascenev1._gameactivity import GameActivity
import bascenev1 as bs
from bascenev1lib.activity.drawscore import DrawScoreScreenActivity
from bascenev1lib.activity.freeforallvictory import FreeForAllVictoryScoreScreenActivity
from bascenev1lib.actor.playerspaz import PlayerSpaz


class Persona5Session(bs.FreeForAllSession):

    def __init__(self) -> None:
        super().__init__()
        self.lobby_activity()

    def lobby_activity(self):
        activity = _bascenev1.newactivity(Persona5StyleActivity, {})
        self.setactivity(activity)

    @override
    def _switch_to_score_screen(self, results: bs.GameResults) -> None:
        # pylint: disable=cyclic-import
        from efro.util import asserttype
        from bascenev1lib.activity.multiteamvictory import (
            TeamSeriesVictoryScoreScreenActivity,
        )
        from bascenev1lib.activity.freeforallvictory import (
            FreeForAllVictoryScoreScreenActivity,
        )
        from bascenev1lib.activity.drawscore import DrawScoreScreenActivity
        from activity.victory_screen_persona_5 import P5DayTransition

        winners = results.winnergroups

        # If there's multiple players and everyone has the same score,
        # call it a draw.
        if len(self.sessionplayers) > 1 and len(winners) < 2:
            self.setactivity(_bascenev1.newactivity(P5DayTransition, {'results': results}))
        else:
            # Award different point amounts based on number of players.
            point_awards = self.get_ffa_point_awards()

            for i, winner in enumerate(winners):
                for team in winner.teams:
                    points = point_awards[i] if i in point_awards else 0
                    team.customdata['previous_score'] = team.customdata['score']
                    team.customdata['score'] += points

            series_winners = [
                team
                for team in self.sessionteams
                if team.customdata['score'] >= self._ffa_series_length
            ]
            series_winners.sort(
                reverse=True,
                key=lambda t: asserttype(t.customdata['score'], int),
            )
            if len(series_winners) == 1 or (
                len(series_winners) > 1
                and series_winners[0].customdata['score'] != series_winners[1].customdata['score']
            ):
                self.setactivity(
                    _bascenev1.newactivity(
                        P5DayTransition,
                        {'winner': series_winners[0]},
                    )
                )
            else:
                self.setactivity(
                    _bascenev1.newactivity(
                        P5DayTransition,
                        {'results': results},
                    )
                )

    @override
    def on_activity_end(self, activity: bs.Activity, results: Any) -> None:
        # pylint: disable=cyclic-import
        from bascenev1lib.tutorial import TutorialActivity
        from bascenev1lib.activity.multiteamvictory import (
            TeamSeriesVictoryScoreScreenActivity,
        )
        from bascenev1._activitytypes import (
            TransitionActivity,
            JoinActivity,
            ScoreScreenActivity,
        )

        # If we have a tutorial to show, that's the first thing we do no
        # matter what.
        if self._tutorial_activity_instance is not None:
            self.setactivity(self._tutorial_activity_instance)
            self._tutorial_activity_instance = None

        # If we're leaving the tutorial activity, pop a transition activity
        # to transition us into a round gracefully (otherwise we'd snap from
        # one terrain to another instantly).
        elif isinstance(activity, TutorialActivity):
            self.setactivity(_bascenev1.newactivity(TransitionActivity))

        # If we're in a between-round activity or a restart-activity, hop
        # into a round.
        elif isinstance(activity, (JoinActivity, TransitionActivity, ScoreScreenActivity)):
            # If we're coming from a series-end activity, reset scores.
            if isinstance(activity, TeamSeriesVictoryScoreScreenActivity):
                self.stats.reset()
                self._game_number = 0
                for team in self.sessionteams:
                    team.customdata['score'] = 0

            # Otherwise just set accum (per-game) scores.
            else:
                self.stats.reset_accum()

            next_game = self._next_game_instance

            self._current_game_spec = self._next_game_spec
            self._next_game_spec = self._playlist.pull_next()
            self._game_number += 1

            # Instantiate the next now so they have plenty of time to load.
            self._instantiate_next_game()

            # (Re)register all players and wire stats to our next activity.
            for player in self.sessionplayers:
                # ..but only ones who have been placed on a team
                # (ie: no longer sitting in the lobby).
                try:
                    has_team = player.sessionteam is not None
                except babase.NotFoundError:
                    has_team = False
                if has_team:
                    self.stats.register_sessionplayer(player)
            self.stats.setactivity(next_game)

            # Now flip the current activity.
            self.setactivity(next_game)

        # If we're leaving a round, go to the score screen.
        else:
            self._switch_to_score_screen(results)


class Persona5StyleActivity(GameActivity[bs.Player, bs.Team]):
    name = ''
    description = ''
    show_controls_guide = False
    default_music = None

    @override
    def __init__(self, settings: dict):

        super().__init__(settings)
        self.slow_motion = False
        self.inherits_slow_motion = False
        self.inherits_music = False
        self.time_limit = 3
        # random.seed(123)
        #self.soundtrack = myassets.audio.jackdafunk.get()
        self.default_music = None

    @classmethod
    def get_supported_maps(cls, sessiontype: _playlist.Session) -> List[str]:
        return ['Courtyard']

    @override
    def on_begin(self) -> None:

        super().on_begin()

        self.setup_standard_time_limit(duration=self.time_limit * 60)

    @override
    def on_transition_in(self) -> None:
        super().on_transition_in()
        # self.ost = bs.newnode(
        #     'sound',
        #     attrs={'sound': self.soundtrack, 'positional': False, 'music': True, 'volume': 2.0},
        # )
        # print(dir(self.ost))

    @override
    def spawn_player_spaz(
        self, player: bs.Player, position: Sequence[float] = (0, 0, 0), angle: float | None = None
    ) -> PlayerSpaz:
        return super().spawn_player_spaz(
            player, self.map.get_ffa_start_position(self.players), angle
        )

    @override
    def end_game(self) -> None:
        results = bs.GameResults()
        for team in self.teams:
            results.set_team_score(team, 0)
        self.end(results=results, delay=3, force=True)

    @override
    def handlemessage(self, msg: Any) -> Any:
        # (Pylint Bug?) pylint: disable=missing-function-docstring

        if isinstance(msg, bs.PlayerDiedMessage):
            # Augment standard behavior.
            super().handlemessage(msg)

            player = msg.getplayer(bs.Player)
            self.respawn_player(player)
        else:
            return super().handlemessage(msg)
        return None
