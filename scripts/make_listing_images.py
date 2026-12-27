# -*- coding: utf-8 -*-
"""
闲鱼上架配图生成器（配置驱动 / 可复用）

用法:
    python make_listing_images.py --config config/example.config.json --out 上架配图

只对你自己的真实实拍做调色、裁切、排版与文字标注，不生成伪造商品图。
依赖: Pillow  (pip install pillow)
"""
import argparse
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

# ---------- 主题预设 ----------
THEMES = {
    "forest": {"primary": "#265230", "mid": "#4A7A42", "accent": "#D69E42",
               "cream": "#F7F3E8", "soft1": "#E2ECDF", "soft2": "#F2E8D4",
               "price": "#B04A2E", "warn": "#A85C1E", "ink": "#263024"},
    "berry":  {"primary": "#332B47", "mid": "#5C4C78", "accent": "#B98A4B",
               "cream": "#F7F3EC", "soft1": "#E8E2F0", "soft2": "#F2E8D8",
               "price": "#A34A3C", "warn": "#A05B22", "ink": "#2B2635"},
    "earth":  {"primary": "#5B4330", "mid": "#8A6B4B", "accent": "#C0853B",
               "cream": "#F7F2E7", "soft1": "#EDE2D0", "soft2": "#F3E6CF",
               "price": "#B04A2E", "warn": "#A05B22", "ink": "#302820"},
}

W, H = 1080, 1440


def detect_font(bold=False):
    """跨平台中文字体探测：Windows / macOS / Linux，找不到则回退默认字体。"""
    candidates_bd = [
        r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf",
        "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ]
    candidates_rg = [
        r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc",
        "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ]
    for p in (candidates_bd if bold else candidates_rg):
        if os.path.exists(p):
            return p
    return None


FONT_BD = detect_font(True)
FONT_RG = detect_font(False)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(path, size):
    try:
        return ImageFont.truetype(path, size) if path else ImageFont.load_default()
    except OSError:
        return ImageFont.load_default()


def enhance(im, strength=1.0):
    """轻微美化，保持真实，不失真。"""
    if strength <= 0:
        return im
    im = ImageEnhance.Contrast(im).enhance(1 + 0.08 * strength)
    im = ImageEnhance.Color(im).enhance(1 + 0.10 * strength)
    im = ImageEnhance.Brightness(im).enhance(1 + 0.03 * strength)
    im = ImageEnhance.Sharpness(im).enhance(1 + 0.15 * strength)
    return im


def cover(im, tw, th):
    w, h = im.size
    s = max(tw / w, th / h)
    nw, nh = int(w * s), int(h * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - tw) // 2, (nh - th) // 2
    return im.crop((l, t, l + tw, t + th))


def rounded(im, radius):
    im = im.convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0], im.size[1]), radius=radius, fill=255)
    im.putalpha(mask)
    return im


def gradient_overlay(size, color, top_alpha=0, bottom_alpha=200):
    w, h = size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for y in range(h):
        a = int(top_alpha + (bottom_alpha - top_alpha) * (y / max(1, h - 1)))
        d.line((0, y, w, y), fill=(color[0], color[1], color[2], a))
    return layer


