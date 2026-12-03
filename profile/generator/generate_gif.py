from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, math, os, random

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
with open(os.path.join(ROOT, "data.json"), encoding="utf-8") as f:
    DATA = json.load(f)

CFG = DATA.get("animation", {})
W, H = int(CFG.get("width", 1920)), int(CFG.get("height", 1000))
FPS = int(CFG.get("fps", 24))
SECONDS = float(CFG.get("duration_seconds", 8))
N = FPS * int(SECONDS)
COLS = int(CFG.get("columns", 104))
CELL = W / COLS
DURATION_MS = round(1000 / FPS)
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
CJK_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
CJK_BOLD_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
RAIN_FONTS = {size: ImageFont.truetype(CJK_PATH, size) for size in (12, 14, 16, 18)}
SMALL = ImageFont.truetype(CJK_PATH, 16)
LABEL = ImageFont.truetype(CJK_PATH, 21)
NAME = ImageFont.truetype(BOLD_PATH, 82)
SUB = ImageFont.truetype(CJK_BOLD_PATH, 21)
OUT = os.path.join(ROOT, "profile-animated.gif")

rng = random.Random(20261128)
glyphs = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜ"
streams = []
for i in range(COLS):
    streams.append({
        "x": int(i * CELL + CELL * .16),
        "start": rng.uniform(-H, H),
        "cycles": rng.choice([1, 1, 2, 2, 3]),
        "font_size": rng.choice([12, 14, 16, 18]),
        "brightness": rng.uniform(0.62, 1.0),
        "length": rng.randint(12, 28),
        "glyphs": [rng.choice(glyphs) for _ in range(42)]
    })

# Soft evergreen background with a subtle vignette; avoid pure black and neon green.
base = Image.new("RGB", (W, H))
px = base.load()
for y in range(H):
    vy = abs(y - H / 2) / (H / 2)
    for x in range(W):
        vx = abs(x - W / 2) / (W / 2)
        shade = 1 - .22 * max(vx, vy)
        px[x, y] = (int(5 * shade), int(7 * shade), int(6 * shade))
base = base.convert("RGBA")

# Very faint technical grid and edge framing.
grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(grid)
for x in range(0, W, 64):
    gd.line((x, 0, x, H), fill=(92, 145, 111, 13), width=1)
for y in range(0, H, 64):
    gd.line((0, y, W, y), fill=(0, 120, 62, 16), width=1)
gd.rounded_rectangle((26, 26, W-26, H-26), radius=14, outline=(112, 173, 132, 95), width=2)
base = Image.alpha_composite(base, grid)

# Fine monochrome display grain and faint scanlines, generated once so they do not flicker.
grain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
grain_draw = ImageDraw.Draw(grain)
for _ in range((W * H) // 420):
    gx, gy = rng.randrange(W), rng.randrange(H)
    level = rng.choice([95, 125, 150, 175])
    grain_draw.point((gx, gy), fill=(level, level + 3, level + 1, rng.randint(5, 13)))
for gy in range(3, H, 5):
    grain_draw.line((0, gy, W, gy), fill=(135, 143, 138, 7), width=1)
base = Image.alpha_composite(base, grain)

frames = []
for frame_no in range(N):
    t = frame_no / FPS
    frame = base.copy()
    rain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rain)

    for s in streams:
        step = int(s["font_size"] * 1.55)
        travel = H + s["length"] * step
        head = (s["start"] + travel * s["cycles"] * frame_no / N) % travel - s["length"] * step
        rain_font = RAIN_FONTS[s["font_size"]]
        for j in range(s["length"]):
            y = head - j * step
            if -28 < y < H + 20:
                glyph_shift = (frame_no * len(s["glyphs"])) // N
                glyph = s["glyphs"][(j + glyph_shift) % len(s["glyphs"])]
                fade = 1 - j / s["length"]
                alpha = int(18 + 205 * fade * s["brightness"])
                if j == 0:
                    color = (205, 255, 222, int(225 + 30 * s["brightness"]))
                else:
                    green = int(55 + 190 * fade * s["brightness"])
                    blue = int(62 + 105 * fade * s["brightness"])
                    color = (int(8 + 18 * fade * s["brightness"]), green, blue, alpha)
                rd.text((s["x"], y), glyph, font=rain_font, fill=color)

    # Slight glow on the rain, then crisp glyphs above it.
    frame = Image.alpha_composite(frame, rain.filter(ImageFilter.GaussianBlur(4)))
    frame = Image.alpha_composite(frame, rain)

    # Central translucent glass panel keeps the identity readable while rain remains visible.
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    panel_box = (W*.105, H*.265, W*.895, H*.735)
    pd.rounded_rectangle(panel_box, radius=26, fill=(2, 6, 4, 220), outline=(112, 173, 132, 125), width=2)

    # Animated small status points, restrained and functional.
    pulse = int(130 + 100 * (0.5 + 0.5 * math.sin(2 * math.pi * frame_no / FPS)))
    pd.ellipse((W*.135, H*.315, W*.135+12, H*.315+12), fill=(0, 230, 118, pulse))
    pd.text((W*.15, H*.303), "[ LYC6 // PERSONAL_PROFILE ]", font=SMALL, fill=(158, 211, 171, 255))
    pd.text((W*.14, H*.405), DATA.get("identity", {}).get("name", "YICONG LI"), font=NAME, fill=(232, 255, 240, 255))
    pd.line((W*.14, H*.535, W*.54, H*.535), fill=(119, 190, 143, 230), width=4)
    # Terminal-style personal introduction: each line types in, then remains visible.
    intro_lines = [
        "BOOT: 城市工程 / 地理数据",
        "MODULE: GIS / DIGITAL SYSTEMS",
        "IDENTITY: YICONG LI // ONLINE"
    ]
    elapsed = max(0.0, frame_no / FPS - 0.45)
    cursor_on = (frame_no // max(1, FPS // 2)) % 2 == 0
    line_y = [H*.565, H*.610, H*.655]
    for idx, line in enumerate(intro_lines):
        before = sum(len(item) / 14.0 + 0.34 for item in intro_lines[:idx])
        typing_time = max(0.0, elapsed - before)
        visible_count = min(len(line), int(typing_time * 14.0))
        if visible_count > 0:
            shown = line[:visible_count]
            if visible_count < len(line) and cursor_on:
                shown += "_"
            pd.text((W*.14, line_y[idx]), shown, font=SMALL, fill=(125, 255, 170, 255))
    pd.text((W*.14, H*.700), "HTTPS://WWW.LYC6.COM", font=LABEL, fill=(0, 230, 118, 255))
    pd.text((W*.86, H*.305), "在线", font=SMALL, fill=(158, 211, 171, 220), anchor="ra")
    pd.text((W*.86, H*.700), "PROFILE  //  GITHUB", font=SMALL, fill=(116, 153, 126, 230), anchor="ra")
    frame = Image.alpha_composite(frame, panel)
    frames.append(frame.convert("RGB"))

# Shared palette prevents color pumping between frames.
palette = frames[0].quantize(colors=96, method=Image.Quantize.MEDIANCUT)
frames = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=DURATION_MS,
               loop=0, optimize=True, disposal=2)
print(f"Generated {OUT}: {W}x{H}, {N} frames at {FPS} FPS, {os.path.getsize(OUT)} bytes")
