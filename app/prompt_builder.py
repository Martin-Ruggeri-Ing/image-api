from typing import Dict
from .models import ChannelTemplate, ScriptTemplate, Scene
class PromptBuilder:
    def build_prompt_for_scene(self, channel: ChannelTemplate, script: ScriptTemplate, scene: Scene) -> str:
        parts = []
        parts.append(channel.style_tokens)
        parts.append(f"palette {' '.join(channel.palette)}")
        parts.append(f"logo placed {channel.logo_placement}")
        parts.append(f"typography {channel.typography}")
        parts.append(f"Video: {script.title} target: {script.audience} tone: {script.tone}")
        parts.append(f"Scene #{scene.scene_number}: {scene.short_desc}")
        if scene.long_desc:
            parts.append(scene.long_desc)
        if scene.characters:
            parts.append('Characters: ' + ', '.join(scene.characters))
        if scene.action:
            parts.append('Action: ' + scene.action)
        if scene.camera:
            parts.append('Camera: ' + scene.camera)
        if scene.objects:
            parts.append('Objects: ' + ', '.join(scene.objects))
        if scene.overlay_text:
            parts.append('Overlay: ' + scene.overlay_text)
        parts.append(f"Resolution: {scene.width or 1920}x{scene.height or 1080}")
        return '. '.join(parts)