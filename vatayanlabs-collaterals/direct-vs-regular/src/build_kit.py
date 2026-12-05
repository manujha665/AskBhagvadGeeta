"""Rebuild kit.html from copy.md. Run from this folder: python3 src/build_kit.py"""
import json, re, markdown
s = open('kit.html').read()
md = open('copy.md').read()
parts = re.split(r'\n---\n\n(?=## )', md)
facts = parts[0].split('\n', 2)[2]
imgs = {'1': ['square.png'], '2': ['square.png'], '3': [f'ig-0{i}.png' for i in range(1, 9)],
        '4': ['reel-cover.png'], '5': [f'ig-0{i}.png' for i in range(1, 9)], '6': ['substack-header.png']}
short = {'1': 'WhatsApp', '2': 'Substack Notes', '3': 'Instagram carousel', '4': 'Reel / Short', '5': 'LinkedIn', '6': 'Substack article'}
html = lambda t: markdown.markdown(t, extensions=['tables'])
data = []
for sec in parts[1:]:
    title, body = sec.split('\n', 1)
    n = title[3:].split('.')[0]
    data.append({'id': 's' + n, 'title': short[n], 'html': html(title + '\n' + body), 'imgs': imgs[n]})
fact = {'id': 'facts', 'title': 'Fact sheet', 'html': html('## Fact sheet\n\n' + facts), 'imgs': ['square.png']}
J = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
s = re.sub(r'const DATA=.*?;const FACTS=.*?;\n', lambda m: 'const DATA=' + J(data) + ';const FACTS=' + J(fact) + ';\n', s, count=1, flags=re.S)
open('kit.html', 'w').write(s)
print('kit.html rebuilt:', [d['title'] for d in data])
