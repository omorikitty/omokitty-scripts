from ..utils import command, server_response
from models.role import Role
import babase


@command(name='help', aliases=['hp'])
def help(ctx): ...


@command(name='end', aliases=['finish'], role=Role.ADMIN)
def end(ctx):
    with ctx.activity.context:
        ctx.activity.end_game()
        server_response(f'Finishing Party...', client_id=None, sender='System')

@command(name='quit', aliases=['q', 'restart', 'reboot'], role=Role.ADMIN)
def restart(ctx):
    babase.quit(confirm=True, quit_type=babase.QuitType.SOFT)