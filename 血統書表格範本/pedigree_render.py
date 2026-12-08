#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""血統書（五代・A4 橫式）產生器
用法:
  python3 pedigree_render.py --data data/BP26-087103.json --out out/BP26-087103
輸出:
  <out>/pedigree.html, pedigree.pdf, pedigree.png
資料格式見 data/_TEMPLATE.json
"""
import html, json, os, subprocess, sys, argparse

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PW, PH = 297, 210          # A4 橫式 (mm)
PAD = 5; HEAD_H = 18
TOP = PAD + HEAD_H + 14
BOT = PH - PAD - 2
TREE_H = BOT - TOP
CW = [46, 56, 54, 52, 52]  # 本鴿 / G1 / G2 / G3 / G4 欄寬
GAPX = (PW - PAD * 2 - sum(CW)) / 4.0
XS = [PAD]
for i in range(4):
    XS.append(XS[-1] + CW[i] + GAPX)
HC = [0, 26.0, 18.0, 13.6, 9.1]   # 各代卡片高
G4 = (TREE_H - 16 * HC[4]) / 15.0
GOLD = "#B08D57"; MALE = "#2B5C8A"; FEMALE = "#A63A32"

def ypos(k, i):
    if k == 4:
        return TOP + i * (HC[4] + G4)
    return (ypos(k + 1, 2 * i) + ypos(k + 1, 2 * i + 1)) / 2.0

def node_y(path):
    return ypos(len(path), int("".join('0' if c == 'F' else '1' for c in path), 2))

def esc(s):
    return html.escape(str(s))

def build(d):
    me, anc = d["self"], d["ancestors"]
    cards, lines = [], []
    for path, c in anc.items():
        col = len(path); x = XS[col]; y = node_y(path); h = HC[col]
        cls = "fa" if path.endswith("F") else "mo"
        meta = " · ".join([v for v in [c.get("color", ""), c.get("eye", "")] if v])
        star = '<span class="star">★</span>' if c.get("mark") else ''
        wl = '<div class="wl"><i></i><i></i></div>' if col in (1, 2) else ''
        cards.append(
            f'<div class="card {cls} c{col}" style="left:{x}mm;top:{y-h/2:.2f}mm;width:{CW[col]}mm;height:{h:.2f}mm">'
            f'<div class="ring">{esc(c["ring"])}{star}</div>'
            f'<div class="name">{esc(c.get("name",""))}</div>'
            + (f'<div class="meta">{esc(meta)}</div>' if meta else '')
            + (f'<div class="note">{esc(c["note"])}</div>' if c.get("note") else '')
            + wl + '</div>')
        if col == 1:
            sx, sy = PAD + CW[0], ypos(0, 0); mx = PAD + CW[0] + GAPX / 2
        else:
            sx, sy = XS[col-1] + CW[col-1], node_y(path[:-1]); mx = sx + GAPX / 2
        lines.append(f'<path d="M{sx:.2f},{sy:.2f} H{mx:.2f} V{y:.2f} H{x:.2f}"/>')
    selfy = ypos(0, 0)
    labels = [("本鴿","SELF"),("父母","G1"),("祖父母","G2"),("曾祖父母","G3"),("高祖父母","G4")]
    gl = "".join(f'<div class="gl" style="left:{XS[i]+1}mm;top:{PAD+HEAD_H+5.0:.2f}mm;width:{CW[i]-2}mm">'
                 f'<b>{z}</b><i>{e}</i></div>' for i,(z,e) in enumerate(labels))
    tags = "".join(f"<span>{esc(t)}</span>" for t in [me.get("sex",""), me.get("color",""), me.get("eye",""), me.get("bloodline","")] if t)
    selfcard = f'''<div class="self" style="left:{PAD}mm;top:{selfy-32:.2f}mm;width:{CW[0]}mm;height:64mm">
 <div class="k">本鴿 / PROBAND</div><div class="r">{esc(me["ring"])}</div><div class="n">{esc(me.get("name",""))}</div>
 <div class="g"><div><label>性別</label><b>{esc(me.get("sex",""))}</b></div><div><label>羽色</label><b>{esc(me.get("color",""))}</b></div>
 <div><label>眼砂</label><b>{esc(me.get("eye",""))}</b></div><div><label>血系</label><b>{esc(me.get("bloodline",""))}</b></div></div>
 <div class="g2"><div><label>出生</label><b>{esc(me.get("born",""))}</b></div><div><label>育種者</label><b>{esc(me.get("breeder",""))}</b></div></div>
</div>'''
    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><style>
@page {{ size:{PW}mm {PH}mm; margin:0 }}
*{{box-sizing:border-box}} html,body{{margin:0;padding:0}}
body{{width:{PW}mm;height:{PH}mm;background:#FFFFFF;color:#1E2A26;
 font-family:"Noto Sans TC","PingFang TC",sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{position:relative;width:{PW}mm;height:{PH}mm;overflow:hidden;background:
 repeating-linear-gradient(45deg, rgba(176,141,87,.03) 0 0.6mm, transparent 0.6mm 1.6mm), #FFFDF8}}
.gold{{position:absolute;left:{PAD-1.2}mm;top:{PAD-1.2}mm;width:{PW-2*(PAD-1.2)}mm;height:{PAD+HEAD_H+1.2}mm;
 border:0.7mm double {GOLD};border-radius:0.6mm}}
.hd{{position:absolute;left:{PAD}mm;top:{PAD}mm;width:{PW-2*PAD}mm;height:{HEAD_H}mm;display:flex;align-items:center;justify-content:space-between;padding:0 4mm}}
.hd .k{{font-size:6.4pt;letter-spacing:.34em;color:#A9854C}}
.hd .t{{font-family:"Songti TC",serif;font-size:15pt;letter-spacing:.18em;color:#2A2A26;margin-top:.6mm}}
.hd .p{{font-size:7.4pt;color:#5E5A50;letter-spacing:.05em;margin-top:.8mm}}
.hd .rt{{text-align:right}} .hd .rk{{font-size:6pt;letter-spacing:.3em;color:#A9854C}}
.hd .rno{{font-family:"Songti TC",serif;font-size:17pt;font-weight:700;letter-spacing:.04em;margin:.4mm 0 .8mm}}
.hd .tags span{{display:inline-block;border:0.25mm solid #D9C79E;border-radius:0.8mm;padding:.5mm 1.6mm;margin-left:1.2mm;font-size:7.4pt;color:#4A4A42}}
svg{{position:absolute;left:0;top:0;width:{PW}mm;height:{PH}mm}}
svg path{{fill:none;stroke:#BBA57C;stroke-width:0.42}}
.card{{position:absolute;background:#FFFFFF;border:0.24mm solid #DFD4BC;border-left:1.2mm solid {MALE};border-radius:0.6mm;padding:1.1mm 1.7mm;overflow:hidden}}
.card.mo{{border-left-color:{FEMALE}}}
.card .ring{{font-size:7.0pt;font-weight:700;color:#1B2A26}}
.card .star{{color:{GOLD};font-size:5.8pt;margin-left:.6mm}}
.card .name{{font-size:6.5pt;font-weight:600;color:#2A3A34;line-height:1.12}}
.card .meta{{font-size:5.2pt;color:#6B6257;margin-top:.25mm}}
.card .note{{font-size:4.9pt;color:#7E7568;line-height:1.15;margin-top:.25mm}}
.c4{{padding:1.1mm 1.5mm}} .c4 .ring{{font-size:6.8pt}} .c4 .name{{font-size:6.3pt}}
.wl{{position:absolute;left:1.7mm;right:1.7mm;bottom:1.3mm}}
.wl i{{display:block;border-bottom:0.18mm dotted #CBBFA6;height:2.6mm}}
.gl{{position:absolute;font-size:6.4pt;color:#9A8F7C;border-bottom:0.2mm solid #E2D7BE;padding-bottom:.5mm}}
.gl b{{color:#8A6A33;letter-spacing:.12em;font-weight:600;margin-right:1mm}}
.gl i{{font-style:normal;font-size:5pt;letter-spacing:.16em;opacity:.75}}
.self{{position:absolute;background:#FFFFFF;border:0.3mm solid #CBB48A;border-radius:0.8mm;padding:2.6mm}}
.self .k{{font-size:5.6pt;letter-spacing:.26em;color:#A9854C}}
.self .r{{font-family:"Songti TC",serif;font-size:12.5pt;font-weight:700;margin:1mm 0 .3mm}}
.self .n{{font-size:7.6pt;color:#2A3A34;letter-spacing:.05em}}
.self .g{{display:grid;grid-template-columns:1fr 1fr;gap:1.4mm 1.4mm;margin-top:2.2mm}}
.self .g2{{display:grid;grid-template-columns:1fr 1fr;gap:1.4mm 1.4mm;margin-top:1.4mm;border-top:0.2mm solid #EDE4CF;padding-top:1.4mm}}
.self label{{display:block;font-size:5pt;color:#9A8F7C;letter-spacing:.1em}}
.self b{{font-size:7pt;color:#1E2A26}}
</style></head><body><div class="page">
<div class="gold"></div>
<div class="hd"><div class="l"><div class="k">PEDIGREE CERTIFICATE</div>
<div class="t">血 統 書</div><div class="p">聯絡電話　{esc(me.get("phone",""))}</div></div>
<div class="rt"><div class="rk">RING NO.</div><div class="rno">{esc(me["ring"])}</div>
<div class="tags">{tags}</div></div></div>
<svg viewBox="0 0 {PW} {PH}" preserveAspectRatio="none">{"".join(lines)}</svg>
{gl}{selfcard}{"".join(cards)}
</div></body></html>'''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scale", default="4")
    a = ap.parse_args()
    d = json.load(open(a.data, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    hp = os.path.join(a.out, "pedigree.html")
    open(hp, "w", encoding="utf-8").write(build(d))
    subprocess.run([CHROME,"--headless","--disable-gpu","--no-pdf-header-footer",
                    f"--print-to-pdf={os.path.join(a.out,'pedigree.pdf')}",
                    "--virtual-time-budget=3000", "file://"+os.path.abspath(hp)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([CHROME,"--headless","--disable-gpu","--hide-scrollbars",
                    f"--force-device-scale-factor={a.scale}","--window-size=1123,794",
                    f"--screenshot={os.path.join(a.out,'pedigree.png')}",
                    "--virtual-time-budget=3000", "file://"+os.path.abspath(hp)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("done:", a.out)

if __name__ == "__main__":
    main()
