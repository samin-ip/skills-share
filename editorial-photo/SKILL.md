---
name: editorial-photo
description: Apply artistic style transfer to existing photos using Gemini's image generation. Transforms photos into different visual styles (watercolor, oil painting, pencil sketch, editorial illustration, etc.) while keeping the subject strictly recognizable — no redrawing or regeneration, just the same image in a different style. Use this skill whenever the user wants to stylize a photo, apply an artistic filter to an image, create an illustrated version of a portrait or photo, or do batch style transfer on multiple images. Triggers on phrases like "style transfer", "make this photo look like", "watercolor version", "illustrate this photo", "stylize", "editorial photo", or any request to transform a photo's visual style.
---

# Editorial Photo

Transform existing photos into different artistic styles using Gemini's image generation API. The key principle: the subject must remain **strictly recognizable** — this is style transfer, not regeneration.

## How it works

The `scripts/style_transfer.py` script sends a photo to Gemini along with a style prompt. Gemini applies the style while preserving the subject, composition, and likeness. The result is saved alongside the original.

## Setup

The script needs:
- **Python package**: `google-genai` (the script auto-installs if missing)
- **API key**: any of `GEMINI_API_KEY`, `GOOGLE_AI_API_KEY`, or `GOOGLE_AI_KEY` in the environment

The narayan-web repo already has `GOOGLE_AI_API_KEY` in `.env` — source it with `source .env` or `export $(cat .env | grep GOOGLE_AI_API_KEY)` before running.

## Usage

### Single image

```bash
python3 ~/.claude/skills/editorial-photo/scripts/style_transfer.py \
  --input "/path/to/photo.jpg" \
  --style "Financial Times watercolor illustration, no text or graphs" \
  --output "/path/to/output.png"
```

### Batch processing

```bash
python3 ~/.claude/skills/editorial-photo/scripts/style_transfer.py \
  --input "/path/to/photos/" \
  --style "Monocle editorial ink and watercolor portrait" \
  --output "/path/to/styled/"
```

When `--input` is a directory, the script processes all images (jpg, jpeg, png, webp) found inside it. Output filenames are `{original_name}_styled.png`.

If `--output` is omitted, styled images are saved to `~/Desktop/Generated/` with a `_styled` suffix.

### Key flags

| Flag | Description |
|------|-------------|
| `--input` | Path to image file or directory of images |
| `--style` | Style prompt describing the desired look |
| `--output` | Output path (file or directory). Optional — defaults to `~/Desktop/Generated/` |
| `--bg` | Background color (e.g. `white`). Adds randomized watercolor wash variations around the subject. Omit for natural style |
| `--model` | Gemini model to use (default: `gemini-3-pro-image-preview`) |
| `--suffix` | Custom suffix instead of `_styled` (e.g. `_watercolor`) |

## Crafting good style prompts

The style prompt is the most important input. Good prompts describe the **medium and aesthetic**, not the subject (Gemini already sees the subject in the photo).

**Good prompts:**
- `"Financial Times / Monocle watercolor illustration, no text or graphs"`
- `"Pencil sketch on cream paper, crosshatching for shadows"`
- `"Ukiyo-e woodblock print style"`
- `"1960s pop art screen print, limited color palette"`
- `"Charcoal drawing on textured paper"`
- `"Oil painting, impressionist brushstrokes, warm palette"`

**Bad prompts:**
- `"A man in a suit"` (describes subject, not style)
- `"Make it better"` (too vague)
- `"Professional headshot"` (that's a photo style, not an artistic style)

Always append **"no text or graphs"** if the style risks Gemini adding decorative text or labels (common with editorial/newspaper styles).

## Workflow

1. **Read the user's request** — identify the photo(s) and desired style
2. **Ask where to save** — if the user hasn't specified, ask once: project (`public/images/generated/`) for website use, or Desktop (`~/Desktop/Generated/`) for review/standalone use. Pass the chosen path via `--output`.
3. **Check prerequisites** — verify `GEMINI_API_KEY` is set and `google-genai` is available
4. **Run the script** — use the appropriate single or batch command
5. **Show the result** — use the Read tool to display the output image to the user
6. **Iterate** — if the user wants adjustments, tweak the style prompt and rerun

## Troubleshooting

- **"API key not set"** — remind user to export GEMINI_API_KEY
- **Safety filter blocks** — Gemini may refuse certain images. Try a slightly different style prompt, or add "professional, tasteful" to the prompt
- **Output looks too different from original** — add "preserve exact likeness and composition" to the style prompt
- **Batch fails partway** — the script continues on error and reports which files failed at the end. Already-completed files are kept.
