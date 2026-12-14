import sys
from pathlib import Path
import numpy as np
from astropy.io import fits
from PIL import Image

def load_frame(path):
    with fits.open(path, do_not_scale_image_data=True) as hdul:
        header = hdul[0].header
        data = hdul[0].data.astype(np.float32) + float(header.get("BZERO", 0))
    return header, data

def stretch_to_png(data, out_path):
    lo, hi = np.percentile(data, [0.5, 99.9])
    img = np.clip((data - lo) / (hi - lo), 0, 1)
    Image.fromarray((np.sqrt(img) * 255).astype(np.uint8)).save(out_path)

frame_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
header, data = load_frame(frame_path)
print("shape:", data.shape)
print("exposure:", header.get("EXPTIME"), "camera:", header.get("INSTRUME"))
print("median:", np.median(data), "max:", data.max())
print("noise:", data[data <= np.median(data)].std())
stretch_to_png(data, out_path)
print("saved", out_path)