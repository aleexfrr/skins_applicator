import os

BASE_DIR = os.getcwd()
BLENDER_PATH = "blender"  # Cambia si Blender no está en PATH

EXPORT_DIR = os.path.join(BASE_DIR, "models")
ZIP_FILE = os.path.join(BASE_DIR, "exported_models.zip")

REMOTE_USER = "ubuntu"
REMOTE_HOST = "192.168.1.100"
REMOTE_PATH = "/home/ubuntu/skins/"

SCRIPT_TEXTURE = os.path.join(BASE_DIR, "scripts/aplicar_textura.py")
SCRIPT_METALLIC = os.path.join(BASE_DIR, "scripts/aplicar_metallic.py")

SKINS_DATA_URL = "https://steamcommunity.com/inventory/76561198322754349/730/2"

PREFIXES = ["StatTrak™", "Souvenir"]

METALLIC_NAME_KEYWORDS = [
    "doppler", "gamma doppler", "marble fade", "fade",
    "case hardened", "slaughter", "tiger tooth",
    "ultraviolet", "black pearl", "blue steel",
    "autotronic", "freehand", "crimson web",
    "stained", "rust coat", "damascus steel",
    "bright water", "night", "forest ddpat", "boreal forest",
    "emerald", "hot rod", "gold",
]

INVALID_KEYWORDS = [
    "sticker", "music kit", "patch", "key",
    "graffiti", "medal", "collectible", "pin",
    "name tag", "sealed graffiti", "coin", "spray"
]