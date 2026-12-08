#!/usr/bin/env python3
"""產生 laws.js：網頁中點擊條號時顯示的法條原文。

資料來源：本機備考資料夾的 laws/*.txt（從全國法規資料庫下載的全文）。
每個檔案第 1 行要有「修正日期：YYYY-MM-DD」，第 2 行要有含 pcode= 的來源網址。

本機沒有的法規（例如部分施行細則），沿用舊 laws.js 裡的資料，並標記為網路版
（s: "web"），網頁會提示「本機沒有這部法規」。

用法：python tools/build_laws.py [laws 資料夾路徑]
      預設讀取 share/ 上一層的 laws/。
新增法規：把全文存進 laws/，再在 index.html 的 LAW_ALIAS 加上網頁中使用的簡稱。
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # share/
OUT = os.path.join(ROOT, 'laws.js')
HEAD = '/* 由 tools/build_laws.py 產生，請勿手動修改。資料來源：本機 laws/（全國法規資料庫全文） */\n'

ART = re.compile(r'^第 ?(\d+(?:-\d+)?) ?條$')
# 款（一、）、目（（一））、及其他接在上一項後面的行
SUB = re.compile(r'^(?:[一二三四五六七八九十百]+、|[（(][一二三四五六七八九十百]+[）)]|\d+\.)')


def parse(path):
    with open(path, encoding='utf-8-sig') as f:
        text = f.read().splitlines()
    m_date = re.search(r'修正日期：(\d{4})-(\d{2})-(\d{2})', text[0])
    m_pc = re.search(r'pcode=([A-Z]\d{7})', text[1] if len(text) > 1 else '')
    if not (m_date and m_pc):
        return None
    name = re.sub(r'（[\d.]+制定）$', '', text[0].split('｜')[0].strip())   # 最低工資法（112.12.27制定）
    arts, cur = {}, None
    for line in text[2:]:
        s = line.strip()
        if s.startswith('【附件】'):   # 檔尾的附件連結清單，不是條文
            break
        if not s or (s.startswith('【') and s.endswith('】')):
            continue
        m = ART.match(s)
        if m:
            cur = arts.setdefault(m.group(1), [])
            continue
        if cur is None:
            continue
        if cur and SUB.match(s):
            cur[-1] += '\n' + s
        else:
            cur.append(s)
    return m_pc.group(1), {'n': name, 'd': ''.join(m_date.groups()), 'a': arts}


def load_old():
    if not os.path.exists(OUT):
        return {}
    s = open(OUT, encoding='utf8').read()
    return json.loads(s[s.index('window.LAWS=') + 12:s.rstrip().rindex(';')])


def main():
    laws_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(ROOT), 'laws')
    old = load_old()
    data = {}
    for path in sorted(glob.glob(os.path.join(laws_dir, '*.txt'))):
        r = parse(path)
        if not r:
            print('略過（沒有修正日期或 pcode）：', os.path.basename(path), file=sys.stderr)
            continue
        pc, law = r
        data[pc] = law
        print('本機', pc, law['n'], len(law['a']), '條', file=sys.stderr)
    # 本機沒有的法規：沿用舊資料，標記網路版
    for pc, law in old.items():
        if pc not in data:
            law['s'] = 'web'
            data[pc] = law
            print('網路', pc, law['n'], file=sys.stderr)
    js = HEAD + 'window.LAWS=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    open(OUT, 'w', encoding='utf8').write(js)
    print('laws.js', len(js.encode()), 'bytes', file=sys.stderr)


if __name__ == '__main__':
    main()
