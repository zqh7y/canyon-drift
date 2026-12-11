import glob, os
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.merge import Merger
SRC = '/tmp/fonts/fontsource-yuji-boku-5.3.1/package/files/'
OLD = '出力功夜察峠影成捕新桜泥華警走足転逃連逮関'
NEW = '勝負敗一二三橋' + '風鋼鬼龍雪虎月雷紅嵐星狼光霧鷹炎鳳刃剣蒼雲闇天'
want = set(OLD + NEW)
found = {}
for f in sorted(glob.glob(SRC + 'yuji-boku-*-400-normal.woff2')):
    cm = TTFont(f).getBestCmap()
    have = {c for c in want if ord(c) in cm and c not in found}
    for c in have: found[c] = f
missing = want - set(found)
print('missing:', ''.join(sorted(missing)))
parts = {}
for c, f in found.items(): parts.setdefault(f, []).append(c)
outs = []
for k, (f, cs) in enumerate(sorted(parts.items())):
    o = f'part{k}.ttf'
    opts = subset.Options(); opts.flavor = None; opts.layout_features = []; opts.name_IDs = ['*']; opts.notdef_outline = True
    ft = TTFont(f); ft.flavor = None
    s = subset.Subsetter(opts); s.populate(text=''.join(cs)); s.subset(ft); ft.save(o); outs.append(o)
m = Merger().merge(outs); m.flavor = 'woff2'; m.save('hud_yuji.woff2')
print(len(outs), 'parts', os.path.getsize('hud_yuji.woff2'), 'bytes')
cm = TTFont('hud_yuji.woff2').getBestCmap(); print(''.join(sorted(chr(c) for c in cm)))
