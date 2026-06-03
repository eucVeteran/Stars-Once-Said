"""Генерация картинок бота: баннер приветствия и квадратная аватарка.

Запуск (нужен Pillow — он НЕ требуется для работы бота, только для генерации):

    pip install pillow
    python scripts/make_assets.py

Создаёт:
    assets/welcome.png  — баннер для приветственного сообщения (1280x720)
    assets/avatar.png   — аватарка бота для @BotFather (640x640)
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

# Палитра «звёздной ночи».
TOP = (11, 16, 38)        # глубокий тёмно-синий
BOTTOM = (43, 27, 77)     # фиолетовый
ACCENT = (255, 214, 102)  # золотой (звёзды/акцент)

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Futura.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def vertical_gradient(w: int, h: int, top, bottom) -> Image.Image:
    base = Image.new("RGB", (w, h), top)
    draw = ImageDraw.Draw(base)
    for y in range(h):
        k = y / max(h - 1, 1)
        r = int(top[0] + (bottom[0] - top[0]) * k)
        g = int(top[1] + (bottom[1] - top[1]) * k)
        b = int(top[2] + (bottom[2] - top[2]) * k)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return base


def star_points(cx, cy, outer, inner, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        r = outer if i % 2 == 0 else inner
        a = rot + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def sprinkle_stars(img: Image.Image, count: int, seed: int) -> None:
    rnd = random.Random(seed)
    w, h = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    for _ in range(count):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        radius = rnd.choice([1, 1, 1, 2, 2, 3])
        alpha = rnd.randint(120, 255)
        draw.ellipse(
            [x - radius, y - radius, x + radius, y + radius],
            fill=(255, 255, 255, alpha),
        )
    # Несколько крупных золотых «сияющих» звёзд.
    for _ in range(count // 18):
        cx, cy = rnd.randint(0, w), rnd.randint(0, h)
        s = rnd.randint(8, 16)
        draw.polygon(
            star_points(cx, cy, s, s * 0.42),
            fill=(ACCENT[0], ACCENT[1], ACCENT[2], rnd.randint(140, 220)),
        )


def draw_centered(draw, text, font, cx, y, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return bbox[3] - bbox[1]


def make_welcome() -> str:
    W, H = 1280, 720
    img = vertical_gradient(W, H, TOP, BOTTOM)
    sprinkle_stars(img, 320, seed=7)
    draw = ImageDraw.Draw(img, "RGBA")

    # Крупная золотая звезда-логотип по центру сверху.
    cx = W / 2
    draw.polygon(star_points(cx, 210, 78, 33), fill=ACCENT)
    draw.polygon(star_points(cx, 210, 78, 33), outline=(255, 255, 255, 90))

    title = load_font(96)
    subtitle = load_font(40)

    draw_centered(draw, "Stars Once Said", title, cx, 320, (255, 255, 255))
    draw_centered(
        draw,
        "Anonymous messages  ·  Анонимные сообщения",
        subtitle,
        cx,
        450,
        (210, 205, 235),
    )
    # Три маленькие золотые звёздочки-разделитель (рисуем, а не глифом).
    for dx in (-70, 0, 70):
        draw.polygon(star_points(cx + dx, 565, 16, 7), fill=ACCENT)

    path = os.path.join(ASSETS, "welcome.png")
    img.save(path, "PNG")
    return path


def make_avatar() -> str:
    S = 640
    img = vertical_gradient(S, S, TOP, BOTTOM)
    sprinkle_stars(img, 120, seed=3)
    draw = ImageDraw.Draw(img, "RGBA")
    cx = cy = S / 2
    # Большая золотая звезда по центру с мягким ореолом.
    draw.ellipse([cx - 230, cy - 230, cx + 230, cy + 230], fill=(255, 214, 102, 28))
    draw.polygon(star_points(cx, cy - 10, 190, 80), fill=ACCENT)
    draw.polygon(star_points(cx, cy - 10, 190, 80), outline=(255, 255, 255, 120))

    path = os.path.join(ASSETS, "avatar.png")
    img.save(path, "PNG")
    return path


def main() -> None:
    os.makedirs(ASSETS, exist_ok=True)
    print("created:", make_welcome())
    print("created:", make_avatar())


if __name__ == "__main__":
    main()
