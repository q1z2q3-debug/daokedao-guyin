#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从母本 book/vol/<slug>/k/*.md 重渲 docs/vol/<slug>/k/*.html（六段＋三图）。

用法：
    python3 scripts/render_vol.py            # 全部十二卷
    python3 scripts/render_vol.py tangyunzheng   # 只渲一卷
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://q1z2q3-debug.github.io/daokedao-guyin'
SECTIONS = ['篇題', '所訓', '條例', '讀法', '圖說', '斷語']

VOLS = [
    ('zhuanzhuguyinlve', '轉注古音略', '五卷　百五韻'),
    ('guyincongmu', '古音叢目', '五卷　百韻叢目'),
    ('guyinlieyao', '古音獵要', '五卷　約取之要'),
    ('guyinyu', '古音餘', '五卷　引而後辨'),
    ('guyinlveli', '古音略例', '一卷　略例四十四'),
    ('qusongguyinyi', '屈宋古音義', '三卷　廿八篇'),
    ('yinlun', '音論', '三卷　十四目'),
    ('shibenyin', '詩本音', '十卷　三百五篇'),
    ('yiyin', '易音', '三卷　六十四卦'),
    ('tangyunzheng', '唐韻正', '十七卷　二百六韻'),
    ('guyinbiao', '古音表', '二卷　古音十部'),
    ('yunbuzheng', '韻補正', '一卷　四類之正'),
]

CSS = '''<style>
@font-face{font-family:"RunzeSerif";src:url("../assets/font/runze-serif.woff2") format("woff2");font-display:swap}
:root{--paper:#F7F4EE;--ink:#25211D;--zhe:#994433;--fade:#7C6D5C;--line:#D9CFBF}
body{background:var(--paper);color:var(--ink);font-family:"RunzeSerif","Noto Serif SC","Songti SC","Source Han Serif SC",serif;
margin:0;padding:0;line-height:1.95;font-size:17px}
.page{max-width:780px;margin:0 auto;padding:44px 26px 96px}
h1{font-size:26px;font-weight:700;letter-spacing:2px;line-height:1.6;margin:0 0 6px}
h2{font-size:17px;font-weight:700;letter-spacing:3px;color:var(--zhe);margin:38px 0 10px;
padding-left:12px;border-left:3px solid var(--zhe)}
p{margin:0 0 1.05em;text-align:justify;text-indent:0}
.meta{text-align:center;color:var(--fade);font-size:13px;letter-spacing:1.5px;margin:6px 0 26px}
figure{margin:26px 0 30px;text-align:center}
figure img{max-width:100%;border:1px solid var(--line);background:#fff}
figcaption{color:var(--fade);font-size:13px;letter-spacing:1px;margin-top:8px}
.foot{text-align:center;color:var(--fade);font-size:14px;margin-top:46px;
padding-top:18px;border-top:1px solid var(--line)}
.toc p{margin:0 0 6px}
.toc a{color:var(--ink);text-decoration:none;border-bottom:1px dotted var(--line)}
.vol-h{color:var(--zhe);font-size:15px;letter-spacing:2px;margin:24px 0 8px}
em{font-style:normal;color:var(--zhe);font-weight:700}
strong{font-weight:700;color:var(--ink)}
ul{margin:0 0 1.05em;padding-left:1.6em}
ul li{margin:0 0 .4em}
hr{border:0;border-top:1px solid var(--line);margin:30px 0}
</style>'''

TAG_KEEP = re.compile(r'</?(?:strong|em|b|i|a|span)[^>]*>')


def md_to_html(text: str) -> str:
    """段落化；保留 strong/em 等行内标签；**粗** 转 strong。"""
    out = []
    for line in text.split('\n'):
        s = line.strip()
        if not s:
            continue
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        out.append(f'<p>{s}</p>')
    return '\n'.join(out)


def parse_md(md: str):
    parts = {}
    cur = None
    for line in md.split('\n'):
        m = re.match(r'^##\s*(\S+)\s*$', line)
        if m and m.group(1) in SECTIONS:
            cur = m.group(1)
            parts[cur] = []
            continue
        if cur:
            parts[cur].append(line)
    return {k: '\n'.join(v).strip() for k, v in parts.items()}


def render_one(slug, name, juan, item, md_path: Path, out_path: Path, assets: Path):
    no = item['no']
    title = item['title']
    parts = parse_md(md_path.read_text(encoding='utf-8'))
    body = []
    for sec in SECTIONS:
        body.append(f'<h2>{sec}</h2>')
        body.append(md_to_html(parts.get(sec, '')))
    nnn = f'{no:03d}'
    figs = []
    f1 = assets / 'fig1' / f'{nnn}a-tu1.jpg'
    if f1.exists():
        figs.append(f'<figure><img src="../assets/fig1/{nnn}a-tu1.jpg" alt="图一 纸本"><figcaption>图一　纸本（所训之象）</figcaption></figure>')
    f2 = assets / 'fig2' / f'{nnn}.svg'
    if f2.exists():
        figs.append(f'<figure><img src="../assets/fig2/{nnn}.svg" alt="图二 义理"><figcaption>图二　义理（所立之界）</figcaption></figure>')
    f3 = assets / 'tian' / f'{nnn}.png'
    if f3.exists():
        figs.append(f'<figure><img src="../assets/tian/{nnn}.png" alt="田字格" style="max-width:300px"><figcaption>田字格 正字「{item.get("char", "　")}」</figcaption></figure>')
    foot = f'{title}　第 {no} 课'
    doc = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>第{nnn}课　{title} ｜ 润泽说 道可道之古音十二種</title>
<meta name="description" content="{juan}">
<link rel="canonical" href="{SITE}/vol/{slug}/k/{nnn}.html">
{CSS}
</head>
<body><div class="page">
{chr(10).join(body)}{''.join(figs)}
<div class="foot">{foot}</div>
</div></body></html>
'''
    out_path.write_text(doc, encoding='utf-8')


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    total = 0
    for slug, name, juan in VOLS:
        if only and slug != only:
            continue
        bdir = ROOT / 'book' / 'vol' / slug
        ch = json.loads((bdir / 'chapters.json').read_text(encoding='utf-8'))
        odir = ROOT / 'docs' / 'vol' / slug / 'k'
        odir.mkdir(parents=True, exist_ok=True)
        assets = ROOT / 'docs' / 'vol' / slug / 'assets'
        n = 0
        for it in ch['items']:
            md = bdir / 'k' / it['file']
            if not md.exists():
                continue
            render_one(slug, name, juan, it, md, odir / it['file'].replace('.md', '.html'), assets)
            n += 1
        total += n
        print(f'{slug}: {n}')
    print('total', total)


if __name__ == '__main__':
    main()
