import re
from typing import List
from .models import Scene
class ScriptProcessor:
    def split_into_scenes(self, script: str) -> List[Scene]:
        raw_scenes = [s.strip() for s in re.split(r'\n\s*\n', script) if s.strip()]
        scenes = []
        index = 1
        for raw in raw_scenes:
            first_line = raw.splitlines()[0]
            short = first_line if len(first_line) < 120 else first_line[:120]
            scenes.append(Scene(scene_number=index, short_desc=short, long_desc=raw, width=1920, height=1080, seed=0))
            index += 1
        return scenes