import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np

R = '/tmp/claude-tool-results/b10174d9-f386-5998-a378-1eff3396f11b/'
def blob(tag): 
    import glob
    return glob.glob(R + '*' + tag + '*.png')[0]

sofar = Image.open('/home/claude/drift/refs/cars_so_far.png').convert('RGB')
def panel(i):
    x, y = [(16,38),(504,38),(16,342),(504,342),(16,646)][i]
    return sofar.crop((x, y, x+471, y+262)).resize((472,264))

def sheet(tag): return Image.open(blob(tag)).convert('RGB')

def three_quarter(img, row):
    w, h = img.size
    y0, y1 = (6, h//2) if row == 0 else (h//2, h-6)
    c = img.crop((6, y0, int(w*0.52), y1))
    a = np.asarray(c).astype(int)
    mag = (a[...,0] > 170) & (a[...,1] < 110) & (a[...,2] > 170)
    ys, xs = np.where(~mag)
    c = c.crop((xs.min(), ys.min(), xs.max()+1, ys.max()+1))
    # paint magenta to dark tile colour
    a = np.asarray(c).astype(int)
    mag = (a[...,0] > 170) & (a[...,1] < 110) & (a[...,2] > 170)
    out = np.asarray(c).copy()
    out[mag] = (34, 36, 40)
    return Image.fromarray(out)

cars = [
 (1,'S15 class',panel(0),0,True,'approved'),(2,'180SX class',panel(0),1,True,'approved'),
 (3,'GT-R class','62hs80',0,False,'new'),(4,'AE86 class','8v2qwu',0,False,'new'),
 (5,'Supra class',panel(2),0,False,'approved'),(6,'SC300 class',panel(2),1,False,'approved'),
 (7,'RX-7 class',panel(3),0,False,'approved'),(8,'RX-8 class','8v2qwu',1,False,'new'),
 (9,'911 class','rldmux',0,False,'new'),(10,'R8 class','xwgj6b',0,False,'new'),
 (11,'Murcielago class','cquag2',0,False,'new'),(12,'Huracan STO class','xwgj6b',1,False,'new'),
 (13,'AMG GT R class','ev68rq',0,False,'new'),(14,'M5 CS class','15t5o4',0,False,'new'),
 (15,'LC 500 class','msqcm1',0,False,'new'),(16,'Vantage class','msqcm1',1,False,'new'),
 (17,'One:1 class','shk0zb',0,True,'new'),(18,'Veyron class','shk0zb',1,True,'new'),
 (19,'Divo class','2ioaws',1,False,'new'),(20,'LaFerrari class','15t5o4',1,True,'new'),
 (21,'Aventador class','whdcxn',0,False,'new'),(22,'Huayra class','whdcxn',1,False,'new'),
 (23,'AMG One class','xs2xj2',0,True,'new'),(24,'Speedtail class','2ioaws',0,False,'new'),
]

TW, TH, PAD, HEAD = 360, 230, 14, 54
cols = 4
groups = [('Low class', 0), ('Mid class', 8), ('High class', 16)]
H = HEAD + sum(36 + 2*(TH+PAD) for _ in groups) + 10
W = cols*(TW+PAD) + PAD
S = Image.new('RGB', (W, H), (20, 21, 24))
d = ImageDraw.Draw(S)
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
    FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
except Exception:
    F = FB = FS = ImageFont.load_default()
d.text((PAD, 14), 'All 24 rival cars, final picks (3/4 view, all facing the same way).', fill=(235,235,235), font=F)
y = HEAD
for gname, start in groups:
    d.text((PAD, y+6), gname, fill=(255,210,110), font=FB)
    y += 36
    for k in range(8):
        n, label, src, row, flip, status = cars[start+k]
        img = src if isinstance(src, Image.Image) else sheet(src)
        car = three_quarter(img, row)
        if flip: car = car.transpose(Image.FLIP_LEFT_RIGHT)
        cx = PAD + (k % cols)*(TW+PAD); cy = y + (k//cols)*(TH+PAD)
        d.rounded_rectangle((cx, cy, cx+TW, cy+TH), 10, fill=(34,36,40))
        sc = min((TW-20)/car.width, (TH-46)/car.height)
        car = car.resize((int(car.width*sc), int(car.height*sc)), Image.LANCZOS)
        S.paste(car, (cx + (TW-car.width)//2, cy + 8 + (TH-46-car.height)//2))
        d.text((cx+12, cy+TH-32), f'{n}  {label}', fill=(240,240,240), font=F)
        col = (120,200,140) if status=='approved' else (150,170,255)
        tw = d.textlength(status, font=FS)
        d.text((cx+TW-12-tw, cy+TH-29), status, fill=col, font=FS)
    y += 2*(TH+PAD)
S.save(sys.argv[1])
print(S.size)
