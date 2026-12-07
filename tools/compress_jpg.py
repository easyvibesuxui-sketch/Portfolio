"""Re-encode the heavy JPGs visually losslessly; report size + SSIM.

usage: python3 tools/compress_jpg.py <site_root> [--apply] files...
(without --apply it only reports; needs Pillow + numpy)
Candidates per file: quality 80..84, progressive, optimize, metadata stripped
(ICC kept — it changes colour), original chroma subsampling kept.
Pick the smallest candidate with SSIM >= 0.985 and PSNR >= 40 dB against the
original that saves >= 8 %; otherwise leave the file untouched.
"""
import io, os, sys
import numpy as np
from PIL import Image, JpegImagePlugin

def ssim(a, b):
    # mean SSIM on luma over 7x7 box windows
    a = a.astype(np.float64); b = b.astype(np.float64)
    def blur(x, k=7):
        # separable k×k box mean via cumulative sums ('valid' region)
        c = np.cumsum(np.pad(x, ((1, 0), (0, 0))), 0); x = (c[k:] - c[:-k]) / k
        c = np.cumsum(np.pad(x, ((0, 0), (1, 0))), 1); return (c[:, k:] - c[:, :-k]) / k
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mu_a, mu_b = blur(a), blur(b)
    saa = blur(a * a) - mu_a ** 2; sbb = blur(b * b) - mu_b ** 2; sab = blur(a * b) - mu_a * mu_b
    m = ((2 * mu_a * mu_b + C1) * (2 * sab + C2)) / ((mu_a ** 2 + mu_b ** 2 + C1) * (saa + sbb + C2))
    return float(m.mean())

def psnr(a, b):
    mse = ((a.astype(np.float64) - b.astype(np.float64)) ** 2).mean()
    return 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)

def luma(im):
    return np.asarray(im.convert("L"))

root = sys.argv[1]; apply = "--apply" in sys.argv
files = [f for f in sys.argv[2:] if not f.startswith("--")]
SUB = {0: "4:4:4", 1: "4:2:2", 2: "4:2:0"}
for rel in files:
    p = os.path.join(root, rel)
    src = Image.open(p); src.load()
    orig = os.path.getsize(p)
    sub = JpegImagePlugin.get_sampling(src)
    icc = src.info.get("icc_profile")
    rgb = src.convert("RGB"); L0 = luma(rgb); A0 = np.asarray(rgb)
    best = None
    for q in (84, 82, 80):
        buf = io.BytesIO()
        kw = dict(quality=q, optimize=True, progressive=True, subsampling=sub)
        if icc: kw["icc_profile"] = icc
        rgb.save(buf, "JPEG", **kw)
        data = buf.getvalue()
        dec = Image.open(io.BytesIO(data)).convert("RGB")
        s = ssim(L0, luma(dec)); ps = psnr(A0, np.asarray(dec))
        ok = s >= 0.985 and ps >= 40 and len(data) <= orig * 0.92
        print(f"  {rel} q{q} {SUB.get(sub)} {len(data)//1024}KB ({100*len(data)/orig:.0f}%) ssim={s:.4f} psnr={ps:.1f} {'ok' if ok else ''}")
        if ok and (best is None or len(data) < len(best[1])):
            best = (q, data, s, ps)
    if best:
        print(f"PICK {rel}: {orig} -> {len(best[1])} bytes (q{best[0]}, ssim {best[2]:.4f}, psnr {best[3]:.1f})")
        if apply:
            open(p, "wb").write(best[1])
    else:
        print(f"KEEP {rel}: {orig} bytes (no candidate passed)")
