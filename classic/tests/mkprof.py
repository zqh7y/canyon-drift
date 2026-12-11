import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
smoke_call = "drawSmoke(k0);" if "drawSmoke(k0);" in s else "drawPuffs(smoke, k0, SMOKE);"
rep(f"""  drawPuffs(dust, k0, DUST);
  drawCar(k0);
  {smoke_call}
  drawSparks(k0); P_('live');""", f"""  drawPuffs(dust, k0, DUST); P_('dust');
  drawCar(k0); P_('car');
  {smoke_call} P_('smoke');
  drawSparks(k0); P_('sparks');""")
open(dst, 'w').write(s)
