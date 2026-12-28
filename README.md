# ComfyUI Wardrobe Studio

[![ComfyUI](https://img.shields.io/badge/ComfyUI-Custom%20Nodes-ec4899?style=flat-square)](https://github.com/comfyanonymous/ComfyUI)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/Dependencies-Pillow%20Only-22c55e?style=flat-square)](requirements.txt)

<p align="center">
  <img src="assets/wardrobe_studio_demo.gif" alt="ComfyUI Wardrobe Studio Demo" width="100%" />
</p>

An **interactive visual wardrobe & outfit prompt builder** right inside **ComfyUI** — designed for character artists, concept designers, and production character-sheet pipelines.

> **Modular Studio Architecture:** `ComfyUI-Wardrobe-Studio` is **not** a black-box all-in-one wrapper with a hidden KSampler. It is a clean, modular wardrobe node that outputs pure `wearing` / `prompt` strings so you keep full node-graph control over your models, LoRAs, samplers, and pipelines.

Instead of digging through walls of raw prompt text, **Wardrobe Studio** gives you a searchable visual card grid with **344 pre-bundled WebP previews (218 Women + 104 Men + 22 Macro Fabric Swatches)**, a top-level **Women | Men** catalog switcher, floating **Visual Material & Color Popover Pickers**, **Saved Presets & Recent History**, a **TXT-driven Random Outfit** generator, a **Character Sheet / Single White-Background Photo** layout switcher, and a **built-in multi-model 1-click preview generator** that works with **Flux 3, Qwen-Image 2.1 (+ Turbo LoRA), MOSS-Image, Ideogram 4.6, Krea-2 Turbo, SDXL, SDXL Turbo/Lightning, Virtual Try-On (VTON), or any Custom ComfyUI API Workflow JSON**.

---

## ✨ Key Features

- **Visual Mini-App Inside ComfyUI (`WardrobeStudio`)**
  - Top-level **`Women | Men`** toggle strictly separating womenswear and menswear catalogs and previews.
  - Switch between **Full Outfit** mode and **Mix & Match** mode (**Top + Outerwear + Bottom + Hosiery + Footwear + Accessories**).
  - Toggle between **Card Grid (`⊞ Cards`)** with square WebP previews and **Compact List (`☰ List`)**.
  - Canvas-isolated smooth scrolling (mouse wheel scrolls cards and popovers cleanly without zooming the ComfyUI canvas).
  - Real-time search across labels, descriptions, and tags.
- **Visual Material Swatch & Color Popover Pickers (Smart Conflict Stripping)**
  - Click **Material** or **Color** to open a crisp floating popover picker inside the node — browse **22 photorealistic macro fabric swatch WebP previews** (cotton, linen, silk satin, velvet, denim, matte/patent leather, suede, corduroy, tweed, lace, sequined, metallic lame, etc.) and **24 accurate color tiles** per garment slot.
  - Automatically strips conflicting color/fabric adjectives from the base prompt before applying your override.
- **Studio Presets, Recent History, JSON Import/Export & Fit Check**
  - Click **`★ Presets`** to save, load, and delete named outfit presets (`wardrobe_custom/studio_state.json`), browse and restore recent unique outfit history, or export/import portable JSON outfit files.
  - Click **`✦ Fit`** for a deterministic 0–100 outfit cohesion check (incomplete Mix & Match slots, dress-code/seasonal clashes, palette balance, and accessory count).
- **Character Sheet, Single White-Background Photo, OR Virtual Try-On (`CharacterSheetPrompt`)**
  - Switch in 1 click between **`Character Sheet (16:9 Turnaround)`**, **`Single Full-Body Photo (White Background)`**, **`Single Portrait Photo (White Background)`**, **`Virtual Try-On (Keep Pose & Background)`**, or **`Raw Prompt Only`** — paired with curated Makeup, Hairstyle, and Expression presets.
- **Built-In Multi-Model 1-Click WebP Preview Generator**
  - Auto-discovers your installed **Checkpoints, UNETs, CLIPs, VAEs, and LoRAs** directly from ComfyUI.
  - **10 Built-In Presets** + **Sampler & Scheduler** selectors right inside the node's **`⚙ Thumbs`** drawer:
    1. **Flux 3 / Klein** (`UNETLoader` + `CLIPLoader(flux3)` + `EmptyFlux2LatentImage`)
    2. **Qwen-Image 2.1** (`UNETLoader` + `CLIPLoader(qwen_image)` + `VAELoader`)
    3. **Qwen-Image 2.1 Turbo / + Turbo LoRA** (fast 8-step turbo UNET or base + optional Turbo LoRA)
    4. **MOSS-Image** (`UNETLoader` + `CLIPLoader(moss_image)` + `EmptyFlux2LatentImage`)
    5. **Ideogram 4.6** (`UNETLoader` + `CLIPLoader(ideogram4)` + `Ideogram4Scheduler` + `SamplerCustomAdvanced`)
    6. **Krea-2 Turbo** (`UNETLoader` + `CLIPLoader(krea2)` + fast 6-step)
    7. **SDXL / Pony / Illustrious** (`CheckpointLoaderSimple`)
    8. **SDXL Turbo / Lightning / Hyper** (fast 6-step distilled checkpoints)
    9. **Custom API Workflow JSON** — drop in **any** ComfyUI API-format `.json` with `{{PROMPT}}` and `{{SEED}}` placeholders!
    10. **Virtual Try-On (VTON) / Custom Workflow** — accepts API workflow templates with `{{PERSON_IMAGE}}`, `{{GARMENT_IMAGE}}`, `{{MASK_IMAGE}}`, `{{PROMPT}}`, `{{SEED}}`, and `{{PREFIX}}`.
  - Converts each render to a lightweight `320×320` **WebP** (~6–15 KB per card) and cleans up temporary PNGs automatically.
  - Regenerate any single garment or material swatch card on hover (`↻`) or batch-generate missing previews for the current category or the entire catalog with live progress and safe Stop.
- **100% Plain-Text Extensible (`.txt`) + 344 Pre-Bundled WebP Previews**
  - Ships ready-to-use with **344 compressed `256×256` SFW WebP preview cards (218 Women + 104 Men + 22 Macro Fabric Swatches)** (~1.3 MB total) + 24 colors across 24 clean `.txt` files — works visually out of the box with zero setup!
  - Drop your own `.txt` files into `wardrobe_custom/` — they are loaded automatically and preserved across `git pull` / Manager updates.
- **Standalone Desktop GUI Utility (`tools/preview_generator_gui.py`)**
  - Optional dark-themed Tkinter app for batch-generating WebP thumbnails outside the browser with live preview, ETA, category checkboxes, and zero CLI flags.

---

## 🧩 Included Nodes

All nodes appear under the **`Wardrobe Studio`** category in ComfyUI:

| Node | Purpose |
| :--- | :--- |
| **Wardrobe Studio (Interactive App)** | Visual card-grid outfit builder with top-level **Women / Men** switch, floating **Material Swatch & Color Popovers**, **Presets & History**, **Fit Check**, search, and built-in multi-model preview generator. Outputs `wearing` (`STRING`). |
| **Wardrobe Random Outfit** | Seed-controlled randomizer reading directly from `.txt` files with a **Women / Men** `gender` selector. Supports *Full Outfit*, *Mix & Match (Top + Bottom)*, *Mix & Match (+ Outerwear)*, color palettes, hosiery, footwear, and accessories. |
| **Wardrobe Mode Switch** | Clean 1-click toggle between `Random Outfit` and `Wardrobe Studio (App)` so you can keep both wired into your workflow at once. |
| **Character Prompt & Layout Builder** | Combines your `character_base` + `wearing` with selectable **`output_layout`** (*Character Sheet 16:9 Turnaround*, *Single Full-Body Photo on White Background*, *Single Portrait Photo on White Background*, *Virtual Try-On Keep Pose & Background*, or *Raw Prompt Only*) plus curated **Makeup**, **Hairstyle**, and **Expression** presets. |

---

## 📦 Installation

### Option 1 — ComfyUI-Manager (Recommended)
1. Open **ComfyUI-Manager** → **Custom Nodes Manager**.
2. Search for **`ComfyUI Wardrobe Studio`**.
3. Click **Install** and restart ComfyUI.

### Option 2 — Comfy CLI
```bash
comfy node install comfyui-wardrobe-studio
```

### Option 3 — Manual (`git clone`)
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/FencerNodes/ComfyUI-Wardrobe-Studio.git
cd ComfyUI-Wardrobe-Studio
pip install -r requirements.txt
```
Restart ComfyUI — you will find the nodes under **Add Node → Wardrobe Studio**.

---

## 🚀 Quick Start

1. Add **`Wardrobe Studio (Interactive App)`** to your graph and pick **`Women`** or **`Men`** in the top bar.
2. Connect its `wearing` (`STRING`) output to **`Character Prompt & Layout Builder`** (choose **Character Sheet** or **Single Photo on White Background**) or any `CLIPTextEncode` node.
3. Click cards to assemble your outfit, open the **Material** / **Color** popovers for tactile fabric & palette overrides, save favorites in **`★ Presets`**, and queue your ComfyUI workflow — all **344 WebP cards** (including macro fabric swatches) are already pre-bundled!
4. *(Optional — for custom `.txt` packs)* Click **`⚙ Thumbs`** in the top bar of the node, pick your installed model preset (**Flux 3**, **Qwen-Image 2.1 / Turbo**, **MOSS-Image**, **Ideogram 4.6**, **Krea-2 Turbo**, **SDXL**, **SDXL Turbo / Lightning**, or **Custom JSON**), click **Save Settings**, and hit **`✨ Generate Missing`** to render matching WebP cards for your new items.

---

## 📝 Adding Your Own Outfits & Categories

You never need to edit Python or JavaScript to expand the wardrobe. Simply add `.txt` files to:
```
ComfyUI-Wardrobe-Studio/wardrobe_custom/
```
*(Or set the `WARDROBE_STUDIO_DIR` environment variable to point to a shared folder anywhere on disk.)*

### File Naming Convention
Prefix any filename with `men_` to route it to the **Men** catalog; files without `men_` belong to the **Women** catalog:

| Prefix | Target Slot |
| :--- | :--- |
| `outfits_*.txt` / `men_outfits_*.txt` | Full Outfit subcategory tab |
| `parts_tops*.txt` / `men_parts_tops*.txt` | Top slot |
| `parts_outerwear*.txt` / `men_parts_outerwear*.txt` | Outerwear slot |
| `parts_bottoms*.txt` / `men_parts_bottoms*.txt` | Bottom slot |
| `parts_hosiery*.txt` | Hosiery & Socks slot (Women) |
| `parts_footwear*.txt` / `men_parts_footwear*.txt` | Footwear slot |
| `parts_accessories*.txt` / `men_parts_accessories*.txt` | Accessories slot (multi-select) |
| `parts_materials.txt` | Shared Material dropdown |
| `parts_colors.txt` | Shared Color dropdown |

### Line Format
Each non-empty line (ignoring lines starting with `#`) supports either:
```text
Short Card Label | full descriptive clothing prompt for your model
```
or plain text without `|` (automatically shortened for the card title):
```text
vintage cropped denim trucker jacket with brass buttons
```
Click **`↻`** in the node toolbar to reload `.txt` files live without restarting ComfyUI.

---

## 🤖 Generate 40+ New Variations with Any LLM

Want to expand beyond the 344 pre-bundled cards? Generate unlimited custom items with any LLM (ChatGPT, Claude, Gemini, or local models), paste them into `wardrobe_custom/`, and click **`✨ Generate Missing`** in **`⚙ Thumbs`** to render matching WebP cards with your own model.

See [`PROMPT_EXPANSION.md`](PROMPT_EXPANSION.md) or copy this prompt directly:

```text
You are a fashion stylist and prompt engineer for photorealistic AI image generation (Flux 3 / Qwen-Image 2.1 / MOSS / Ideogram 4.6 / Krea-2 / SDXL).

Generate 40 unique, varied, 100% SFW clothing descriptions for the category: [INSERT CATEGORY, e.g., "Casual Streetwear", "Evening Dresses", "Footwear"].

STRICT OUTPUT RULES:
1. Output ONLY raw lines — no numbering, no bullet points, no markdown fences, no intro/outro text.
2. Every line MUST follow this exact format separated by a single pipe `|`:
   Short Card Label | concise, vivid English clothing description
3. Keep the Short Card Label under 35 characters (2–5 clear words, Title Case).
4. Write the description in natural English (12–28 words): silhouette, fabric texture, cut, key details, and color palette.
5. Target subject: [womenswear / menswear / unisex] ONLY — do NOT mix in other genders.
6. Every line must be visually distinct — NO near-duplicates or simple color swaps of the same outfit.
7. Describe ONLY clothing/accessories — do NOT mention face, hair, pose, lighting, camera, background, or quality buzzwords.
8. Keep every item 100% SFW and tasteful.
```

---

## 🎯 Workflows & Quality Tiers

Rather than locking quality modes inside a monolithic node, the [`examples/`](examples/) workflow library is organized into **two clear quality tiers** for different production needs — and will continue growing with new graphs over time. Drag and drop any `.json` directly into ComfyUI:

### 🏆 Studio Grade (Character LoRA) — *peak likeness & production quality*
Use your own trained character LoRA for maximum facial consistency, anatomy fidelity, and production-ready detail:

| Workflow | Model | Description |
| :--- | :--- | :--- |
| [`01_StudioGrade_SDXL_LoRA.json`](examples/01_StudioGrade_SDXL_LoRA.json) | **SDXL** | Classic studio SDXL pipeline wired with `LoraLoader` for your character LoRA + Wardrobe Studio / Random Outfit switch. |
| [`02_StudioGrade_Krea2Turbo_LoRA.json`](examples/02_StudioGrade_Krea2Turbo_LoRA.json) | **Krea-2 Turbo** | Fast 6-step production pipeline (`CFG 1.0`, `euler` / `beta`) on Krea-2 Turbo with your character LoRA. |

### ⚡ Zero-Shot (Photo Character) — *solid & fast, just drop a reference photo*
No LoRA training required — load a single reference photo of your character for rapid lookdev, outfit exploration, and concept iteration:

| Workflow | Model | Description |
| :--- | :--- | :--- |
| [`03_ZeroShot_Qwen21_Photo.json`](examples/03_ZeroShot_Qwen21_Photo.json) | **Qwen-Image 2.1** | Zero-shot character sheet or single white-background studio photo from one reference photo (`<image1>`) via Qwen-Image 2.1. |
| [`04_ZeroShot_Flux3_Photo.json`](examples/04_ZeroShot_Flux3_Photo.json) | **Flux 3 Klein** | Zero-shot character identity transfer from a single reference photo (`<ref_image_0>`) via Flux 3 Klein (`ReferenceMultiLatent`). |

### 👗 Virtual Try-On (VTON) — *swap outfits directly on any real photo*
Keep the person's exact face, body pose, lighting, and background intact while swapping their clothes from **Wardrobe Studio** (plus an optional **Garment Reference Photo** slot):

| Workflow | Model | Description |
| :--- | :--- | :--- |
| [`05_VirtualTryOn_OutfitSwap.json`](examples/05_VirtualTryOn_OutfitSwap.json) | **Qwen-Image 2.1 VTON** | Full Virtual Try-On workflow (`Load Person Photo` + optional `Load Garment Photo` + Wardrobe Studio outfit/material/color overrides). Pre-configured with the **Virtual Try-On (Keep Pose & Background)** prompt layout. |
| [`vton_qwen21_api_template.json`](examples/api_templates/vton_qwen21_api_template.json) | **API Template** | Ready-to-use VTON API workflow template auto-discovered by the **`⚙ Thumbs`** Virtual Try-On preset (`{{PERSON_IMAGE}}`, `{{PROMPT}}`, `{{SEED}}`, `{{PREFIX}}`). |

> *No hidden KSamplers. Full node-graph control. Swap or build your own workflows freely.*

---

## 🔧 Using a Custom Workflow JSON for Preview Generation

Want to generate previews using **any** other model or custom LoRA stack?
1. Export any working ComfyUI workflow via **File → Export (API)** (see [`examples/api_templates/custom_preview_api_template.json`](examples/api_templates/custom_preview_api_template.json)).
2. Replace the positive prompt string with `"{{PROMPT}}"`, the negative prompt with `"{{NEGATIVE}}"` (optional), the seed value with `"{{SEED}}"`, and the `SaveImage` `filename_prefix` with `"{{PREFIX}}"`.
3. In the node's **`⚙ Thumbs`** drawer, select **`Custom API Workflow JSON`** and paste the full path to your `.json` file.

---

## 🖥️ Standalone Desktop Preview Generator

Prefer generating thumbnails in a separate window with a live preview pane and category checklist?
- **Windows (1-click, no console window):** double-click [`tools/Launch_Preview_GUI.bat`](tools/Launch_Preview_GUI.bat) *(automatically finds ComfyUI Portable `python_embeded` or system Python)*.
- **Linux / macOS:** run [`tools/launch_preview_gui.sh`](tools/launch_preview_gui.sh) or:
```bash
python tools/preview_generator_gui.py
```
Make sure ComfyUI is running — the app connects automatically, loads your installed models, and lets you generate missing WebP previews with Start/Stop and live ETA.

---

## 📄 License & Disclaimer

Released under the [MIT License](LICENSE). Contributions, PRs, and new SFW wardrobe packs are welcome!

> **Disclaimer:** This software is provided **"as is"**, without warranty of any kind, express or implied. It is a general-purpose text prompt builder and UI tool for ComfyUI and does **not** include any AI models or weights. Users are solely responsible for the models, prompts, reference images, and content they choose to load or generate, as well as compliance with applicable laws and third-party model licenses. The author and contributors assume no liability for any damages, claims, or user-generated outputs.
