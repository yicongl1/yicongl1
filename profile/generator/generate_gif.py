from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, math, os, random

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
with open(os.path.join(ROOT, "data.json"), encoding="utf-8") as f:
    DATA = json.load(f)

CFG = DATA.get("animation", {})
W, H = int(CFG.get("width", 1440)), int(CFG.get("height", 780))
FPS = int(CFG.get("fps", 24))
SECONDS = float(CFG.get("duration_seconds", 8))
N = int(FPS * SECONDS)
COLS = int(CFG.get("columns", 62))
DURATION_MS = round(1000 / FPS)
CELL = W / COLS
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT = ImageFont.truetype(FONT_PATH, max(15, int(CELL * .68)))
NAME_FONT = ImageFont.truetype(FONT_BOLD, 88)
OUT = os.path.join(ROOT, "profile-animated.gif")

# Each column has a fixed phase and speed. Moving the head by a fractional
# number of pixels every frame creates continuous motion instead of frame jumps.
rng = random.Random(20261128)
streams = []
for i in range(COLS):
    streams.append({
        "x": int(i * CELL + CELL * .18),
        "start": rng.uniform(-H, H),
        "speed": rng.uniform(95, 190),  # pixels / second
        "length": rng.randint(10, 25),
        "phase": rng.randint(0, 1_000_000)
    })

# Fixed dark background and restrained vignette.
base = Image.new("RGB", (W, H))
p = base.load()
for y in range(H):
    vy = abs(y - H * .5) / (H * .5)
    for x in range(W):
        vx = abs(x - W * .5) / (W * .5)
        shade = max(0.0, 1 - .28 * max(vx, vy))
        p[x, y] = (int(2 * shade), int(10 * shade), int(7 * shade))

# Very subtle grid, almost hidden behind the rain.
grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(grid)
for x in range(0, W, 48):
    gd.line((x, 0, x, H), fill=(0, 90, 45, 12), width=1)
for y in range(0, H, 48):
    gd.line((0, y, W, y), fill=(0, 90, 45, 12), width=1)
base = Image.alpha_composite(base.convert("RGBA"), grid)

frames = []
for frame_no in range(N):
    t = frame_no / FPS
    frame = base.copy()
    rain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rain)

    for idx, stream in enumerate(streams):
        x = stream["x"]
        head = (stream["start"] + stream["speed"] * t) % (H + stream["length"] * 28) - stream["length"] * 28
        for j in range(stream["length"]):
            y = head - j * 27
            if -30 <= y < H + 20:
                # A deterministic pseudo-random binary digit that changes over time.
                bit = "1" if ((stream["phase"] + frame_no // 5 + j * 13) % 7) < 3 else "0"
                fade = max(0, 1 - j / stream["length"])
                green = int(70 + 155 * fade)
                alpha = int(30 + 225 * fade)
                if j == 0:
                    color = (205, 255, 225, 245)
                else:
                    color = (0, green, int(55 + 65 * fade), alpha)
                d.text((x, y), bit, font=FONT, fill=color)

    # Subtle glow only around the brightest leading digits; keep the image crisp.
    glow = rain.filter(ImageFilter.GaussianBlur(5))
    frame = Image.alpha_composite(frame, glow)
    frame = Image.alpha_composite(frame, rain)

    # Minimal name plate: no slogans, no decorative strike-through lines.
    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    box = (W * .19, H * .39, W * .81, H * .64)
    pd.rounded_rectangle(box, radius=18, fill=(0, 8, 6, 172), outline=(0, 210, 105, 65), width=2)
    name = DATA.get("identity", {}).get("name", "YICONG LI")
    bbox = pd.textbbox((0, 0), name, font=NAME_FONT)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pd.text(((W - tw) / 2, H * .465), name, font=NAME_FONT, fill=(225, 255, 236, 255))
    frame = Image.alpha_composite(frame, plate)
    frames.append(frame.convert("RGB"))

# Use one shared palette for all frames to prevent color flicker.
palette = frames[0].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
frames = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
frames[0].save(
    OUT, save_all=True, append_images=frames[1:], duration=DURATION_MS,
    loop=0, optimize=True, disposal=2
)
print(f"Generated {OUT}: {W}x{H}, {N} frames, {FPS} FPS, {os.path.getsize(OUT)} bytes")
