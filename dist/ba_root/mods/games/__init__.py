import sys
import os
import babase
import importlib

sys.path.append(babase.app.env.python_directory_user + "/games")
games = os.listdir("ba_root/mods/games")
for game in games:
    if game.endswith(".py"):
        # print(game)
        importlib.import_module("games." + game[:-3])
