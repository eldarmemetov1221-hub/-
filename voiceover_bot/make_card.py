"""Карточка вопроса для blog3d.py: «Вопрос N», картинка с сайта, текст вопроса, варианты в рамках.

Запуск:  python make_card.py БИЛЕТ ВОПРОС картинка.jpg out.png
Текст вопроса и вариантов берётся из pdd800.json, строки переносятся по ширине карточки.
Без картинки (вопрос без рисунка) передайте "-" вместо пути.
Необязательный 5-й аргумент - порядок вариантов как на присланной картинке, например 1,3,2.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = "/usr/share/fonts/truetype/dejavu/"
W, PAD = 1280, 40


def wrap(d, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=font) > width:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def make(bilet, n, img_path, out, order=None):
    q = next(x for x in json.load(open(os.path.join(HERE, "pdd800.json"), encoding="utf-8")) if x["bilet"] == bilet and x["n"] == n)
    if order:
        q = dict(q, options=[q["options"][i - 1] for i in order])
    B = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 54); Q = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 44)
    N = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 52); T = ImageFont.truetype(F + "DejaVuSans.ttf", 40)
    d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    iw = W - 2 * PAD
    img = None
    if img_path and img_path != "-":
        img = Image.open(img_path).convert("RGB"); ih = int(img.height * iw / img.width); img = img.resize((iw, ih), Image.LANCZOS)
    ql = wrap(d0, q["q"], Q, iw)
    items = [wrap(d0, o, T, iw - 130 - 30) for o in q["options"]]
    H = PAD + 90 + (ih + 30 if img else 0) + len(ql) * 58 + 20 + sum(len(i) * 52 + 58 + 20 for i in items) + 20
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    d.text((PAD, PAD), f"Вопрос {n}", font=B, fill="black"); y = PAD + 90
    if img:
        m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, iw, ih), radius=36, fill=255)
        c.paste(img, (PAD, y), m); y += ih + 30
    for l in ql:
        d.text((PAD, y), l, font=Q, fill="black"); y += 58
    y += 20
    for i, lines in enumerate(items, 1):
        hh = len(lines) * 52 + 58
        d.rounded_rectangle((PAD, y, W - PAD, y + hh), radius=28, outline="#dcdcdc", width=3, fill="white")
        d.text((PAD + 42, y + (hh - 60) // 2), f"{i}.", font=N, fill="black")
        for k, l in enumerate(lines):
            d.text((PAD + 130, y + 26 + k * 52), l, font=T, fill="black")
        y += hh + 20
    c.save(out)
    ok = q["options"].index(q["correct"]) + 1 if q.get("correct") in q["options"] else None
    print(out, c.size, "правильный:", ok)
    return q


if __name__ == "__main__":
    make(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4],
         [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None)
