import requests
import base64
from typing import Tuple
class ImageGenerator:
    def __init__(self, api_url: str):
        self.api_url = api_url.rstrip('/')
    def request_generation_payload(self, prompt: str, width: int, height: int, seed: int) -> dict:
        return {
            "prompt": prompt,
            "width": width,
            "height": height,
            "seed": seed,
            "sampler_name": "Euler a",
            "steps": 28,
            "cfg_scale": 7.5
        }
    def generate_image_bytes(self, prompt: str, width: int, height: int, seed: int) -> bytes:
        payload = self.request_generation_payload(prompt, width, height, seed)
        resp = requests.post(f"{self.api_url}/sdapi/v1/txt2img", json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        images = data.get('images')
        if not images:
            raise RuntimeError('No images returned')
        image_b64 = images[0]
        return base64.b64decode(image_b64)
