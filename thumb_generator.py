"""
Multi-model WebP thumbnail generator for ComfyUI-Wardrobe-Studio.

Supported modern generator presets:
  1. flux3            - Flux 3 / Klein (UNETLoader + CLIPLoader type=flux3 + EmptyFlux2LatentImage)
  2. qwen_image       - Qwen-Image 2.1 (UNETLoader + CLIPLoader type=qwen_image + VAELoader)
  3. qwen_image_turbo - Qwen-Image 2.1 Turbo / + optional Turbo LoRA (fast 8-step)
  4. moss_image       - MOSS-Image (UNETLoader + CLIPLoader type=moss_image + EmptyFlux2LatentImage)
  5. ideogram4        - Ideogram 4.6 (UNETLoader + CLIPLoader type=ideogram4 + Ideogram4Scheduler + SamplerCustomAdvanced)
  6. krea2            - Krea-2 Turbo (UNETLoader + CLIPLoader type=krea2 + VAELoader, fast 6-step)
  7. sdxl             - SDXL / Pony / Illustrious (CheckpointLoaderSimple, 768x768, 20 steps)
  8. sdxl_turbo       - SDXL Turbo / Lightning / Hyper (CheckpointLoaderSimple, 768x768, 6 steps)
  9. custom_json      - Any user-supplied ComfyUI API-format workflow JSON with {{PROMPT}} and {{SEED}} placeholders
"""

from __future__ import annotations

import asyncio
import copy
import json
import logging
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from .catalog import get_settings_path, get_thumbs_dir
except ImportError:
    from catalog import get_settings_path, get_thumbs_dir

DEFAULT_NEGATIVE_PROMPT = (
    "blurry, low quality, deformed, distorted, bad anatomy, extra limbs, watermark, text, logo, signature, "
    "cropped head, busy background, cluttered background, cartoon, anime, illustration"
)

GENERATOR_PRESETS: Dict[str, Dict[str, Any]] = {
    "flux3": {
        "name": "Flux 3 / Klein (UNET + Qwen3-VL)",
        "description": "Flux 3 / Klein diffusion model with flux3 CLIP and flux2 VAE.",
        "defaults": {
            "width": 768,
            "height": 768,
            "steps": 15,
            "cfg": 1.0,
            "sampler_name": "er_sde",
            "scheduler": "simple",
        },
        "fields": ["unet", "clip", "vae"],
    },
    "qwen_image": {
        "name": "Qwen-Image 2.1 (UNET + Qwen3-VL)",
        "description": "Qwen-Image 2.1 diffusion model with qwen_image CLIP and qwen_image_2.1 VAE.",
        "defaults": {
            "width": 768,
            "height": 768,
            "steps": 25,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "simple",
        },
        "fields": ["unet", "clip", "vae"],
    },
    "qwen_image_turbo": {
        "name": "Qwen-Image 2.1 Turbo / + Turbo LoRA (Fast)",
        "description": "Fast 8-step Qwen-Image 2.1 Turbo UNET, or base Qwen-Image 2.1 with an optional Turbo LoRA.",
        "defaults": {
            "width": 768,
            "height": 768,
            "steps": 8,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "simple",
        },
        "fields": ["unet", "clip", "vae", "lora"],
    },
    "moss_image": {
        "name": "MOSS-Image (UNET + Qwen3.5)",
        "description": "MOSS-Image diffusion model with moss_image CLIP and flux2 VAE.",
        "defaults": {
            "width": 768,
            "height": 768,
            "steps": 25,
            "cfg": 2.5,
            "sampler_name": "er_sde",
            "scheduler": "simple",
        },
        "fields": ["unet", "clip", "vae"],
    },
    "ideogram4": {
        "name": "Ideogram 4.6 (UNET + Ideogram4Scheduler)",
        "description": "Ideogram 4.6 diffusion model with ideogram4 CLIP, flux2 VAE, and Ideogram4Scheduler.",
        "defaults": {
            "width": 768,
            "height": 768,
            "steps": 12,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "ideogram4",
        },
        "fields": ["unet", "clip", "vae"],
    },
    "krea2": {
        "name": "Krea-2 Turbo (Fast 6-Step)",
        "description": "Krea-2 Turbo diffusion model with krea2 CLIP and qwen_image_vae.",
        "defaults": {
            "width": 640,
            "height": 640,
            "steps": 6,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "beta",
        },
        "fields": ["unet", "clip", "vae"],
    },
    "sdxl": {
        "name": "SDXL / Pony / Illustrious (Checkpoint)",
        "description": "Standard single-file SDXL checkpoint via CheckpointLoaderSimple.",
        "defaults": {
            "width": 768,
            "height": 768,
            "steps": 20,
            "cfg": 6.5,
            "sampler_name": "dpmpp_2m",
            "scheduler": "karras",
        },
        "fields": ["checkpoint"],
    },
    "sdxl_turbo": {
        "name": "SDXL Turbo / Lightning / Hyper (Fast 6-Step)",
        "description": "Fast distilled SDXL checkpoint (Lightning, Hyper, DMD2, Turbo).",
        "defaults": {
            "width": 768,
            "height": 768,
            "steps": 6,
            "cfg": 1.8,
            "sampler_name": "euler",
            "scheduler": "sgm_uniform",
        },
        "fields": ["checkpoint"],
    },
    "custom_json": {
        "name": "Custom API Workflow JSON (Any Model)",
        "description": "Uses your own ComfyUI API-format workflow JSON containing {{PROMPT}} and {{SEED}}.",
        "defaults": {
            "width": 768,
            "height": 768,
            "steps": 8,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "simple",
        },
        "fields": ["custom_workflow_path"],
    },
    "vton_custom": {
        "name": "Virtual Try-On / Custom Workflow",
        "description": "Runs a user-provided VTON API workflow with person/garment/mask placeholders.",
        "defaults": {
            "width": 768,
            "height": 1024,
            "steps": 20,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "normal",
        },
        "fields": ["custom_workflow_path", "person_image", "garment_image", "mask_image"],
    },
}

