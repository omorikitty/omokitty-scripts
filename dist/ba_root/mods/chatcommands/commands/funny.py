import bascenev1 as bs
from ..utils import TargetArg, command, Arg
from models.role import Role


@command(
    name="kill",
    args=[Arg("target", TargetArg(optional=True), required=False)],
    aliases=["k"],
    role=Role.VIP,
)
def kill(ctx, target):
    # print(dir(target._player))
    target.handle_message(bs.DieMessage())
    # target.announce(f'tas muelto {target.name}...')


@command(
    name="setname",
    args=[
        Arg("target", TargetArg(optional=True), required=False),
        Arg("name", default="Jhon Doe", merge=True),
    ],
    aliases=["st"],
    role=Role.ADMIN,
)
def setname(ctx, target, name):
    # print(dir(target._player))
    target.setname(name)


@command(name="slow", aliases=["sm"], role=Role.ADMIN)
def slow_motion(ctx):
    with ctx.activity.context:
        gnode = ctx.activity.globalsnode
        flag = not gnode.slow_motion
        gnode.slow_motion = flag
