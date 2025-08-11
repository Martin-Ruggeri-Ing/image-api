import hashlib
from rq import get_current_job
from .image_generator import ImageGenerator
from .prompt_builder import PromptBuilder
from .storage import LocalStorage
from .cache import RedisCache
from .models import ChannelTemplate, ScriptTemplate, Scene
class TaskRunner:
    def __init__(self, api_url: str, storage_path: str, redis_url: str):
        self.generator = ImageGenerator(api_url)
        self.builder = PromptBuilder()
        self.storage = LocalStorage(storage_path)
        self.cache = RedisCache(redis_url)
    def compute_prompt_hash(self, prompt: str) -> str:
        return hashlib.sha256(prompt.encode('utf-8')).hexdigest()
    def generate_scene_image(self, channel_json: dict, script_json: dict, scene_json: dict) -> dict:
        channel = ChannelTemplate(**channel_json)
        script = ScriptTemplate(**script_json)
        scene = Scene(**scene_json)
        prompt = self.builder.build_prompt_for_scene(channel, script, scene)
        prompt_hash = self.compute_prompt_hash(prompt)
        cached = self.cache.get(prompt_hash)
        if cached:
            return {"scene_number": scene.scene_number, "status": "cached", "path": cached}
        seed = scene.seed or 0
        image_bytes = self.generator.generate_image_bytes(prompt, scene.width or 1920, scene.height or 1080, seed)
        filename = f"scene_{scene.scene_number}_{prompt_hash[:8]}.png"
        path = self.storage.save_image_bytes(filename, image_bytes)
        self.cache.set(prompt_hash, path)
        job = get_current_job()
        return {"scene_number": scene.scene_number, "status": "completed", "path": path, "job_id": job.get_id() if job else None}
