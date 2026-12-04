# SHARE BRAIN: your AI as a short code, to paste to Claude so it can be built into the game for every player
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: sys.exit(f'pattern found {n}x (want {count}): {old[:90]!r}')
    s = s.replace(old, new)
rep("const labBtn = labButton(14), labSpd = labButton(54), labRst = labButton(94);",
    "const labBtn = labButton(14), labSpd = labButton(54), labRst = labButton(94), labShr = labButton(134);")
rep("  labSpd.style.display = labRst.style.display = LAB.on ? 'block' : 'none';",
    "  labSpd.style.display = labRst.style.display = labShr.style.display = LAB.on ? 'block' : 'none';\n  labShr.textContent = 'SHARE BRAIN';")
rep("labSpd.addEventListener('click', e => { e.stopPropagation(); labSpeed(); });",
    r"""labSpd.addEventListener('click', e => { e.stopPropagation(); labSpeed(); });
labShr.addEventListener('click', e => { e.stopPropagation(); shareBrain(); });
// your AI as a short code: its version, its generation and its 14 numbers
const brainCode = () => 'CANYON-BRAIN v' + LAB.ver + ' g' + LAB.gen + ' ' + (LAB.champ || PRO).map(v => Math.round(v * 1e5)).join('.');
function shareBrain() {
  if (!LAB.champ || sameX(LAB.champ, SHIPPED.x)) return labMsg('NOTHING NEW TO SHARE YET', '#ffb36a', 'your AI is still the one everyone gets (v' + LAB.ver + ') · train until it upgrades', 3.2, 3);
  const code = brainCode();
  const show = copied => {             // the code in a box, to copy by hand if the copy didn't work
    let box = document.getElementById('brainBox');
    if (!box) {
      box = document.createElement('div'); box.id = 'brainBox';
      box.style.cssText = 'position:absolute;left:7%;right:7%;top:28%;pointer-events:auto;padding:12px;border-radius:12px;background:rgba(8,12,20,0.95);' +
        'border:1px solid rgba(127,227,255,0.6);color:#e9edf5;font:600 12px system-ui,-apple-system,Segoe UI,sans-serif;text-align:center';
      const title = document.createElement('div'), ta = document.createElement('textarea'), ok = document.createElement('button');
      title.style.cssText = 'margin-bottom:8px;color:#7fe3ff;font-style:italic;font-weight:800';
      ta.readOnly = true; ta.style.cssText = 'width:100%;height:70px;font:12px monospace;background:#0c1117;color:#e9edf5;border:1px solid #3a4452;border-radius:8px;padding:6px;box-sizing:border-box;resize:none';
      ok.textContent = 'DONE'; ok.style.cssText = 'margin-top:8px;padding:7px 16px;border-radius:8px;border:1px solid rgba(127,227,255,0.55);background:#0c1117;color:#7fe3ff;font:italic 800 12px system-ui,sans-serif;cursor:pointer';
      ok.addEventListener('click', e => { e.stopPropagation(); box.remove(); });
      for (const ev of ['pointerdown', 'keydown', 'keyup']) box.addEventListener(ev, e => e.stopPropagation());
      box.append(title, ta, ok); labBox.appendChild(box);
    }
    box.firstChild.textContent = copied ? 'COPIED ✓  ·  PASTE IT TO CLAUDE' : 'YOUR BRAIN  ·  COPY THIS AND PASTE IT TO CLAUDE';
    const ta = box.querySelector('textarea'); ta.value = code; ta.focus(); ta.select();
  };
  try { navigator.clipboard.writeText(code).then(() => show(true), () => show(false)); } catch (e) { show(false); }
}""")
open(p, 'w').write(s); print('ok')