DEFAULT_SETTINGS: Dict[str, Any] = {
    "preset": "sdxl_turbo",
    "checkpoint": "",
    "unet": "",
    "clip": "",
    "vae": "",
    "lora": "",
    "lora_strength": 1.0,
    "custom_workflow_path": "",
    "person_image": "",
    "garment_image": "",
    "mask_image": "",
    "width": 768,
    "height": 768,
    "steps": 6,
    "cfg": 1.8,
    "sampler_name": "euler",
    "scheduler": "sgm_uniform",
    "negative_prompt": DEFAULT_NEGATIVE_PROMPT,
    "keep_raw_png": False,
    "thumb_size": 320,
    "webp_quality": 82,
}


def discover_installed_models() -> Dict[str, List[str]]:
    """Queries ComfyUI's live folder_paths for installed checkpoints, UNETs, CLIPs, VAEs, and LoRAs."""
    out: Dict[str, List[str]] = {"checkpoints": [], "unets": [], "clips": [], "vaes": [], "loras": [], "vton_workflows": []}
    try:
        import folder_paths  # type: ignore

        for key, folder_keys in (
            ("checkpoints", ("checkpoints",)),
            ("unets", ("diffusion_models", "unet")),
            ("clips", ("text_encoders", "clip")),
            ("vaes", ("vae",)),
            ("loras", ("loras",)),
        ):
            seen = set()
            items: List[str] = []
            for fk in folder_keys:
                try:
                    for name in folder_paths.get_filename_list(fk) or []:
                        if name not in seen:
                            seen.add(name)
                            items.append(name)
                except Exception:
                    pass
            out[key] = sorted(items)
    except Exception:
        pass
    custom_vton_dir = Path(__file__).resolve().parent / "wardrobe_custom" / "vton_workflows"
    example_dir = Path(__file__).resolve().parent / "examples" / "api_templates"
    workflow_paths = list(custom_vton_dir.glob("*.json")) if custom_vton_dir.is_dir() else []
    if example_dir.is_dir():
        workflow_paths.extend(p for p in example_dir.glob("*vton*.json") if p.is_file())
    out["vton_workflows"] = sorted(str(p) for p in workflow_paths)
    return out


