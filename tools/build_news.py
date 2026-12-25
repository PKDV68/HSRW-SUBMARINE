"""Builds the news section from news/posts/*.md.

Each post is one Markdown file named YYYY-MM-DD-some-title.md with a header:

    ---
    title: Our new website is live
    date: 2026-11-30          (or just 2026-11 for a month)
    image: img/news/photo.jpg (optional, path from the site root)
    image_alt: What the photo shows
    summary: One or two sentences for the overview and link previews.
    ---
    The text, in Markdown.

Writes news/index.html, news/<slug>/index.html and sitemap.xml. Runs in the deploy.
"""
import datetime, glob, html, os, re
import markdown

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://hsrwsubmarine.de'
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
TRACK = """<script>/* cookieless visit counter, see api/hit.php */(()=>{try{if(navigator.webdriver||localStorage.getItem('hsrw-nostats'))return}catch(e){}try{const q=new URLSearchParams(location.search),d=JSON.stringify({p:location.pathname,r:document.referrer,s:q.get('utm_source')||q.get('ref')||'',w:screen.width});navigator.sendBeacon?navigator.sendBeacon('/api/hit.php',d):fetch('/api/hit.php',{method:'POST',body:d,keepalive:true})}catch(e){}})()</script>"""

def load():
    posts = []
    for f in sorted(glob.glob(os.path.join(root, 'news/posts/*.md'))):
        raw = open(f, encoding='utf-8').read()
        m = re.match(r'---\s*\n(.*?)\n---\s*\n(.*)', raw, re.S)
        if not m: print('skipped (no header):', f); continue
        meta = {}
        for line in m.group(1).splitlines():
            if ':' in line:
                k, v = line.split(':', 1); meta[k.strip()] = v.strip()
        if meta.get('draft', '').lower() == 'true': continue
        slug = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', os.path.basename(f)[:-3])
        d = meta.get('date', os.path.basename(f)[:10])
        parts = [int(x) for x in d.split('-')]
        if len(parts) == 2: shown, sort = f'{MONTHS[parts[1]-1]} {parts[0]}', datetime.date(parts[0], parts[1], 1)
        else: sort = datetime.date(*parts); shown = f'{sort.day} {MONTHS[sort.month-1]} {sort.year}'
        body = markdown.markdown(m.group(2), extensions=['extra', 'sane_lists'])
        posts.append(dict(meta, slug=slug, shown=shown, sort=sort, body=body))
    posts.sort(key=lambda p: p['sort'], reverse=True)
    return posts

e = lambda s: html.escape(s or '', quote=True)


def pic(path, alt, cls='', sizes='(max-width: 760px) 92vw, 720px', lazy=True):
    """<img> for a post image. Uses the .webp next to a .jpg/.png when it exists, plus a 900 px variant
    (name-900.webp) as srcset, so pages stay light. Link previews (og:image) keep the original file."""
    base, ext = os.path.splitext(path)
    src, srcset = path, ''
    if ext.lower() in ('.jpg', '.jpeg', '.png') and os.path.exists(os.path.join(root, base + '.webp')):
        src = base + '.webp'
        if os.path.exists(os.path.join(root, base + '-900.webp')):
            srcset = f' srcset="/{e(base)}-900.webp 900w, /{e(src)} 1600w" sizes="{sizes}"'
    attrs = (' loading="lazy"' if lazy else '') + ' decoding="async"' + (f' class="{cls}"' if cls else '')
    return f'<img{attrs} src="/{e(src)}"{srcset} alt="{e(alt)}">'

