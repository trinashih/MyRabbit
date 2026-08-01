# Desktop Pet Asset Pipeline

This repository is the first foundation for a **character-neutral, pluggable
desktop-pet engine**. It is not an AI image generator. Milestone 1 provides a
local PNG processing pipeline that can serve rabbits, cats, birds, original
creatures, and future character packs without coupling the engine to any one
design.

The GitHub repository is currently named `MyRabbit` for continuity. The code
and asset contract intentionally use neutral terminology so the repository can
be renamed later without rewriting the pipeline.

## Requirements

- Python 3.12
- Pillow
- rembg and ONNX Runtime (background removal runs locally)

The first `rembg` run may download its segmentation model. Image processing
after that is local; no online image-removal service is used.

## Installation

```powershell
git clone https://github.com/Trina0224/MyRabbit.git
cd MyRabbit
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

macOS/Linux activation:

```bash
source .venv/bin/activate
```

## Usage

Launch the first static desktop-pet prototype:

```powershell
python -m desktop_pet.app
```

The pet starts at the bottom-right of the desktop, stays above normal windows,
can be dragged with the left mouse button, and closes with a right click.

The approved default assembly lives in
`characters/companion_v1/character.json`. The accidentally funny original
assembly is intentionally preserved as
`characters/companion_v1/presets/funny_squished.json` for a future triggered
expression:

```powershell
python -m desktop_pet.app --character characters/companion_v1/presets/funny_squished.json
```

Render the configured character without launching the desktop window:

```powershell
python -m tools.render_character characters/companion_v1/character.json preview.png
```

Upscale with Lanczos (alpha is preserved):

```powershell
python tools/upscale.py input.png output.png --scale 4
python tools/upscale.py input.png output.png --scale 4 --sharpen
```

Remove a background locally:

```powershell
python tools/remove_background.py input.png output.png
```

Center every PNG in a folder on a transparent 2048×2048 canvas:

```powershell
python tools/align_assets.py input_folder output_folder
python tools/align_assets.py input_folder output_folder --width 1024 --height 1024
```

Export a PNG atlas and `sprites.json`:

```powershell
python tools/sprite_sheet.py assets/sprites assets/sprites/sprite_sheet.png
```

Run the complete pipeline:

```powershell
python tools/process.py input.png
python tools/process.py input.png --scale 4 --sharpen --sprite-sheet
```

The master process writes intermediate files under `assets/cleaned` and
`assets/upscaled`, then places the aligned result in `assets/sprites`.

## Project structure

```text
MyRabbit/
├── tools/
│   ├── process.py
│   ├── upscale.py
│   ├── remove_background.py
│   ├── split_sheet.py
│   ├── align_assets.py
│   └── sprite_sheet.py
├── desktop_pet/
│   ├── app.py
│   └── character.py
├── characters/
│   └── companion_v1/
│       └── character.json
├── assets/
│   ├── original/
│   ├── cleaned/
│   ├── parts/
│   └── sprites/
├── tests/
├── README.md
├── requirements.txt
└── .gitignore
```

Generated character art is ignored by Git by default. A future character-pack
contract can keep engine code and licensed/source assets in separate packages.

## Pipeline

```text
Original image
  → local background removal
  → Lanczos upscale
  → transparent canvas alignment
  → optional sprite-sheet export
```

## Roadmap

- Define versioned, swappable character packs
- Automatic asset splitting
- Ear detection
- Eye detection
- Mouth extraction
- Tail extraction
- Sprite animation generation
- Desktop pet renderer (PySide6)

These roadmap items are deliberately not implemented in milestone 1.

## Tests

```powershell
python -m pytest
```
### Autonomous desktop preview

Run the first complete behavior loop (sit, trot, stop, and turn at screen
edges):

```bash
python -m desktop_pet.autonomous
```

Left-drag moves the pet. Right-click closes it.
