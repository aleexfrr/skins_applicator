import os, sys, bpy, re

# === CONFIGURACIÓN DE RUTAS ===
BASE_DIR = os.getcwd()
ASSETS_FOLDER = os.path.abspath(os.path.join(BASE_DIR, "assets/images"))
FALLBACK_TEXTURE_FOLDER = os.path.abspath(os.path.join(BASE_DIR, "scripts/exportados"))
MODELS_FOLDER = os.path.join(BASE_DIR, "models")
WEAPONS_FOLDER = os.path.join(BASE_DIR, "assets/weapons")

# === ALIAS DE ARMAS Y SKINS ===
weapon_aliases = {
    "desert-eagle": ["desert_eagle", "deserteagle", "deag", "deagle"],
    "m4a1-s": ["m4a1s", "m4a1-s", "m4a1-sil"],
    "ak-47": ["ak", "ak47", "ak_47", "ak-47"],
    "galil-ar": ["galilar", "galil", "galil_ar"],
    "usp-s": ["usp", "usp-s", "usp_s"],
    "ump-45" : ["ump", "ump45", "ump_45", "ump-45"],
    "karambit": ["kar", "karambit", "karam"],
    "dual-berettas": ["dualberettas", "dual", "duals"],
    "butterfly-knife" : ["butterflyknife", "butterfly"],
    "paracord-knife" : ["paracordknife", "paracord"],
}

skin_aliases = {
    "dragon_lore": ["dragon", "dragonlore", "dragon_lore", "lore"],
    "crime_scene": ["crime", "crime_scene", "crimescene"],
    "phoenix_blacklight": ["phoenix", "blacklight", "phoenix_blacklight"],
    "case_hardened": ["case", "case_hardened", "hardened"],
}

# === MODELOS PERSONALIZADOS POR SKIN ===
weapon_skin_models = {
    "desert-eagle": {
        "printstream": "desert_eagle.obj",
        "heat_treated": "deagle.obj",
    },
    "m4a1-s": {
        "fade": "m4a1-sil.obj",
        "__default__": "m4a1-s.obj",
    },
    "awp": {
        "longdog": "awp-s.obj",
        "__default__": "awp.obj",
    },
}

def sanitize_filename(name):
    name = name.replace(" ", "_").replace("-", "")
    name = re.sub(r'[<>:"/\\|?*\u2122]', '_', name)
    name = re.sub(r'_+', '_', name)
    return name.lower()

def get_aliases(name, alias_dict):
    name = name.lower()
    return alias_dict.get(name, [name])

def find_exact_texture(base_folder, texture_names, extensions):
    print(f"\n📁 Explorando carpeta: {base_folder}")

    blacklist_keywords = ["red", "white", "overlay", "mask", "glow", "alpha", "normal", "rough", "ao", "depth", "tint"]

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

    print("❌ No se encontró ninguna coincidencia precisa en esta carpeta.")
    return None

