import requests

steamid = "76561198322754349"
assetid = "7846652543829994569"

inspect_link_template = "steam://rungame/730/76561202255233023/+csgo_econ_action_preview%20S%steamid%A{assetid}D{assetid}"
inspect_link = inspect_link_template.replace("%steamid", steamid).format(assetid=assetid)

def get_paint_seed(inspect_url):
    api_url = "https://api.csgofloat.com/"
    params = {"url": inspect_url}

    try:
        response = requests.get(api_url, params=params)
        data = response.json()

        if "iteminfo" in data:
            info = data["iteminfo"]
            print("✅ Datos del arma encontrados:")
            print(f"🧪 Paint Seed: {info['paintseed']}")
            print(f"🟣 Paint Index (Skin ID): {info['paintindex']}")
            print(f"🎯 Float Value: {info['floatvalue']}")
            print(f"🔫 Arma: {info['weapon_type']}")
            print(f"💎 Nombre: {info['item_name']}")
            print(f"📦 Exterior: {info['wear_name']}")
            print(f"🧍 Propietario: {info['steamid']}")
        else:
            print("❌ No se pudo obtener información del arma.")
    except Exception as e:
        print(f"⚠️ Error: {e}")

get_paint_seed(inspect_link)
