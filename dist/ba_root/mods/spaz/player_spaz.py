import asyncio
from typing import Sequence, override
import bascenev1lib
from bascenev1lib.actor.playerspaz import PlayerSpaz
import bascenev1 as bs
import babase
from bascenev1lib.actor.spazfactory import SpazFactory
from spaz.effects.register import geteffects
from boostrap import Bootstrapper
from database import Repositories


class PlayerSpazModify(PlayerSpaz):

    # EFFECTS = dict()

    def __init__(
        self,
        player: bs.Player,
        *,
        color: Sequence[float] = (1.0, 1.0, 1.0),
        highlight: Sequence[float] = (0.5, 0.5, 0.5),
        cloud_spaz_def: bs.SpazDef | None = None,
        character: str = "Spaz",
        powerups_expire: bool = True,
    ):
        super().__init__(
            player,
            color=color,
            highlight=highlight,
            character=character,
            cloud_spaz_def=cloud_spaz_def,
            powerups_expire=powerups_expire,
        )

        # self.critical_hit_sound: bs.Sound = myassets.audio.criticalhit.get()
        self.inventory = dict()

        setattr(self.node, "behavior_version", 0)
        setattr(self, "_demo_mode", True)

        # self.jojo = Jojos(spaz=self.node)
        babase.app.create_async_task(self.applyeffects(player))
        # print(dir(self))

    async def applyeffects(self, player):
        account_id = player.sessionplayer.get_account_id()
        inventory = await asyncio.to_thread(Repositories.inventory.get, account_id)
        # print(inventory)
        if not self.is_alive():
            return

        if activity := self.getactivity():
            for name, effect in geteffects().items():
                # {"tag": Tag}
                item = self.inventory["items"].get(name)
                # custom = item["custom"]

                if item is None:
                    # print(f"{name}: {effect}")
                    continue

                # print(item)
                with activity.context:
                    eff = effect(spaz=self, custom=item["custom"] or {})
                    eff.apply()

    @override
    def handlemessage(self, msg):
        if isinstance(msg, bs.HitMessage):
            super().handlemessage(msg)
            damage = int(0.22 * self.node.damage)
            # print(damage)
            if damage >= 500 and msg.hit_type == "punch":
                bs.camerashake(intensity=0.7)
                # self.critical_hit_sound.play(2.0, position=self.node.position)
                SpazFactory.get().punch_sound_stronger.play(
                    1.0,
                    position=self.node.position,
                )
                self.light = bs.newnode(
                    "light",
                    attrs={
                        "position": self.node.position,
                        "color": (1, 0, 0),
                        "volume_intensity_scale": 1.0,
                    },
                )
                bs.animate(
                    self.light, "intensity", {0: 0, 0.2: 1.5, 0.7: 0}, loop=False
                )
                bs.timer(0.7, self.light.delete)
                self.sweat = bs.emitfx(
                    position=self.node.position,
                    chunk_type="sweat",
                    count=60,
                    scale=4.0,
                    spread=0.6,
                )
                self.sparks = bs.emitfx(
                    position=self.node.position,
                    chunk_type="spark",
                    count=45,
                    scale=1.0,
                    spread=1.0,
                )
        elif isinstance(msg, bs.DieMessage):
            super().handlemessage(msg)

        else:
            return super().handlemessage(msg)


@Bootstrapper.mod
def init():
    bascenev1lib.actor.playerspaz.PlayerSpaz = PlayerSpazModify
