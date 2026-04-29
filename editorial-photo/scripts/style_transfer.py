#!/usr/bin/env python3
"""
Style transfer using Gemini's image generation API.
Applies artistic styles to photos while preserving the subject.
"""

from __future__ import annotations

import argparse
import os
import random
import subprocess
import sys
from pathlib import Path

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
DEFAULT_OUTPUT_DIR = Path.home() / "Desktop" / "Generated"

# Background wash variations — randomly picked per image to give each portrait
# a unique organic feel. These describe how watercolor washes spread around the
# subject on a flat-color background.
BG_WASH_VARIATIONS = [
    (
        "Add loose, expressive watercolor washes that spread outward from the "
        "subject in soft blues and warm ochre tones, with scattered ink splatter "
        "dots. The washes should bleed well beyond the figure's silhouette into "
        "the surrounding space."
    ),
    (
        "Let watercolor pigment pool and bloom asymmetrically around the subject — "
        "heavier washes on one side, lighter mist on the other. Include a few "
        "deliberate drip marks running downward."
    ),
    (
        "Surround the subject with airy, transparent watercolor clouds in muted "
        "teal and warm grey. Keep the washes very loose and atmospheric, fading "
        "softly at the edges with tiny speckled droplets."
    ),
    (
        "Create bold, confident brush strokes radiating from behind the subject. "
        "Mix cool slate-blue washes with touches of raw sienna. Add a handful of "
        "fine ink spatters for energy."
    ),
    (
        "Use wet-on-wet watercolor blooms that spread organically around the "
        "shoulders and head. Blend soft indigo with hints of burnt umber. "
        "Let some washes overlap and create gentle colour mixing where they meet."
    ),
    (
        "Apply delicate, scattered watercolor marks around the subject — small "
        "splashes, dry-brush streaks, and a few floating droplets. Keep it airy "
        "and minimal, more negative space than paint."
    ),
]


def ensure_genai():
    """Install google-genai if not available."""
    try:
        import google.genai  # noqa: F401
    except ImportError:
        print("Installing google-genai...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", "google-genai"]
        )


def get_output_path(input_path: Path, output: str | None, suffix: str) -> Path:
    """Determine output file path."""
    if output and Path(output).suffix:
        # output is a file path
        return Path(output)
    elif output:
        # output is a directory
        out_dir = Path(output)
        out_dir.mkdir(parents=True, exist_ok=True)
        return out_dir / f"{input_path.stem}{suffix}.png"
    else:
        # default to ~/Desktop/Generated/
        DEFAULT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        return DEFAULT_OUTPUT_DIR / f"{input_path.stem}{suffix}.png"


def transfer_style(
    input_path: Path,
    style: str,
    output_path: Path,
    model: str,
    bg_color: str | None = None,
) -> bool:
    """Apply style transfer to a single image. Returns True on success."""
    from google import genai
    from google.genai import types

    api_key = (
        os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GOOGLE_AI_API_KEY")
        or os.environ.get("GOOGLE_AI_KEY")
    )
    if not api_key:
        print("Error: No Gemini API key found.", file=sys.stderr)
        print("Set one of: GEMINI_API_KEY, GOOGLE_AI_API_KEY, or GOOGLE_AI_KEY", file=sys.stderr)
        print("Get a key at https://aistudio.google.com/apikey", file=sys.stderr)
        sys.exit(1)

    client = genai.Client(api_key=api_key)

    print(f"  Loading {input_path.name}...")
    img_bytes = input_path.read_bytes()
    mime = "image/jpeg" if input_path.suffix.lower() in {".jpg", ".jpeg"} else f"image/{input_path.suffix.lower().lstrip('.')}"

    bg_instruction = ""
    if bg_color:
        wash = random.choice(BG_WASH_VARIATIONS)
        bg_instruction = (
            f" The background must be {bg_color} with no paper texture — "
            f"the background surface itself should be smooth, clean {bg_color} "
            f"like a digital canvas, not textured watercolor paper. "
            f"{wash}"
        )
        print(f"  Background wash: {wash[:60]}...")

    prompt = (
        f"Apply this artistic style to the photo: {style}. "
        f"Keep the subject, composition, and likeness exactly as they are. "
        f"Only change the visual rendering style.{bg_instruction}"
    )

    print(f"  Applying style: {style}")
    response = client.models.generate_content(
        model=model,
        contents=[
            types.Content(
                parts=[
                    types.Part(
                        inline_data=types.Blob(mime_type=mime, data=img_bytes)
                    ),
                    types.Part(text=prompt),
                ]
            )
        ],
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE", "TEXT"],
        ),
    )

    # Extract image from response
    candidate = response.candidates[0] if response.candidates else None
    if not candidate or not candidate.content or not candidate.content.parts:
        reason = getattr(candidate, "finish_reason", "unknown") if candidate else "no candidates"
        print(f"  Warning: No content returned for {input_path.name} (reason: {reason})", file=sys.stderr)
        # Debug: print raw response structure
        print(f"  Debug: candidates={response.candidates}", file=sys.stderr)
        return False

    for part in candidate.content.parts:
        if part.inline_data is not None:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(part.inline_data.data)
            print(f"  Saved: {output_path}")
            return True

    print(f"  Warning: No image in response for {input_path.name}", file=sys.stderr)
    for part in candidate.content.parts:
        if part.text:
            print(f"  Model said: {part.text}", file=sys.stderr)
    return False


def main():
    parser = argparse.ArgumentParser(
        description="Apply artistic style transfer to photos using Gemini"
    )
    parser.add_argument("--input", "-i", required=True, help="Image file or directory")
    parser.add_argument("--style", "-s", required=True, help="Style description")
    parser.add_argument("--output", "-o", help="Output file or directory (optional)")
    parser.add_argument("--suffix", default="_styled", help="Output filename suffix (default: _styled)")
    parser.add_argument("--bg", default=None, help="Flat background color (e.g. 'white', '#f5f5f5')")
    parser.add_argument(
        "--model",
        default="gemini-3-pro-image-preview",
        help="Gemini model (default: gemini-3-pro-image-preview)",
    )
    args = parser.parse_args()

    ensure_genai()

    input_path = Path(args.input).expanduser().resolve()

    if input_path.is_file():
        # Single file mode
        out = get_output_path(input_path, args.output, args.suffix)
        print(f"Style transfer: {input_path.name}")
        success = transfer_style(input_path, args.style, out, args.model, args.bg)
        sys.exit(0 if success else 1)

    elif input_path.is_dir():
        # Batch mode
        images = sorted(
            p for p in input_path.iterdir()
            if p.suffix.lower() in IMAGE_EXTENSIONS
        )
        if not images:
            print(f"No images found in {input_path}", file=sys.stderr)
            sys.exit(1)

        print(f"Batch style transfer: {len(images)} images in {input_path}")
        succeeded, failed = [], []
        for i, img in enumerate(images, 1):
            print(f"\n[{i}/{len(images)}] {img.name}")
            out = get_output_path(img, args.output, args.suffix)
            try:
                ok = transfer_style(img, args.style, out, args.model, args.bg)
                (succeeded if ok else failed).append(img.name)
            except Exception as e:
                print(f"  Error: {e}", file=sys.stderr)
                failed.append(img.name)

        print(f"\nDone: {len(succeeded)} succeeded, {len(failed)} failed")
        if failed:
            print(f"Failed: {', '.join(failed)}")
        sys.exit(0 if not failed else 1)

    else:
        print(f"Not found: {input_path}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
