"""Upscale given textures 12x side by side with a pixel grid: python zoom.py out.png a.png b.png"""
import sys
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
S = 12
ims = [Image.open(f).convert("RGBA") for f in files]
W = sum(i.width * S + 8 for i in ims); H = max(i.height for i in ims) * S
sheet = Image.new("RGBA", (W, H), (139, 139, 139, 255))
x = 0
for im in ims:
    big = im.resize((im.width * S, im.height * S), Image.NEAREST)
    sheet.alpha_composite(big, (x, 0))
    d = ImageDraw.Draw(sheet)
    for k in range(0, im.width + 1, 4):
        d.line([(x + k * S, 0), (x + k * S, H)], fill=(120, 120, 120, 255))
    for k in range(0, im.height + 1, 4):
        d.line([(x, k * S), (x + im.width * S, k * S)], fill=(120, 120, 120, 255))
    x += im.width * S + 8
sheet.save(out)
