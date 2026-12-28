# LLM Prompt Template — Expanding Your Wardrobe `.txt` Files

Copy and paste the prompt below into any LLM (ChatGPT, Claude, Gemini, or a local LLM) to generate dozens of clean, non-duplicate outfits or garment parts in the exact format required by **ComfyUI Wardrobe Studio**.

---

## Copy-Paste Prompt (English, 100% SFW)

```text
You are a fashion stylist and prompt engineer for photorealistic AI image generation (Flux 3 / Qwen-Image 2.1 / MOSS / Ideogram 4.6 / Krea-2 / SDXL).

Generate 40 unique, varied, 100% SFW clothing descriptions for the category: [INSERT CATEGORY, e.g., "Casual Streetwear", "Evening Dresses", "Winter Outerwear", "Fantasy Armor", "Footwear", "Accessories"].

STRICT OUTPUT RULES:
1. Output ONLY raw lines — no numbering, no bullet points, no markdown code fences, no intro or outro text.
2. Every line MUST follow this exact two-column format separated by a single pipe `|`:
   Short Card Label | concise, vivid English clothing description
3. Keep the Short Card Label under 35 characters (2–5 clear words, Title Case).
4. Write the prompt description in natural, descriptive English (12–28 words): specify silhouette, fabric texture, cut, key styling details, and color palette.
5. Target subject: [INSERT TARGET, e.g., "womenswear" / "menswear" / "unisex"] ONLY — do NOT mix in other genders.
6. Every single line must be visually distinct — NO near-duplicates, NO repeating the same outfit with only a color swap.
7. Describe ONLY the clothing/accessories — do NOT mention face, hair, pose, lighting, camera, background, or quality buzzwords ("8k", "masterpiece", "photorealistic").
8. Keep every item 100% SFW and tasteful.
```

---

## Where to Paste the Generated Lines

1. Save them into a new or existing `.txt` file inside `ComfyUI-Wardrobe-Studio/wardrobe_custom/` (e.g., `outfits_cyberpunk.txt` or `parts_tops_custom.txt`).
2. Click **`↻`** in the **Wardrobe Studio** node toolbar to reload immediately.
3. Click **`✨ Previews (N)`** to automatically generate lightweight `320×320` WebP preview cards for every new line using your selected model preset.
