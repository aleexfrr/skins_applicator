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

SCRIPT_TEXTURE = os.path.join(BASE_DIR, "scripts/aplicar_textura.py")
SCRIPT_METALLIC = os.path.join(BASE_DIR, "scripts/aplicar_metallic.py")

PREFIXES = ["StatTrak™", "Souvenir"]

# Palabras clave para detectar acabado metálico
METALLIC_KEYWORDS = ["cromo", "metalizado", "brillante", "perl", "anodiz", "carbón vegetal", "recubierto",
  "acero inoxidable", "espejo", "iridiscente", "reflectante", "pulido"]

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
    weapon_kebab = to_kebab_case(weapon_name)
    skin_snake = to_snake_case(skin_name)
    return f"{weapon_kebab}_{skin_snake}"

def is_metallic_description(description_list):
    for desc in description_list:
        if desc.get("value"):
            lower_desc = desc["value"].lower()
            if any(keyword in lower_desc for keyword in METALLIC_KEYWORDS):
                return True
    return False

def main():
    with open(SKINS_DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    skins = data.get("descriptions", [])
    processed = set()

    for skin in skins:
        market_name = skin.get("market_hash_name", "")
        if not market_name:
            continue

        normalized_name = sanitize_name(market_name)
        if not normalized_name or normalized_name in processed:
            continue

        processed.add(normalized_name)
        normalized_name = normalized_name.lstrip('-')

        # Verificar si la descripción tiene acabado metálico
        is_metallic = is_metallic_description(skin.get("descriptions", []))

        script_to_run = SCRIPT_METALLIC if is_metallic else SCRIPT_TEXTURE
        print(f"\nEjecutando Blender para skin: {normalized_name} ({'metallic' if is_metallic else 'normal'})")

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
