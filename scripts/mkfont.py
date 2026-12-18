#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建古音十二種合册宋体子集：docs/assets/font/runze-serif.woff2 及十二卷卷内副本。

字符集 = docs/**/*.html + docs/**/*.svg + 卷内字图 + ASCII + 常用中西标点；
建完用 fontTools 复核 miss 必须为 0。
用法：python3 scripts/mkfont.py
"""
import glob, os, shutil, subprocess

TTC = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'
NUM = 2                      # 2 = SC
OUT = 'docs/assets/font/runze-serif.woff2'
EXTRA = ''.join(chr(c) for c in range(0x20, 0x7F))
EXTRA += '　、。，．；：？！「」『』（）〔〕【】《》〈〉·—…～﹏＄％＆＊＋－／＝'
EXTRA += '　０１２３４５６７８９·※←→↑↓○●□■△▲▽▼◆◇★☆'


def charset():
    files = sorted(glob.glob('docs/**/*.html', recursive=True))
    files += sorted(glob.glob('docs/**/*.svg', recursive=True))
    files += sorted(glob.glob('book/**/*.md', recursive=True))
    files += sorted(glob.glob('book/**/*.json', recursive=True))
    buf = []
    for p in files:
        buf.append(open(p, encoding='utf-8').read())
    text = ''.join(buf) + EXTRA
    return ''.join(sorted(set(text)))


def main():
    text = charset()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = '/tmp/guyin_font_chars.txt'
    open(tmp, 'w', encoding='utf-8').write(text)
    subprocess.run(['pyftsubset', TTC, '--font-number=%d' % NUM,
                    '--flavor=woff2', '--layout-features=', '--no-hinting',
                    '--text-file=%s' % tmp, '--output-file=%s' % OUT], check=True)
    from fontTools.ttLib import TTFont
    cmap = set(TTFont(OUT).getBestCmap())
    miss = [c for c in text if ord(c) > 0x7F and ord(c) not in cmap]
    print('字集', len(set(text)), '缺字', len(miss), ''.join(miss[:20]))
    for d in glob.glob('docs/vol/*/assets/font'):
        shutil.copy2(OUT, os.path.join(d, 'runze-serif.woff2'))
    print('已铺卷内', len(glob.glob('docs/vol/*/assets/font/runze-serif.woff2')))


if __name__ == '__main__':
    main()
