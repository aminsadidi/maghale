"""Insert white strips with Persian panel labels (الف) (ب) ... under each row of panels."""
import sys
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
SRC, DST = sys.argv[1], sys.argv[2]
FONT = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
L = ["الف", "ب", "ج", "د", "ه", "و", "ز", "ح", "ط", "ی"]
# name: (row cut fractions (end of each row), [x centres per row])
SPEC = {
 "Fig02_WF_sweep_all_structures": ([0.455, 1.0], [[0.29, 0.78]] * 2),
 "Fig03_JV_low_vs_high_WF": ([1.0], [[0.29, 0.77]]),
 "Fig04_mechanism_leakage_and_barrier": ([1.0], [[0.31, 0.79]]),
 "Fig05_thickness_map_CN": ([1.0], [[0.24, 0.72]]),
 "Fig06_thickness_ratio": ([1.0], [[0.29, 0.70]]),
 "Fig08_doping_map_CN": ([1.0], [[0.25, 0.73]]),
 "Fig09_doping_x_WF_tolerance": ([0.465, 1.0], [[0.30, 0.77]] * 2),
 "Fig10_interface_defects": ([0.505, 1.0], [[0.19, 0.52, 0.85]] * 2),
 "Fig12_ideality_and_temperature": ([0.83, 1.0], [[0.29, 0.78], []]),
 "Fig13_Mott_Schottky": ([1.0], [[0.26, 0.64]]),
 "Fig15_uncertainty": ([1.0], [[0.29, 0.70]]),
 "Fig14_band_diagrams_back_contact": ([0.47, 1.0], [[0.136, 0.329, 0.521, 0.714, 0.906]] * 2),
}
im = Image.open(f"{SRC}/{sys.argv[3]}.png").convert("RGB")
W, H = im.size
cuts, xs = SPEC[sys.argv[3]]
fs = int(max(40, min(W, 2400) * 0.026))
font = ImageFont.truetype(FONT, fs)
strip = int(fs * 2.0)
pieces, y0, k = [], 0, 0
for c, row in zip(cuts, xs):
    y1 = int(round(c * H))
    pieces.append(im.crop((0, y0, W, y1)))
    if row:
        s = Image.new("RGB", (W, strip), "white"); d = ImageDraw.Draw(s)
        for x in row:
            t = f"({L[k]})"; k += 1
            w = d.textlength(t, font=font, direction="rtl")
            d.text((x * W - w / 2, strip * 0.15), t, fill="black", font=font, direction="rtl")
        pieces.append(s)
    y0 = y1
out = Image.new("RGB", (W, sum(p.size[1] for p in pieces)), "white")
y = 0
for p in pieces:
    out.paste(p, (0, y)); y += p.size[1]
out.save(f"{DST}/{sys.argv[3]}.png", dpi=(300, 300))
print(sys.argv[3], k)
