"""
ComfyUI nodes provided by ComfyUI-Wardrobe-Studio (100% SFW, English UI).

Nodes:
  - WardrobeStudio       : Interactive visual wardrobe builder mini-app (cards, materials, colors, auto-previews)
  - WardrobeRandomOutfit : TXT-driven random outfit & mix-and-match generator
  - WardrobeModeSwitch   : Clean selector between Random Outfit and Wardrobe Studio App
  - CharacterSheetPrompt : Turnaround character reference sheet prompt builder with makeup/hair/expression presets
"""

from __future__ import annotations

import random
from typing import Dict, List, Tuple

from .catalog import _collect_txt_filenames, classify_txt_file, read_prompt_values

# =============================================================================
# SFW PRESETS FOR CharacterSheetPrompt
# =============================================================================
MAKEUP_PRESETS: Dict[str, str] = {
    "Natural / No Makeup": "no makeup, fresh natural bare skin",
    "Clean Girl Glow": "clean girl natural makeup, light dewy skin glow, soft rosy blush, groomed natural brows, clear glossy lip balm",
    "Soft Glam": "soft glam makeup, warm neutral eyeshadow, thin crisp eyeliner, lengthened lashes, gentle cheek highlight, satin nude-pink lips",
    "Classic Winged Liner": "crisp minimalist black winged eyeliner, clean glowing complexion, soft matte rose-nude lips",
    "Evening Glam": "glamorous evening makeup, defined winged eyeliner, full lashes, sculpted cheekbones, warm bronzer, glossy berry-mauve lips",
    "Smokey Eye": "classic dark smokey eye makeup, blended charcoal eyeshadow, defined lashes, satin nude lips",
    "Classic Red Lip": "classic editorial makeup, crisp black winged eyeliner, radiant complexion, bold velvet crimson-red lips",
    "Sun-Kissed Summer": "sun-kissed summer glow makeup, warm bronzed cheeks, soft peachy blush across nose bridge, sheer hydrating lip gloss",
    "Editorial Wet Glow": "high-fashion editorial glass-skin makeup, luminous highlight, glossy lids, sheer clear lip gloss",
    "Rosy Cold-Girl": "soft cold-girl makeup, rosy pink blush across cheeks and nose tip, glowing skin, sheer tinted berry lips",
    "Glitter Party": "festive party makeup, subtle shimmering metallic eyeshadow, winged liner, glowing cheekbones, satin lip gloss",
    "Editorial Goth": "bold gothic editorial makeup, graphic black eyeliner, matte porcelain complexion, deep satin plum lips",
    "Custom (none added)": "",
}

HAIR_PRESETS: Dict[str, str] = {
    "Default (Character Hair)": "",
    "Sleek Straight": "hair styled loose, sleek, silky, and straight",
    "Soft Natural Waves": "hair styled in soft loose natural waves falling over the shoulders",
    "Voluminous Beach Waves": "voluminous tousled beachy waves with airy natural movement",
    "Sleek High Ponytail": "hair tied up in a sleek high ponytail with soft face-framing strands",
    "Clean Low Ponytail": "hair gathered into a clean center-parted low ponytail",
    "Casual Messy Bun": "hair gathered in a casual messy high bun with loose front strands framing the face",
    "Sculpted High Updo": "neat sculpted high updo bun exposing the neck and collarbones",
    "Double Space Buns": "playful double high space buns with wispy face-framing strands",
    "Half-Up Half-Down": "hair styled half-up half-down with flowing lengths over the shoulders",
    "Twin Braids": "hair braided into two neat twin braids resting over the front shoulders",
    "Side Braid": "hair woven into a single loose side braid draped over one shoulder",
    "Chin-Length Bob": "chic chin-length short bob haircut framing the jawline",
    "Shoulder-Length Lob": "sleek shoulder-length lob haircut with clean ends",
    "Layered Wolf Cut": "layered shaggy wolf-cut hairstyle with textured volume and wispy bangs",
    "Curtain Bangs": "long layered hair with soft parted curtain bangs framing the cheekbones",
    "Straight Blunt Bangs": "sleek hair with full straight blunt bangs right above the eyebrows",
    "Minimalist Headband": "loose flowing hair styled neatly with a slim minimalist headband",
    "Short Textured Crop": "clean modern short textured crop haircut with tapered sides",
    "Slicked-Back Undercut": "neat slicked-back hair with clean tapered sides",
    "Messy Medium Waves": "relaxed medium-length tousled wavy hair naturally parted",
    "Classic Side Part": "refined classic side-parted short haircut",
    "Clean Buzz Cut": "crisp minimalist short buzz cut",
}

