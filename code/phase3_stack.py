import sys
from pathlib import Path
import astroalign as aa
import cv2
import numpy as np
from astropy.io import fits
from PIL import Image

def load(path):
    with fits.open(path, do_not_scale_image_data=True) as hdul:
        return hdul[0].data.astype(np.float32)

def debayer(raw):
    img16 = np.clip(raw * 65535, 0, 65535).astype(np.uint16)
    rgb = cv2.cvtColor(img16, cv2.COLOR_BayerRG2RGB)
    return rgb.astype(np.float32) / 65535.0

def noise(rgb):
    green = rgb[200:600, 200:600, 1]
    return np.median(np.abs(green - np.median(green))) * 1.4826 * 65535

def stretch_png(rgb, out_path):
    lo, hi = np.percentile(rgb, [0.5, 99.9])
    img = np.clip((rgb - lo) / (hi - lo), 0, 1)
    Image.fromarray((np.sqrt(img) * 255).astype(np.uint8)).save(out_path)

calib_dir, out_fits = Path(sys.argv[1]), Path(sys.argv[2])
files = sorted(calib_dir.glob("*.fits"))
print(len(files), "frames")

reference = debayer(load(files[0]))
print("single frame noise: %.1f" % noise(reference))
stack = [reference]
for f in files[1:]:
    frame = debayer(load(f))
    try:
        transform, _ = aa.find_transform(frame[:, :, 1], reference[:, :, 1])
        aligned_rgb, _ = aa.apply_transform(transform, frame, reference)
        stack.append(aligned_rgb)
    except Exception as e:
        print("skip", f.name, type(e).__name__)
print(len(stack), "frames aligned")

stacked = np.median(np.array(stack), axis=0)
print("stacked noise: %.1f" % noise(stacked))
out_fits.parent.mkdir(parents=True, exist_ok=True)
fits.writeto(out_fits, np.moveaxis(stacked, -1, 0), overwrite=True)
stretch_png(stacked, out_fits.with_suffix(".png"))
print("saved", out_fits)