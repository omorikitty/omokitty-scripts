# ba_meta require api 9


import babase


# ba_meta export babase.Plugin
class Mods(babase.Plugin):
    def on_app_running(self) -> None:
        from boostrap import Bootstrapper

        Bootstrapper.run(
            modules=[
                'database',
                'games',
                'spaz.player_spaz',
                'stats.statsplayer',
                'session.player_request',
                'session.servermode',
                'activity.maps_overload',
                'activity.colormap',
                'actor.rpwicon_p5',
                'chatcommands.commands',
                'models.store',
                'UI',
            ]
        )

    def on_app_shutdown(self) -> None: ...
