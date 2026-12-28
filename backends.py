"""Extensible thumbnail backend registry.

The current renderer remains the default backend. The registry gives future
renderers (remote services, local pipelines, or user plugins) a stable contract
without changing the catalog or node output.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List


@dataclass(frozen=True)
class BackendDescriptor:
    id: str
    name: str
    kind: str
    capabilities: List[str]
    status: str = "available"


_BACKENDS: Dict[str, BackendDescriptor] = {
    "comfy_local": BackendDescriptor(
        "comfy_local", "ComfyUI Local Workflow", "local", ["batch", "seeded", "webp"],
    ),
    "custom_api": BackendDescriptor(
        "custom_api", "Custom ComfyUI API Workflow", "workflow", ["custom_nodes", "seeded", "webp"],
    ),
    "vton_custom": BackendDescriptor(
        "vton_custom",
        "Virtual Try-On Workflow",
        "vton",
        ["person_image", "garment_image", "mask_image", "seeded", "webp"],
    ),
}


def list_backends() -> List[dict]:
    return [asdict(item) for item in _BACKENDS.values()]
