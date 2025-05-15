import os
import json
import subprocess

# Configuración rutas
BASE_DIR = os.getcwd()
SKINS_DATA_FILE = os.path.join(BASE_DIR, "data/skins_data.json")
BLENDER_PATH = "blender"  # Si Blender no está en PATH, pon aquí la ruta completa

SCRIPT_TO_RUN = os.path.join(BASE_DIR, "scripts/aplicar_classid.py")

def main():
    # Cargar JSON de skins
    with open(SKINS_DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Extraer todos los classid únicos (como strings)
    classids = set()
    for skin in data.get("descriptions", []):
        classids.add(str(skin.get("classid", "")))

    print(f"Se encontraron {len(classids)} classids.")

    # Ejecutar Blender por cada classid
    for classid in classids:
        print(f"\nEjecutando Blender para classid: {classid}")
        command = [
            BLENDER_PATH,
            "-b",
            "-P", SCRIPT_TO_RUN,
            "--",
            classid
        ]
        # Llamar al proceso y esperar a que termine
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            print(f"Error ejecutando Blender para classid {classid}:")
            print(result.stderr)
        else:
            print(f"Ejecutado correctamente para classid {classid}")
            print(result.stdout)
            print(result.stderr)

if __name__ == "__main__":
    main()
