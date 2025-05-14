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
def main(input_name, float_value=0.0):
    if "_" not in input_name:
        print("❌ Formato inválido. Usa: nombrearma_skin")
        return

    weapon_name, skin_name = input_name.split("_", 1)
    print(f"🎯 Generando modelo para: {weapon_name} con skin {skin_name} (float: {float_value})")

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

    # === TEXTURA ORIGINAL ===
    tex_node = nodes.new(type='ShaderNodeTexImage')
    tex_node.location = (-600, 0)
    tex_node.image = bpy.data.images.load(texture_path)

    # === NODO DE DESGASTE ===
    wear_color_node = nodes.new(type='ShaderNodeRGB')
    wear_color_node.outputs[0].default_value = (0.2, 0.2, 0.2, 1)  # Gris para desgaste
    wear_color_node.location = (-600, -200)

    # === MEZCLA DE DESGASTE Y TEXTURA ===
    mix_node = nodes.new(type='ShaderNodeMixRGB')
    mix_node.blend_type = 'MIX'
    mix_node.location = (-300, 0)
    mix_node.inputs['Fac'].default_value = float_value  # El float controla la mezcla

    # === BSDF ===
    bsdf_node = nodes.new(type='ShaderNodeBsdfPrincipled')
    bsdf_node.location = (0, 0)

    # === SALIDA ===
    output_node = nodes.new(type='ShaderNodeOutputMaterial')
    output_node.location = (300, 0)

    # === CONEXIONES ===
    links.new(wear_color_node.outputs['Color'], mix_node.inputs['Color1'])  # Desgaste
    links.new(tex_node.outputs['Color'], mix_node.inputs['Color2'])  # Textura original
    links.new(mix_node.outputs['Color'], bsdf_node.inputs['Base Color'])  # Color final al BSDF
    links.new(bsdf_node.outputs['BSDF'], output_node.inputs['Surface'])  # BSDF al output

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

# === ARGUMENTOS ===
if __name__ == "__main__":
    if "--" in sys.argv:
        args_index = sys.argv.index("--") + 1
        args = sys.argv[args_index:]
        if len(args) >= 1:
            input_name = args[0]
            float_value = float(args[1]) if len(args) > 1 else 0.0
            main(input_name, float_value)
        else:
            print("Error: no se proporcionó el nombre del arma y skin después de '--'.")
    else:
        print("Error: debes pasar el nombre y skin con el formato 'arma_skin' después de '--'.")
