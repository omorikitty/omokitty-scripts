import asyncio
from datetime import datetime
import functools
import logging
from typing import Callable, List
import babase
import bascenev1
from models.inventory import Inventory
from models.stats import PlayerStats
from boostrap import Bootstrapper
from database import Repositories
import bascenev1 as bs


class JoinPlayer:
    _criticals: List[Callable] = []
    _cosmetic: List[Callable] = []

    @classmethod
    def critical(cls, func: Callable) -> Callable:
        cls._criticals.append(func)
        return func
        # print(f'{func.__name__}')

    @classmethod
    def cosmetic(cls, func: Callable) -> Callable:
        cls._criticals.append(func)
        return func
        # print(f'{func.__name__}')

    async def execute(self, name_player, account, client):
        # criticals
        for fn in self._criticals:
            try:
                await asyncio.to_thread(fn, name_player, account, client)
            except Exception as e:
                raise e


handler = JoinPlayer()


def expirate(till: str) -> bool:
    for fmt in ("%d/%m/%Y, %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(till, fmt) < datetime.now()
        except ValueError:
            continue
    return False


def message(msg: str, client: int, private=True, color=(1, 1, 1)):
    bascenev1.broadcastmessage(msg, clients=[client], transient=private, color=color)


def kick(client: int, reason: str):
    message(reason, client, color=(0.8, 0.4, 0.6))
    babase.pushcall(
        lambda: babase.apptimer(
            0.05, lambda: bascenev1.disconnect_client(client, ban_time=1000)
        ),
        from_other_thread=True,
    )


@JoinPlayer.critical
def boostrap_data(name_player, account, client):
    result = Repositories.stats.get(account)
    if result is None:
        message(
            f"Welcome {name_player}. We are saving your data; please wait a moment...",
            client,
            color=(1, 1, 0),
        )
        Repositories.stats.default(account, PlayerStats(_id=account, name=name_player))
        Repositories.inventory.default(account, Inventory())
        return False


@JoinPlayer.critical
def ban(name_player, account, client):
    ban_data = Repositories.bans.get(account)
    if not ban_data:
        return False
    till = ban_data.get("till")
    is_temp = isinstance(till, str)

    if is_temp and expirate(till):
        Repositories.bans.delete(account)
        return True

    ban_state_msg = till if is_temp else "Never"
    kick(client, f"You have been banned. Ban Expires on: {ban_state_msg} IST")
    return False


@JoinPlayer.critical
def check_expire_items(name_player, account, client):
    inventory = Repositories.inventory.get(account)
    item = inventory["items"]
    changed = False

    for item_name, value in list(item.items()):
        expire = value.get("expire")
        if expire and expirate(expire):
            item.pop(item_name)
            message(f"{item_name} Expired", client)
            changed = True

    if changed:
        Repositories.inventory.update(account, inventory, final=True)


def on_player_request_decorate(func):
    @functools.wraps(func)
    def on_player_request(self, player) -> bool:
        result = func(self, player)
        account_id = player.get_account_id()
        client_id = player.inputdevice.client_id
        name_full = player.inputdevice.get_v1_account_name(full=True)
        # print(account_id)
        if account_id is None:
            return False

        babase.app.create_async_task(handler.execute(name_full, account_id, client_id))
        return result

    return on_player_request


def on_player_leave_decorate(func):
    @functools.wraps(func)
    def wrapper(self, sessionplayer: bs.SessionPlayer):
        accountid = sessionplayer.get_account_id()
        try:
            return func(self, sessionplayer)
        finally:
            if accountid is not None:
                try:
                    Repositories.stats.leave(accountid)
                except Exception:
                    logging.warning("error guardando a %s al salir", accountid)
                    return

    return wrapper


@Bootstrapper.mod
def init():
    bascenev1.Session.on_player_request = on_player_request_decorate(
        bascenev1.Session.on_player_request
    )
    bascenev1.Session.on_player_leave = on_player_leave_decorate(
        bascenev1.Session.on_player_leave
    )
    # print(f'Modding -> {on_player_request_decorate.__name__}')
