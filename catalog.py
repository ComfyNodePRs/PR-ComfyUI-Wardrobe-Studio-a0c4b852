"""
Wardrobe catalog loader for ComfyUI-Wardrobe-Studio.

Supports:
  - Built-in SFW wardrobe/*.txt files
  - User custom overrides/additions in wardrobe_custom/*.txt (preserved across git pull)
  - Optional external directory via WARDROBE_STUDIO_DIR environment variable
  - Line formats:
      * "Short Label | full prompt description"
      * "full prompt description" (auto-titled)
  - Deterministic SHA-1 thumbnail filenames in thumbs/<id>.webp
"""

from __future__ import annotations

import hashlib
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

PACKAGE_ROOT = Path(__file__).resolve().parent
BUILTIN_WARDROBE_DIR = PACKAGE_ROOT / "wardrobe"
CUSTOM_WARDROBE_DIR = PACKAGE_ROOT / "wardrobe_custom"


def get_wardrobe_dirs() -> List[Path]:
    """Returns ordered wardrobe directories (built-in first, then user custom / env override)."""
    dirs: List[Path] = []
    if BUILTIN_WARDROBE_DIR.is_dir():
        dirs.append(BUILTIN_WARDROBE_DIR)
    if CUSTOM_WARDROBE_DIR.is_dir():
        dirs.append(CUSTOM_WARDROBE_DIR)
    env_dir = os.environ.get("WARDROBE_STUDIO_DIR", "").strip()
    if env_dir:
        p = Path(env_dir)
        if p.is_dir() and p not in dirs:
            dirs.append(p)
    return dirs


def get_thumbs_dir() -> Path:
    env_dir = os.environ.get("WARDROBE_STUDIO_DIR", "").strip()
    if env_dir and Path(env_dir).is_dir():
        d = Path(env_dir) / "thumbs"
    else:
        d = BUILTIN_WARDROBE_DIR / "thumbs"
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_settings_path() -> Path:
    CUSTOM_WARDROBE_DIR.mkdir(parents=True, exist_ok=True)
    return CUSTOM_WARDROBE_DIR / "generator_settings.json"


# Display metadata: filename -> (group_id, human_label, gender)
FILE_META: Dict[str, Tuple[str, str, str]] = {
    # Womenswear
    "outfits_casual_street.txt": ("outfit", "Casual & Street", "women"),
    "outfits_party_evening.txt": ("outfit", "Evening & Party", "women"),
    "outfits_beach_resort.txt": ("outfit", "Beach & Resort", "women"),
    "outfits_home_cozy.txt": ("outfit", "Cozy Loungewear", "women"),
    "outfits_sport_active.txt": ("outfit", "Sport & Active", "women"),
    "outfits_work_formal.txt": ("outfit", "Work & Formal", "women"),
    "outfits_fantasy_scifi.txt": ("outfit", "Fantasy & Sci-Fi", "women"),
    "parts_tops.txt": ("top", "Tops", "women"),
    "parts_outerwear.txt": ("outerwear", "Outerwear", "women"),
    "parts_bottoms.txt": ("bottom", "Bottoms", "women"),
    "parts_hosiery.txt": ("hosiery", "Hosiery & Socks", "women"),
    "parts_footwear.txt": ("footwear", "Footwear", "women"),
    "parts_accessories.txt": ("accessories", "Accessories", "women"),
    # Menswear
    "men_outfits_casual_street.txt": ("outfit", "Casual & Street", "men"),
    "men_outfits_formal_evening.txt": ("outfit", "Formal & Evening", "men"),
    "men_outfits_sport_beach.txt": ("outfit", "Sport & Beach", "men"),
    "men_outfits_work_scifi.txt": ("outfit", "Work & Sci-Fi", "men"),
    "men_parts_tops.txt": ("top", "Tops", "men"),
    "men_parts_outerwear.txt": ("outerwear", "Outerwear", "men"),
    "men_parts_bottoms.txt": ("bottom", "Bottoms", "men"),
    "men_parts_footwear.txt": ("footwear", "Footwear", "men"),
    "men_parts_accessories.txt": ("accessories", "Accessories", "men"),
    # Shared unisex
    "parts_materials.txt": ("material", "Materials", "unisex"),
    "parts_colors.txt": ("color", "Colors", "unisex"),
}


