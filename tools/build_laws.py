#!/usr/bin/env python3
"""產生 laws.js：網頁中點擊條號時顯示的法條原文。

資料來源：全國法規資料庫 Open API 的 GitHub 鏡像
https://github.com/kong0107/mojLawSplitJSON （arranged 分支，每部法規一個 JSON）

用法：python3 tools/build_laws.py
新增法規：在下方 LAWS 加一行（pcode 可在 law.moj.gov.tw 網址的 pcode= 找到），
並在 index.html 的 LAW_ALIAS 加上網頁中使用的簡稱。
"""
import json, os, sys, urllib.request

SRC = 'https://raw.githubusercontent.com/kong0107/mojLawSplitJSON/arranged/ch/{}.json'
LAWS = [
    'N0090001', 'N0090006',            # 就業服務法、施行細則
    'N0030001', 'N0030002',            # 勞動基準法、施行細則
    'N0050001', 'N0050002',            # 勞工保險條例、施行細則
    'N0050021', 'N0050022',            # 就業保險法、施行細則
    'N0050031', 'N0050039',            # 勞工職業災害保險及保護法、施行細則
    'N0030014', 'N0030015',            # 性別平等工作法、施行細則
    'N0030020', 'N0030021',            # 勞工退休金條例、施行細則
    'N0030006',                        # 勞工請假規則
    'N0030028',                        # 最低工資法
    'N0020007',                        # 勞資爭議處理法
    'N0020012',                        # 大量解僱勞工保護法
    'N0020001', 'N0020002',            # 工會法、施行細則
    'N0020006',                        # 團體協約法
    'I0050021',                        # 個人資料保護法
    'N0090055', 'N0090056',            # 中高齡者及高齡者就業促進法、施行細則
    'N0090057', 'N0090058', 'N0090059', 'N0090060', 'N0090061',  # 中高齡子法、銀髮據點
    'D0050046',                        # 身心障礙者權益保障法
    'N0080001', 'N0080002', 'N0080008',  # 職業訓練法、施行細則、職訓機構辦法
    'A0030295',                        # 外國專業人才延攬及僱用法
    'N0090027',                        # 雇主聘僱外國人許可及管理辦法
    'N0090029',                        # 第 8～10 款工作資格及審查標準
    'N0090031',                        # 第 1～6 款工作資格及審查標準
    'N0090064',                        # 外國技術人力工作資格及許可管理辦法
    'L0050018',                        # 受聘僱外國人健康檢查管理辦法
    'N0090023',                        # 轉換雇主或工作程序準則
    'N0090002',                        # 私立就業服務機構許可及管理辦法
    'N0090028',                        # 私立就業服務機構收費項目及金額標準
    'N0050025',                        # 就業保險促進就業實施辦法
    'N0090025',                        # 就業促進津貼實施辦法
    'N0040013',                        # 就業保險失業者創業協助辦法
    'N0080019',                        # 雇主聘僱本國籍照顧服務員補助辦法
    'N0090046',                        # 青年跨域就業促進補助實施辦法
    'N0090024',                        # 就業保險之職業訓練及訓練經費管理運用辦法
    'N0060001',                        # 職業安全衛生法
]


def artno(n):
    a, b = divmod(n, 100)
    return f'{a}-{b}' if b else str(a)


def lines(node, depth=0):
    out = []
    if 'text' in node:
        out.append(node['text'])
    if 'table' in node:
        out.append(node['table'])
    for c in node.get('children', []):
        out += lines(c, depth + 1)
    return out


def build(pcode):
    with urllib.request.urlopen(SRC.format(pcode), timeout=60) as r:
        d = json.load(r)
    arts = {}
    for a in d['articles']:
        no = artno(a['number'])
        arts[no] = ['\n'.join(lines(p)) for p in a['content']]
    return {'n': d['name'], 'd': d.get('LawModifiedDate', ''), 'a': arts}


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data = {}
    for p in LAWS:
        data[p] = build(p)
        print(p, data[p]['n'], len(data[p]['a']), file=sys.stderr)
    js = ('/* 由 tools/build_laws.py 產生，請勿手動修改。資料來源：全國法規資料庫（經 kong0107/mojLawSplitJSON） */\n'
          'window.LAWS=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    open(os.path.join(root, 'laws.js'), 'w', encoding='utf8').write(js)
    print('laws.js', len(js.encode()), 'bytes', file=sys.stderr)


if __name__ == '__main__':
    main()
