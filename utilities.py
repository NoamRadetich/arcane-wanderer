# ---------------------------
# importing libraries
# ---------------------------
import pygame
import sys
import os
from os import path, walk, listdir
from os.path import join
import pymunk
from pytmx.util_pygame import load_pygame
import random

pygame.init()


SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 32
font = pygame.font.SysFont("segoeuiemoji", 14, bold=True)

display_surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))


# ---------------------------
# Get the correct base path for resources
# ---------------------------
if getattr(sys, "frozen", False):
    # Running as PyInstaller executable
    BASE_PATH = sys._MEIPASS
else:
    # Running as normal Python script
    BASE_PATH = os.path.dirname(os.path.abspath(__file__))


def get_resource_path(*args):
    """Get the correct path to resources, whether running as script or executable."""
    return os.path.join(BASE_PATH, "resources", *args)


# ---------------------------
# maps
# ---------------------------
maps = {}
for dirpath, dirnames, filenames in walk(get_resource_path("world_maps")):
    for filename in filenames:
        if filename.lower().endswith(".tmx"):
            maps[(filename.split(".")[0])] = load_pygame(
                get_resource_path("world_maps", filename)
            )


# ---------------------------
# images
# ---------------------------
scroll = pygame.image.load(get_resource_path("scroll_background.png"))

images_dictionary = {
    "Fire Spell": {"frames": [], "colorkey": (31, 16, 42), "lasting_time": (1000, 200)},
    "Storm Spell": {
        "frames": [],
        "colorkey": (0, 128, 128),
        "lasting_time": (1000, 200),
    },
    "River Spell": {"frames": [], "colorkey": (0, 0, 0), "lasting_time": (1000, 200)},
    "leaf": {"frames": [], "colorkey": (0, 0, 0), "lasting_time": 2000},
    "cloud": {"frames": [], "colorkey": (0, 128, 128), "lasting_time": 2000},
    "magic fire": {"frames": [], "colorkey": (31, 16, 42), "lasting_time": 2000},
    "skeleton": {"frames": [], "colorkey": (0, 0, 0), "lasting_time": 10000},
    "bonepile": {"frames": [], "colorkey": (0, 0, 0), "lasting_time": 3000},
    "Necromancer Spell": {
        "frames": [],
        "colorkey": (0, 0, 0),
        "lasting_time": (3000, 200),
    },
    "dragon": {"frames": [], "colorkey": (0, 0, 0), "lasting_time": 3000000},
    "Dragon Flame": {"frames": [], "colorkey": (31, 16, 42), "lasting_time": 1000},
    "Blood Spell": {"frames": [], "colorkey": (10, 5, 46), "lasting_time": (3000, 200)},
    "bat": {"frames": [], "colorkey": (0, 0, 0), "lasting_time": 30000},
    # "Steam Burst": {"frames": [], "colorkey": (0, 0, 0), "lasting_time": 3000},
}

"""Purpose: Config and resource-loading module for a Pygame game.
Setup — Pygame init, screen constants, font, display surface.
Paths — get_resource_path() handles both script and PyInstaller exe paths.
Maps — Scans resources/world_maps/ and loads all .tmx files into maps dict.
Images — Loads scroll_background.png, then loads animation frames from subfolders into images_dictionary. 
Each entry has "frames" (list of surfaces) and "colorkey" (transparent color, or None for alpha).
"""
for image_folder_name, data in images_dictionary.items():
    folder = get_resource_path(image_folder_name)
    for file_name in sorted(listdir(folder)):
        full_path = path.join(folder, file_name)
        if data["colorkey"] is None:
            surf = pygame.image.load(full_path).convert_alpha()
        else:
            surf = pygame.image.load(full_path).convert()
            surf.set_colorkey(data["colorkey"])
        data["frames"].append(surf)
