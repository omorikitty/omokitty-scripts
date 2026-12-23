import asyncio
from dataclasses import dataclass
from opcode import opname
from typing import (
    Any,
    Callable,
    Dict,
    List,
    Optional,
    Protocol,
    Sequence,
    Tuple,
    Type,
    Union,
)
from database import Repositories
from common.config.config_loader import ConfigFactory
from models.command import CommandContext
from models.role import Role
from models.player import PlayerClient
import bascenev1 as bs
import _bascenev1

COMMANDS: Dict[str, Dict] = {}


class UsageError(Exception):
    """return error command"""


class SpecType(Protocol):
    def parse(self, token: str, ctx, name): ...


class TargetArg:
    def __init__(self, optional: bool = False):
        self.optional = optional

    def parse(self, token, ctx, name):
        return target_player(token, ctx, optional=self.optional)


class IntArg:
    def __init__(self) -> None:
        pass

    def parse(self, token, ctx, name):
        if not token.isdigit():
            raise UsageError(f"an integer-type argument was expected")
        return int(token)


class TupleArg:
    def __int__(self):
        pass

    def parse(self, token: str, ctx, name):
        if not token.startswith("("):
            raise UsageError(f"{name} debe ser una tupla")
        return


@dataclass
class Arg:
    name: str
    type: Any = None
    default: Any = None
    merge: bool = False
    required: bool = False


class GetPlayerStrategy:
    @staticmethod
    def client(players: list[bs.SessionPlayer], client) -> bs.SessionPlayer | None:
        return next(
            (splayer for splayer in players if splayer.inputdevice.client_id == client),
            None,
        )

    @staticmethod
    def index(players: list[bs.SessionPlayer], index: int) -> bs.SessionPlayer | None:
        return players[index] if 0 <= index < len(players) else None


def parser_args_compile(specs: Sequence[Arg]):
    def wrapper(ctx: "CommandContext") -> dict:
        parsed = {}
        tokens = ctx.args
        i = 0
        for spec in specs:

            if i < len(tokens):
                token = " ".join(tokens[i:]) if spec.merge else tokens[i]
                i = len(tokens) if spec.merge else i + 1
                parsed[spec.name] = (
                    spec.type.parse(token, ctx, spec.name) if spec.type else token
                )
            elif spec.required:
                raise UsageError(f"the '{spec.name}' argument is missing.")
            elif spec.type:
                parsed[spec.name] = spec.type.parse(None, ctx, spec.name)
            else:
                parsed[spec.name] = spec.default

        return parsed

    return wrapper


def command(
    name: str,
    role: Role = Role.USER,
    args: Optional[Sequence[Arg]] = None,
    aliases: Optional[Sequence[str]] = None,
    usage: str = "",
):

    parsed_args = parser_args_compile(args or [])

    def deco(func: Callable):
        entry = {"func": func, "args": parsed_args, "role": role, "usage": usage}
        COMMANDS[name.lower()] = entry
        if aliases:
            for alias in aliases:
                COMMANDS[alias.lower()] = entry

        return func

    return deco


# clientid: 113 or index: 1
def resolve_player(ctx, token: str | None) -> bs.SessionPlayer | None:
    if not token.isdigit():
        raise UsageError(
            f"target: '{token}' must be an integer; use 'clientid' or 'id'"
        )

    if not token:
        raise UsageError("no target")

    players = ctx.session.sessionplayers
    idx = int(token)
    if len(token) == 1:
        return GetPlayerStrategy.index(players, idx)

    return GetPlayerStrategy.client(players, idx)


def target_player(token: str | None, ctx, optional: bool) -> PlayerClient:
    if token is None and optional:
        return ctx.player
    player = resolve_player(ctx, token)
    if player is None:
        raise UsageError(f"Target Not Found")
    return PlayerClient(player)


def command_line(msg: str) -> Tuple[str, List[str]]:
    parts = msg.split(" ")
    command_name = parts[0][1:].lower()
    args = parts[1:]
    return (command_name, args)


def get_roster_info_player(client_id, roster) -> dict:
    data = next((r for r in roster if r["client_id"] == client_id), None)
    if data is None:
        raise bs.PlayerNotFoundError()

    in_lobby = len(data["players"]) == 0
    display_name = (
        data["display_string"] if in_lobby else data["players"][0]["name_full"]
    )
    account_id = data.get("account_id")
    return {
        "display_name": display_name,
        "account_id": account_id,
    }


def build_context_command(msg: str, client_id: int) -> CommandContext:
    roster, session, activity = (
        _bascenev1.get_game_roster(),
        _bascenev1.get_foreground_host_session(),
        _bascenev1.get_foreground_host_activity(),
    )
    command_name, token_args = command_line(msg)
    rplayer = get_roster_info_player(client_id, roster)
    player = GetPlayerStrategy.client(session.sessionplayers, client_id)
    client_player = PlayerClient(player) if player else None

    return CommandContext(
        command=command_name,
        args=token_args,
        display_name=rplayer["display_name"],
        client_id=client_id,
        player=client_player,
        session=session,
        activity=activity,
        account_id=rplayer["account_id"],
    )


def server_response(
    msg: str, client_id: Sequence[int] | None = None, sender: str | None = None
):
    for line in msg.splitlines():
        _bascenev1.chatmessage(
            line,
            clients=client_id,
            sender_override=sender if sender else "",
        )


def everyone(session) -> list[PlayerClient]:
    clients = []
    for player in session.sessionplayers:
        clients.append(PlayerClient(player))
    return clients


async def get_role(account_id):
    result = await asyncio.to_thread(Repositories.roles.get, account_id)
    role = Role.from_name(result["authority"]) if result else Role.USER
    return role
