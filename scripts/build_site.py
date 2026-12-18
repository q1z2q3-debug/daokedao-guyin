#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""并档：古音十二种（原 12 仓）→ daokedao-guyin 一册十二卷。

只搬不改：课页 HTML 原样入 docs/vol/<slug>/k/，资产入 docs/vol/<slug>/assets/，
故页内相对路径（../assets/…）不变；仅改 canonical 指向新站。母本 md 入 book/vol/<slug>/。
"""
import json, re, shutil
from pathlib import Path

SRC = Path('/home/user/Doubao/chats/38450693190946306/_work/z5')
DST = Path('/home/user/Doubao/chats/38450693190946306/_work/z8/daokedao-guyin')
SITE = 'https://q1z2q3-debug.github.io/daokedao-guyin'

VOLS = [
    ('zhuanzhuguyinlve', 'zzg', '轉注古音略', '明 楊慎', '五卷　百五韻'),
    ('guyincongmu',      'gcm', '古音叢目', '明 楊慎', '五卷　百韻叢目'),
    ('guyinlieyao',      'gly', '古音獵要', '明 楊慎', '五卷　約取之要'),
    ('guyinyu',          'gyu', '古音餘', '明 楊慎', '五卷　引而後辨'),
    ('guyinlveli',       'gl',  '古音略例', '明 楊慎', '一卷　略例四十四'),
    ('qusongguyinyi',    'csd', '屈宋古音義', '明 陳第', '三卷　廿八篇'),
    ('yinlun',           'yln', '音論', '崑山 顧炎武', '三卷　十四目'),
    ('shibenyin',        'sby', '詩本音', '崑山 顧炎武', '十卷　三百五篇'),
    ('yiyin',            'yy',  '易音', '崑山 顧炎武', '三卷　六十四卦'),
    ('tangyunzheng',     'tz',  '唐韻正', '崑山 顧炎武', '十七卷　二百六韻'),
    ('guyinbiao',        'gb',  '古音表', '崑山 顧炎武', '二卷　古音十部'),
    ('yunbuzheng',       'ybz', '韻補正', '崑山 顧炎武', '一卷　四類之正'),
]

CSS = '''<style>
@font-face{font-family:"RunzeSerif";src:url("%(root)sassets/font/runze-serif.woff2") format("woff2");font-display:swap}
:root{--paper:#F7F4EE;--ink:#25211D;--zhe:#994433;--fade:#7C6D5C;--line:#D9CFBF}
body{background:var(--paper);color:var(--ink);font-family:"RunzeSerif","Noto Serif SC","Songti SC","Source Han Serif SC",serif;margin:0;padding:0;line-height:1.95;font-size:17px}
.page{max-width:780px;margin:0 auto;padding:44px 26px 96px}
h1{font-size:26px;font-weight:700;letter-spacing:2px;line-height:1.6;margin:0 0 6px}
h2{font-size:17px;font-weight:700;letter-spacing:3px;color:var(--zhe);margin:38px 0 10px;padding-left:12px;border-left:3px solid var(--zhe)}
p{margin:0 0 1.05em;text-align:justify;text-indent:0}
.meta{text-align:center;color:var(--fade);font-size:13px;letter-spacing:1.5px;margin:6px 0 26px}
.foot{text-align:center;color:var(--fade);font-size:14px;margin-top:46px;padding-top:18px;border-top:1px solid var(--line)}
.toc p{margin:0 0 6px}.toc a{color:var(--ink);text-decoration:none;border-bottom:1px dotted var(--line)}
.vol-h{color:var(--zhe);font-size:15px;letter-spacing:2px;margin:24px 0 8px}
em{font-style:normal;color:var(--zhe);font-weight:700}strong{font-weight:700;color:var(--ink)}
ul{margin:0 0 1.05em;padding-left:1.6em}ul li{margin:0 0 .4em}
hr{border:0;border-top:1px solid var(--line);margin:30px 0}
table{border-collapse:collapse;width:100%%;font-size:15px;margin:12px 0 18px}
td,th{border-bottom:1px solid var(--line);padding:6px 4px;text-align:left;vertical-align:top}
</style>'''


def page(title, desc, canonical, body, root=''):
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}/{canonical}">
{CSS % {'root': root}}
</head>
<body><div class="page">
{body}
<div class="foot">润泽说 道可道之古音十二種 · v0.1.0 · CC BY-NC-SA 4.0</div>
</div></body></html>
'''


def md2para(md: str) -> str:
    out = []
    for line in md.split('\n'):
        s = line.strip()
        if not s or s.startswith('#'):
            if s.startswith('#'):
                out.append(f'<h2>{s.lstrip("# ").strip()}</h2>')
            continue
        out.append(f'<p>{s}</p>')
    return '\n'.join(out)


def apk_block(out, ver):
    """首页下载块；包不在则不返回，只留空串。灌资产时按 apk-dl 标记整段剥除。"""
    apk = DST / 'docs' / 'dl' / f'{out}-v{ver}.apk'
    if not apk.exists():
        return ''
    import hashlib
    h = hashlib.sha256(apk.read_bytes()).hexdigest()
    mb = apk.stat().st_size / 1048576
    return (f'<!-- apk-dl:start --><h2 id="apk">離線讀本（安卓）</h2>'
            f'<p><a class="dl" href="dl/{out}-v{ver}.apk">下載 古音十二種·合册 APK（{mb:.1f} MB）</a></p>'
            f'<p class="small">零權限、斷網可讀、內嵌宋體；十二卷 {0} 課盡在一包。<br>'
            f'SHA-256：<code>{h}</code></p><!-- apk-dl:end -->')


def main():
    vols_meta = []
    mulu_all = []
    for idx, (slug, old, name, author, juan) in enumerate(VOLS, 1):
        s = SRC / old
        vdst = DST / 'docs' / 'vol' / slug
        (vdst / 'k').mkdir(parents=True, exist_ok=True)
        # 课页
        pages = sorted((s / 'docs' / 'k').glob('*.html'))
        for p in pages:
            t = p.read_text(encoding='utf-8')
            t = re.sub(r'https://q1z2q3-debug\.github\.io/daokedao-[a-z]+/',
                       f'{SITE}/vol/{slug}/', t)
            (vdst / 'k' / p.name).write_text(t, encoding='utf-8')
        # 资产
        adst = vdst / 'assets'
        if adst.exists():
            shutil.rmtree(adst)
        shutil.copytree(s / 'docs' / 'assets', adst)
        # 母本
        bdst = DST / 'book' / 'vol' / slug
        if bdst.exists():
            shutil.rmtree(bdst)
        shutil.copytree(s / 'book', bdst)
        ch = json.loads((bdst / 'chapters.json').read_text(encoding='utf-8'))
        xu = (bdst / '叙.md').read_text(encoding='utf-8') if (bdst / '叙.md').exists() else ''
        ty = (bdst / '體例.md').read_text(encoding='utf-8') if (bdst / '體例.md').exists() else ''
        # 卷首页
        toc = '\n'.join(
            f'<p><a href="k/{it["file"][:-3]}.html">第{it["no"]:03d}课　{it["title"]}</a></p>'
            for it in ch['items'])
        body = (f'<div class="meta">卷{idx}　{name}　{author}　·　{juan}　·　v0.1.0</div>'
                f'<p style="text-align:center;font-size:14px"><a href="../../index.html">总目</a> · '
                f'<a href="../../mulu.html#v{idx}">全册课目</a> · 已落 <em>{len(pages)}</em> 课</p><hr>'
                f'{md2para(xu)}<h2>卷内课目</h2><div class="toc">{toc}</div>')
        (vdst / 'index.html').write_text(
            page(f'卷{idx}　{name}｜润泽说 道可道之古音十二種', f'{author}《{name}》，{juan}',
                 f'vol/{slug}/', body, root='../../'), encoding='utf-8')
        vols_meta.append(dict(idx=idx, slug=slug, name=name, author=author, juan=juan,
                              n=len(pages), lessons=[(it['no'], it['title'], it['file'][:-3] + '.html') for it in ch['items']]))
        print(f'卷{idx} {name}: {len(pages)} 课')

    # 总目
    rows = ''.join(
        f'<tr><td>卷{v["idx"]}</td><td><a href="vol/{v["slug"]}/">{v["name"]}</a></td>'
        f'<td>{v["author"]}</td><td>{v["juan"]}</td><td>{v["n"]}</td></tr>' for v in vols_meta)
    total = sum(v['n'] for v in vols_meta)
    body = (f'<div class="meta">十二卷　十二種　同源整理本　v0.1.0</div>'
            f'<p style="text-align:center;font-size:14px"><a href="xu.html">叙</a> · <a href="tiyu.html">體例</a> · '
            f'<a href="mulu.html">全册课目</a> · 已落 <em>{total}</em> 课</p><hr>'
            '<h2>此册何为一册</h2>'
            '<p>十二種本各自成书，然同出一源：皆據《欽定四庫全書》本，皆以「一韻一課、六段（篇題／所訓／條例／讀法／圖說／斷語）」為體，'
            '皆以《廣韻》二百六韻為共用坐標。昔者十二倉並立，書目十二條、離線包十二枚，讀者不知所從；今並為一冊十二卷，'
            '舊倉一律留檔、標「舊代留檔，勿引」，正文不刪。</p>'
            '<p>楊慎五種（轉注古音略、古音叢目、古音獵要、古音餘、古音略例）以韻隸字、以書證音；'
            '陳第五卷之前一書（屈宋古音義）以篇定讀；顧炎武五書（音論、詩本音、易音、唐韻正、古音表）立法、行法、正韻、總分；'
            '韻補正則正吳棫之失。十二卷合觀，古音之學自明而清，脈絡可尋。</p>'
            f'<h2>十二卷</h2><table><tr><th>卷</th><th>書</th><th>撰人</th><th>卷次</th><th>課數</th></tr>{rows}</table>'
            f'<p class="small">口径：课数为本册实落页数（由 <code>docs/vol/*/k/</code> 实数得出），不取书目自报。</p>'
            + apk_block('daokedao-guyin', '0.1.0').replace('{0}', str(total)))
    (DST / 'docs' / 'index.html').write_text(
        page('润泽说 道可道之古音十二種', f'古音十二种同源整理本，十二卷 {total} 课', '', body),
        encoding='utf-8')

    # 全册课目
    blocks = []
    for v in vols_meta:
        toc = '\n'.join(f'<p><a href="vol/{v["slug"]}/k/{f[:-3]}.html">第{n:03d}课　{t}</a></p>'
                        for n, t, f in v['lessons'])
        blocks.append(f'<h2 id="v{v["idx"]}">卷{v["idx"]}　{v["name"]}（{v["n"]} 课）</h2><div class="toc">{toc}</div>')
    body = f'<div class="meta">全册 {total} 课</div><p><a href="index.html">总目</a></p>' + '\n'.join(blocks)
    (DST / 'docs' / 'mulu.html').write_text(
        page('全册课目｜润泽说 道可道之古音十二種', f'十二卷 {total} 课总目', 'mulu.html', body),
        encoding='utf-8')
    print('总课数', total)

    # book/chapters.json（卷级索引）
    (DST / 'book' / 'chapters.json').write_text(json.dumps({
        'title': '润泽说 道可道之古音十二種',
        'vols': [{k: v[k] for k in ('idx', 'slug', 'name', 'author', 'juan', 'n')} for v in vols_meta],
        'total_lessons': total,
    }, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
