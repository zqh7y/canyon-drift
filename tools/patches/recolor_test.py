import numpy as np, colorsys, sys
from PIL import Image
def hexrgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def recolor(img, paint, rim):
    a = np.asarray(img).astype(np.float32)/255
    rgb, al = a[...,:3], a[...,3:]
    mx, mn = rgb.max(-1), rgb.min(-1); V = mx; S = np.where(mx>1e-4, (mx-mn)/np.maximum(mx,1e-4), 0)
    r,g,b = rgb[...,0], rgb[...,1], rgb[...,2]
    d = np.maximum(mx-mn, 1e-4)
    H = np.where(mx==r, ((g-b)/d)%6, np.where(mx==g, (b-r)/d+2, (r-g)/d+4))*60
    def band(h0, w):
        dh = np.abs(((H-h0)+180)%360-180); return np.clip(1-(dh-w)/18, 0, 1)
    mP = band(140, 32) * np.clip((S-0.18)/0.17, 0, 1) * np.clip((V-0.08)/0.1, 0, 1)
    mR = band(226, 22) * np.clip((S-0.45)/0.15, 0, 1) * np.clip((V-0.08)/0.1, 0, 1)
    out = rgb.copy()
    for m, tgt, vref in ((mP, hexrgb(paint), 0.753), (mR, hexrgb(rim), 1.0)):
        shade = np.clip(V/vref, 0, 1.6)[...,None]
        white = np.clip((1-S)*1.1, 0, 1)[...,None]          # highlights are less saturated
        lum = 0.3*tgt[0]+0.59*tgt[1]+0.11*tgt[2]
        c = np.clip(tgt*shade, 0, 1)
        c = c + (1-c)*white*0.85
        out = out*(1-m[...,None]) + c*m[...,None]
    return Image.fromarray((np.dstack([out, al])*255).astype(np.uint8), 'RGBA')
cars = [(1,'#d8262e','#d9d9d9'),(5,'#f2f2f2','#222222'),(9,'#1f3c8f','#c9a24a'),(12,'#f5c200','#111111'),(14,'#111318','#c0392b'),(18,'#6a2ca0','#e8e8e8'),(20,'#ff6a00','#1a1a1a'),(23,'#2b2f36','#29c7ff')]
S = Image.new('RGBA', (4*330, 2*(170+300)), (40,43,50,255))
for i,(n,p,r) in enumerate(cars):
    q = recolor(Image.open(f'r{n:02d}_q.png'), p, r); q.thumbnail((320,160))
    t = recolor(Image.open(f'r{n:02d}_t.png'), p, r); t.thumbnail((140,290))
    x, y = (i%4)*330+5, (i//4)*470+5
    S.alpha_composite(q, (x,y)); S.alpha_composite(t, (x+90, y+170))
S.convert('RGB').save('_recolor.png')
