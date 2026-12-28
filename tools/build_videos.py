"""Fills videos/index.html from videos/episodes.json and writes videos/ep1/ … videos/ep8/ from it.

Each episode page is the same player with that episode preselected, plus its own title, description,
canonical URL and link preview (og:image = that episode's thumbnail), so a shared link shows the right
episode on WhatsApp, LinkedIn and others. Texts live in animations/episodes.py; build.py --publish writes episodes.json. Then run:  python3 tools/build_videos.py
Runs in the deploy too."""
import html, json, os, re

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://hsrwsubmarine.de'

def build():
    page = os.path.join(root, 'videos/index.html')
    src = open(page, encoding='utf-8').read()
    eps = json.load(open(os.path.join(root, 'videos/episodes.json'), encoding='utf-8'))
    js = 'const EPS=[\n' + ',\n'.join(' ' + json.dumps(e, ensure_ascii=False, separators=(',', ':')) for e in eps) + '];\n'
    src = re.sub(r'const EPS=\[.*?\];\n(?=const \$=)', lambda m: js, src, count=1, flags=re.S)
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'VideoObject', 'name': e['title'], 'description': e['short'], 'thumbnailUrl': f'{SITE}/videos/ep{e["n"]}.webp',
          'contentUrl': f'{SITE}/videos/ep{e["n"]}.mp4', 'uploadDate': '2026-12-28', 'duration': f'PT{round(e["dur"]) // 60}M{round(e["dur"]) % 60}S'} for e in eps]}
    src = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', src, count=1, flags=re.S)
    open(page, 'w', encoding='utf-8').write(src)
    for e in eps:
        n, title, desc = e['n'], e['title'], e['short']
        t, d, url = html.escape(title + ' · Isurus series'), html.escape(desc), f'{SITE}/videos/ep{n}/'
        p = src
        p = re.sub(r'<title>.*?</title>', f'<title>{t} · HSRW Submarine Team</title>', p, count=1)
        p = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{d}">', p, count=1)
        p = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', p, count=1)
        p = re.sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="video.other">', p, count=1)
        p = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t}">', p, count=1)
        p = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{d}">', p, count=1)
        p = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', p, count=1)
        p = re.sub(r'<meta property="og:image" content="[^"]*">',
                   f'<meta property="og:image" content="{SITE}/videos/ep{n}.webp">\n<meta property="og:video" content="{SITE}/videos/ep{n}.mp4">\n<meta property="og:video:type" content="video/mp4">', p, count=1)
        p = p.replace('<body data-ep="">', f'<body data-ep="{n}">', 1)
        # first paint: show this episode's poster before the script runs
        p = p.replace('poster="/videos/ep1.webp"><source id="src" src="/videos/ep1.mp4"', f'poster="/videos/ep{n}.webp"><source id="src" src="/videos/ep{n}.mp4"', 1)
        d_ = os.path.join(root, 'videos', f'ep{n}')
        os.makedirs(d_, exist_ok=True)
        open(os.path.join(d_, 'index.html'), 'w', encoding='utf-8').write(p)
    print(f'videos: {len(eps)} episode pages built')


if __name__ == '__main__':
    build()
