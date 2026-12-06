# -*- coding: utf-8 -*-
"""T01 杂志封面 · 三种构图（3:4 母版 1080x1440）

用法：
    python cover_t01.py --photo 素材/原始/xxx.jpg --out 素材/成品/T01
不给 --photo 时使用占位图（仅用于版式调试）。

设计约束：
- 品牌色：炭灰 CARBON / 品牌红 RED / 银白 SILVER，荧光黄 YELLOW 只做功能强调
- 杂志式排版：出血大图 + 刊头 + 细线 + 小字 metadata，不做广告海报式堆叠
- 文字不超过三级：刊头 / 主标题 / 说明
"""
import argparse
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1440
# 车会美品牌色板 V1.0（2026-12）
CARBON = (36, 39, 43)      # #24272B 炭灰：标题背景、主视觉
RED = (179, 43, 50)        # #B32B32 品牌红：品牌识别、强调线
SILVER = (245, 245, 245)   # #F5F5F5 银白：正文、留白
METAL = (167, 173, 180)    # #A7ADB4 金属灰：辅助文字、线条
YELLOW = (245, 208, 0)     # #F5D000 强调黄：参数/价格/重点知识
WHITE = (255, 255, 255)

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '03_视觉模板', 'fonts')
BOLD = os.path.join(FONT_DIR, 'NotoSansSC-Bold.otf')
REG = os.path.join(FONT_DIR, 'NotoSansSC-Regular.otf')


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_cover(img, w, h):
    """等比缩放并居中裁切，铺满 w×h（不拉伸）"""
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - w) // 2, (nh - h) // 2
    return img.crop((left, top, left + w, top + h))


def contain(img, w, h):
    """等比缩放放进 w×h（不裁切），返回图像和实际尺寸"""
    iw, ih = img.size
    scale = min(w / iw, h / ih)
    nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
    return img.resize((nw, nh), Image.LANCZOS)


def wrap(text, fnt, max_w, draw):
    lines, cur = [], ''
    for ch in text:
        if ch == '\n':
            lines.append(cur); cur = ''; continue
        if draw.textlength(cur + ch, font=fnt) <= max_w:
            cur += ch
        else:
            lines.append(cur); cur = ch
    if cur:
        lines.append(cur)
    return lines


def block(draw, text, fnt, x, y, max_w, fill, gap=1.25, align='left'):
    lh = int(fnt.size * gap)
    for i, line in enumerate(wrap(text, fnt, max_w, draw)):
        w = draw.textlength(line, font=fnt)
        dx = x if align == 'left' else x - w if align == 'right' else x - w / 2
        draw.text((dx, y + i * lh), line, font=fnt, fill=fill)
    return y + len(wrap(text, fnt, max_w, draw)) * lh


def placeholder(w=W, h=H):
    base = Image.new('RGB', (w, h), (60, 64, 70))
    d = ImageDraw.Draw(base)
    for y in range(h):
        t = y / h
        c = tuple(int(74 - 44 * t + 4 * ((x % 7) - 3)) for x in (0,))
        d.line([(0, y), (w, y)], fill=(int(74 - 44 * t), int(78 - 46 * t), int(86 - 48 * t)))
    for i in range(-h, w, 90):
        d.line([(i, h), (i + h, 0)], fill=(90, 95, 102), width=1)
    f1 = font(BOLD, 56)
    f2 = font(REG, 30)
    txt = '实拍照片占位'
    tw = d.textlength(txt, font=f1)
    d.text(((w - tw) / 2, h / 2 - 70), txt, font=f1, fill=(235, 238, 242))
    sub = '替换为真实照片后重新生成 · 1080 × 1440'
    sw = d.textlength(sub, font=f2)
    d.text(((w - sw) / 2, h / 2 + 10), sub, font=f2, fill=(190, 196, 204))
    return base


# ---------------- 构图 A：全图出血 + 底部渐变 + 大标题 ----------------
def cover_a(photo, title, subtitle, out):
    base = fit_cover(photo, W, H).convert('RGB')
    # 底部渐变（从 y=760 到 H）
    overlay = Image.new('L', (1, H), 0)
    for y in range(760, H):
        overlay.putpixel((0, y), int(235 * ((y - 760) / (H - 760)) ** 1.35))
    overlay = overlay.resize((W, H))
    dark = Image.new('RGB', (W, H), CARBON)
    base = Image.composite(dark, base, overlay)
    d = ImageDraw.Draw(base)

    m = 80
    f_kicker, f_title, f_sub, f_tag = font(REG, 26), font(BOLD, 92), font(REG, 34), font(REG, 24)

    # 刊头
    d.text((m, 70), '车会美汽车装饰', font=f_kicker, fill=SILVER)
    kicker_w = d.textlength('车会美汽车装饰', font=f_kicker)
    d.line([(m, 118), (m + kicker_w, 118)], fill=RED, width=3)

    # 主标题（最多两行）
    y = block(d, title, f_title, m, 880, W - m * 2, WHITE, gap=1.18)
    # 荧光黄功能线
    d.rectangle([m, y + 22, m + 96, y + 30], fill=YELLOW)
    y2 = block(d, subtitle, f_sub, m, y + 56, W - m * 2, (215, 219, 225))

    # 角标
    d.text((m, H - 76), '车会美汽车装饰 · 东莞', font=f_tag, fill=(198, 203, 210))
    d.text((W - m - d.textlength('T01', font=f_tag), H - 76), 'T01', font=f_tag, fill=(150, 156, 164))

    base.save(out, quality=95, subsampling=1)
    return out


