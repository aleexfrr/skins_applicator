import os, sys, bpy, json, re, itertools

# === CONFIGURACIÓN DE RUTAS ===
BASE_DIR = os.getcwd()
ASSETS_FOLDER = os.path.abspath(os.path.join(BASE_DIR, "scripts/exportados"))
MODELS_FOLDER = os.path.join(BASE_DIR, "models")
WEAPONS_FOLDER = os.path.join(BASE_DIR, "assets/weapons")
SKINS_DATA_FILE = os.path.join(BASE_DIR, "data/skins_data.json")

# === FUNCIONES AUXILIARES ===
def sanitize_filename(name):
    name = name.replace(" ", "_")
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    name = re.sub(r'_+', '_', name)
    return name.lower()

def get_skin_data_by_classid(classid):
    with open(SKINS_DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    for skin in data["descriptions"]:
        if skin["classid"] == str(classid):
            return skin
    return None

def generate_name_variants(weapon, skin):
    skin_parts = skin.split("_")
    variants = set()

    # Combinaciones de todas las permutaciones de skin_parts con el arma
    for i in range(len(skin_parts), 0, -1):
        for perm in itertools.permutations(skin_parts, i):
            perm_str = "_".join(perm)
            variants.add(f"{weapon}_{perm_str}")
            variants.add(f"{perm_str}_{weapon}")

    # También incluir variaciones más simples
    variants.add(weapon)
    variants.update(skin_parts)
    variants.add(skin)
    return list(variants)

def find_existing_file_precise(base_folder, weapon_names, skin_names, extensions):
    print(f"\n📁 Explorando carpeta: {base_folder}")
    print(f"🔫 Armas: {weapon_names}")
    print(f"🎨 Skins: {skin_names}")
    print(f"📦 Extensiones permitidas: {extensions}")

    # Excluir texturas con estos patrones (suelen ser overlays, filtros o variantes no deseadas)
    blacklist_keywords = [
        "red", "white", "overlay", "mask", "glow", "alpha", "normal", "rough", "ao", "depth", "tint"
    ]

    files = [f for f in os.listdir(base_folder)
             if any(f.lower().endswith(ext) for ext in extensions)
             and not any(kw in f.lower() for kw in blacklist_keywords)]

    files_lower = [f.lower() for f in files]

    all_variants = []
    for weapon in weapon_names:
        for skin in skin_names:
            variants = generate_name_variants(weapon, skin)
            all_variants.extend(variants)

    all_variants = sorted(set(all_variants), key=lambda x: -len(x))

    for variant in all_variants:
        for file_name, original in zip(files_lower, files):
            if variant in file_name:
                print(f"🎯 Coincidencia con patrón '{variant}': {original}")
                return os.path.join(base_folder, original)

    print("❌ No se encontró ninguna coincidencia entre las variaciones.")
    return None

def remove_wear_text(name):
    # Elimina cualquier cosa entre paréntesis, como " (Factory New)"
    return re.sub(r"\s*\([^)]*\)", "", name).strip()

# === SCRIPT PRINCIPAL ===
def main(classid):
    skin = get_skin_data_by_classid(classid)
    if not skin:
        print("❌ No se encontró la skin con ese classid.")
        return

    print(f"🎯 Generando modelo para: {skin['market_hash_name']}")

    # === GENERACIÓN DE CANDIDATOS ===
    cleaned_market_name = remove_wear_text(skin['market_name'])
    cleaned_market_hash_name = remove_wear_text(skin['market_hash_name'])

    market_name = sanitize_filename(cleaned_market_hash_name.replace(" | ", "_"))
    raw_weapon = skin['name'].split("|")[0].strip().lower().replace(" ", "_")
    raw_skin = cleaned_market_hash_name.split("|")[1].strip().lower().replace(" ",
                                                                              "_") if "|" in cleaned_market_hash_name else ""

    weapon_candidates = [raw_weapon]
    skin_candidates = list(dict.fromkeys([
        raw_skin,
        sanitize_filename(cleaned_market_name),
        sanitize_filename(cleaned_market_hash_name),
    ]))

    print("🔍 Buscando textura entre:", skin_candidates)
    texture_path = find_existing_file_precise(ASSETS_FOLDER, weapon_candidates, skin_candidates, [".tga", ".png", ".jpg"])
    if not texture_path:
        raise FileNotFoundError("❌ No se encontró ninguna textura válida para la skin.")
    print("✅ Textura encontrada:", texture_path)

    print("🔍 Buscando modelo entre:", weapon_candidates)
    model_path = find_existing_file_precise(WEAPONS_FOLDER, weapon_candidates, weapon_candidates, [".obj", ".fbx"])
    if not model_path:
        raise FileNotFoundError("❌ No se encontró el modelo del arma.")
    print("✅ Modelo encontrado:", model_path)

    export_path = os.path.join(MODELS_FOLDER, f"{market_name}.glb")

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
