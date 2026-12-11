# a close-up clip that follows your car, from clip_pass.py's frames: python3 passmp4.py DIR OUT.mp4 [clip ...]
# Crops half the (double-resolution) frame round the car (or whatever the positions follow), smoothed so the view
# doesn't shake, with it a little below the middle so the road ahead shows (env AT: how far down, 0.6).
import sys, json, glob, os, subprocess, tempfile
AT = float(os.environ.get('AT', '0.6'))
from PIL import Image
D, OUT = sys.argv[1], sys.argv[2]
CL = sys.argv[3:] or sorted({os.path.basename(f).split('_')[0] for f in glob.glob(D + '/c*_pos.json')})
tmp = tempfile.mkdtemp(); n = 0
for c in CL:
    pos = json.load(open(f'{D}/{c}_pos.json')); fs = sorted(glob.glob(f'{D}/{c}_0*.jpg'))
    W, H = Image.open(fs[0]).size; w, h = W // 2, H // 2
    sm = []
    for k in range(len(pos)):
        a = pos[max(0, k - 12): k + 13]
        sm.append((sum(p[0] for p in a) / len(a), sum(p[1] for p in a) / len(a)))
    for k, f in enumerate(fs):
        x, y = sm[k]
        x0 = int(min(max(0, x - w / 2), W - w)); y0 = int(min(max(0, y - AT * h), H - h))
        Image.open(f).crop((x0, y0, x0 + w, y0 + h)).save(f'{tmp}/f{n:05d}.jpg', quality=92); n += 1
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{tmp}/f%05d.jpg', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'veryfast', '-crf', '21', OUT], check=True)
print(OUT, n, 'frames')
