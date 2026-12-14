# Chand Pe Chai — Cosmothon PS3

AI astrophotography post-processing and calibration. Input: 40 raw 60-second
FITS frames per target from the organiser dataset (ZWO ASI533MC Pro,
3008x3008, sensor at -10 C) plus master bias, dark and flat frames.
Output: one cleaned colour photo per target, with measured proof that the
method removes noise without inventing stars.

Targets: M13 (globular cluster), M27 Dumbbell Nebula, M31 Andromeda Galaxy,
Eagle Nebula, M51 Whirlpool Galaxy. One of each type, so the demo covers a
cluster, two nebulae and two galaxies.

## Pipeline

1. **Look at the data** (`code/phase1_look.py`) — read one raw frame, print
   shape, exposure, camera, median and noise, save a stretched PNG.
   M13 single frame: median 3048, noise 44.3.
2. **Calibration** (`code/phase2_calibrate.py`) —
   `calibrated = (light - dark) / flat`, with the flat bias-corrected and
   normalised. Masters are stored 0 to 1, lights 0 to 65535, so the code
   scales the light first. Proof: M13 background corner 262 ADU, edge 263
   ADU. Equal means the dark corners (vignetting) are fixed.
3. **Debayer, align, stack** (`code/phase3_stack.py`) — OpenCV debayer
   rebuilds colour, astroalign matches star patterns to undo telescope
   drift, median stacking cancels random noise. All 40 frames aligned on
   every target.
4. **AI processing** — GraXpert (free, trained on astrophotos) removes the
   background gradient, then denoises at strength 0.5, called from the
   command line. `code/phase4_finish.py` then balances the three colour
   channels and stretches. M13 channel medians after balancing: 270, 271,
   271.
5. **Proof** (`code/phase5_proof.py`, `code/phase5_before_after.py`) —
   noise and star counts before and after denoising, plus a before/after
   sheet (`output/before_after.png`): one raw frame on the left, the final
   photo on the right.

## Results (measured on the organiser dataset, 14 Dec 2026)

| Target | Noise stacked | Noise denoised | Stars stacked | Stars denoised |
|---|---|---|---|---|
| M13 | 8.9 | 5.3 | 6,332 | 7,511 |
| M27 | 22.5 | 19.8 | 10,834 | 10,158 |
| M31 | 10.9 | 5.7 | 137,394 | 155,046 |
| Eagle | 12.3 | 8.0 | 31,684 | 32,560 |
| M51 | 12.1 | 6.8 | 6,648 | 8,417 |

Noise is in ADU, measured as MAD x 1.4826 on a background patch. Single
frames start at noise 43 to 56, so stacking alone cuts noise roughly five
times (M13: 43.0 to 8.9) before any AI step.

## Honest limits

- **Star counts rise after denoising** (M13: 6,332 to 7,511). That is the
  counting rule, not invented stars: a star is counted when it is 12x the
  noise level, so when noise falls, fainter real stars cross the line.
- **M31's 137,394 is a detection count, not a star count.** The galaxy's
  own structure trips the peak detector. Do not present it as stars.
- **M27's noise stays high** (22.5 to 19.8) because nebula light falls in
  the patch where noise is measured.
- **Colour is not perfect.** Eagle came out blue where it should be red,
  and M27 leans green. The channel-median balance is a simple method; a
  proper white reference would do better.
- **No PSNR.** The dataset has no clean reference image, so noise and star
  counts are the evaluation, not PSNR against ground truth.

## Run it

From the `cosmino hackathon` folder, in the `gen_ai` environment. Replace
M27 with any target; folder names in the dataset are `M13`, `M27_Dumbbell`,
`M31`, `Eagle_Nebula`, `M51`.

```powershell
python code\phase2_calibrate.py "Cosmothon_2026_Dataset\M27_Dumbbell" "Cosmothon_2026_Dataset\Calibration_frames" "output\calibrated\M27"
python code\phase3_stack.py "output\calibrated\M27" "output\stacked\M27_stacked.fits"
Start-Process "D:\graxpert_com\GraXpert.exe" -Wait -ArgumentList '"G:\My Drive\project marathon\cosmino hackathon\output\stacked\M27_stacked.fits" -cli -cmd background-extraction -output "G:\My Drive\project marathon\cosmino hackathon\output\stacked\M27_bg"'
Start-Process "D:\graxpert_com\GraXpert.exe" -Wait -ArgumentList '"G:\My Drive\project marathon\cosmino hackathon\output\stacked\M27_bg.fits" -cli -cmd denoising -strength 0.5 -output "G:\My Drive\project marathon\cosmino hackathon\output\stacked\M27_denoised"'
python code\phase4_finish.py "output\stacked\M27_denoised.fits" "output\final\M27_final.png"
python code\phase5_proof.py
python code\phase5_before_after.py
```

Note: GraXpert must be started with `Start-Process -Wait`. A plain `&` call
returns immediately while GraXpert keeps writing in the background, and the
next step then fails because its input file does not exist yet.

## Layout

```
cosmino hackathon\
  Cosmothon_2026_Dataset\   organiser data, untouched
  code\                     phase1 to phase5 scripts
  output\
    calibrated\             calibrated frames per target
    stacked\                stacked, background-extracted, denoised FITS
    final\                  final PNG per target
    before_after.png        demo sheet, all five targets
```

Tools, all free: Python, astropy, OpenCV, astroalign, GraXpert. No paid
model, no GPU requirement beyond what GraXpert uses on its own.