def _pick_first_matching(items: List[str], hints: Tuple[str, ...]) -> str:
    for h in hints:
        for it in items:
            if h in it.lower():
                return it
    return items[0] if items else ""


def load_generator_settings() -> Dict[str, Any]:
    cfg = dict(DEFAULT_SETTINGS)
    sp = get_settings_path()
    if sp.is_file():
        try:
            saved = json.loads(sp.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                cfg.update(saved)
        except Exception:
            pass

    if cfg.get("preset") not in GENERATOR_PRESETS:
        cfg["preset"] = DEFAULT_SETTINGS["preset"]

    # Auto-fill empty model slots from installed ComfyUI models so it works out of the box
    models = discover_installed_models()
    if not cfg["checkpoint"] and models["checkpoints"]:
        cfg["checkpoint"] = _pick_first_matching(models["checkpoints"], ("xl", "sdxl", "juggernaut", "realvis", "pony"))
    if not cfg["unet"] and models["unets"]:
        cfg["unet"] = _pick_first_matching(models["unets"], ("flux3", "qwen_image_2.1", "moss", "ideogram", "krea2"))
    if not cfg["clip"] and models["clips"]:
        cfg["clip"] = _pick_first_matching(models["clips"], ("qwen3vl", "qwen3.5", "qwen"))
    if not cfg["vae"] and models["vaes"]:
        cfg["vae"] = _pick_first_matching(models["vaes"], ("flux2-vae", "qwen_image_2.1_vae", "qwen_image_vae"))
    return cfg


def save_generator_settings(updates: Dict[str, Any]) -> Dict[str, Any]:
    cfg = load_generator_settings()
    for k in DEFAULT_SETTINGS.keys():
        if k in updates:
            cfg[k] = updates[k]
    sp = get_settings_path()
    sp.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    return cfg


def build_thumb_prompt(group: str, en_val: str, gender: str = "women") -> str:
    """Creates clean, 100% SFW studio catalog prompts tailored to each garment slot, fabric, and gender."""
    if group == "material":
        return (
            f"Macro studio textile swatch photograph of {en_val}, soft natural draped folds filling the entire square frame, "
            "highly detailed tactile fabric weave, fiber grain, and surface sheen under clean directional studio light, "
            "editorial material sample only, neutral natural color tone, no person, no mannequin, no text, no watermark, "
            "ultra-sharp photorealistic macro photography"
        )
    model_str = "a male fashion model" if gender == "men" else "a female fashion model"
    if group == "hosiery":
        return (
            f"Clean studio fashion catalog close-up photo focusing on lower legs and knees wearing {en_val}, "
            "framed from mid-thigh down to the ankles, modest fashion hosiery photography, "
            "centered square framing, neutral light-grey seamless studio background, soft even studio lighting, "
            "photorealistic hosiery fabric texture, sharp focus, no text, no watermarks"
        )
    if group == "footwear":
        legs_str = "men's feet and lower legs in tailored trousers" if gender == "men" else "female feet and lower legs"
        return (
            f"Clean studio fashion catalog close-up photo focusing on {legs_str} wearing {en_val}, "
            "centered square framing, neutral light-grey seamless studio background, soft even studio lighting, "
            "photorealistic footwear material detail, sharp focus, no text, no watermarks"
        )
    if group == "accessories":
        return (
            f"Clean editorial fashion close-up studio photo of a fully clothed {model_str} wearing a plain white cotton crew-neck t-shirt and classic blue denim jeans, "
            f"clearly wearing {en_val}, accessory centered and clearly highlighted, neutral light-grey seamless studio background, "
            "soft even studio lighting, sharp photorealistic detail, no text, no watermarks"
        )
    if group in ("top", "outerwear"):
        return (
            f"Clean studio fashion lookbook photo of {model_str} from the waist up wearing {en_val}, "
            "centered square framing, neutral light-grey seamless studio background, soft even studio lighting, "
            "sharp photorealistic fabric texture, no text, no watermarks"
        )
    if group == "bottom":
        return (
            f"Clean studio fashion lookbook photo of {model_str} wearing a plain white fitted t-shirt and {en_val}, "
            "framing focused clearly on the waist, hips, and lower garment, neutral light-grey seamless studio background, "
            "soft even studio lighting, sharp photorealistic fabric texture, no text, no watermarks"
        )
    return (
        f"Clean studio fashion lookbook photo of {model_str} standing on a neutral light-grey seamless studio background, "
        f"wearing {en_val}, full-body or three-quarter centered framing clearly showing the entire outfit fit and texture, "
        "soft even studio lighting, sharp photorealistic photography, no text, no watermarks"
    )


def _substitute_placeholders(obj: Any, prompt: str, negative: str, seed: int, prefix: str, extra: Optional[Dict[str, Any]] = None) -> Any:
    if isinstance(obj, dict):
        return {k: _substitute_placeholders(v, prompt, negative, seed, prefix, extra) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_substitute_placeholders(v, prompt, negative, seed, prefix, extra) for v in obj]
    if isinstance(obj, str):
        if obj == "{{SEED}}":
            return seed
        s = obj.replace("{{PROMPT}}", prompt)
        s = s.replace("{{NEGATIVE}}", negative)
        s = s.replace("{{PREFIX}}", prefix)
        for key, value in (extra or {}).items():
            s = s.replace("{{" + key.upper() + "}}", str(value or ""))
        return s
    return obj


def build_api_graph(settings: Dict[str, Any], prompt_txt: str, seed: int, tid: str) -> Dict[str, Any]:
    """Builds a ComfyUI API prompt graph for the chosen modern generator preset."""
    preset = str(settings.get("preset") or "sdxl_turbo").strip()
    defs = GENERATOR_PRESETS.get(preset, {}).get("defaults", {})
    width = int(settings.get("width") or defs.get("width", 768))
    height = int(settings.get("height") or defs.get("height", 768))
    steps = int(settings.get("steps") or defs.get("steps", 8))
    cfg_val = float(settings.get("cfg") if settings.get("cfg") is not None else defs.get("cfg", 1.0))
    sampler = str(settings.get("sampler_name") or defs.get("sampler_name", "euler"))
    scheduler = str(settings.get("scheduler") or defs.get("scheduler", "simple"))
    neg_txt = str(settings.get("negative_prompt") or DEFAULT_NEGATIVE_PROMPT)
    prefix = f"_wardrobe_studio_thumbs/{tid}"

    if preset in ("custom_json", "vton_custom"):
        wf_path = Path(str(settings.get("custom_workflow_path") or "").strip())
        if not wf_path.is_file():
            raise FileNotFoundError(f"Custom workflow JSON not found: {wf_path}")
        raw_graph = json.loads(wf_path.read_text(encoding="utf-8"))
        extra = {
            "person_image": settings.get("person_image", ""),
            "garment_image": settings.get("garment_image", ""),
            "mask_image": settings.get("mask_image", ""),
        }
        return _substitute_placeholders(copy.deepcopy(raw_graph), prompt_txt, neg_txt, seed, prefix, extra)

    if preset in ("sdxl", "sdxl_turbo"):
        ckpt = str(settings.get("checkpoint") or "").strip()
        if not ckpt:
            raise ValueError("No checkpoint selected. Open Generator Settings and pick an installed SDXL checkpoint.")
        return {
            "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt_txt, "clip": ["1", 1]}},
            "3": {"class_type": "CLIPTextEncode", "inputs": {"text": neg_txt, "clip": ["1", 1]}},
            "4": {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
            "5": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["1", 0],
                    "positive": ["2", 0],
                    "negative": ["3", 0],
                    "latent_image": ["4", 0],
                    "seed": seed,
                    "steps": steps,
                    "cfg": cfg_val,
                    "sampler_name": sampler,
                    "scheduler": scheduler,
                    "denoise": 1.0,
                },
            },
            "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
            "9": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
        }

    # Modern UNET + CLIPLoader + VAELoader family
    unet = str(settings.get("unet") or "").strip()
    clip = str(settings.get("clip") or "").strip()
    vae = str(settings.get("vae") or "").strip()
    if not (unet and clip and vae):
        raise ValueError(f"Preset '{preset}' requires UNET, CLIP, and VAE selected in Generator Settings.")

    if preset == "ideogram4":
        return {
            "10": {"class_type": "UNETLoader", "inputs": {"unet_name": unet, "weight_dtype": "default"}},
            "11": {"class_type": "CLIPLoader", "inputs": {"clip_name": clip, "type": "ideogram4", "device": "default"}},
            "12": {"class_type": "VAELoader", "inputs": {"vae_name": vae}},
            "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt_txt, "clip": ["11", 0]}},
            "5": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
            "14": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
            "15": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": sampler}},
            "16": {
                "class_type": "Ideogram4Scheduler",
                "inputs": {
                    "steps": steps,
                    "width": width,
                    "height": height,
                    "mu": 1.25,
                    "std": 2.25,
                    "alpha": 0.25,
                },
            },
            "17": {"class_type": "BasicGuider", "inputs": {"model": ["10", 0], "conditioning": ["6", 0]}},
            "3": {
                "class_type": "SamplerCustomAdvanced",
                "inputs": {
                    "noise": ["14", 0],
                    "guider": ["17", 0],
                    "sampler": ["15", 0],
                    "sigmas": ["16", 0],
                    "latent_image": ["5", 0],
                },
            },
            "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["12", 0]}},
            "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": prefix}},
        }

    clip_type_map = {
        "flux3": "flux3",
        "qwen_image": "qwen_image",
        "qwen_image_turbo": "qwen_image",
        "moss_image": "moss_image",
        "krea2": "krea2",
    }
    if preset not in clip_type_map:
        raise ValueError(f"Unknown generator preset: {preset}")

    latent_cls = "EmptyFlux2LatentImage" if preset in ("flux3", "moss_image") else "EmptyLatentImage"
    graph: Dict[str, Any] = {
        "10": {"class_type": "UNETLoader", "inputs": {"unet_name": unet, "weight_dtype": "default"}},
        "11": {"class_type": "CLIPLoader", "inputs": {"clip_name": clip, "type": clip_type_map[preset], "device": "default"}},
        "12": {"class_type": "VAELoader", "inputs": {"vae_name": vae}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt_txt, "clip": ["11", 0]}},
        "5": {"class_type": latent_cls, "inputs": {"width": width, "height": height, "batch_size": 1}},
    }

    model_ref: List[Any] = ["10", 0]
    lora_name = str(settings.get("lora") or "").strip()
    if preset == "qwen_image_turbo" and lora_name:
        graph["14"] = {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": ["10", 0],
                "lora_name": lora_name,
                "strength_model": float(settings.get("lora_strength") or 1.0),
            },
        }
        model_ref = ["14", 0]

    if preset == "moss_image" and cfg_val > 1.0:
        graph["13"] = {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["11", 0]}}
    else:
        graph["13"] = {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["6", 0]}}

    graph["3"] = {
        "class_type": "KSampler",
        "inputs": {
            "model": model_ref,
            "positive": ["6", 0],
            "negative": ["13", 0],
            "latent_image": ["5", 0],
            "seed": seed,
            "steps": steps,
            "cfg": cfg_val,
            "sampler_name": sampler,
            "scheduler": scheduler,
            "denoise": 1.0,
        },
    }
    graph["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["12", 0]}}
    graph["9"] = {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": prefix}}
    return graph


THUMB_GEN_STATE: Dict[str, Any] = {
    "running": False,
    "stop_requested": False,
    "done": 0,
    "total": 0,
    "seq": 0,
    "current_label": "",
    "last_generated_id": "",
    "last_error": "",
    "errors": 0,
}
_THUMB_GEN_TASK: Optional[asyncio.Task] = None


def _extract_first_image_meta(history_entry: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    outputs = history_entry.get("outputs", {})
    for node_out in outputs.values():
        imgs = node_out.get("images")
        if imgs:
            return imgs[0]
    return None


def render_one_thumb_sync(
    base_url: str,
    group: str,
    en_val: str,
    tid: str,
    settings: Dict[str, Any],
    seed_offset: int = 0,
    out_dir: Optional[Path] = None,
    temp_dir: Optional[Path] = None,
    gender: str = "women",
) -> Path:
    from PIL import Image

    thumbs_dir = get_thumbs_dir()
    seed = (int(tid[:8], 16) + seed_offset * 104729) % 2_000_000_000
    prompt_txt = build_thumb_prompt(group, en_val, gender=gender)
    api_graph = build_api_graph(settings, prompt_txt, seed, tid)

    req = urllib.request.Request(
        f"{base_url}/prompt",
        data=json.dumps({"prompt": api_graph}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        pid = json.loads(r.read().decode("utf-8"))["prompt_id"]

    if out_dir is None or temp_dir is None:
        import folder_paths  # type: ignore

        out_dir = Path(folder_paths.get_output_directory())
        temp_dir = Path(folder_paths.get_temp_directory())

    thumb_px = int(settings.get("thumb_size") or 320)
    webp_q = int(settings.get("webp_quality") or 82)
    keep_raw = bool(settings.get("keep_raw_png", False))

    for _ in range(360):
        if THUMB_GEN_STATE["stop_requested"]:
            raise InterruptedError("Stopped by user")
        with urllib.request.urlopen(f"{base_url}/history/{pid}", timeout=15) as r:
            h = json.loads(r.read().decode("utf-8"))
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI execution error: {st.get('messages')}")
            if st.get("completed"):
                it = _extract_first_image_meta(h[pid])
                if not it:
                    raise RuntimeError("No output image returned by workflow")
                root = temp_dir if it.get("type") == "temp" else out_dir
                sub = it.get("subfolder", "")
                src = (root / sub / it["filename"]) if sub else (root / it["filename"])
                if not src.is_file():
                    raise FileNotFoundError(f"Rendered image not found: {src}")

                dst = thumbs_dir / f"{tid}.webp"
                with Image.open(src) as im:
                    im = im.convert("RGB")
                    w, h_img = im.size
                    if w != h_img:
                        side = min(w, h_img)
                        left = (w - side) // 2
                        top = (h_img - side) // 2
                        im = im.crop((left, top, left + side, top + side))
                    im = im.resize((thumb_px, thumb_px), Image.Resampling.LANCZOS)
                    im.save(dst, "WEBP", quality=webp_q, method=4)

                if not keep_raw and (it.get("type") == "temp" or "_wardrobe_studio_thumbs" in str(src)):
                    try:
                        src.unlink(missing_ok=True)
                    except Exception:
                        pass
                return dst
        time.sleep(0.5)
    raise TimeoutError(f"Timed out waiting for ComfyUI prompt {pid}")


async def _run_batch(
    base_url: str,
    tasks_list: List[Tuple[str, str, str, str, str]],
    settings: Dict[str, Any],
    seed_offset: int = 0,
) -> None:
    THUMB_GEN_STATE.update(
        {
            "running": True,
            "stop_requested": False,
            "done": 0,
            "total": len(tasks_list),
            "current_label": "",
            "last_error": "",
            "errors": 0,
        }
    )
    try:
        for grp, tid, label, en_val, gender in tasks_list:
            if THUMB_GEN_STATE["stop_requested"]:
                break
            THUMB_GEN_STATE["current_label"] = label
            try:
                await asyncio.to_thread(render_one_thumb_sync, base_url, grp, en_val, tid, settings, seed_offset, None, None, gender)
                THUMB_GEN_STATE["last_generated_id"] = tid
                THUMB_GEN_STATE["seq"] = int(THUMB_GEN_STATE.get("seq", 0)) + 1
            except InterruptedError:
                break
            except Exception as exc:
                logging.warning("[ComfyUI-Wardrobe-Studio] Preview generation failed for %s: %s", label, exc)
                THUMB_GEN_STATE["errors"] += 1
                THUMB_GEN_STATE["last_error"] = str(exc)
            THUMB_GEN_STATE["done"] += 1
    finally:
        THUMB_GEN_STATE["running"] = False
        THUMB_GEN_STATE["current_label"] = ""


def start_batch_async(
    base_url: str,
    tasks_list: List[Tuple[str, str, str, str, str]],
    settings: Dict[str, Any],
    seed_offset: int = 0,
) -> None:
    global _THUMB_GEN_TASK
    _THUMB_GEN_TASK = asyncio.create_task(_run_batch(base_url, tasks_list, settings, seed_offset=seed_offset))
