import sys
from pathlib import Path
import numpy as np
from astropy.io import fits
from PIL import Image

in_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
with fits.open(in_path, do_not_scale_image_data=True) as hdul:
    rgb = hdul[0].data.astype(np.float32)
if rgb.shape[0] == 3:
    rgb = np.moveaxis(rgb, 0, -1)

medians = np.array([np.median(rgb[:, :, c]) for c in range(3)])
rgb = rgb * (medians.mean() / medians)
print("channel medians:", np.round(medians * 65535).astype(int))

bg = np.median(rgb)
img = np.clip(rgb - bg, 0, None)
img = np.arcsinh(img / (bg * 0.5)) / np.arcsinh(1.0 / (bg * 0.5))
out_path.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out_path)
print("saved", out_path)