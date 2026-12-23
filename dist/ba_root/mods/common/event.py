from typing import Callable, List

suscribers: dict[str, List[Callable]] = {}


# def suscribe(eventype: str, func: Callable) -> Callable:
#     if not eventype in suscribers:
#         suscribers[eventype] = []
#     suscribers[eventype].append(func)
#     return func


# the best... xdd
def suscribe(eventype: str):
    def wraper(func):
        if not eventype in suscribers:
            suscribers[eventype] = []
        suscribers[eventype].append(func)
        return func

    return wraper


def notify(eventype: str, obj_data):
    if not eventype in suscribers:
        return
    # announce
    for handler in suscribers[eventype]:
        handler(obj_data)
