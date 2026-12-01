"""Shared helpers for the German build (tools/build_de.py) and the string extractor."""
import re
from bs4 import BeautifulSoup, NavigableString, Tag

BLOCK = {'p','h1','h2','h3','h4','h5','h6','li','a','button','figcaption','span','td','th','label','small','div','b','i','strong','em','summary','option','dt','dd','blockquote','title','legend'}
INLINE_OK = {'b','i','strong','em','br','span','a','code','sup','sub','u','small'}
ATTRS = ('alt','aria-label','title','placeholder')
META = ('description','og:title','og:description','twitter:title','twitter:description','og:image:alt','twitter:image:alt')

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

def has_text(el):
    return re.search(r'[A-Za-z]{2}', el.get_text()) is not None

def leaf_blocks(soup):
    """Elements whose children are only text or inline tags, holding real words.
    The outermost such element wins, so a sentence with <b> inside stays one segment."""
    out = []
    def walk(el):
        for ch in el.children:
            if not isinstance(ch, Tag) or ch.name in ('script','style','svg','noscript'):
                continue
            inline_only = all(isinstance(c, NavigableString) or (c.name in INLINE_OK and all(isinstance(g, NavigableString) or g.name in INLINE_OK for g in c.descendants if isinstance(g, Tag))) for c in ch.children)
            if ch.name in BLOCK and inline_only and has_text(ch):
                out.append(ch)
            else:
                walk(ch)
    walk(soup)
    return out
