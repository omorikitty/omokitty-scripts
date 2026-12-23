import bascenev1 as bs
from .chat_manager import proccess_command


def custom_filter_chat_message(filter_chat_func):
    def wrapper(msg, client_id):
        result = filter_chat_func(msg, client_id)
        proccess_command(msg, client_id)
        return result

    return wrapper