CSS = """
:root{--navy:#061a2e;--deep:#030f1c;--teal:#0c3b52;--cyan:#4fd1e8;--blue:#1e6fd9;--off:#f4f7fa;--line:#dbe5ee;--soft:#4a6076}
*{box-sizing:border-box}body{margin:0;background:var(--off);color:var(--navy);font:16px/1.7 Inter,system-ui,sans-serif}
a{color:var(--blue)}
.top{background:linear-gradient(180deg,var(--teal),var(--navy) 70%,var(--deep));color:#fff;padding:22px 0 48px}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}.narrow{max-width:760px}
.bar{display:flex;justify-content:space-between;align-items:center;gap:16px}
:focus-visible{outline:2px solid #4fd1e8;outline-offset:3px}
.brand{color:#fff;text-decoration:none;font-family:'Barlow Condensed',sans-serif;font-weight:700;letter-spacing:.04em;font-size:18px}.brand span{color:var(--cyan)}
.bar nav a{color:#dfe8f0;text-decoration:none;font-size:14px;margin-left:22px}.bar nav a:hover{color:var(--cyan)}
.eyebrow{font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--cyan);margin:40px 0 8px}
h1{font-family:'Barlow Condensed',sans-serif;font-weight:700;font-size:clamp(40px,6vw,60px);line-height:1.02;margin:0;text-transform:uppercase}
.top p.lead{color:#c4d6e6;margin:12px 0 0;max-width:620px}
main{padding:44px 0 80px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:22px}
.card{background:#fff;border:1px solid var(--line);border-top:2px solid var(--cyan);display:flex;flex-direction:column;text-decoration:none;color:inherit;transition:transform .2s,box-shadow .2s}
.card:hover{transform:translateY(-3px);box-shadow:0 18px 40px -24px rgba(6,26,46,.45)}
.card img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;background:var(--teal)}
.card .noimg{aspect-ratio:16/9;background:linear-gradient(160deg,var(--teal),var(--navy));display:flex;align-items:center;justify-content:center;color:var(--cyan);font-family:'Barlow Condensed',sans-serif;font-size:28px;letter-spacing:.08em}
.card .in{padding:18px 20px 22px;display:flex;flex-direction:column;flex:1}
.date{font-size:12px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--blue)}
.card h2{font-family:'Barlow Condensed',sans-serif;font-size:26px;line-height:1.1;margin:6px 0 8px}
.card p{margin:0;color:var(--soft);font-size:14.5px;line-height:1.6;flex:1}
.more{margin-top:14px;font-weight:700;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--navy)}
.hero{width:100%;max-height:460px;object-fit:cover;display:block;margin:0 0 30px;background:var(--teal)}
article{font-size:17px}article p,article li{color:#22384d}article h2{font-family:'Barlow Condensed',sans-serif;font-size:30px;margin:34px 0 6px}
article img{max-width:100%}article ul{padding-left:22px}article li{margin-bottom:8px}
.back{display:inline-block;margin-top:36px;font-weight:700;text-decoration:none}
footer{border-top:1px solid var(--line);padding:22px 0;font-size:14px;color:var(--soft)}footer a{color:var(--soft);margin-right:16px}
@media(max-width:640px){.bar nav a{margin-left:14px;font-size:13px}.bar nav a.opt{display:none}}
@media(max-width:400px){.wrap{padding-left:16px;padding-right:16px}.brand{font-size:16px}.bar nav a{margin-left:12px}}
"""

def page(title, desc, url, img, body, extra_head=''):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0c3b52">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="stylesheet" href="/fonts/fonts.css">
<link rel="alternate" type="application/rss+xml" title="HSRW Submarine Team news" href="/news/feed.xml">
{extra_head}<style>{CSS}</style>
</head>
<body>
{body}
<footer><div class="wrap"><a href="/">Home</a><a href="/news/">News</a><a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz / Privacy</a></div></footer>
{TRACK}
</body>
</html>
"""

def top(eyebrow, h1, lead=''):
    return f"""<header class="top"><div class="wrap">
