"""List every translatable string in the English pages (text + alt/aria-label/title/placeholder/data-wa/meta)."""
import sys, json, glob, os, re
from html.parser import HTMLParser

PAGES = ['index.html', 'courses.html', 'about.html', 'international.html', 'gallery.html', 'contact.html']
ATTRS = {'alt', 'aria-label', 'title', 'placeholder', 'data-wa', 'label'}  # keep in sync with i18n_build.py
META = {'description', 'og:title', 'og:description'}

class X(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.skip = 0; self.out = []
    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'svg'): self.skip += 1
        a = dict(attrs)
        if tag == 'meta' and (a.get('name') in META or a.get('property') in META): self.out.append(a['content'])
        for k in ATTRS:
            if a.get(k) and not (tag == 'img' and k == 'alt' and a[k] == ''): self.out.append(a[k])
        if tag == 'option' and a.get('value'): self.out.append(a['value'])
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag in ('script', 'style', 'svg'): self.skip -= 1
    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'svg'): self.skip -= 1
    def handle_data(self, d):
        if not self.skip and d.strip(): self.out.append(' '.join(d.split()))

def segments(site):
    seen = {}
    for p in PAGES:
        x = X(); x.feed(open(os.path.join(site, p), encoding='utf-8').read())
        for s in x.out:
            seen.setdefault(s, p)
    return seen

if __name__ == '__main__':
    seg = segments(sys.argv[1])
    json.dump(seg, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(seg), 'unique strings')
