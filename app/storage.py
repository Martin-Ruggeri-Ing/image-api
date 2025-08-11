import os
from pathlib import Path
class LocalStorage:
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
    def ensure_base_path_exists(self) -> None:
        self.base_path.mkdir(parents=True, exist_ok=True)
    def save_image_bytes(self, filename: str, data: bytes) -> str:
        self.ensure_base_path_exists()
        full_path = self.base_path / filename
        with open(full_path, 'wb') as f:
            f.write(data)
        return str(full_path)