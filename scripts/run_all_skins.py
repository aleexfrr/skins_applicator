import os, json, subprocess, re, shutil

# Configuración rutas
BASE_DIR = os.getcwd()
SKINS_DATA_FILE = os.path.join(BASE_DIR, "data/skins_data.json")
BLENDER_PATH = "blender"  # Cambia si Blender no está en PATH

# Ruta carpeta de modelos exportados
EXPORT_DIR = os.path.join(BASE_DIR, "models")
ZIP_FILE = os.path.join(BASE_DIR, "exported_models.zip")

# Configuración del servidor remoto
REMOTE_USER = "ubuntu"
REMOTE_HOST = "192.168.1.100"
REMOTE_PATH = "/home/ubuntu/skins/"

SCRIPT_TO_RUN = os.path.join(BASE_DIR, "scripts/aplicar_textura.py")

PREFIXES = ["StatTrak™", "Souvenir"]

def to_kebab_case(text):
    return re.sub(r"[^\w]+", "-", text.strip().lower())

def to_snake_case(text):
    return re.sub(r"[^\w]+", "_", text.strip().lower())

def sanitize_name(full_name):
    # Quitar prefijos como StatTrak™ o Souvenir
    for prefix in PREFIXES:
        full_name = full_name.replace(prefix, "")

    # Eliminar el wear (por ejemplo "(Factory New)")
    full_name = re.sub(r"\s*\(.*?\)", "", full_name)

    # Separar por "|"
    if "|" not in full_name:
        return None

    weapon_name, skin_name = map(str.strip, full_name.split("|", 1))

    # Normalizar formatos
    weapon_kebab = to_kebab_case(weapon_name)
    skin_snake = to_snake_case(skin_name)

    return f"{weapon_kebab}_{skin_snake}"

def main():
    with open(SKINS_DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    skin_names = set()
    for skin in data.get("descriptions", []):
        market_name = skin.get("market_hash_name", "")
        if market_name:
            normalized_name = sanitize_name(market_name)
            if normalized_name:
                skin_names.add(normalized_name)

    print(f"Se encontraron {len(skin_names)} skins.")

    for skin_name in skin_names:
        skin_name = skin_name.lstrip('-')
        print(f"\nEjecutando Blender para skin: {skin_name}")
        command = [
            BLENDER_PATH,
            "-b",
            "-P", SCRIPT_TO_RUN,
            "--",
            skin_name
        ]
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            print(f"❌ Error ejecutando Blender para skin {skin_name}:")
            print(result.stderr)
        else:
            print(f"✅ Ejecutado correctamente para skin {skin_name}")
            print(result.stdout)

# Comprimir la carpeta de modelos exportados
def compress_exported_models():
    if os.path.exists(ZIP_FILE):
        os.remove(ZIP_FILE)  # Evita errores si ya existe
    shutil.make_archive("exported_models", "zip", EXPORT_DIR)
    print("📦 Carpeta exportada comprimida correctamente.")

# Enviar el archivo comprimido al servidor remoto
def send_to_server():
    scp_command = [
        "scp",
        ZIP_FILE,
        f"{REMOTE_USER}@{REMOTE_HOST}:{REMOTE_PATH}"
    ]
    print(f"📤 Enviando '{ZIP_FILE}' a {REMOTE_USER}@{REMOTE_HOST}:{REMOTE_PATH}...")
    result = subprocess.run(scp_command, capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        print("❌ Error al enviar el archivo al servidor:")
        print(result.stderr)
    else:
        print("✅ Archivo enviado correctamente.")

# Limpieza de archivos temporales
def clean_up():
    # Eliminar el ZIP
    if os.path.exists(ZIP_FILE):
        os.remove(ZIP_FILE)
        print("🧹 Archivo ZIP local eliminado: exported_models.zip")

    # Eliminar y recrear la carpeta exported_models/
    if os.path.exists(EXPORT_DIR):
        shutil.rmtree(EXPORT_DIR)
        print("🧹 Carpeta models/ eliminada.")

    os.makedirs(EXPORT_DIR, exist_ok=True)
    print("📁 Carpeta models/ recreada.")

if __name__ == "__main__":
    main()
    # compress_exported_models()
    # send_to_server()
    # clean_up()
