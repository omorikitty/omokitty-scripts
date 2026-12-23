from ast import alias
import asyncio

from ..utils import TupleArg, TargetArg, command, server_response, Arg, everyone
from database import Repositories
from models.role import Role
from spaz import effects
import babase


async def _fetch_stats_async_(ctx) -> None:
    stats = await asyncio.to_thread(Repositories.stats.get, ctx.account_id) or {}
    name = str(stats.get("name") or "Player")
    kills = stats.get("kills", 0)
    deaths = stats.get("deaths", 0)
    score = stats.get("score", 0)
    matches = stats.get("matches", 0)

    message = (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"  {name}'s Stats\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"  ⁍ Kills:   {kills}\n"
        f"  ⁍ Deaths:  {deaths}\n"
        f"  ⁍ Score:   {score}\n"
        f"  ⁍ Matches: {matches}"
    )

    server_response(
        message,
        client_id=[ctx.client_id],
    )


@command(name="accountid", aliases=["id", "pb"], role=Role.USER)
def fetch_account_id(ctx):
    ctx.player.notify(f"Your Account id: {ctx.account_id}")


@command(name="me", aliases=["stats"], role=Role.USER)
def stats(ctx):
    babase.app.create_async_task(_fetch_stats_async_(ctx))


@command(
    name="say",
    args=[Arg("message", required=True, merge=True)],
    aliases=["s", "sy"],
    usage="Example: /say <message>",
    role=Role.USER,
)
def say(ctx, message):
    server_response(message, client_id=None, sender="Server")


@command(
    name="ping",
    args=[Arg("target", TargetArg(optional=True), required=False)],
    aliases=["pg"],
    role=Role.USER,
    usage="/ping or /ping <index/client_id>",
)
def ping(ctx, target):
    print(ctx.args)
    server_response(f"{target.name}'s")
    server_response(f"Ping: {target.ping}ms")


@command(name="pingall", role=Role.USER)
def pingall(ctx):
    server_response(f"🌐︎ Ping Players")
    for player in everyone(ctx.session):
        server_response(f"{player.name}'s: {player.ping}ms")


@command(
    name="settag",
    args=[
        Arg("tag", merge=True, default="<set your tag>"),
        Arg("color", TupleArg, default=(1, 1, 1)),
    ],
    role=Role.USER,
    aliases=["stag", "stt"],
    usage="/settag <tag> <color>\nExample: /settag mytag (1,1,1)[r,g,b]",
)
def settag(ctx, tag, color):
    effect = ctx.player.actor.inventory
    if t := effect.get("tag"):
        effect["tag"].update({"tag": tag, "color": color})
        Repositories.inventory.update(ctx.account_id, effect)