def classify_txt_file(filename: str) -> Tuple[str, str, str]:
    if filename in FILE_META:
        return FILE_META[filename]
    low = filename.lower()
    gender = "men" if low.startswith("men_") else "women"
    clean_low = low[4:] if low.startswith("men_") else low
    stem = Path(filename).stem
    if stem.lower().startswith("men_"):
        stem = stem[4:]
    for prefix in ("outfits_", "parts_tops_", "parts_bottoms_", "parts_"):
        if stem.lower().startswith(prefix):
            stem = stem[len(prefix):]
            break
    label = stem.replace("_", " ").replace("-", " ").strip().title() or filename
    if clean_low.startswith("parts_tops"):
        return ("top", label, gender)
    if clean_low.startswith("parts_outerwear") or clean_low.startswith("parts_jackets"):
        return ("outerwear", label, gender)
    if clean_low.startswith("parts_bottoms"):
        return ("bottom", label, gender)
    if clean_low.startswith("parts_hosiery") or clean_low.startswith("parts_stockings"):
        return ("hosiery", label, gender)
    if clean_low.startswith("parts_footwear") or clean_low.startswith("parts_shoes"):
        return ("footwear", label, gender)
    if clean_low.startswith("parts_accessories"):
        return ("accessories", label, gender)
    if clean_low.startswith("parts_materials"):
        return ("material", label, "unisex")
    if clean_low.startswith("parts_colors"):
        return ("color", label, "unisex")
    return ("outfit", label, gender)


def item_thumb_id(en_prompt: str) -> str:
    return hashlib.sha1(en_prompt.strip().lower().encode("utf-8")).hexdigest()[:12]


def thumb_path_for(en_prompt: str) -> Path:
    return get_thumbs_dir() / f"{item_thumb_id(en_prompt)}.webp"


def _collect_txt_filenames() -> List[str]:
    found: Dict[str, Path] = {}
    for d in get_wardrobe_dirs():
        for p in sorted(d.glob("*.txt")):
            found[p.name] = p
    ordered = [fn for fn in FILE_META.keys() if fn in found]
    extras = sorted(fn for fn in found.keys() if fn not in FILE_META)
    return ordered + extras


def read_raw_lines(filename: str) -> List[str]:
    """Merges lines for `filename` across built-in and custom wardrobe directories (deduplicated)."""
    lines: List[str] = []
    seen = set()
    for d in get_wardrobe_dirs():
        p = d / filename
        if not p.is_file():
            continue
        for raw in p.read_text(encoding="utf-8").splitlines():
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            key = s.lower()
            if key not in seen:
                seen.add(key)
                lines.append(s)
    return lines


def read_prompt_values(filename: str) -> List[str]:
    """Returns pure prompt strings (strips optional 'Label | ' prefix)."""
    vals: List[str] = []
    for line in read_raw_lines(filename):
        if "|" in line:
            _, val = line.split("|", 1)
            val = val.strip()
            if val:
                vals.append(val)
        else:
            vals.append(line)
    return vals


def parse_labeled_items(filename: str, with_thumbs: bool = False) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    seen_ids = set()
    thumbs_dir = get_thumbs_dir() if with_thumbs else None

    for line in read_raw_lines(filename):
        if "|" in line:
            lbl, val = [x.strip() for x in line.split("|", 1)]
        else:
            val = line
            lbl = (val[:44] + "...") if len(val) > 46 else val
        if not val:
            continue
        tid = item_thumb_id(val)
        if tid in seen_ids:
            continue
        seen_ids.add(tid)

        words = [w.strip(".,;:()[]{}") for w in val.lower().replace("-", " ").split()]
        entry: Dict[str, Any] = {
            "id": tid,
            "label": lbl,
            "value": val,
            "tags": sorted({w for w in words if len(w) > 2}),
        }
        if with_thumbs and thumbs_dir is not None:
            tp = thumbs_dir / f"{tid}.webp"
            if tp.is_file():
                st = tp.stat()
                entry["hasThumb"] = True
                entry["thumbUrl"] = f"/wardrobe_studio/thumb/{tid}.webp?v={st.st_mtime_ns}_{st.st_size}"
            else:
                entry["hasThumb"] = False
                entry["thumbUrl"] = ""
        items.append(entry)
    return items


def build_catalog_payload() -> Dict[str, Any]:
    groups: Dict[str, List[Dict[str, Any]]] = {
        "outfit": [],
        "top": [],
        "outerwear": [],
        "bottom": [],
        "hosiery": [],
        "footwear": [],
        "accessories": [],
        "material": [],
        "color": [],
    }
    missing_total = 0
    total_visual = 0

    for fname in _collect_txt_filenames():
        grp, label, gender = classify_txt_file(fname)
        is_visual = grp != "color"
        parsed = parse_labeled_items(fname, with_thumbs=is_visual)
        if not parsed:
            continue
        miss = sum(1 for it in parsed if not it.get("hasThumb")) if is_visual else 0
        if is_visual:
            missing_total += miss
            total_visual += len(parsed)
        groups.setdefault(grp, []).append(
            {
                "file": fname,
                "label": label,
                "group": grp,
                "gender": gender,
                "missing": miss,
                "items": parsed,
            }
        )

    return {
        "schema_version": 2,
        "generated_at": int(time.time()),
        "wardrobe_dir": str(BUILTIN_WARDROBE_DIR),
        "custom_dir": str(CUSTOM_WARDROBE_DIR),
        "total_items": total_visual,
        "missing_total": missing_total,
        "groups": groups,
    }
