"""Builds de/index.html (German) from index.html and tools/de.json.

Runs automatically in the IONOS deploy. Any English text without a German
translation stays English, so the German page never breaks after an edit.
After changing English text, run  python3 tools/extract_strings.py  to see
what needs translating, then add those keys to tools/de.json.
"""
import json, os, re, sys
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(__file__))
from i18n_common import leaf_blocks, norm, ATTRS, META
import build_news

build_news.fill_home(build_news.load())  # newest posts on the home page first, so the German page gets them too

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(root, 'tools/de.json'), encoding='utf-8'))
soup = BeautifulSoup(open(os.path.join(root, 'index.html'), encoding='utf-8').read(), 'html.parser')

done = 0
for el in leaf_blocks(soup):
    k = norm(el.decode_contents())
    if k in T and T[k]:
        el.clear()
        el.append(BeautifulSoup(T[k], 'html.parser'))
        done += 1
for el in soup.find_all(True):
    for a in ATTRS:
        v = el.get(a)
        if v and norm(v) in T and T[norm(v)]:
            el[a] = T[norm(v)]
for m in soup.find_all('meta'):
    if (m.get('name') or m.get('property')) in META and m.get('content') and norm(m['content']) in T:
        m['content'] = T[norm(m['content'])]

MONATE = ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']
for t in soup.find_all('time'):  # news dates
    y, m, d = t['datetime'].split('-')
    t.string = (f'{int(d)}. ' if t.get_text()[:1].isdigit() else '') + f'{MONATE[int(m)-1]} {y}'

for h in soup.select('.tier h3'):  # the sponsor level, not our (female) captain
    if h.get_text() == 'Kapitänin': h.string = 'Kapitän'

soup.html['lang'] = 'de'
# The page lives one folder down: make relative links point back up.
skip = re.compile(r'^(https?:|//|/|#|mailto:|tel:|data:|javascript:)')
for el in soup.find_all(True):
    for a in ('href', 'src', 'poster'):
        v = el.get(a)
        if v and not skip.match(v):
            el[a] = '../' + v
    v = el.get('srcset')
    if v:  # "img/a-900.webp 900w, img/a.webp 1600w" -> each relative URL gets ../
        el['srcset'] = ', '.join(('../' + c.strip() if not re.match(r'(https?:)?/|data:|#|\.\./', c.strip()) else c.strip()) for c in v.split(','))
for m in soup.find_all('meta', property='og:url'):
    m['content'] = 'https://hsrwsubmarine.de/de/'
for m in soup.find_all('meta', property='og:locale'):
    m['content'] = 'de_DE'
c = soup.find('link', rel='canonical')
if c: c['href'] = 'https://hsrwsubmarine.de/de/'
# Language switch points back to English
sw = soup.find('a', class_='lang-sw')
if sw:
    sw['href'] = '../'; sw['hreflang'] = 'en'; sw['lang'] = 'en'; sw['title'] = 'English version'; sw.string = 'EN'

os.makedirs(os.path.join(root, 'de'), exist_ok=True)
open(os.path.join(root, 'de/index.html'), 'w', encoding='utf-8').write(str(soup))
print(f'de/index.html written, {done} segments translated')
