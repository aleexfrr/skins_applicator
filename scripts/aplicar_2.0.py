import os, sys, bpy, re

# === CONFIGURACIÓN DE RUTAS ===
BASE_DIR = os.getcwd()
ASSETS_FOLDER = os.path.join(BASE_DIR, "assets/images")
MODELS_FOLDER = os.path.join(BASE_DIR, "models")
WEAPONS_FOLDER = os.path.join(BASE_DIR, "assets/weapons")


# === FUNCIONES AUXILIARES ===
def sanitize_filename(name):
    name = name.replace(" ", "_")
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    name = re.sub(r'_+', '_', name)
    return name


# === SCRIPT PRINCIPAL ===
def main(input_name):
    # Separar nombre del arma y skin
    if "_" not in input_name:
        print("❌ Formato inválido. Usa: nombrearma_skin")
        return

    weapon_name, skin_name = input_name.split("_", 1)

    print(f"🎯 Generando modelo para: {weapon_name} con skin {skin_name}")

    model_path = os.path.join(WEAPONS_FOLDER, f"{weapon_name}.obj")
    texture_path = os.path.join(ASSETS_FOLDER, f"{input_name}.png")
    export_filename = f"{weapon_name}_{skin_name}.glb"
    export_path = os.path.join(MODELS_FOLDER, sanitize_filename(export_filename))

    # === LIMPIA LA ESCENA ===
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # === IMPORTAR MODELO ===
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Modelo no encontrado: {model_path}")
    bpy.ops.import_scene.obj(filepath=model_path)

    # === OBTENER OBJETO IMPORTADO ===
    imported_objects = bpy.context.selected_objects
    if not imported_objects:
        raise RuntimeError("No se ha importado ningún objeto")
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

    if not os.path.exists(texture_path):
        raise FileNotFoundError(f"Textura no encontrada: {texture_path}")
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
            input_name = sys.argv[args_index]
            main(input_name)
        else:
            print("Error: no se proporcionó el nombre del arma y skin después de '--'.")
    else:
        print("Error: debes pasar el nombre y skin con el formato 'arma_skin' después de '--'.")
