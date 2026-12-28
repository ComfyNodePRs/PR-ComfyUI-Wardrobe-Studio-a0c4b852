"""Persistent studio state and deterministic outfit cohesion analyzer.

This module has no ComfyUI dependency so it can be unit-tested and reused
by the HTTP API, standalone tools, and frontend widgets.
"""

from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List

try:
    from .catalog import CUSTOM_WARDROBE_DIR
except ImportError:  # pragma: no cover - convenient standalone usage
    from catalog import CUSTOM_WARDROBE_DIR

STATE_PATH = CUSTOM_WARDROBE_DIR / "studio_state.json"
MAX_HISTORY = 30


def _read_state() -> Dict[str, Any]:
    try:
        value = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _write_state(state: Dict[str, Any]) -> None:
    CUSTOM_WARDROBE_DIR.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix="studio_state_", suffix=".json", dir=CUSTOM_WARDROBE_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(state, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(name, STATE_PATH)
    finally:
        try:
            os.unlink(name)
        except FileNotFoundError:
            pass


def _has_any_selection(studio_state: Dict[str, Any]) -> bool:
    sel = studio_state.get("selected") if isinstance(studio_state.get("selected"), dict) else {}
    for k in ("outfit", "top", "outerwear", "bottom", "hosiery", "footwear"):
        if str(sel.get(k) or "").strip():
            return True
    accs = sel.get("accessories")
    if isinstance(accs, list) and any(str(a or "").strip() for a in accs):
        return True
    return bool(str(studio_state.get("customExtra") or "").strip())


def _canonical_fingerprint(studio_state: Dict[str, Any]) -> str:
    relevant = {
        "gender": studio_state.get("gender", "women"),
        "mode": studio_state.get("mode", "full"),
        "selected": studio_state.get("selected", {}),
        "slotStyle": studio_state.get("slotStyle", {}),
        "condition": studio_state.get("condition", ""),
        "customExtra": studio_state.get("customExtra", ""),
    }
    return json.dumps(relevant, sort_keys=True, ensure_ascii=False)


def list_presets() -> List[Dict[str, Any]]:
    presets = list(_read_state().get("presets", {}).values())
    presets.sort(key=lambda p: int(p.get("updatedAt") or 0), reverse=True)
    return presets


def save_preset(preset: Dict[str, Any]) -> Dict[str, Any]:
    name = str(preset.get("name", "")).strip()[:80]
    if not name:
        raise ValueError("Preset name is required")
    state = _read_state()
    now = int(time.time())
    old = state.setdefault("presets", {}).get(name, {})
    saved = {
        "name": name,
        "state": preset.get("state", {}),
        "summary": str(preset.get("summary", "")).strip()[:180],
        "updatedAt": now,
        "createdAt": old.get("createdAt", now),
    }
    state["presets"][name] = saved
    _write_state(state)
    return saved


def delete_preset(name: str) -> bool:
    state = _read_state()
    presets = state.setdefault("presets", {})
    existed = name in presets
    presets.pop(name, None)
    if existed:
        _write_state(state)
    return existed


def append_history(studio_state: Dict[str, Any], summary: str = "") -> bool:
    if not _has_any_selection(studio_state):
        return False
    state = _read_state()
    history = state.setdefault("history", [])
    fp = _canonical_fingerprint(studio_state)
    if history and _canonical_fingerprint(history[0].get("state", {})) == fp:
        return False
    history.insert(
        0,
        {
            "timestamp": int(time.time()),
            "summary": str(summary or "").strip()[:180],
            "state": studio_state,
        },
    )
    state["history"] = history[:MAX_HISTORY]
    _write_state(state)
    return True


def get_history() -> List[Dict[str, Any]]:
    return _read_state().get("history", [])[:MAX_HISTORY]


def clear_history() -> None:
    state = _read_state()
    if state.get("history"):
        state["history"] = []
        _write_state(state)


def _words(value: Any) -> set[str]:
    return {w.strip(".,;:()[]{}") for w in str(value or "").lower().replace("-", " ").split() if len(w) > 2}


def analyze_selection(selection: Dict[str, Any]) -> Dict[str, Any]:
    """Return explainable warnings, tips, and a deterministic 0..100 cohesion score."""
    gender = str(selection.get("gender") or "women").lower()
    mode = str(selection.get("mode") or "full").lower()
    chosen = selection.get("selected", {}) if isinstance(selection.get("selected", {}), dict) else {}
    styles = selection.get("slotStyle", {}) if isinstance(selection.get("slotStyle", {}), dict) else {}

    warnings: List[Dict[str, str]] = []
    suggestions: List[str] = []
    score = 100

    # Determine which slots are actually emitted by buildWearingString()
    primary_slots = ("outfit",) if mode == "full" else ("top", "outerwear", "bottom")
    shared_slots = ("footwear",) if gender == "men" else ("hosiery", "footwear")
    active_slots = primary_slots + shared_slots

    active_values: List[str] = [str(chosen.get(k) or "").strip() for k in active_slots]
    accessories = chosen.get("accessories", []) if isinstance(chosen.get("accessories", []), list) else []
    active_accs = [str(a or "").strip() for a in accessories if str(a or "").strip()]
    active_non_empty = [v for v in active_values if v] + active_accs

    if not active_non_empty:
        return {
            "score": 0,
            "warnings": [],
            "suggestions": ["Pick a Full Outfit or combine Top + Bottom in Mix & Match to start building a look."],
        }

    # Check mode completeness & hidden inactive pieces
    if mode == "full":
        if not str(chosen.get("outfit") or "").strip():
            warnings.append({
                "level": "warning",
                "code": "missing_outfit",
                "message": "No Full Outfit selected yet (only footwear or accessories are active).",
            })
            score -= 22
        if any(str(chosen.get(k) or "").strip() for k in ("top", "outerwear", "bottom")):
            warnings.append({
                "level": "info",
                "code": "hidden_split",
                "message": "Saved Mix & Match top/outerwear/bottom pieces are paused while Full Outfit mode is active.",
            })
            score -= 4
    else:
        has_top = bool(str(chosen.get("top") or "").strip())
        has_bottom = bool(str(chosen.get("bottom") or "").strip())
        if not has_top:
            warnings.append({
                "level": "warning",
                "code": "missing_top",
                "message": "Add a Top for a complete Mix & Match silhouette.",
            })
            score -= 20
        if not has_bottom:
            warnings.append({
                "level": "warning",
                "code": "missing_bottom",
                "message": "Add a Bottom for a complete Mix & Match silhouette.",
            })
            score -= 20
        if str(chosen.get("outfit") or "").strip():
            warnings.append({
                "level": "info",
                "code": "hidden_full",
                "message": "Saved Full Outfit is paused while Mix & Match mode is active.",
            })
            score -= 4

    if gender == "men" and str(chosen.get("hosiery") or "").strip():
        warnings.append({
            "level": "info",
            "code": "hidden_hosiery",
            "message": "Hosiery slot is hidden in Men mode; clear it if you do not want hosiery in the prompt.",
        })
        score -= 5

    # Formality / seasonal clash detection (ONLY across active slots)
    tokens = set().union(*(_words(x) for x in active_non_empty))
    formal_kw = {"tuxedo", "gown", "tailored", "blazer", "suit", "opera", "evening", "velvet", "silk"}
    sport_beach_kw = {"swimsuit", "bikini", "swimwear", "boardshorts", "flip", "tracksuit", "gym", "athletic", "leggings"}
    winter_kw = {"puffer", "parka", "overcoat", "trench", "shearling", "cable"}
    beach_kw = {"swimsuit", "bikini", "swimwear", "boardshorts", "sarong", "sandals"}

    if (tokens & formal_kw) and (tokens & sport_beach_kw):
        warnings.append({
            "level": "warning",
            "code": "style_conflict",
            "message": "Formal and athletic/beachwear cues are mixed — align footwear or outerwear for a cohesive dress code.",
        })
        score -= 14
    if (tokens & winter_kw) and (tokens & beach_kw):
        warnings.append({
            "level": "warning",
            "code": "season_conflict",
            "message": "Heavy cold-weather outerwear is paired with beach/resort pieces.",
        })
        score -= 12

    # Active color & material override analysis
    active_colors: List[str] = []
    active_mats: List[str] = []
    for slot in active_slots:
        if not str(chosen.get(slot) or "").strip():
            continue
        st = styles.get(slot) if isinstance(styles.get(slot), dict) else {}
        if str(st.get("color") or "").strip():
            active_colors.append(str(st["color"]))
        if str(st.get("material") or "").strip():
            active_mats.append(str(st["material"]))

    vivid_set = {"red", "crimson", "burgundy", "orange", "terracotta", "yellow", "mustard", "green", "emerald", "blue", "cobalt", "purple", "plum", "lavender", "pink"}
    vivid_hits = set().union(*(_words(c) for c in active_colors)) & vivid_set if active_colors else set()
    if len(vivid_hits) >= 3:
        warnings.append({
            "level": "info",
            "code": "palette_busy",
            "message": "Three or more strong color overrides are active — anchoring one slot in a neutral tone improves balance.",
        })
        score -= 8
        suggestions.append("Set outerwear or footwear to Matte Black, Ivory Cream, or Sand Beige as a neutral anchor.")

    if len(active_mats) >= 2 and len(set(active_mats)) >= 2:
        suggestions.append("Nice tactile contrast between different fabric overrides.")

    if len(active_accs) > 3:
        warnings.append({
            "level": "info",
            "code": "accessories_heavy",
            "message": f"{len(active_accs)} accessories selected — trimming to 1–3 keeps the character sheet silhouette crisp.",
        })
        score -= 6

    if not str(chosen.get("footwear") or "").strip() and mode == "split":
        suggestions.append("Optional: pick Footwear for full-body character turnarounds.")

    if not warnings and not suggestions:
        suggestions.append("Cohesive look with clean slot coverage — ready to generate.")

    return {
        "score": max(0, min(100, score)),
        "warnings": warnings,
        "suggestions": suggestions,
    }