EXPRESSION_PRESETS: Dict[str, str] = {
    "Calm Neutral": "calm neutral expression",
    "Soft Warm Smile": "soft subtle warm smile",
    "Bright Genuine Smile": "bright warm genuine open smile with sparkling eyes",
    "Confident Half-Smirk": "confident subtle knowing half-smirk",
    "Poised Editorial Gaze": "poised confident high-fashion editorial gaze with slightly lifted chin",
    "Playful Wink": "cheeky playful wink with a light smile",
    "Shy Soft Blush": "shy gentle expression with a soft natural blush across the cheeks",
    "Curious & Bright": "bright curious expression with softly lifted brows",
    "Serious Focused": "focused serious expression with steady calm gaze",
    "Relaxed Serene": "relaxed serene expression with soft calm eyes",
}

OUTPUT_LAYOUT_PRESETS: Dict[str, str] = {
    "Character Sheet (16:9 Turnaround)": (
        "Layout:\n"
        "- Left panel: close-up bust portrait from the chest up, front-facing, {expression}, looking directly at the camera.\n"
        "- Right panel: full-body character turnaround of the exact same character in the exact same outfit, front view and back view standing side-by-side in a natural relaxed A-pose with arms slightly away from the body, head-to-toe fully visible.\n"
        "Identical face, hair, body proportions, and outfit across all three views.\n\n"
        "Clean seamless pure white studio background, soft even studio lighting with zero harsh shadows, true-to-life natural skin tones, balanced contrast, sharp focus, 85mm professional studio photography. No text, no watermarks."
    ),
    "Single Full-Body Photo (White Background)": (
        "Single full-body studio fashion photograph of the character standing naturally head-to-toe, front-facing with relaxed editorial poise, {expression}, looking directly at the camera.\n\n"
        "Clean seamless pure white studio background, soft even studio lighting with subtle natural shadow, true-to-life skin tones, sharp garment and fabric texture, 85mm professional studio photography. Single continuous frame, no split panels, no collage, no text, no watermarks."
    ),
    "Single Portrait Photo (White Background)": (
        "Single waist-up editorial studio portrait photograph of the character, front-facing with natural poise, {expression}, looking directly at the camera.\n\n"
        "Clean seamless pure white studio background, soft flattering studio key light, true-to-life skin tones, crisp clothing texture, 85mm professional studio portrait photography. Single continuous frame, no split panels, no collage, no text, no watermarks."
    ),
    "Virtual Try-On (Keep Pose & Background)": (
        "Virtual try-on edit of the person in <image1>. Replace only their outfit so they are naturally wearing the described clothing with realistic fabric drape, shadows, and lighting matching their body.\n\n"
        "Preserve the exact face, hair, skin tone, body pose, hands, camera angle, lighting, and original background from <image1> unchanged. {expression}. Seamless photorealistic clothing swap, single continuous frame, no split panels, no text, no watermarks."
    ),
    "Raw Prompt Only (No Layout / Background)": "",
}


