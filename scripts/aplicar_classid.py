import os, sys, bpy, json, re
from itertools import permutations

# === CONFIGURACIÓN DE RUTAS ===
BASE_DIR = os.getcwd()
ASSETS_FOLDER = os.path.abspath(os.path.join(BASE_DIR, "scripts/exportados"))
MODELS_FOLDER = os.path.join(BASE_DIR, "models")
WEAPONS_FOLDER = os.path.join(BASE_DIR, "assets/weapons")
SKINS_DATA_FILE = os.path.join(BASE_DIR, "data/skins_data.json")

# === ALIAS DE ARMAS Y SKINS ===
weapon_aliases = {
    "desert eagle": ["deagle", "deserteagle", "desert_eagle", "deag"],
    "m4a1-s": ["m4a1s", "m4a1_s", "m4a1-s"],
    "ak-47": ["ak", "ak47", "ak_47", "ak-47"],
    "galil ar": ["galilar", "galil", "galil-ar", "galil_ar"],
    "usp-s": ["usp", "usp-s", "usp_s"],
    "ump-45" : ["ump", "ump45", "ump_45", "ump-45"],
}

skin_aliases = {
    "dragon lore": ["dragon", "dragonlore", "dragon_lore"],
    "crime scene": ["crime", "crime_scene", "crimescene"],
    "phoenix blacklight": ["phoenix", "blacklight", "phoenix_blacklight"],
}

# === FUNCIONES AUXILIARES ===
def sanitize_filename(name):
    name = name.replace(" ", "_").replace("-", "")
    name = re.sub(r'[<>:"/\\|?*\u2122]', '_', name)
    name = re.sub(r'_+', '_', name)
    return name.lower()

def clean_market_hash_name(name):
    # Elimina prefijos comunes como "★", "StatTrak™", "Souvenir", etc.
    name = re.sub(r"^(★\s*)?(StatTrak™\s*)?(Souvenir\s*)?", "", name, flags=re.IGNORECASE)

    # Elimina el contenido entre paréntesis, como "(Factory New)"
    name = re.sub(r"\s*\([^)]*\)", "", name)

    return name.strip()

