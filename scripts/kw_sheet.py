"""Sheet for a Kelvin-lid pass: David's direct-gaze photo, face open/closed, eyes open/half/full; optional previous pass eyes row. usage: kw_sheet.py N [prevN]"""
import sys
from PIL import Image
N = sys.argv[1]; D = 'C:/Users/Administrator/repos/metahuman-twin/export/take6_groom/'; ref = Image.open(r'C:\Users\Administrator\attachments\7a64501b-93a5-41ff-b13f-75f510145422\image.png').convert('RGB'); H = 500
fit = lambda im, h: im.resize((int(im.width * h / im.height), h)); ey = lambda n: [fit(Image.open(f'{D}_bm_{n}_e_{t}.png').convert('RGB').crop((0, 300, 1000, 700)), 300) for t in ('0', '05', '10')]
rows = [[fit(ref, H)] + [fit(Image.open(f'{D}_bm_{N}_f_{t}.png').convert('RGB'), H) for t in ('0', '10')], ey(N)] + ([ey(sys.argv[2])] if len(sys.argv) > 2 else [])
W = max(sum(x.width + 10 for x in r) for r in rows) + 10; c = Image.new('RGB', (W, sum(r[0].height + 10 for r in rows) + 10), (20, 20, 20)); y = 10
for r in rows:
    x = 10
    for im in r: c.paste(im, (x, y)); x += im.width + 10
    y += r[0].height + 10
c.save(f'{D}_kw{N}_cmp.jpg', quality=90); print(c.size)
