"""Lists every translatable segment of index.html that tools/de.json does not have yet.
Run:  python3 tools/extract_strings.py   (prints JSON of missing keys)"""
import json, os, sys
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(__file__))
from i18n_common import *
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
soup = BeautifulSoup(open(os.path.join(root, 'index.html'), encoding='utf-8').read(), 'html.parser')
have = json.load(open(os.path.join(root, 'tools/de.json'), encoding='utf-8')) if os.path.exists(os.path.join(root, 'tools/de.json')) else {}
keys = []
for el in leaf_blocks(soup):
    k = norm(el.decode_contents())
    if k not in have and k not in keys: keys.append(k)
for el in soup.find_all(True):
    for a in ATTRS:
        v = el.get(a)
        if v and re.search(r'[A-Za-z]{3}', v):
            k = norm(v)
            if k not in have and k not in keys: keys.append(k)
for m in soup.find_all('meta'):
    if (m.get('name') or m.get('property')) in META and m.get('content'):
        k = norm(m['content'])
        if k not in have and k not in keys: keys.append(k)
print(json.dumps({k: '' for k in keys}, ensure_ascii=False, indent=1))