class CharacterSheetPrompt:
    """Builds a structured character prompt with selectable output layout (turnaround sheet, single white-bg photo, or raw), wearing, makeup, hair, and expression presets."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "wearing": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "placeholder": "Outfit description (or connect Wardrobe Studio / Random Outfit)...",
                    },
                ),
                "output_layout": (
                    list(OUTPUT_LAYOUT_PRESETS.keys()),
                    {"default": "Character Sheet (16:9 Turnaround)"},
                ),
                "makeup": (list(MAKEUP_PRESETS.keys()), {"default": "Clean Girl Glow"}),
                "hair_style": (list(HAIR_PRESETS.keys()), {"default": "Default (Character Hair)"}),
                "expression": (list(EXPRESSION_PRESETS.keys()), {"default": "Calm Neutral"}),
                "character_base": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "Young woman, natural proportions, clear skin.",
                    },
                ),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "build"
    CATEGORY = "Wardrobe Studio"

    def build(
        self,
        wearing: str,
        output_layout: str,
        makeup: str,
        hair_style: str,
        expression: str,
        character_base: str,
    ) -> Tuple[str]:
        parts: List[str] = []
        base = (character_base or "").strip()
        is_sheet = output_layout == "Character Sheet (16:9 Turnaround)"
        if base:
            if is_sheet and "sheet" not in base.lower() and "turnaround" not in base.lower():
                parts.append(f"Photorealistic 16:9 character reference sheet of {base}")
            else:
                parts.append(base)

        details: List[str] = []
        w = (wearing or "").strip()
        if w:
            details.append(w if w.lower().startswith("wearing ") else f"wearing {w}")

        mk = MAKEUP_PRESETS.get(makeup, "").strip()
        if mk:
            details.append(f"Makeup: {mk}.")

        hr = HAIR_PRESETS.get(hair_style, "").strip()
        if hr:
            details.append(f"Hair styling: {hr}.")

        expr = EXPRESSION_PRESETS.get(expression, "calm neutral expression")
        layout_tpl = OUTPUT_LAYOUT_PRESETS.get(output_layout, "")
        if not layout_tpl and expr:
            details.append(f"Expression: {expr}.")

        if details:
            parts.append("\n".join(details))

        if layout_tpl:
            parts.append(layout_tpl.format(expression=expr))
        return ("\n\n".join(parts),)


# =============================================================================
# RANDOM OUTFIT NODE (TXT-DRIVEN)
# =============================================================================
def _get_dynamic_outfit_categories(gender_filter: str = "Any") -> Dict[str, List[str]]:
    """Dynamically discovers all outfits_*.txt / men_outfits_*.txt files across built-in and wardrobe_custom/ directories."""
    g_target = gender_filter.lower()
    outfit_files = []
    for fn in _collect_txt_filenames():
        grp, _lbl, g = classify_txt_file(fn)
        if grp != "outfit":
            continue
        if g_target in ("women", "men") and g != g_target:
            continue
        outfit_files.append(fn)
    cats: Dict[str, List[str]] = {"Any (All Styles)": outfit_files}
    for fn in outfit_files:
        _, label, g = classify_txt_file(fn)
        key = f"{label} ({g.title()})" if g_target == "any" and any(classify_txt_file(x)[1] == label and x != fn for x in outfit_files) else label
        cats.setdefault(key, []).append(fn)
    return cats


COLOR_ACCENTS: Dict[str, str] = {
    "Default (Outfit Colors)": "",
    "Random Color Palette": "__RANDOM__",
    "Black & Monochrome": "in a sleek black monochrome color palette",
    "White & Ivory": "in a crisp white and ivory color palette",
    "Beige & Earth Tones": "in warm beige, camel, and earth tones",
    "Deep Burgundy & Wine": "with deep burgundy and wine accents",
    "Emerald & Forest Green": "with rich emerald-green tones",
    "Midnight Navy & Cobalt": "in midnight navy and cobalt-blue tones",
    "Pastel Pink & Lavender": "in soft pastel blush-pink and lavender tones",
    "Metallic Gold & Silver": "with shimmering metallic gold and silver accents",
}


def _read_pool(filenames: List[str]) -> List[str]:
    pool: List[str] = []
    for fn in filenames:
        pool.extend(read_prompt_values(fn))
    return pool


class WardrobeRandomOutfit:
    """Randomly selects and combines outfits or separates from editable .txt files."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "gender": (["Women", "Men", "Any"], {"default": "Women"}),
                "mode": (
                    [
                        "Full Outfit (by Category)",
                        "Mix & Match (Top + Bottom)",
                        "Mix & Match (+ Outerwear)",
                        "Random (Full or Mix)",
                    ],
                    {"default": "Full Outfit (by Category)"},
                ),
                "category": (list(_get_dynamic_outfit_categories("Any").keys()), {"default": "Any (All Styles)"}),
                "color_accent": (list(COLOR_ACCENTS.keys()), {"default": "Default (Outfit Colors)"}),
                "hosiery": (["None", "Random (50%)", "Always Include"], {"default": "Random (50%)"}),
                "footwear": (["None", "Random (70%)", "Always Include"], {"default": "Always Include"}),
                "accessories": (["None", "Random (1 item)", "Random (2 items)"], {"default": "Random (1 item)"}),
                "extra_details": (
                    "STRING",
                    {"multiline": False, "default": "", "placeholder": "Optional extra details..."},
                ),
                "seed": ("INT", {"default": 42, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("wearing",)
    FUNCTION = "generate"
    CATEGORY = "Wardrobe Studio"

    def generate(
        self,
        gender: str,
        mode: str,
        category: str,
        color_accent: str,
        hosiery: str,
        footwear: str,
        accessories: str,
        extra_details: str,
        seed: int,
    ) -> Tuple[str]:
        rng = random.Random(seed)
        pieces: List[str] = []
        eff_gender = gender if gender in ("Women", "Men") else rng.choice(["Women", "Men"])
        is_men = eff_gender == "Men"

        eff_mode = mode
        if eff_mode == "Random (Full or Mix)":
            eff_mode = rng.choice(["Full Outfit (by Category)", "Mix & Match (Top + Bottom)"])

        if eff_mode == "Full Outfit (by Category)":
            dyn_cats = _get_dynamic_outfit_categories(eff_gender)
            clean_cat = category.replace(" (Women)", "").replace(" (Men)", "")
            pool = _read_pool(dyn_cats.get(category) or dyn_cats.get(clean_cat) or dyn_cats["Any (All Styles)"])
            if pool:
                pieces.append(rng.choice(pool))
        else:
            tops = read_prompt_values("men_parts_tops.txt" if is_men else "parts_tops.txt")
            bottoms = read_prompt_values("men_parts_bottoms.txt" if is_men else "parts_bottoms.txt")
            outer = read_prompt_values("men_parts_outerwear.txt" if is_men else "parts_outerwear.txt") if eff_mode == "Mix & Match (+ Outerwear)" else []
            if tops:
                pieces.append(rng.choice(tops))
            if outer:
                pieces.append(f"layered with {rng.choice(outer)}")
            if bottoms:
                pieces.append(rng.choice(bottoms))

        # Hosiery (womenswear only)
        if not is_men and (hosiery == "Always Include" or (hosiery == "Random (50%)" and rng.random() < 0.5)):
            pool = read_prompt_values("parts_hosiery.txt")
            if pool:
                pieces.append(rng.choice(pool))

        # Footwear
        if footwear == "Always Include" or (footwear == "Random (70%)" and rng.random() < 0.7):
            pool = read_prompt_values("men_parts_footwear.txt" if is_men else "parts_footwear.txt")
            if pool:
                pieces.append(rng.choice(pool))

        # Accessories
        acc_count = 1 if accessories == "Random (1 item)" else (2 if accessories == "Random (2 items)" else 0)
        if acc_count > 0:
            pool = read_prompt_values("men_parts_accessories.txt" if is_men else "parts_accessories.txt")
            if pool:
                k = min(acc_count, len(pool))
                pieces.extend(rng.sample(pool, k))

        # Color accent
        acc_val = COLOR_ACCENTS.get(color_accent, "")
        if acc_val == "__RANDOM__":
            opts = [v for v in COLOR_ACCENTS.values() if v and v != "__RANDOM__"]
            if opts:
                pieces.append(rng.choice(opts))
        elif acc_val:
            pieces.append(acc_val)

        if extra_details and extra_details.strip():
            pieces.append(extra_details.strip())

        return (", ".join(p.strip(" ,.") for p in pieces if p.strip()),)


class WardrobeModeSwitch:
    """Cleanly switches between Random Outfit and Wardrobe Studio App (or any two wearing strings)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "source": (
                    ["Random Outfit", "Wardrobe Studio (App)"],
                    {"default": "Wardrobe Studio (App)"},
                ),
            },
            "optional": {
                "random_wearing": ("STRING", {"forceInput": True}),
                "studio_wearing": ("STRING", {"forceInput": True}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("wearing",)
    FUNCTION = "select"
    CATEGORY = "Wardrobe Studio"

    def select(
        self,
        source: str,
        random_wearing: str = "",
        studio_wearing: str = "",
    ) -> Tuple[str]:
        if source == "Random Outfit":
            return (random_wearing or "",)
        return (studio_wearing or "",)


class WardrobeStudio:
    """
    Interactive mini-app node inside ComfyUI for picking outfits/separates, per-slot
    materials & colors, and generating WebP card previews using any installed model preset.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "wearing_text": ("STRING", {"multiline": True, "default": ""}),
            },
            "hidden": {
                "unique_id": "UNIQUE_ID",
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("wearing",)
    FUNCTION = "emit"
    CATEGORY = "Wardrobe Studio"

    def emit(self, wearing_text: str, unique_id=None) -> Tuple[str]:
        return ((wearing_text or "").strip(),)


NODE_CLASS_MAPPINGS = {
    "WardrobeStudio": WardrobeStudio,
    "WardrobeRandomOutfit": WardrobeRandomOutfit,
    "WardrobeModeSwitch": WardrobeModeSwitch,
    "CharacterSheetPrompt": CharacterSheetPrompt,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "WardrobeStudio": "Wardrobe Studio (Interactive App)",
    "WardrobeRandomOutfit": "Wardrobe Random Outfit",
    "WardrobeModeSwitch": "Wardrobe Mode Switch",
    "CharacterSheetPrompt": "Character Prompt & Layout Builder",
}
