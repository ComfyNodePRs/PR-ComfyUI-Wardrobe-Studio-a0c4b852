"""
HTTP API routes registered on ComfyUI's PromptServer for Wardrobe Studio.
"""

from __future__ import annotations

import re
import time
from typing import List, Tuple

from aiohttp import web

from .catalog import build_catalog_payload, get_thumbs_dir
from .thumb_generator import (
    GENERATOR_PRESETS,
    THUMB_GEN_STATE,
    discover_installed_models,
    load_generator_settings,
    save_generator_settings,
    start_batch_async,
)
from .studio_state import (
    analyze_selection,
    append_history,
    clear_history,
    delete_preset,
    get_history,
    list_presets,
    save_preset,
)
from .backends import list_backends

_NO_CACHE = {
    "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
    "Pragma": "no-cache",
    "Expires": "0",
}


def register_routes() -> None:
    try:
        from server import PromptServer  # type: ignore
    except Exception:
        return

    server = getattr(PromptServer, "instance", None)
    if server is None or not hasattr(server, "routes"):
        return

    @server.routes.get("/wardrobe_studio/catalog")
    async def get_catalog(request: web.Request):
        return web.json_response(build_catalog_payload(), headers=_NO_CACHE)

    @server.routes.get("/wardrobe_studio/thumb/{tid}.webp")
    async def get_thumb(request: web.Request):
        tid = re.sub(r"[^a-fA-F0-9]", "", request.match_info.get("tid", ""))
        tp = get_thumbs_dir() / f"{tid}.webp"
        if tp.is_file():
            return web.Response(
                body=tp.read_bytes(),
                content_type="image/webp",
                headers={"Cache-Control": "public, max-age=86400"},
            )
        raise web.HTTPNotFound()

    @server.routes.get("/wardrobe_studio/models")
    async def get_models(request: web.Request):
        return web.json_response(
            {
                "models": discover_installed_models(),
                "presets": GENERATOR_PRESETS,
                "settings": load_generator_settings(),
            },
            headers=_NO_CACHE,
        )

    @server.routes.get("/wardrobe_studio/backends")
    async def get_backends(request: web.Request):
        return web.json_response({"backends": list_backends()}, headers=_NO_CACHE)

    @server.routes.post("/wardrobe_studio/settings")
    async def post_settings(request: web.Request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        saved = save_generator_settings(body if isinstance(body, dict) else {})
        return web.json_response({"ok": True, "settings": saved}, headers=_NO_CACHE)

    @server.routes.get("/wardrobe_studio/presets")
    async def get_presets(request: web.Request):
        return web.json_response({"presets": list_presets()}, headers=_NO_CACHE)

    @server.routes.post("/wardrobe_studio/presets")
    async def post_preset(request: web.Request):
        try:
            body = await request.json()
            saved = save_preset(body if isinstance(body, dict) else {})
            return web.json_response({"ok": True, "preset": saved}, headers=_NO_CACHE)
        except ValueError as exc:
            raise web.HTTPBadRequest(text=str(exc))

    @server.routes.delete("/wardrobe_studio/presets/{name}")
    async def remove_preset(request: web.Request):
        name = request.match_info.get("name", "")
        return web.json_response({"ok": delete_preset(name)}, headers=_NO_CACHE)

    @server.routes.get("/wardrobe_studio/history")
    async def get_studio_history(request: web.Request):
        return web.json_response({"history": get_history()}, headers=_NO_CACHE)

    @server.routes.post("/wardrobe_studio/history")
    async def post_studio_history(request: web.Request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        if not isinstance(body, dict):
            raise web.HTTPBadRequest(text="History entry must be an object")
        st = body.get("state") if isinstance(body.get("state"), dict) else body
        summary = str(body.get("summary") or "") if isinstance(body.get("state"), dict) else ""
        added = append_history(st, summary=summary)
        return web.json_response({"ok": True, "added": added}, headers=_NO_CACHE)

    @server.routes.delete("/wardrobe_studio/history")
    async def clear_studio_history(request: web.Request):
        clear_history()
        return web.json_response({"ok": True}, headers=_NO_CACHE)

    @server.routes.post("/wardrobe_studio/analyze")
    async def analyze_studio_selection(request: web.Request):
        try:
            body = await request.json()
        except Exception:
            body = {}
        return web.json_response(analyze_selection(body if isinstance(body, dict) else {}), headers=_NO_CACHE)

    @server.routes.get("/wardrobe_studio/thumb_status")
    async def get_thumb_status(request: web.Request):
        return web.json_response(dict(THUMB_GEN_STATE), headers=_NO_CACHE)

    @server.routes.post("/wardrobe_studio/stop_thumbs")
    async def stop_thumbs(request: web.Request):
        THUMB_GEN_STATE["stop_requested"] = True
        return web.json_response({"ok": True}, headers=_NO_CACHE)

    @server.routes.post("/wardrobe_studio/generate_thumbs")
    async def generate_thumbs(request: web.Request):
        if THUMB_GEN_STATE["running"]:
            return web.json_response(
                {"started": False, "reason": "already_running", "state": dict(THUMB_GEN_STATE)},
                headers=_NO_CACHE,
            )
        try:
            body = await request.json()
        except Exception:
            body = {}

        target_file = str(body.get("file") or "__all__").strip()
        target_ids = set(body.get("ids") or [])
        force = bool(body.get("force", False))

        settings = load_generator_settings()
        if isinstance(body.get("settings"), dict):
            settings = save_generator_settings(body["settings"])

        payload = build_catalog_payload()
        todo: List[Tuple[str, str, str, str, str]] = []
        seen_ids = set()

        for grp, files in payload["groups"].items():
            if grp == "color":
                continue
            for fobj in files:
                if not target_ids and target_file != "__all__" and fobj["file"] != target_file:
                    continue
                gender = fobj.get("gender", "women")
                for it in fobj["items"]:
                    if target_ids and it["id"] not in target_ids:
                        continue
                    if (force or not it.get("hasThumb")) and it["id"] not in seen_ids:
                        seen_ids.add(it["id"])
                        todo.append((grp, it["id"], it["label"], it["value"], gender))

        if not todo:
            return web.json_response({"started": False, "reason": "nothing_missing", "total": 0}, headers=_NO_CACHE)

        seed_offset = int(time.time()) % 10000 if force else 0
        base_url = f"http://{request.host}"
        start_batch_async(base_url, todo, settings, seed_offset=seed_offset)
        return web.json_response({"started": True, "total": len(todo)}, headers=_NO_CACHE)
