# 홈 화면 바로가기 그림(앱 아이콘)을 그린다: 대대 천 + 3쿠션 길 + 공 세 개. 실행: python make_icon.py
import os
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); N = 2048
def ball(d, im, x, y, r, col):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((x - r + 22, y - r + 34, x + r + 22, y + r + 34), fill=(0, 0, 0, 120)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(im); d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    dark = Image.new('RGBA', im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dark); dd.ellipse((x - r, y - r, x + r, y + r), fill=(0, 0, 0, 70)); dd.ellipse((x - r * 1.25, y - r * 1.35, x + r * 0.75, y + r * 0.65), fill=(0, 0, 0, 0)); im.alpha_composite(dark.filter(ImageFilter.GaussianBlur(18)))
    hl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse((x - r * 0.55, y - r * 0.62, x - r * 0.05, y - r * 0.18), fill=(255, 255, 255, 170)); im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(20)))
im = Image.new('RGBA', (N, N), (36, 22, 12, 255)); d = ImageDraw.Draw(im)
for i in range(N): d.line((0, i, N, i), fill=(48 - i * 22 // N, 30 - i * 14 // N, 17 - i * 8 // N, 255))          # 나무 레일
m = 250; d.rectangle((m - 46, m - 46, N - m + 46, N - m + 46), fill=(24, 62, 96, 255))                               # 쿠션
cl = Image.new('RGBA', (N, N), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl); cd.rectangle((m, m, N - m, N - m), fill=(46, 116, 170, 255)); im.alpha_composite(cl)
vg = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ImageDraw.Draw(vg).rectangle((m, m, N - m, N - m), fill=(10, 30, 60, 90)); mk = Image.new('L', (N, N), 0); ImageDraw.Draw(mk).ellipse((m - 100, m - 100, N - m + 100, N - m + 100), fill=255)
vg.putalpha(Image.composite(Image.new('L', (N, N), 0), vg.getchannel('A'), mk.filter(ImageFilter.GaussianBlur(160)))); im.alpha_composite(vg)
d = ImageDraw.Draw(im)
for k in range(1, 4):                                                                                              # 포인트
    p = m + (N - 2 * m) * k / 4
    for x, y in ((p, 120), (p, N - 120), (120, p), (N - 120, p)): d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(240, 234, 216, 255))
a, b = m + 40, N - m - 40                                                                                          # 3쿠션 길: 수구 → 위 → 왼쪽 → 아래 → 노란 공
path = [(1380, 1330), (980, a), (a, 900), (760, b), (1420, 1560)]
d.line(path, fill=(255, 255, 255, 235), width=30, joint='curve')
for x, y in path[1:4]: d.ellipse((x - 44, y - 44, x + 44, y + 44), fill=(120, 226, 160, 255))
ball(d, im, 1380, 1330, 150, (246, 243, 234, 255)); ball(d, im, 1480, 1590, 150, (242, 196, 30, 255)); ball(d, im, 1540, 690, 150, (214, 52, 40, 255))
im = im.convert('RGB')
for size, name in ((512, 'icon-512.png'), (192, 'icon-192.png'), (180, 'apple-touch-icon.png'), (48, 'favicon.png')):
    im.resize((size, size), Image.LANCZOS).save(os.path.join(H, name)); print(name)
im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(H, 'src', 'icon-1024.png'))
