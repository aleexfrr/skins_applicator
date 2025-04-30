import bpy, os, json, re, sys, math

print("Iniciando el generador de skins...")

ASSETS_FOLDER = os.path.join(os.getcwd(), "assets/images")
MODELS_FOLDER = os.path.join(os.getcwd(), "models")
WEAPONS_FOLDER = os.path.join(os.getcwd(), "assets/weapons")

# Función personalizada para importar un archivo .obj con corrección de rotación
def import_obj(path):
    vertices = []
    caras = []

    with open(path, 'r') as archivo:
        for linea in archivo:
            if linea.startswith('#') or len(linea.strip()) == 0:
                continue

            partes = linea.strip().split()

            if partes[0] == 'v':
                x, y, z = map(float, partes[1:4])
                vertices.append((x, y, z))

            elif partes[0] == 'f':
                cara = [int(idx.split('/')[0]) - 1 for idx in partes[1:]]
                caras.append(cara)

    nombre = bpy.path.basename(path).split(".")[0]
    malla = bpy.data.meshes.new(nombre + "_malla")
    obj = bpy.data.objects.new(nombre, malla)

    bpy.context.collection.objects.link(obj)
    malla.from_pydata(vertices, [], caras)
    malla.update()

    # Seleccionar y activar el objeto
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    # Corregir orientación del objeto (rotar -90 grados en el eje X)
    obj.rotation_euler[0] = +math.pi / 2

    print(f"Modelo importado: {nombre}")
    return obj


# Crear el objeto 3D usando el importador personalizado
def create_3d_model(skin_name):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    weapon_name = skin_name.split("_")[0].lower()
    model_filename = f"weapon_{weapon_name}.obj"
    #model_filename = "weapon_deagle.obj"  # Cambia esto al nombre del modelo que necesites
    model_path = os.path.join(WEAPONS_FOLDER, model_filename)

    if not os.path.exists(model_path):
        print(f"Advertencia: No se encontró el modelo {model_path}. Usando cubo como modelo de respaldo.")
        bpy.ops.mesh.primitive_cube_add(size=2)
        obj = bpy.context.active_object
        obj.name = "SkinModel"
    else:
        try:
            print(f"Importando archivo OBJ desde: {model_path}")
            obj = import_obj(model_path)
            obj.name = "SkinModel"
        except Exception as e:
            print(f"Error al importar el archivo OBJ: {e}")
            return None

    return obj

def scale_uvs_to_texture(obj, img):
    # Asegúrate de que el objeto tenga una capa UV activa
    uv_layer = obj.data.uv_layers.active.data

    # Obtener el ancho y la altura de la imagen de la textura
    width, height = img.size

    # Normalizar y escalar las coordenadas UV según el tamaño de la textura
    for uv in uv_layer:
        # Normalizar las coordenadas UV (en caso de que no estén dentro del rango [0, 1])
        uv.uv[0] = (uv.uv[0] % 1.0)  # Normalizar el valor en el eje X
        uv.uv[1] = (uv.uv[1] % 1.0)  # Normalizar el valor en el eje Y
        
        # Escalar las coordenadas UV en función del tamaño de la textura
        uv.uv[0] *= width  # Escalar en el eje X
        uv.uv[1] *= height  # Escalar en el eje Y

    print(f"UVs escalados correctamente a las dimensiones de la textura: {width}x{height}")


def apply_texture_to_model(obj, texture_path):
    # Cargar la imagen de la textura directamente desde bpy
    try:
        img = bpy.data.images.load(texture_path)
    except Exception as e:
        print(f"Error al cargar la imagen: {e}")
        return

    # Redimensionar la imagen a una potencia de dos si no lo es
    if not is_power_of_two(img.size[0]) or not is_power_of_two(img.size[1]):
        print(f"Redimensionando la imagen a la siguiente potencia de dos...")
        img.scale(next_power_of_two(img.size[0]), next_power_of_two(img.size[1]))

    # Asegurarse de que el objeto tiene coordenadas UV
    if not obj.data.uv_layers:
        print("El objeto no tiene coordenadas UV. Creando un 'unwrap'.")
        
        # Cambiar al modo de edición antes de hacer un 'unwrap'
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode='EDIT')  # Cambiar a modo de edición

        # Realizar un 'unwrap' (con la opción 'ANGLE_BASED')
        bpy.ops.uv.unwrap(method='ANGLE_BASED')

        # Volver al modo de objeto después del unwrap
        bpy.ops.object.mode_set(mode='OBJECT')

    # Crear un material
    mat = bpy.data.materials.new(name="SkinMaterial")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    tex_image = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex_image.image = img

    # Cambiar la interpolación de la textura a "Closest"
    tex_image.interpolation = 'Closest'

    # Ajustar el mapeo UV para que coincida con la resolución de la textura
    scale_uvs_to_texture(obj, img)

    # Conectar el nodo de textura al nodo de BSDF
    mat.node_tree.links.new(bsdf.inputs["Base Color"], tex_image.outputs["Color"])

    # Asignar el material al objeto
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)

def export_model_to_glb(obj, filename):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    bpy.ops.export_scene.gltf(
        filepath=filename,
        export_format='GLB',
        use_selection=True,
        export_apply=True
    )


def generate_skin_model(skin_name):
    texture_path = os.path.join(ASSETS_FOLDER, skin_name + ".png")
    model_path = os.path.join(MODELS_FOLDER, skin_name + ".glb")

    if not os.path.exists(texture_path):
        print(f"Error: la imagen {texture_path} no se encuentra.")
        return

    obj = create_3d_model(skin_name)

    if obj is None:
        print("No se pudo crear el modelo 3D.")
        return

    apply_texture_to_model(obj, texture_path)
    export_model_to_glb(obj, model_path)
    print(f"Modelo 3D generado y exportado a: {model_path}")


def get_skin_data_by_classid(classid):
    with open("data/skins_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    for skin in data["descriptions"]:
        if skin["classid"] == str(classid):
            return skin
    return None


def get_skin_name_by_classid(classid):
    skin_data = get_skin_data_by_classid(classid)

    if skin_data is None:
        print(f"No se encontró la skin con classid {classid}.")
        return None

    filename = sanitize_filename(skin_data["market_name"])
    return filename


def sanitize_filename(name):
    name = name.replace(" ", "_")
    name = re.sub(r'[<>:"/\\\\|?*]', '_', name)
    name = re.sub(r'_+', '_', name)
    return name


def is_power_of_two(n):
    return (n & (n - 1)) == 0 and n > 0


def next_power_of_two(n):
    return 2 ** math.ceil(math.log(n, 2))


def main(classid):
    skin_name = get_skin_name_by_classid(classid)
    if skin_name:
        generate_skin_model(skin_name)


if __name__ == "__main__":
    if "--" in sys.argv:
        args_index = sys.argv.index("--") + 1
        if len(sys.argv) > args_index:
            try:
                classid = int(sys.argv[args_index])
                main(classid)
            except ValueError:
                print("Error: el classid debe ser un número entero.")
        else:
            print("Error: no se proporcionó un classid después de '--'.")
    else:
        print("Error: debes pasar el classid después de '--'.")
