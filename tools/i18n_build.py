"""Build the Bahasa Malaysia pages (ms/*.html) from the English pages.

Usage (from the repo root):  python3 tools/i18n_build.py

- Translations live in i18n/ms.json ("strings": English -> BM, "keep": text that stays as-is).
- Also keeps the English pages in sync: EN|BM switch in the header, hreflang tags, sitemap entries.
- Prints any English text that has no translation yet and exits with code 1, so nothing ships half-translated.
"""
import html, json, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = 'https://gloriabta.com/'
PAGES = ['index.html', 'courses.html', 'about.html', 'international.html', 'gallery.html', 'contact.html', 'privacy.html']
ATTRS = {'alt', 'aria-label', 'title', 'placeholder', 'data-wa', 'label'}
META = {'description', 'og:title', 'og:description'}
RAW = ('script', 'style', 'svg')


class Translator(HTMLParser):
    def __init__(self, table, missing):
        super().__init__(convert_charrefs=True)
        self.table, self.missing, self.out, self.skip = table, missing, [], 0

    def tr(self, text):
        key = ' '.join(text.split())
        if key in self.table:
            return self.table[key]
        self.missing.add(key)
        return key

    def tag(self, tag, attrs, selfclose=False):
        raw = self.get_starttag_text()
        a = dict(attrs)
        is_meta = tag == 'meta' and (a.get('name') in META or a.get('property') in META)
        new, changed = [], False
        for k, v in attrs:
            if v and (k in ATTRS or (k == 'content' and is_meta) or (k == 'value' and tag == 'option')):
                nv = self.tr(v)
                changed |= nv != v
                v = nv
            new.append((k, v))
        if not changed:
            return raw
        body = ''.join(f' {k}' if v is None else f' {k}="{html.escape(v, quote=True)}"' for k, v in new)
        return f'<{tag}{body}{"/" if selfclose else ""}>'

    def handle_starttag(self, tag, attrs):
        if tag in RAW:
            self.skip += 1
        self.out.append(self.tag(tag, attrs))

    def handle_startendtag(self, tag, attrs):
        self.out.append(self.tag(tag, attrs, selfclose=True))

    def handle_endtag(self, tag):
        if tag in RAW:
            self.skip -= 1
        self.out.append(f'</{tag}>')

    def handle_data(self, data):
        if self.skip or not data.strip():
            self.out.append(data)
            return
        lead = data[:len(data) - len(data.lstrip())]
        trail = data[len(data.rstrip()):]
        text = self.tr(data)
        if text[:1] in '.,;:)':          # BM sentence continues straight after the previous inline element
            lead = ''
        self.out.append(lead + html.escape(text, quote=False) + trail)

    def handle_comment(self, data):
        self.out.append(f'<!--{data}-->')

    def handle_decl(self, decl):
        self.out.append(f'<!{decl}>')


def switch(href, code, label, text):
    return f'<a class="lang-switch" href="{href}" hreflang="{code}" lang="{code}" aria-label="{label}">{text}</a>'


def hreflang(path):
    return (f'  <link rel="alternate" hreflang="en" href="{DOMAIN}{path}">\n'
            f'  <link rel="alternate" hreflang="ms" href="{DOMAIN}ms/{path}">\n'
            f'  <link rel="alternate" hreflang="x-default" href="{DOMAIN}{path}">\n')


def sync_english(page, s):
    """Make sure the English page links to its BM twin."""
    path = '' if page == 'index.html' else page
    if 'class="lang-switch"' not in s:
        s = s.replace('<div class="header-tools">\n',
                      '<div class="header-tools">\n      ' + switch('ms/' + ('' if page == 'index.html' else page), 'ms', 'Bahasa Malaysia', 'BM') + '\n', 1)
    if 'hreflang="ms"' not in s.split('</head>')[0]:
        canon = f'  <link rel="canonical" href="{DOMAIN}{path}">\n'
        s = s.replace(canon, canon + hreflang(path), 1)
    return s


def build_ms(page, s, table, missing):
    path = '' if page == 'index.html' else page
    t = Translator(table, missing)
    t.feed(s)
    t.close()
    out = ''.join(t.out)
    out = out.replace('<html lang="en">', '<html lang="ms">', 1)
    out = re.sub(r'(href|src|poster)="(assets/[^"]*)"', r'\1="../\2"', out)
    out = re.sub(r'<a class="lang-switch"[^>]*>BM</a>', switch('../' + ('' if page == 'index.html' else page), 'en', 'English', 'EN'), out)
    out = out.replace(f'<link rel="canonical" href="{DOMAIN}{path}">', f'<link rel="canonical" href="{DOMAIN}ms/{path}">', 1)
    out = out.replace(f'<meta property="og:url" content="{DOMAIN}{path}">', f'<meta property="og:url" content="{DOMAIN}ms/{path}">', 1)
    out = out.replace('<meta property="og:type" content="website">',
                      '<meta property="og:type" content="website">\n  <meta property="og:locale" content="ms_MY">', 1)
    return out


def sync_sitemap():
    p = os.path.join(ROOT, 'sitemap.xml')
    s = open(p, encoding='utf-8').read()
    for page in PAGES:
        path = '' if page == 'index.html' else page
        loc = f'<loc>{DOMAIN}ms/{path}</loc>'
        if loc not in s:
            s = s.replace('</urlset>', f'  <url>{loc}<lastmod>2026-11-28</lastmod></url>\n</urlset>')
    open(p, 'w', encoding='utf-8').write(s)


def main():
    data = json.load(open(os.path.join(ROOT, 'i18n', 'ms.json'), encoding='utf-8'))
    table = dict(data['strings'])
    table.update({k: k for k in data['keep']})
    os.makedirs(os.path.join(ROOT, 'ms'), exist_ok=True)
    missing_all = {}
    for page in PAGES:
        p = os.path.join(ROOT, page)
        en = sync_english(page, open(p, encoding='utf-8').read())
        open(p, 'w', encoding='utf-8').write(en)
        missing = set()
        open(os.path.join(ROOT, 'ms', page), 'w', encoding='utf-8').write(build_ms(page, en, table, missing))
        if missing:
            missing_all[page] = sorted(missing)
    sync_sitemap()
    if missing_all:
        print('Untranslated text (add to i18n/ms.json "strings", or to "keep" if it stays English):')
        for page, items in missing_all.items():
            for m in items:
                print(f'  {page}: {m}')
        sys.exit(1)
    print(f'Built {len(PAGES)} BM pages in ms/ - everything translated.')


if __name__ == '__main__':
    main()
