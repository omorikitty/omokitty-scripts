import babase
from common.config.config_loader import ConfigFactory
from .utils import (
    COMMANDS,
    Arg,
    UsageError,
    build_context_command,
    server_response,
    parser_args_compile,
    get_role,
)

config = ConfigFactory.get("config.toml", section="chat_commands")
prefixes = config["prefixes"]


def prefix(msg) -> bool:
    for p in prefixes:
        if msg.startswith(p):
            return True
    return False


def proccess_command(msg, client_id):
    if not prefix(msg):
        return msg
    babase.app.create_async_task(_on_command_proccess(msg, client_id))
    return None


async def _on_command_proccess(msg, client_id):

    context = build_context_command(msg, client_id)
    entry = COMMANDS.get(context.command)

    if entry is None:
        server_response(
            f'The command "{context.command}" does not exist.', client_id=[client_id]
        )
        return

    role = await get_role(context.account_id)
    if role < entry["role"]:
        server_response(
            f"You do not have permission to use the command.", client_id=[client_id]
        )
        return

    try:
        args = entry["args"](context)
        entry["func"](context, **args)
    except UsageError as e:
        server_response((f"{e}\n" f"  ⤷ Use: {entry['usage']}"))


def _test_proccess_command_(msg, client_id):
    raw_msg = msg.strip().lower()
    # print(raw_msg)
    if not raw_msg.startswith("."):
        return msg

    try:
        context = build_context_command(msg, client_id)
        # print(f'context as builded: \n{context}')
        entry = COMMANDS[context.command]
        # print(f'Command: {entry}')
        entry_args_test = [
            Arg(name="target"),
            Arg(name="reason", required=True),
        ]
        args = parser_args_compile(entry_args_test)
        print(args(context))
    except UsageError as e:
        server_response(f"{e}", client_id=client_id, sender="\ue063System")
    return msg
