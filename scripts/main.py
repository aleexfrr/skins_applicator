import os, subprocess, re, shutil, requests

# Configuración rutas
BASE_DIR = os.getcwd()
BLENDER_PATH = "blender"  # Cambia si Blender no está en PATH

EXPORT_DIR = os.path.join(BASE_DIR, "models")
ZIP_FILE = os.path.join(BASE_DIR, "exported_models.zip")

REMOTE_USER = "ubuntu"
REMOTE_HOST = "192.168.1.100"
REMOTE_PATH = "/home/ubuntu/skins/"

SCRIPT_TEXTURE = os.path.join(BASE_DIR, "scripts/aplicar_textura.py")
SCRIPT_METALLIC = os.path.join(BASE_DIR, "scripts/aplicar_metallic.py")

# URL donde se encuentra el JSON de skins
SKINS_DATA_URL = "https://steamcommunity.com/inventory/76561198322754349/730/2"

PREFIXES = ["StatTrak™", "Souvenir"]

METALLIC_KEYWORDS = [
    "cromo", "metalizado", "metalizados", "brillante", "perl", "anodiz",
    "carbón vegetal", "recubierto", "acero inoxidable",
    "espejo", "iridiscente", "reflectante", "pulido", "dorado",
]

INVALID_KEYWORDS = [
    "sticker", "music kit", "patch", "case", "key",
    "graffiti", "medal", "collectible", "pin",
    "name tag", "sealed graffiti", "coin", "spray"
]

def to_kebab_case(text):
    return re.sub(r"[^\w]+", "-", text.strip().lower())

def to_snake_case(text):
    return re.sub(r"[^\w]+", "_", text.strip().lower())

def sanitize_name(full_name):
    for prefix in PREFIXES:
        full_name = full_name.replace(prefix, "")
    full_name = re.sub(r"\s*\(.*?\)", "", full_name)
    if "|" not in full_name:
        return None
    weapon_name, skin_name = map(str.strip, full_name.split("|", 1))
    weapon_kebab = to_kebab_case(weapon_name)
    skin_snake = to_snake_case(skin_name)
    return f"{weapon_kebab}_{skin_snake}"

def is_metallic_description(skin):
    # Verifica si es una Doppler directamente
    market_name = skin.get("market_hash_name", "").lower()
    if "doppler" in market_name or "fade" in market_name or "gamma doppler" in market_name or "gold" in market_name:
        return True

    # Verifica descripciones por keywords
    descriptions = skin.get("descriptions", [])
    for desc in descriptions:
        value = desc.get("value", "")
        if not value.strip():
            continue
        # Limpiar etiquetas HTML y bajar a minúsculas
        text = re.sub(r"<.*?>", "", value).lower()
        if any(keyword in text for keyword in METALLIC_KEYWORDS):
            return True

    return False


def is_valid_skin(market_hash_name):
    lower_name = market_hash_name.lower()
    return not any(invalid in lower_name for invalid in INVALID_KEYWORDS)

def main():
    print(f"📥 Descargando datos desde {SKINS_DATA_URL}...")
    response = requests.get(SKINS_DATA_URL)
    if response.status_code != 200:
        print("❌ Error al descargar el JSON de skins.")
        return

    data = response.json()
    skins = data.get("descriptions", [])
    processed = set()

    for skin in skins:
        market_name = skin.get("market_hash_name", "")
        if not market_name or not is_valid_skin(market_name):
            continue

        normalized_name = sanitize_name(market_name)
        if not normalized_name or normalized_name in processed:
            continue

        processed.add(normalized_name)
        normalized_name = normalized_name.lstrip('-')

        # is_metallic = is_metallic_description(skin.get("descriptions", []))
        is_metallic = is_metallic_description(skin)
        script_to_run = SCRIPT_METALLIC if is_metallic else SCRIPT_TEXTURE
        print(f"\n🛠 Ejecutando Blender para: {normalized_name} ({'metallic' if is_metallic else 'normal'})")

        command = [
            BLENDER_PATH,
            "-b",
            "-P", script_to_run,
            "--",
            normalized_name
        ]
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            print(f"❌ Error ejecutando Blender para skin {normalized_name}:")
            print(result.stderr)
        else:
            print(f"✅ Ejecutado correctamente para skin {normalized_name}")
            print(result.stdout)

def compress_exported_models():
    if os.path.exists(ZIP_FILE):
        os.remove(ZIP_FILE)
    shutil.make_archive("exported_models", "zip", EXPORT_DIR)
    print("📦 Carpeta exportada comprimida correctamente.")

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

def clean_up():
    if os.path.exists(ZIP_FILE):
        os.remove(ZIP_FILE)
        print("🧹 Archivo ZIP local eliminado: exported_models.zip")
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
