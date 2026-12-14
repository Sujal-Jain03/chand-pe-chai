"""Before/after sheet for the 5 Cosmothon targets.

Run from the "cosmino hackathon" folder, no arguments:
    python code\\phase5_before_after.py
Before = first raw frame of the target, stretched like Phase 1.
After  = output\\final\\<Target>_final.png
Targets whose final photo is not ready yet are skipped.
"""
from pathlib import Path

import numpy as np
from astropy.io import fits
from PIL import Image, ImageDraw, ImageFont

TARGETS = [("M13", "M13"), ("M27", "M27_Dumbbell"), ("M31", "M31"),
           ("Eagle", "Eagle_Nebula"), ("M51", "M51")]
SIZE, LABEL = 600, 36


def before_image(folder):
    frame = sorted(folder.glob("*.fits"))[0]
    with fits.open(frame, do_not_scale_image_data=True) as hdul:
        data = hdul[0].data.astype(np.float32) + float(hdul[0].header.get("BZERO", 0))
    lo, hi = np.percentile(data, [0.5, 99.9])
    img = np.sqrt(np.clip((data - lo) / (hi - lo), 0, 1))
    return Image.fromarray((img * 255).astype(np.uint8)).convert("RGB")


def font():
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, 24)
        except OSError:
            pass
    return ImageFont.load_default()


rows = []
for name, folder in TARGETS:
    final = Path("output/final") / (name + "_final.png")
    raw_dir = Path("Cosmothon_2026_Dataset") / folder
    if not final.exists() or not raw_dir.exists():
        print("skip", name, "- final photo not ready")
        continue
    rows.append((name, before_image(raw_dir).resize((SIZE, SIZE)),
                 Image.open(final).convert("RGB").resize((SIZE, SIZE))))
    print(name, "ok")

sheet = Image.new("RGB", (SIZE * 2, (SIZE + LABEL) * len(rows)), "black")
draw = ImageDraw.Draw(sheet)
for i, (name, before, after) in enumerate(rows):
    y = i * (SIZE + LABEL)
    draw.text((10, y + 5), name + "  -  before (1 raw frame)", fill="white", font=font())
    draw.text((SIZE + 10, y + 5), name + "  -  after (40 frames + AI)", fill="white", font=font())
    sheet.paste(before, (0, y + LABEL))
    sheet.paste(after, (SIZE, y + LABEL))

out = Path("output/before_after.png")
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out)
print("saved", out, sheet.size)
