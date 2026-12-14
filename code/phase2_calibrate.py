import sys
from pathlib import Path
import numpy as np
from astropy.io import fits

def load(path):
    with fits.open(path, do_not_scale_image_data=True) as hdul:
        header = hdul[0].header
        data = hdul[0].data.astype(np.float32) + float(header.get("BZERO", 0))
    if data.max() > 2:
        data = data / 65535.0
    return data

target_dir, calib_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out_dir.mkdir(parents=True, exist_ok=True)

bias = load(calib_dir / "Master_Bias.fit")
dark = load(calib_dir / "Master_Dark.fit")
flat = load(calib_dir / "Master_Flat.fit")
flat = flat - bias
flat = flat / np.median(flat)
print("bias %.3f | dark %.3f | flat range %.2f-%.2f"
      % (np.median(bias), np.median(dark), flat.min(), flat.max()))

frames = sorted(target_dir.glob("*.fits"))
for f in frames:
    light = load(f)
    calibrated = (light - dark) / flat
    fits.writeto(out_dir / f.name, calibrated, overwrite=True)
    if f == frames[0]:
        print("background: corner %.0f ADU, edge %.0f ADU"
              % (np.median(calibrated[:200, :200]) * 65535,
                 np.median(calibrated[:200, 1400:1600]) * 65535))
print("%d frames calibrated -> %s" % (len(frames), out_dir))