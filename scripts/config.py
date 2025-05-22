import os

BASE_DIR = os.getcwd()
BLENDER_PATH = "blender"  # Cambia si Blender no está en PATH

# Rutas a la carpeta de exportación y al archivo ZIP
EXPORT_DIR = os.path.join(BASE_DIR, "models")
ZIP_FILE = os.path.join(BASE_DIR, "exported_models.zip")

# Datos de conexión al servidor remoto
REMOTE_USER = "ubuntu" # Cambia si el usuario no es ubuntu
REMOTE_HOST = "192.168.1.100" # Cambia a la IP del servidor remoto
REMOTE_PATH = "/home/ubuntu/skins/" # Cambia a la ruta del servidor remoto

# Rutas a los scripts de Blender
SCRIPT_TEXTURE = os.path.join(BASE_DIR, "scripts/aplicar_textura.py")
SCRIPT_METALLIC = os.path.join(BASE_DIR, "scripts/aplicar_metallic.py")

# URL de los datos del inventario de Steam
SKINS_DATA_URL = "https://steamcommunity.com/inventory/76561198322754349/730/2"

# Lista de prefijos que indican que la skin es una StatTrak o Souvenir
PREFIXES = ["StatTrak™", "Souvenir"]

# Lista de palabras clave que indican que el objeto es una skin metálica
METALLIC_NAME_KEYWORDS = [
    "doppler", "gamma doppler", "marble fade", "fade",
    "case hardened", "slaughter", "tiger tooth",
    "ultraviolet", "black pearl", "blue steel",
    "autotronic", "freehand", "crimson web",
    "stained", "rust coat", "damascus steel",
    "bright water", "night", "forest ddpat", "boreal forest",
    "emerald", "hot rod", "gold",
]

# Lista de palabras clave que indican que el objeto no es una skin
INVALID_KEYWORDS = [
    "sticker", "music kit", "patch", "key",
    "graffiti", "medal", "collectible", "pin",
    "name tag", "sealed graffiti", "coin", "spray"
]