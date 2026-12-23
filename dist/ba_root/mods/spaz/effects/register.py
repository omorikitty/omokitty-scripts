from models.effect_player import Effect

effects: dict[str, type["Effect"]] = {}


def effect(name: str):
    if not name:
        raise ValueError("effect name cannot be empty")

    def wrapper(cls: type["Effect"]) -> type["Effect"]:
        if name in effects:
            raise RuntimeError(f"effect {name} is already exists")
        effects[name] = cls
        return cls

    return wrapper


def geteffects():
    return effects.copy()
