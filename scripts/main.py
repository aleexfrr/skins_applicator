import re, subprocess
from config import *

class SkinProcessor:
    def __init__(self, data):
        self.data = data
        self.processed = set()

    @staticmethod
    def to_kebab_case(text):
        return re.sub(r"[^\w]+", "-", text.strip().lower())

    @staticmethod
    def to_snake_case(text):
        return re.sub(r"[^\w]+", "_", text.strip().lower())

    def sanitize_name(self, full_name):
        for prefix in PREFIXES:
            full_name = full_name.replace(prefix, "")
        full_name = re.sub(r"\s*\(.*?\)", "", full_name)
        if "|" not in full_name:
            return None
        weapon_name, skin_name = map(str.strip, full_name.split("|", 1))
        weapon_kebab = self.to_kebab_case(weapon_name)
        skin_snake = self.to_snake_case(skin_name)
        return f"{weapon_kebab}_{skin_snake}".lstrip("-")

    def is_metallic_by_name(self, name):
        lower_name = name.lower()
        return any(keyword in lower_name for keyword in METALLIC_NAME_KEYWORDS)

    def is_valid_skin(self, market_hash_name):
        lower_name = market_hash_name.lower()
        return not any(invalid in lower_name for invalid in INVALID_KEYWORDS)

    def is_already_exported(self, name):
        return os.path.exists(os.path.join(EXPORT_DIR, f"{name}.glb"))

    def get_skins(self):
        return self.data.get("descriptions", [])

class BlenderExecutor:
    def __init__(self):
        os.makedirs(EXPORT_DIR, exist_ok=True)
        os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)
        self.error_log_path = os.path.join(BASE_DIR, "logs", "blender_errors.log")

    def run(self, name, metallic):
        script = SCRIPT_METALLIC if metallic else SCRIPT_TEXTURE
        command = [BLENDER_PATH, "-b", "-P", script, "--", name]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        # Detectar error real aunque returncode sea 0
        error_indicators = ["Traceback", "Error", "Exception"]
        combined_output = (result.stdout or "") + (result.stderr or "")
        has_error_output = any(err in combined_output for err in error_indicators)

        if result.returncode != 0 or has_error_output:
            with open(self.error_log_path, "a", encoding="utf-8") as log_file:
                log_file.write(f"\n❌ Error ejecutando Blender para '{name}':\n")
                log_file.write("COMMAND:\n" + " ".join(command) + "\n")
                log_file.write("STDOUT:\n" + (result.stdout or "") + "\n")
                log_file.write("STDERR:\n" + (result.stderr or "") + "\n")
                log_file.write("-" * 80 + "\n")
            return False

        return True
