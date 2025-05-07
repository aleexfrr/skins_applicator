import os
import subprocess
import shutil

# === CONFIGURACIÓN ===
VRF_PATH = r"C:\Users\aferr\Downloads\Source2Viewer.exe"
VPK_FILE = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\core\pak01_dir.vpk"
EXTRACTION_DIR = r"C:\Users\aferr\Downloads\cs2_extracted"
OUTPUT_TEXTURES = r"C:\Users\aferr\Downloads\cs2_textures"
weapon = "ak47"
skin = "redline"

# === EXTRAER EL .VPK ===
def extract_vpk(vpk_path, out_dir):
    if os.path.exists(out_dir):
        print("🧹 Limpiando extracción anterior...")
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    print("📦 Extrayendo VPK...")
    subprocess.run([VRF_PATH, "-i", vpk_path, "-o", out_dir], check=True)
    print("✅ Extracción completa.")

# === BUSCAR Y CONVERTIR TEXTURAS ===
def find_and_convert_textures(base_dir, weapon, skin, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if weapon in file.lower() and skin in file.lower() and file.endswith(".vtex_c"):
                full_path = os.path.join(root, file)
                print(f"🎯 Encontrado: {full_path}")
                subprocess.run([VRF_PATH, "-i", full_path, "-o", output_dir], check=True)

# === FLUJO COMPLETO ===
extract_vpk(VPK_FILE, EXTRACTION_DIR)
find_and_convert_textures(EXTRACTION_DIR, weapon, skin, OUTPUT_TEXTURES)
