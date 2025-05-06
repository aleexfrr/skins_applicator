import requests, json, os, re

# Función para sanitizar el nombre del archivo y evitar caracteres no permitidos
def sanitize_filename(name):
    # Reemplazar los espacios por guiones bajos
    name = name.replace(" ", "_")
    # Sustituir caracteres no permitidos
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    # Reemplazar múltiples guiones bajos consecutivos por uno solo
    name = re.sub(r'_+', '_', name)
    return name

# Función para obtener los datos de la skin por classid
def get_skin_data_by_classid(classid):
    # Cambiar la ruta del archivo JSON a la carpeta 'data'
    with open("data/skins_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    # Iterar sobre las descripciones de las skins para encontrar la que coincida con el classid
    for skin in data["descriptions"]:
        if skin["classid"] == str(classid):
            return skin
    return None

# Función para descargar la imagen y guardarla en la carpeta 'assets'
def download_icon(icon_url, filename):
    # Asegurarse de que la carpeta 'assets' exista
    if not os.path.exists('assets'):
        os.makedirs('assets')

    # Descargar la imagen con una resolución más alta (765x765)
    url = f"https://steamcommunity-a.akamaihd.net/economy/image/{icon_url}/512x512"
    response = requests.get(url)
    if response.status_code == 200:
        # Guardar la imagen en la carpeta 'assets'
        filepath = os.path.join("assets", "images", filename)
        with open(filepath, "wb") as f:
            f.write(response.content)
        print(f"Imagen descargada y guardada en: {filepath}")
    else:
        print("Error al descargar la imagen.")

# Función principal
def main(classid):
    skin = get_skin_data_by_classid(classid)
    if skin:
        # Imprimir la información de la skin
        print(f"Nombre: {skin['name']}")
        print(f"Tipo: {skin.get('type')}")
        print(f"Imagen: https://steamcommunity-a.akamaihd.net/economy/image/{skin['icon_url']}")

        # Generar el nombre del archivo para la imagen
        filename = sanitize_filename(skin["market_name"]) + ".png"

        # Descargar la imagen y guardarla en la carpeta 'assets'
        download_icon(skin["icon_url"], filename)
    else:
        print("No se encontró la skin.")

if __name__ == "__main__":
    # Llamar a la función principal con un classid de ejemplo
    main(6216439265) # M4A1-S - FADE
    # main(6216347861) # Desert Eagle - Heat Treated
