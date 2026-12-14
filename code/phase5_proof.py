# import sys
# from pathlib import Path
# import numpy as np
# from astropy.io import fits

# def green(path):
#     d = fits.open(path, do_not_scale_image_data=True)[0].data.astype(np.float32)
#     if d.ndim == 3:
#         d = d[1] if d.shape[0] == 3 else d[:, :, 1]
#     return d

# def metrics(g):
#     patch = g[200:600, 200:600]
#     med = np.median(g)
#     noise = np.median(np.abs(patch - np.median(patch))) * 1.4826 * 65535
#     thr = med + 12 * noise / 65535
#     c = g[1:-1, 1:-1]
#     is_max = (c > thr)
#     for dy in (-1, 0, 1):
#         for dx in (-1, 0, 1):
#             if dy or dx:
#                 is_max &= c >= g[1+dy:g.shape[0]-1+dy, 1+dx:g.shape[1]-1+dx]
#     return noise, int(is_max.sum())

# folder = Path(sys.argv[1])
# print("| Target | Noise (ADU) | Stars detected |")
# print("|---|---|---|")
# for f in sorted(folder.glob("*_stacked.fits")):
#     n, s = metrics(green(f))
#     print(f"| {f.name.replace('_stacked.fits','')} | {n:.1f} | {s} |")


from pathlib import Path
import numpy as np
from astropy.io import fits

def green(path):
    with fits.open(path, do_not_scale_image_data=True) as hdul:
        d = hdul[0].data.astype(np.float32)
    if d.ndim == 3:
        d = d[1] if d.shape[0] == 3 else d[:, :, 1]
    return d

def metrics(g):
    patch = g[200:600, 200:600]
    noise = np.median(np.abs(patch - np.median(patch))) * 1.4826 * 65535
    thr = np.median(g) + 12 * noise / 65535
    c = g[1:-1, 1:-1]
    is_max = c > thr
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                is_max &= c >= g[1 + dy:g.shape[0] - 1 + dy, 1 + dx:g.shape[1] - 1 + dx]
    return noise, int(is_max.sum())

stacked_dir = Path("output/stacked")
print("| Target | Noise stacked | Noise denoised | Stars stacked | Stars denoised |")
print("|---|---|---|---|---|")
for f in sorted(stacked_dir.glob("*_stacked.fits")):
    target = f.name.replace("_stacked.fits", "")
    denoised = stacked_dir / f"{target}_denoised.fits"
    if not denoised.exists():
        print(f"| {target} | denoised file missing, Phase 4 chalao pehle |")
        continue
    n1, s1 = metrics(green(f))
    n2, s2 = metrics(green(denoised))
    print(f"| {target} | {n1:.1f} | {n2:.1f} | {s1} | {s2} |")
print()
# print("Proof: noise kam hua, star count lagbhag wahi raha = kuch invent nahi kiya.")