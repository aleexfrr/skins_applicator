import os
import sys
import bpy

print("Iniciando el generador de skins...")

def main(weapon_name):
    # === CONFIGURACIÓN DE RUTAS ===
    BASE_DIR = os.getcwd()
    ASSETS_FOLDER = os.path.join(BASE_DIR, "assets/images")
    MODELS_FOLDER = os.path.join(BASE_DIR, "models")
    WEAPONS_FOLDER = os.path.join(BASE_DIR, "assets/weapons")

    model_path = os.path.join(WEAPONS_FOLDER, f"{weapon_name}.obj")
    texture_path = os.path.join(ASSETS_FOLDER, f"{weapon_name}.tga")
    export_path = os.path.join(MODELS_FOLDER, f"{weapon_name}.glb")

    # === LIMPIA LA ESCENA ===
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # === IMPORTAR MODELO ===
    if model_path.lower().endswith(".obj"):
        bpy.ops.import_scene.obj(filepath=model_path)
    elif model_path.lower().endswith(".fbx"):
        bpy.ops.import_scene.fbx(filepath=model_path)
    elif model_path.lower().endswith((".glb", ".gltf")):
        bpy.ops.import_scene.gltf(filepath=model_path)
    else:
        raise ValueError("Formato de modelo no soportado")

    # === OBTENER OBJETO IMPORTADO ===
    imported_objects = bpy.context.selected_objects
    if not imported_objects:
        raise RuntimeError("No se ha importado ningún objeto")

    obj = imported_objects[0]
    bpy.context.view_layer.objects.active = obj

    # === USAR O CREAR MATERIAL ===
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

    image = bpy.data.images.load(texture_path)
    tex_node.image = image

    links.new(tex_node.outputs['Color'], bsdf_node.inputs['Base Color'])
    links.new(bsdf_node.outputs['BSDF'], output_node.inputs['Surface'])

    # === UVs ===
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
            weapon_name = sys.argv[args_index]
            main(weapon_name)
        else:
            print("Error: no se proporcionó el nombre del arma después de '--'.")
    else:
        print("Error: debes pasar el nombre del arma después de '--'.")