from time import time
import functools
import importlib
from typing import List

GREEN = '\033[92m'
BLUE = '\033[94m'
YELLOW = '\033[93m'
RESET = '\033[0m'


class Bootstrapper:
    _startups = []

    @classmethod
    def mod(cls, func):
        cls._startups.append(func)
        return func

    @classmethod
    def run(cls, modules: List[str]):
        # print(f"\n{BLUE}▶ Boot Modding{RESET}")
        print(f"\n{BLUE}▶ Initializing Boostrap...{RESET}")

        print(f"\n{BLUE}Preparing Import Modules...{RESET}")
        for module in modules:
            importlib.import_module(module)
        print(f"Import {len(modules)} Modules")

        print(f"\n{BLUE}Initializing Services... {RESET}")
        for fn in cls._startups:
            fn()

        print(f"\n{GREEN}Boostrap Completed{RESET}\n", flush=True)
