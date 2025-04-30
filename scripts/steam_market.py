import requests

# Steam Market API base URL
STEAM_MARKET_URL = "https://api.steampowered.com/ISteamEconomy/GetAssetPrices/v1/"

# Parámetros de ejemplo para la solicitud
params = {
    "appid": 730,  # ID de la aplicación CS:GO
    "currency": 1,  # Moneda (1 es para USD)
    "market_hash_name": "M4A1-S | Desteñido (Factory New)"  # Nombre del artículo del mercado (asegúrate de tener el nombre correcto)
}

def get_skin_info():
    try:
        # Hacemos la solicitud GET
        response = requests.get(STEAM_MARKET_URL, params=params)
        
        # Imprimimos la respuesta para depuración
        print("Respuesta del servidor:", response.text)
        
        # Si la respuesta está vacía o no es válida, se lanzará un error
        response.raise_for_status()
        
        # Intentamos parsear la respuesta JSON
        data = response.json()
        
        # Verificamos si la clave 'result' está presente en la respuesta
        if 'result' in data and 'assets' in data['result']:
            assets = data['result']['assets']
            for asset in assets:
                # Mostramos información de la skin
                print("🧪 Skin Found:")
                print(f"🎯 Name: {asset['market_hash_name']}")
                print(f"💎 Price: {asset['price']['amount']}")
                print(f"💰 Price with currency: {asset['price']['formatted_price']}")
                print(f"📦 Wear: {asset['wear_name']}")
                print(f"🧍 Steam ID: {asset['steamid']}")
                # Puedes agregar más detalles dependiendo de lo que necesitas

        else:
            print("❌ No se pudo obtener información sobre la skin.")
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Error en la solicitud: {e}")
    except ValueError as e:
        print(f"⚠️ Error al procesar la respuesta JSON: {e}")
    except Exception as e:
        print(f"⚠️ Error desconocido: {e}")

get_skin_info()
