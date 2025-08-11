from pydantic import BaseModel
from typing import List, Optional

class ChannelTemplate(BaseModel):
    channel: str
    palette: List[str]
    logo_placement: str
    typography: str
    style_tokens: str

class ScriptTemplate(BaseModel):
    title: str
    topic_tags: List[str]
    audience: str
    tone: str
    visual_metaphors: List[str]

class Scene(BaseModel):
    scene_number: int
    short_desc: str
    long_desc: Optional[str]
    characters: Optional[List[str]]
    action: Optional[str]
    camera: Optional[str]
    objects: Optional[List[str]]
    overlay_text: Optional[str]
    aspect: Optional[str]
    width: Optional[int]
    height: Optional[int]
    seed: Optional[int]
