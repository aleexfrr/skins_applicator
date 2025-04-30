import requests
from bs4 import BeautifulSoup

def get_skin_info_from_csgostash(assetid):
    url = f"https://www.csgostash.com/skin/{assetid}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        # Realizamos la solicitud con el encabezado User-Agent
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extraemos la información de la página
            name = soup.find("h1", class_="skin-name").text.strip()
            description = soup.find("div", class_="skin-description").text.strip()
            price = soup.find("span", class_="skin-price").text.strip()
            
            print(f"Skin: {name}")
            print(f"Descripción: {description}")
            print(f"Precio: {price}")
        else:
            print(f"No se pudo acceder a la página del skin. Código de respuesta: {response.status_code}")
    except Exception as e:
        print(f"Error: {e}")

# Ejemplo con un AssetID de una skin
assetid = "7846652543829994569"  # Cambia por el AssetID que quieras
get_skin_info_from_csgostash(assetid)
