"""
ComfyUI-Wardrobe-Studio
-----------------------
Interactive visual wardrobe & outfit builder for ComfyUI with:
  - Card-grid WebP previews + searchable TXT-driven catalog
  - Per-slot Material & Color customization with smart conflict stripping
  - Built-in multi-model 1-click WebP preview generator (Flux 3, Qwen-Image 2.1, MOSS-Image, Ideogram 4.6, Krea-2, SDXL, SDXL Turbo, or any Custom Workflow JSON)
  - TXT-driven Random Outfit generator, Mode Switch, and Character Sheet Prompt Builder
"""

from .api import register_routes
from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

WEB_DIRECTORY = "./web"

try:
    register_routes()
except Exception:
    pass

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