def get_skin_data_by_classid(classid):
    with open(SKINS_DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    for skin in data["descriptions"]:
        if skin["classid"] == str(classid):
            return skin
    return None

def get_aliases(name, alias_dict):
    name = name.lower()
    if name in alias_dict:
        return alias_dict[name]
    else:
        return [name]

def find_exact_texture(base_folder, texture_names, extensions):
    print(f"\n📁 Explorando carpeta: {base_folder}")
    print(f"📦 Extensiones permitidas: {extensions}")

    blacklist_keywords = [
        "red", "white", "overlay", "mask", "glow", "alpha", "normal", "rough", "ao", "depth", "tint"
    ]

    files = [
        f for f in os.listdir(base_folder)
        if os.path.splitext(f)[1].lower() in extensions
        and not any(kw in f.lower() for kw in blacklist_keywords)
    ]

    for file in files:
        file_lower = file.lower()
        for pattern in texture_names:
            if pattern in file_lower:
                print(f"🎯 Coincidencia con patrón '{pattern}': {file}")
                return os.path.join(base_folder, file)

    print("❌ No se encontró ninguna coincidencia precisa.")
    return None

def find_model(base_folder, weapon_candidates, extensions):
    print(f"\n📁 Explorando carpeta: {base_folder}")
    print(f"🔫 Armas: {weapon_candidates}")
    print(f"📦 Extensiones permitidas: {extensions}")

    files = [
        f for f in os.listdir(base_folder)
        if os.path.splitext(f)[1].lower() in extensions
    ]

    for weapon in weapon_candidates:
        for file in files:
            if weapon in file.lower():
                print(f"🎯 Coincidencia con patrón '{weapon}': {file}")
                return os.path.join(base_folder, file)

    print("❌ No se encontró el modelo del arma.")
    return None

# === SCRIPT PRINCIPAL ===
def main(classid):
    skin = get_skin_data_by_classid(classid)
    if not skin:
        print("❌ No se encontró la skin con ese classid.")
        return

    print(f"🎯 Generando modelo para: {skin['market_hash_name']}")

    # === PREPROCESAMIENTO ===
    cleaned_market_hash_name = clean_market_hash_name(skin['market_hash_name'])

    # ✅ Extraer arma y skin desde market_hash_name
    if "|" in cleaned_market_hash_name:
        weapon_part, skin_part = cleaned_market_hash_name.split("|", 1)
        weapon_part = weapon_part.strip()
        skin_part = skin_part.strip()
    else:
        raise ValueError("❌ El market_hash_name no contiene separador '|': " + cleaned_market_hash_name)

    # Obtener listas de alias para armas y skins
    weapon_variants = get_aliases(weapon_part, weapon_aliases)
    skin_variants = get_aliases(skin_part, skin_aliases)
    if skin_variants == [skin_part.lower()]:
        # Si no hay alias definidos, sanitiza el nombre básico como variante
        skin_variants = [sanitize_filename(skin_part)]

    # Generar todas las combinaciones posibles para buscar texturas
    possible_texture_names = []
    for w in weapon_variants:
        for s in skin_variants:
            possible_texture_names.append(f"{w}_{s}")
            possible_texture_names.append(f"{s}_{w}")

    print("🔍 Buscando textura entre:", possible_texture_names)
    texture_path = find_exact_texture(ASSETS_FOLDER, possible_texture_names, [".tga", ".png", ".jpg"])
    if not texture_path:
        raise FileNotFoundError("❌ No se encontró ninguna textura válida para la skin.")
    print("✅ Textura encontrada:", texture_path)

    # Para modelos: mantener guiones, solo minúsculas
    raw_weapon_model = weapon_part.lower()
    model_path = find_model(WEAPONS_FOLDER, [raw_weapon_model] + weapon_variants, [".obj", ".fbx"])
    if not model_path:
        raise FileNotFoundError("❌ No se encontró el modelo del arma.")
    print("✅ Modelo encontrado:", model_path)

    export_path = os.path.join(MODELS_FOLDER, f"{sanitize_filename(cleaned_market_hash_name)}.glb")

    # === LIMPIA LA ESCENA ===
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # === IMPORTAR MODELO ===
    if model_path.endswith(".obj"):
        bpy.ops.import_scene.obj(filepath=model_path)
    elif model_path.endswith(".fbx"):
        bpy.ops.import_scene.fbx(filepath=model_path)
    else:
        raise RuntimeError("⚠️ Formato de modelo no soportado.")

    # === OBTENER OBJETO IMPORTADO ===
    imported_objects = bpy.context.selected_objects
    if not imported_objects:
        raise RuntimeError("❌ No se ha importado ningún objeto")
    obj = imported_objects[0]
    bpy.context.view_layer.objects.active = obj

    # === MATERIALES ===
    if obj.data.materials:
        material = obj.data.materials[0]
        material.use_nodes = True
    else:
        material = bpy.data.materials.new(name="CSGO_Skin")
        material.use_nodes = True
        obj.data.materials.append(material)

    # === CONFIGURAR NODOS ===
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()

    tex_node = nodes.new(type='ShaderNodeTexImage')
    bsdf_node = nodes.new(type='ShaderNodeBsdfPrincipled')
    output_node = nodes.new(type='ShaderNodeOutputMaterial')

    tex_node.location = (-400, 0)
    bsdf_node.location = (0, 0)
    output_node.location = (400, 0)

    tex_node.image = bpy.data.images.load(texture_path)
    links.new(tex_node.outputs['Color'], bsdf_node.inputs['Base Color'])
    links.new(bsdf_node.outputs['BSDF'], output_node.inputs['Surface'])

    # === UV MAP ===
    if not obj.data.uv_layers:
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=66, island_margin=0.03)
        bpy.ops.object.mode_set(mode='OBJECT')

    # === EXPORTAR ===
    bpy.ops.export_scene.gltf(
        filepath=export_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_materials='EXPORT',
    )

    print(f"✅ Modelo exportado correctamente a: {export_path}")

if __name__ == "__main__":
    if "--" in sys.argv:
        args_index = sys.argv.index("--") + 1
        if len(sys.argv) > args_index:
            classid = sys.argv[args_index]
            main(classid)
        else:
            print("Error: no se proporcionó el classid después de '--'.")
    else:
        print("Error: debes pasar el classid después de '--'.")