def find_model(base_folder, weapon_candidates, extensions):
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
def main(identifier):
    if "_" not in identifier:
        raise ValueError("❌ El parámetro debe tener el formato <arma>_<skin>. Ej: ak47_dragon_lore")

    weapon_raw, skin_raw = identifier.split("_", 1)
    weapon_variants = get_aliases(weapon_raw, weapon_aliases)
    skin_variants = get_aliases(skin_raw, skin_aliases)
    if skin_variants == [skin_raw]:
        skin_variants = [sanitize_filename(skin_raw)]

    possible_texture_names = []
    for w in weapon_variants:
        for s in skin_variants:
            possible_texture_names.append(f"{w}_{s}")
            possible_texture_names.append(f"{s}_{w}")

    print(f"\n🔍 Buscando textura entre: {possible_texture_names}")
    texture_path = find_exact_texture(ASSETS_FOLDER, possible_texture_names, [".tga", ".png", ".jpg"])

    # Intento secundario si no se encontró textura
    if not texture_path:
        print("\n🔄 Intentando buscar textura en carpeta alternativa...")
        texture_path = find_exact_texture(FALLBACK_TEXTURE_FOLDER, possible_texture_names, [".tga", ".png", ".jpg"])

    if not texture_path:
        raise FileNotFoundError("❌ No se encontró ninguna textura válida en ninguna carpeta.")

    print("✅ Textura encontrada:", texture_path)

    raw_weapon_model = weapon_raw.lower()
    skin_key = sanitize_filename(skin_raw)
    model_path = None

    # Buscar modelo específico si aplica
    if raw_weapon_model in weapon_skin_models:
        weapon_models = weapon_skin_models[raw_weapon_model]
        if skin_key in weapon_models:
            model_filename = weapon_models[skin_key]
            candidate_path = os.path.join(WEAPONS_FOLDER, model_filename)
            if os.path.isfile(candidate_path):
                model_path = candidate_path
                print(f"🎯 Usando modelo específico para '{raw_weapon_model}_{skin_key}': {model_filename}")
        elif "__default__" in weapon_models:
            model_filename = weapon_models["__default__"]
            candidate_path = os.path.join(WEAPONS_FOLDER, model_filename)
            if os.path.isfile(candidate_path):
                model_path = candidate_path
                print(f"ℹ️ Usando modelo por defecto para '{raw_weapon_model}': {model_filename}")

    # Fallback por coincidencia con alias si no se encontró
    if not model_path:
        model_path = find_model(WEAPONS_FOLDER, [raw_weapon_model] + weapon_variants, [".obj", ".fbx"])

    if not model_path:
        raise FileNotFoundError("❌ No se encontró el modelo del arma.")
    print("✅ Modelo encontrado:", model_path)

    export_path = os.path.join(MODELS_FOLDER, f"{sanitize_filename(identifier)}.glb")

    # === LIMPIAR ESCENA ===
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # === IMPORTAR MODELO ===
    if model_path.endswith(".obj"):
        bpy.ops.import_scene.obj(filepath=model_path)
    elif model_path.endswith(".fbx"):
        bpy.ops.import_scene.fbx(filepath=model_path)
    else:
        raise RuntimeError("⚠️ Formato de modelo no soportado.")

    imported_objects = bpy.context.selected_objects
    if not imported_objects:
        raise RuntimeError("❌ No se ha importado ningún objeto")
    obj = imported_objects[0]
    bpy.context.view_layer.objects.active = obj

    # === APLICAR MATERIAL ===
    if obj.data.materials:
        material = obj.data.materials[0]
        material.use_nodes = True
    else:
        material = bpy.data.materials.new(name="CSGO_Skin")
        material.use_nodes = True
        obj.data.materials.append(material)

    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()

    tex_node = nodes.new(type='ShaderNodeTexImage')
    bsdf_node = nodes.new(type='ShaderNodeBsdfPrincipled')
    output_node = nodes.new(type='ShaderNodeOutputMaterial')

    tex_node.location = (-400, 0)
    bsdf_node.location = (0, 0)
    output_node.location = (400, 0)

    # Cargar textura
    tex_node.image = bpy.data.images.load(texture_path)

    # Conexiones
    links.new(tex_node.outputs['Color'], bsdf_node.inputs['Base Color'])
    links.new(bsdf_node.outputs['BSDF'], output_node.inputs['Surface'])

    # Ajustes de material
    bsdf_node.inputs['Metallic'].default_value = 0.7  # 0.0 = nada metálico, 1.0 = completamente metálico
    bsdf_node.inputs['Roughness'].default_value = 0.25  # Opcional: superficie más brillante

    # === UV MAPPING ===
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

    print(f"\n✅ Modelo exportado correctamente a: {export_path}")

# === ENTRADA DEL SCRIPT ===
if __name__ == "__main__":
    if "--" in sys.argv:
        args_index = sys.argv.index("--") + 1
        if len(sys.argv) > args_index:
            identifier = sys.argv[args_index]
            main(identifier)
        else:
            print("❌ Error: no se proporcionó el nombre del arma y skin después de '--'.")
    else:
        print("❌ Error: debes pasar el nombre del arma y skin como argumento después de '--'.")
