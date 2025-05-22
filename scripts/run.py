from main import SkinProcessor, BlenderExecutor
from config import SKINS_DATA_URL
import requests

print(f"\U0001F4E5 Descargando datos desde {SKINS_DATA_URL}...")
response = requests.get(SKINS_DATA_URL)
if response.status_code != 200:
    print("❌ Error al descargar el JSON de skins.")
    exit(1)

data = response.json()
skin_processor = SkinProcessor(data)
blender = BlenderExecutor()

for skin in skin_processor.get_skins():
    market_name = skin.get("market_hash_name", "")
    if not market_name or not skin_processor.is_valid_skin(market_name):
        continue

    normalized_name = skin_processor.sanitize_name(market_name)
    if not normalized_name or normalized_name in skin_processor.processed:
        continue

    if skin_processor.is_already_exported(normalized_name):
        print(f"⏩ Ya existe: {normalized_name}.glb")
        continue

    skin_processor.processed.add(normalized_name)
    is_metallic = skin_processor.is_metallic_by_name(market_name)

    print(f"\n🛠 Procesando {normalized_name} ({'metallic' if is_metallic else 'normal'})")
    success = blender.run(normalized_name, is_metallic)
    if success:
        print(f"✅ Exportado {normalized_name}")
    else:
        print(f"❌ Error exportando {normalized_name}")