def wrap_text(draw, text, fnt, max_w):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        test = cur + ch
        if draw.textlength(test, font=fnt) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, text, fnt, x, y, max_w, fill, line_gap=10):
    for ln in wrap_text(draw, text, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += fnt.size + line_gap
    return y


def pill(draw, xy, text, fnt, bg, fg, pad_x=24, pad_y=14, radius=36):
    x, y = xy
    tw = draw.textlength(text, font=fnt)
    bw, bh = tw + pad_x * 2, fnt.size + pad_y * 2
    draw.rounded_rectangle((x, y, x + bw, y + bh), radius=radius, fill=bg)
    draw.text((x + pad_x, y + pad_y - 2), text, font=fnt, fill=fg)
    return bw, bh


def load_img(root, rel):
    p = rel if os.path.isabs(rel) else os.path.join(root, rel)
    return Image.open(p).convert("RGB")


def base_canvas(t):
    im = Image.new("RGB", (W, H), rgb(t["cream"]))
    ImageDraw.Draw(im).rectangle((0, 0, W, 18), fill=rgb(t["primary"]))
    return im, ImageDraw.Draw(im)


def slide_cover(s, root, t, enhance_level):
    bg = enhance(load_img(root, s["image"]), enhance_level)
    bg = cover(bg, W, H).convert("RGBA")
    bg.alpha_composite(gradient_overlay((W, 600), rgb(t["primary"]), 230, 0), (0, 0))
    bg.alpha_composite(gradient_overlay((W, 380), rgb(t["primary"]), 0, 235), (0, H - 380))
    d = ImageDraw.Draw(bg)
    if s.get("badge"):
        pill(d, (54, 48), s["badge"], font(FONT_BD, 30), rgb(t["accent"]), (255, 255, 255), 22, 10, 30)
    d.text((54, 130), s["title"], font=font(FONT_BD, s.get("title_size", 80)), fill=(255, 255, 255))
    d.text((54, 245), s["subtitle"], font=font(FONT_BD, 52), fill=(240, 236, 218))
    d.rectangle((54, 335, 174, 341), fill=rgb(t["accent"]))
    if s.get("line"):
        d.text((54, 365), s["line"], font=font(FONT_RG, 34), fill=(235, 235, 225))
    x, y = 54, H - 300
    for tag in s.get("tags", []):
        bw, _ = pill(d, (x, y), tag, font(FONT_BD, 34), (255, 255, 255), rgb(t["primary"]), 24, 14, 36)
        x += bw + 16
    if s.get("footer"):
        d.text((54, H - 180), s["footer"], font=font(FONT_RG, 30), fill=(240, 238, 228))
    if s.get("price_line"):
        d.text((54, H - 120), s["price_line"], font=font(FONT_RG, 28), fill=(224, 216, 194))
    return bg.convert("RGB")


def slide_compare(s, root, t, enhance_level):
    im, d = base_canvas(t)
    d.text((54, 56), s["title"], font=font(FONT_BD, 58), fill=rgb(t["primary"]))
    d.text((54, 140), s["subtitle"], font=font(FONT_RG, 34), fill=rgb(t["mid"]))
    left = enhance(load_img(root, s["left_image"]), enhance_level)
    right = enhance(load_img(root, s["right_image"]), enhance_level)
    cw = (W - 108 - 24) // 2
    for i, pic in enumerate((left, right)):
        x = 54 + i * (cw + 24)
        pic = cover(pic, cw, 560)
        im.paste(rounded(pic, 24), (x, 210), rounded(pic, 24))
        d = ImageDraw.Draw(im)
        d.text((x + 12, 785), s["left_label" if i == 0 else "right_label"], font=font(FONT_BD, 34), fill=rgb(t["primary"]))
    y = 860
    cards = [("left_card_title", "left_card_body", "soft1"), ("right_card_title", "right_card_body", "soft2")]
    for a, b, key in cards:
        d.rounded_rectangle((54, y, W - 54, y + 170), radius=22, fill=rgb(t[key]))
        d.text((82, y + 20), s[a], font=font(FONT_BD, 34), fill=rgb(t["primary"]))
        draw_wrapped(d, s[b], font(FONT_RG, 27), 82, y + 72, W - 164, rgb(t["ink"]), 6)
        y += 190
    if s.get("note"):
        d.rounded_rectangle((54, y + 10, W - 54, y + 160), radius=20, fill=rgb(t["cream"]), outline=rgb(t["accent"]), width=3)
        draw_wrapped(d, s["note"], font(FONT_RG, 27), 82, y + 34, W - 164, rgb(t["warn"]), 8)
    return im


def slide_feature(s, root, t, enhance_level):
    im, d = base_canvas(t)
    d.text((54, 56), s["title"], font=font(FONT_BD, 62), fill=rgb(t["primary"]))
    d.text((54, 140), s["subtitle"], font=font(FONT_RG, 34), fill=rgb(t["mid"]))
    photo = enhance(load_img(root, s["image"]), enhance_level)
    photo = cover(photo, W - 108, 680)
    im.paste(rounded(photo, 28), (54, 215), rounded(photo, 28))
    d = ImageDraw.Draw(im)
    y = 935
    for i, (title, sub) in enumerate(s["items"], 1):
        d.rounded_rectangle((54, y, 132, y + 74), radius=18, fill=rgb(t["mid"]))
        d.text((66, y + 12), f"{i:02d}", font=font(FONT_BD, 38), fill=(255, 255, 255))
        d.text((154, y - 2), title, font=font(FONT_BD, 36), fill=rgb(t["ink"]))
        d.text((154, y + 46), sub, font=font(FONT_RG, 26), fill=(96, 96, 88))
        y += 108
    return im


def slide_usage(s, root, t, enhance_level):
    im, d = base_canvas(t)
    d.text((54, 56), s["title"], font=font(FONT_BD, 60), fill=rgb(t["primary"]))
    d.text((54, 140), s["subtitle"], font=font(FONT_RG, 34), fill=rgb(t["mid"]))
    y = 225
    for num, title, body in s["steps"]:
        d.rounded_rectangle((54, y, W - 54, y + 285), radius=26, fill=(255, 255, 255), outline=(226, 228, 220), width=2)
        d.rounded_rectangle((82, y + 26, 168, y + 112), radius=18, fill=rgb(t["mid"]))
        d.text((100, y + 36), num, font=font(FONT_BD, 52), fill=(255, 255, 255))
        d.text((196, y + 34), title, font=font(FONT_BD, 44), fill=rgb(t["primary"]))
        draw_wrapped(d, body, font(FONT_RG, 29), 196, y + 108, W - 274, rgb(t["ink"]), 10)
        y += 308
    if s.get("tip_title"):
        d.rounded_rectangle((54, 1190, W - 54, 1375), radius=22, fill=rgb(t["soft1"]))
        d.text((82, 1210), s["tip_title"], font=font(FONT_BD, 34), fill=rgb(t["primary"]))
        draw_wrapped(d, s["tip_body"], font(FONT_RG, 27), 82, 1262, W - 164, rgb(t["ink"]), 6)
    return im


def slide_spec(s, root, t, enhance_level):
    im, d = base_canvas(t)
    d.text((54, 56), s["title"], font=font(FONT_BD, 62), fill=rgb(t["primary"]))
    d.text((54, 140), s["subtitle"], font=font(FONT_RG, 34), fill=rgb(t["mid"]))
    # 规格卡：高度随行数自适应
    spec_lines = s["spec_lines"]
    spec_size = 42 if len(spec_lines) <= 2 else 38
    spec_gap = 66 if len(spec_lines) <= 2 else 58
    c1_top = 225
    c1_bot = c1_top + 95 + len(spec_lines) * spec_gap
    d.rounded_rectangle((54, c1_top, W - 54, c1_bot), radius=28, fill=rgb(t["primary"]))
    d.text((90, c1_top + 30), s["spec_label"], font=font(FONT_BD, 38), fill=(214, 228, 210))
    y = c1_top + 96
    for ln in spec_lines:
        d.text((90, y), ln, font=font(FONT_BD, spec_size), fill=(255, 255, 255))
        y += spec_gap
    # 价格卡
    c2_top = c1_bot + 36
    c2_bot = c2_top + 110 + len(s["price_lines"]) * 84
    d.rounded_rectangle((54, c2_top, W - 54, c2_bot), radius=28, fill=(255, 255, 255), outline=(226, 228, 220), width=2)
    d.text((90, c2_top + 30), s["price_label"], font=font(FONT_BD, 38), fill=rgb(t["primary"]))
    y = c2_top + 102
    for ln in s["price_lines"]:
        d.text((90, y), ln, font=font(FONT_BD, 52), fill=rgb(t["price"]))
        y += 84
    # 运费卡
    c3_top = c2_bot + 36
    c3_bot = c3_top + 96 + len(s["ship_lines"].split("\n")) * 42
    c3_bot = min(c3_bot, H - 120)
    d.rounded_rectangle((54, c3_top, W - 54, c3_bot), radius=28, fill=rgb(t["soft2"]))
    d.text((90, c3_top + 28), s["ship_label"], font=font(FONT_BD, 38), fill=rgb(t["mid"]))
    draw_wrapped(d, s["ship_lines"], font(FONT_RG, 29), 90, c3_top + 96, W - 180, rgb(t["ink"]), 10)
    if s.get("footer"):
        d.text((54, H - 92), s["footer"], font=font(FONT_RG, 26), fill=rgb(t["mid"]))
    return im


SLIDE_FUNCS = {"cover": slide_cover, "compare": slide_compare, "feature": slide_feature,
               "usage": slide_usage, "spec": slide_spec}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="配置文件路径(json)")
    ap.add_argument("--out", default="上架配图", help="输出目录")
    args = ap.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    cfg_dir = os.path.dirname(os.path.abspath(args.config))
    root = cfg.get("image_root", ".")
    # 相对路径一律基于配置文件所在目录解析，保证在任意 cwd 下都能运行
    if not os.path.isabs(root):
        root = os.path.normpath(os.path.join(cfg_dir, root))
    t = THEMES.get(cfg.get("theme", "forest"), THEMES["forest"])
    if cfg.get("colors"):
        t = dict(t)
        t.update({k: v for k, v in cfg["colors"].items() if k in THEMES["forest"]})
    enh = cfg.get("enhance", 1.0)
    os.makedirs(args.out, exist_ok=True)

    for i, s in enumerate(cfg["slides"], 1):
        fn = SLIDE_FUNCS[s["type"]]
        name = s.get("name", s["type"])
        im = fn(s, root, t, enh)
        out = os.path.join(args.out, f"闲鱼图{i}_{name}.png")
        im.save(out, "PNG")
        print("SAVED", out)


if __name__ == "__main__":
    main()
