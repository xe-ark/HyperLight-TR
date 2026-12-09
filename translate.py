#!/usr/bin/env python3
"""apktool ile çözülmüş HyperLight dizininde İngilizce -> Türkçe çeviri uygular."""
import json, re, sys, glob, os
import xml.etree.ElementTree as ET

root = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arsc import read_pool
# Orijinal resources.arsc içindeki İngilizce dizeler (sıra sabit) ile tr.jsonl satır satır eşleşir
_pool = read_pool(open(sys.argv[2], 'rb').read())['strings']
_en = [x for x in _pool if not x.startswith('res/') and not re.search('[^\x00-\x7f·×…–—’“”≥≤→°]', x) and re.search('[A-Za-z]{3}', x)]
_tr = []
for _i in range(1, 6):
    _tr += [json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tr%d.jsonl' % _i), encoding='utf-8')]
assert len(_tr) <= len(_en)
_spec = lambda t: sorted(re.findall(r'%\d*\$?[sd]', t))
M = {e: t for e, t in zip(_en, _tr) if _spec(e) == _spec(t)}
print('çeviri girdisi:', len(_tr), 'geçerli:', len(M))

# smali içine gömülü Çince metinler
DEX = {
 " 个": " adet", "%d个通知": "%d bildirim", "+n通知": "+n bildirim", "+n閫氱煡": "+n bildirim",
 "从下方点击磁贴添加到文件夹": "Klasöre eklemek için aşağıdan bir karoya dokunun",
 "充电中": "Şarj oluyor", "勿扰": "Rahatsız Etme", "取消": "İptal", "可添加磁贴": "Eklenebilir karolar",
 "大": "Büyük", "完成": "Bitti", "小": "Küçük", "已达上限 ": "Sınıra ulaşıldı ", "已选磁贴": "Seçili karolar",
 "手电筒": "El feneri", "折叠": "Daralt", "新建融合文件夹": "Yeni birleşik klasör", "点": "Dokun",
 "点击": "Dokun", "点击两个可互换 · 全部为大图标": "Yer değiştirmek için ikisine dokunun · Hepsi büyük simge",
 "点击两个可互换 · 前2个为大图标": "Yer değiştirmek için ikisine dokunun · İlk 2 büyük simge",
 "点击两个可互换 · 前3个为大图标": "Yer değiştirmek için ikisine dokunun · İlk 3 büyük simge",
 "点击添加": "Eklemek için dokunun", "确定": "Tamam", "编辑融合文件夹": "Birleşik klasörü düzenle",
 "融合文件夹": "Birleşik klasör", "解散": "Çöz", "请至少选择 2 个磁贴": "Lütfen en az 2 karo seçin",
 "通知中心": "Bildirim Merkezi",
}

def unesc(s):
    return re.sub(r'\\(.)', lambda m: '\n' if m.group(1) == 'n' else m.group(1), s)

def esc(s):
    s = s.replace('\\', '\\\\').replace("'", "\\'").replace('"', '\\"').replace('\n', '\\n')
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    if s.startswith(('@', '?')): s = '\\' + s
    return s

n_xml = 0
for f in glob.glob(os.path.join(root, 'res', 'values*', 'strings.xml')):
    d = os.path.basename(os.path.dirname(f))
    if d != 'values' and not re.match(r'values-en($|-)', d):
        continue
    src = open(f, encoding='utf-8').read()
    def rep(m):
        global n_xml
        body = m.group(3)
        key = unesc(body.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'))
        if key in M and M[key] != key:
            n_xml += 1
            return m.group(1) + esc(M[key]) + m.group(4)
        return m.group(0)
    new = re.sub(r'(<string\b[^>]*>)()(.*?)(</string>)', rep, src, flags=re.S)
    open(f, 'w', encoding='utf-8').write(new)
    print('işlendi', f)
print('xml çevrilen:', n_xml)

n_sm = 0
for f in glob.glob(os.path.join(root, 'smali*', '**', '*.smali'), recursive=True):
    s = open(f, encoding='utf-8').read()
    if not re.search('[\u4e00-\u9fff]', s) and 'n閫氱煡' not in s:
        continue
    def r(m):
        global n_sm
        v = m.group(2)
        if v in DEX:
            n_sm += 1
            return m.group(1) + DEX[v] + m.group(3)
        return m.group(0)
    s2 = re.sub(r'(const-string(?:/jumbo)? [vp]\d+, ")([^"\n]*)(")', r, s)
    if s2 != s: open(f, 'w', encoding='utf-8').write(s2)
print('smali çevrilen:', n_sm)
