# editorial-photo

Style transfer for existing photos using Gemini's image generation API. Applies artistic styles (watercolor, ink, pencil, oil painting, etc.) while keeping the subject **strictly recognizable** — no redrawing or regeneration.

## Features

- **Single image or batch** — point at a file or a directory
- **Randomised background washes** — when `--bg` is set, each image gets a unique organic watercolor spread (6 variations: expressive blues/ochre, asymmetric pooling, teal clouds, bold radiating strokes, wet-on-wet blooms, minimal scattered marks)
- **No paper texture** — backgrounds stay smooth and digital-canvas clean, only paint and splashes bleed into the space
- **Default output** — saves to `~/Desktop/Generated/` when `--output` is omitted

## Usage

```bash
# Single image
python3 scripts/style_transfer.py \
  --input "/path/to/photo.jpg" \
  --style "Financial Times / Monocle watercolor illustration, no text or graphs" \
  --bg white

# Batch — each portrait gets a different wash
python3 scripts/style_transfer.py \
  --input "/path/to/photos/" \
  --style "Financial Times / Monocle watercolor illustration, no text or graphs" \
  --bg white \
  --output "/path/to/styled/"
```

## Flags

| Flag | Default | Description |
|---|---|---|
| `--input` | required | Image file or directory |
| `--style` | required | Style prompt (medium + aesthetic, not subject) |
| `--output` | `~/Desktop/Generated/` | Output file or directory |
| `--bg` | none | Background colour (e.g. `white`). Enables randomised wash variations |
| `--model` | `gemini-3-pro-image-preview` | Gemini model |
| `--suffix` | `_styled` | Output filename suffix |

## Install as Claude Code skill

Copy the skill folder to your Claude Code skills directory:

```bash
cp -r editorial-photo ~/.claude/skills/editorial-photo
```

API keys are stored in 1Password — **Engineering** vault, item **gemini-api-images**. Pull them into your environment:

```bash
export GOOGLE_AI_API_KEY=$(op read "op://Engineering/gemini-api-images/GOOGLE_AI_API_KEY")
```

Or add to your project `.env` once:

```bash
echo "GOOGLE_AI_API_KEY=$(op read 'op://Engineering/gemini-api-images/GOOGLE_AI_API_KEY')" >> .env
```

Once installed, Claude Code will automatically use the skill when you ask to stylise a photo. Try:

- *"Make a watercolor version of this headshot"*
- *"Style transfer the team photos in ~/photos/ with white background"*
- *"Turn this portrait into a Monocle editorial illustration"*

## Requirements

- Python 3.9+
- `google-genai` package (auto-installed if missing)
- API key: `GOOGLE_AI_API_KEY` (1Password → Engineering → gemini-api-images)