<div class="bar"><a class="brand" href="/">HSRW SUBMARINE <span>TEAM</span></a><nav><a href="/#team" class="opt">Team</a><a href="/#sponsors" class="opt">Sponsors</a><a href="/news/">News</a></nav></div>
<p class="eyebrow">{eyebrow}</p><h1>{h1}</h1>{f'<p class="lead">{lead}</p>' if lead else ''}
</div></header>"""

def fill_home(posts):
    """Puts the three newest posts into the home page, between the NEWS markers in index.html."""
    f = os.path.join(root, 'index.html')
    s = open(f, encoding='utf-8').read()
    cards = ''.join(f'<a class="hn-card" href="news/{p["slug"]}/">{pic(p["image"], p.get("image_alt", ""), sizes="(max-width: 860px) 92vw, 360px") if p.get("image") else ""}<h3>{e(p["title"])}</h3><time datetime="{p["sort"].isoformat()}">{p["shown"]}</time><p>{e(p.get("summary", ""))}</p></a>\n' for p in posts[:3])
    new = re.sub(r'(<!-- NEWS:START -->).*?(<!-- NEWS:END -->)', lambda m: m.group(1) + '\n' + cards + m.group(2), s, flags=re.S)
    if new != s: open(f, 'w', encoding='utf-8').write(new)


def build():
    posts = load()
    fill_home(posts)
    os.makedirs(os.path.join(root, 'news'), exist_ok=True)
    cards = []
    for p in posts:
        img = pic(p['image'], p.get('image_alt', ''), sizes='(max-width: 700px) 92vw, 340px') if p.get('image') else '<div class="noimg">ISURUS</div>'
        cards.append(f'<a class="card" href="/news/{p["slug"]}/">{img}<div class="in"><span class="date">{p["shown"]}</span><h2>{e(p["title"])}</h2><p>{e(p.get("summary",""))}</p><span class="more">Read more →</span></div></a>')
        url = f'{SITE}/news/{p["slug"]}/'
        ogimg = f'{SITE}/{p["image"]}' if p.get('image') else f'{SITE}/og-image.jpg'
        hero = pic(p['image'], p.get('image_alt', ''), cls='hero', lazy=False) if p.get('image') else ''
        ld = '<script type="application/ld+json">' + __import__('json').dumps({"@context":"https://schema.org","@type":"BlogPosting","headline":p['title'],"datePublished":p['sort'].isoformat(),"image":ogimg,"url":url,"author":{"@type":"Organization","name":"HSRW Submarine Team"},"publisher":{"@type":"Organization","name":"HSRW Submarine Team","logo":{"@type":"ImageObject","url":f"{SITE}/img/logo.webp"}}}, ensure_ascii=False) + '</script>\n'
        body = top(p['shown'], e(p['title'])) + f'<main><div class="wrap narrow">{hero}<article>{p["body"]}</article><a class="back" href="/news/">← All news</a></div></main>'
        d = os.path.join(root, 'news', p['slug']); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page(f'{p["title"]} · HSRW Submarine Team', p.get('summary', ''), url, ogimg, body, ld))
    body = top('Build log', 'News from the team', 'What we are building, testing and racing, straight from the HSRW Submarine Team in Kleve.') + f'<main><div class="wrap"><div class="grid">{"".join(cards)}</div></div></main>'
    open(os.path.join(root, 'news/index.html'), 'w', encoding='utf-8').write(page('News · HSRW Submarine Team', 'News and build updates from the HSRW Submarine Team at Hochschule Rhein-Waal in Kleve.', f'{SITE}/news/', f'{SITE}/og-image.jpg', body))
    # RSS feed
    items = ''.join(f'<item><title>{e(p["title"])}</title><link>{SITE}/news/{p["slug"]}/</link><guid>{SITE}/news/{p["slug"]}/</guid><pubDate>{p["sort"].strftime("%a, %d %b %Y")} 12:00:00 +0000</pubDate><description>{e(p.get("summary",""))}</description></item>' for p in posts)
    open(os.path.join(root, 'news/feed.xml'), 'w', encoding='utf-8').write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>HSRW Submarine Team news</title><link>{SITE}/news/</link><description>Build log of the HSRW Submarine Team</description>{items}</channel></rss>\n')
    # sitemap
    urls = [('/', '1.0'), ('/de/', '0.9'), ('/news/', '0.8'), ('/stt-2027/', '0.8'), ('/dive.html', '0.6'), ('/trim/', '0.5'), ('/sim/', '0.5'), ('/teardown/', '0.5'), ('/impressum/', '0.1'), ('/datenschutz/', '0.1')] + [(f'/news/{p["slug"]}/', '0.6') for p in posts]
    sm = ''.join(f'  <url><loc>{SITE}{u}</loc><priority>{pr}</priority></url>\n' for u, pr in urls)
    open(os.path.join(root, 'sitemap.xml'), 'w', encoding='utf-8').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n')
    print(f'news: {len(posts)} posts built')

if __name__ == '__main__':
    build()
