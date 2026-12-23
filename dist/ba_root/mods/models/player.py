from typing import Any
import bascenev1 as bs
from chatcommands import utils
from models.effect_player import Effect


class PlayerClient:
    def __init__(self, player: bs.SessionPlayer) -> None:
        self._player = player
        self._client_id = self._player.inputdevice.client_id
        # print(type(self._client_id))

    @property
    def actor(self):
        if not self.ingame():
            raise bs.NotFoundError(f"actor ref no still exists")
        return self.activityplayer.actor

    def ingame(self) -> bool:
        return self._player.in_game

    @property
    def activityplayer(self):
        player = self._player.activityplayer
        if not player:
            raise bs.PlayerNotFoundError()
        return player

    @property
    def ping(self):
        return bs.get_client_ping(self._client_id)

    @property
    def name(self) -> str:
        return self._player.inputdevice.get_v1_account_name(full=True)

    def handle_message(self, msg):
        if self.ingame():
            self.activityplayer.actor.node.handlemessage(msg)

    def notify(self, message: str = "", sender: str = ""):
        utils.server_response(message, client_id=[self._client_id], sender=sender)