# ---------------- 构图 B：上下分栏（上文字 / 下图） ----------------
def cover_b(photo, title, subtitle, out):
    base = Image.new('RGB', (W, H), CARBON)
    d = ImageDraw.Draw(base)
    m = 80
    f_kicker, f_title, f_sub, f_tag = font(REG, 24), font(BOLD, 84), font(REG, 32), font(REG, 24)

    d.text((m, 80), '车会美汽车装饰  |  汽车贴膜 · 蓄电池', font=f_kicker, fill=(176, 182, 190))
    d.line([(m, 128), (W - m, 128)], fill=(64, 69, 76), width=2)

    d.rectangle([m, 186, m + 8, 186 + 150], fill=RED)
    y = block(d, title, f_title, m + 40, 178, W - m * 2 - 40, WHITE, gap=1.2)
    block(d, subtitle, f_sub, m + 40, y + 26, W - m * 2 - 40, (198, 204, 212))

    # 图片区
    top = 560
    ph = fit_cover(photo, W, H - top).convert('RGB')
    base.paste(ph, (0, top))
    # 图片上沿细黄线
    d.rectangle([0, top, W, top + 4], fill=YELLOW)

    d.text((m, H - 68), '车会美汽车装饰 · 东莞', font=f_tag, fill=SILVER)
    d.text((W - m - d.textlength('T01', font=f_tag), H - 68), 'T01', font=f_tag, fill=(150, 156, 164))
    base.save(out, quality=95, subsampling=1)
    return out


# ---------------- 构图 C：画册式（留白 + 居中图 + 下方标题） ----------------
def cover_c(photo, title, subtitle, out):
    base = Image.new('RGB', (W, H), SILVER)
    d = ImageDraw.Draw(base)
    m = 90
    f_kicker, f_title, f_sub, f_tag = font(REG, 24), font(BOLD, 68), font(REG, 30), font(REG, 22)

    d.text((m, 70), '车会美汽车装饰', font=f_kicker, fill=CARBON)
    d.text((W - m - d.textlength('汽车贴膜 · 蓄电池', font=f_kicker), 70), '汽车贴膜 · 蓄电池', font=f_kicker, fill=(110, 116, 124))

    # 图片
    box_w, box_h = W - m * 2, 860
    ph = contain(photo, box_w, box_h).convert('RGB')
    x = (W - ph.width) // 2
    y = 150
    base.paste(ph, (x, y))
    d.rectangle([x, y, x + ph.width, y + ph.height], outline=(205, 209, 214), width=2)

    ty = y + ph.height + 48
    d.rectangle([m, ty, m + 64, ty + 6], fill=RED)
    ty2 = block(d, title, f_title, m, ty + 28, W - m * 2, CARBON, gap=1.22)
    block(d, subtitle, f_sub, m, ty2 + 18, W - m * 2, (86, 92, 100))

    d.line([(m, H - 92), (W - m, H - 92)], fill=(198, 203, 209), width=1)
    d.text((m, H - 72), '车会美汽车装饰 · 东莞', font=f_tag, fill=(70, 76, 84))
    d.text((W - m - d.textlength('T01', font=f_tag), H - 72), 'T01', font=f_tag, fill=(150, 156, 164))
    base.save(out, quality=95, subsampling=1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--photo', default=None)
    ap.add_argument('--out', default='05_待审核成品/T01样张')
    ap.add_argument('--title', default='汽车贴膜\n真的越贵越好吗？')
    ap.add_argument('--subtitle', default='拆解膜料、工时与质保，教你判断钱花在哪')
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outdir = args.out if os.path.isabs(args.out) else os.path.join(root, args.out)
    os.makedirs(outdir, exist_ok=True)

    photo = Image.open(args.photo) if args.photo else placeholder()
    outs = []
    outs.append(cover_a(photo, args.title, args.subtitle, os.path.join(outdir, 'T01_A_出血大标题.png')))
    outs.append(cover_b(photo, args.title, args.subtitle, os.path.join(outdir, 'T01_B_上下分栏.png')))
    outs.append(cover_c(photo, args.title, args.subtitle, os.path.join(outdir, 'T01_C_画册留白.png')))
    for o in outs:
        print(os.path.relpath(o, root))


if __name__ == '__main__':
    main()
