#!/usr/bin/env python3
"""Build mengyahh.com (萌芽 Meng Ya) from content/**/*.md.

    python scripts/build.py

content/home.md          -> /
content/about.md         -> /about/
content/consulting.md    -> /services/consulting/
content/systems.md       -> /services/systems/
content/contact.md       -> /contact/
content/products/*.md    -> /appsheet/<name>/      one page per system
content/portfolio/*.md   -> /portfolio/<name>/     project galleries
Also writes sitemap.xml, robots.txt and CNAME. Standard library only.
Set GOATCOUNTER= (empty) to build without view counting.
"""
import glob
import html
import os
import re

import blocks as B
import mdlite as M

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')
DOMAIN = 'mengyahh.com'
SITE = f'https://{DOMAIN}'
NAME = '萌芽 Meng Ya'
TAGLINE = '微型組織的營運夥伴'
EMAIL = 'mengyahh@gmail.com'
GOATCOUNTER = os.environ.get('GOATCOUNTER', 'mengyahh')
DEFAULT_OG = '/assets/img/banner.webp'
esc = html.escape

# (label, address, key) — an item with a list instead of an address is a drop-down
NAV = [
    ('關於', '/about/', 'about'),
    ('服務', [('組織優化顧問', '/services/consulting/', 'consulting'), ('微型組織管理系統', '/services/systems/', 'systems')], 'services'),
    ('聯絡', '/contact/', 'contact'),
]
FONTS = 'IBM+Plex+Mono:wght@400;500&family=Noto+Sans+TC:wght@400;500;700&family=Chiron+Sung+HK:wght@400..700'
CHEV = ('<svg class="chev" viewBox="0 0 12 12" width="9" height="9" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>')


def link(label, url, key, current):
    cur = ' aria-current="page"' if key == current else ''
    return f'<a href="{url}"{cur}>{label}</a>'


def nav_html(current):
    items = []
    for label, target, key in NAV:
        if isinstance(target, str):
            items.append(f'<li>{link(label, target, key, current)}</li>')
            continue
        here = ' class="here"' if current in [k for _, _, k in target] else ''
        sub = ''.join(f'<li>{link(l, u, k, current)}</li>' for l, u, k in target)
        items.append(f'<li class="has-sub"><details><summary{here}>{label}{CHEV}</summary><ul class="sub-list">{sub}</ul></details></li>')
    return ''.join(items)


def layout(*, title, desc, path, body, current=None, css=(), js=(), og_image=None):
    """Shared page shell. Every address is root-relative."""
    styles = ''.join(f'<link rel="stylesheet" href="/assets/css/{c}.css">' for c in ('site', 'work', 'main') + tuple(css))
    scripts = ''.join(f'<script src="/assets/js/{j}.js" defer></script>' for j in ('nav', 'top') + tuple(js))
    og_image = SITE + (og_image or DEFAULT_OG)
    analytics = stats = ''
    if GOATCOUNTER:
        analytics = f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
        stats = '\n    <p class="copy">本站以 GoatCounter 統計瀏覽次數：不使用 cookie，也不記錄個人資料。</p>'
    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%8C%B1%3C/text%3E%3C/svg%3E">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{esc(og_image)}">
<meta property="og:locale" content="zh_TW">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={FONTS}&display=swap">
{styles}
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<a class="skip" href="#main">跳到主要內容</a>
<header class="topbar">
  <div class="wrap">
    <p class="brand"><a class="wordmark" href="/">{NAME}</a><span class="tagline">{TAGLINE}</span></p>
    <button type="button" class="menu-btn" aria-expanded="false" aria-controls="menu" aria-label="開啟選單"><span></span></button>
    <nav id="menu" aria-label="主選單"><ul class="topnav">{nav_html(current)}</ul></nav>
  </div>
</header>
<main id="main">
<div class="work">
{body}
</div>
</main>
<footer>
  <div class="wrap">
    <p>© {NAME}</p>
    <p>email：<a href="mailto:{EMAIL}">{EMAIL}</a></p>{stats}
  </div>
</footer>
{scripts}
{analytics}
</body>
</html>
'''


def load(*parts):
    path = os.path.join(CONTENT, *parts)
    return M.split_front(open(path, encoding='utf-8').read().replace('\r\n', '\n'))


def page_head(title, lede=''):
    lede = f'<p class="lede">{M.inline(lede)}</p>' if lede else ''
    return f'<header class="hero">\n  <div class="wrap">\n    <div class="page-head"><h1>{M.esc(title)}</h1>{lede}</div>\n  </div>\n</header>\n'


def r_home_hero(body):
    """The opening of the home page: "# " is the page's main statement, the other paragraphs follow."""
    found = M.blocks(body)
    title = next((M.heading_text(r) for k, r in found if k == 'h1'), NAME)
    lede = ''.join(f'<p class="lede">{M.inline(r)}</p>' for k, r in found if k == 'p')
    return f'<header class="hero home">\n  <div class="wrap">\n    <h1 class="statement">{M.esc(title)}</h1>\n    {lede}\n  </div>\n</header>\n'


def r_cards(body):
    """"### [name](address)" followed by a sentence or two: one card each, the whole card is the link."""
    cards = []
    for kind, raw in M.blocks(body):
        if kind == 'h3':
            m = re.match(r'^\[([^\]]+)\]\(([^)\s]+)\)$', M.heading_text(raw))
            if not m:
                raise SystemExit(f'::: cards titles must look like "### [文字](網址)" (got "{raw[:30]}")')
            cards.append([m.group(1), m.group(2), ''])
        elif kind == 'p' and cards:
            cards[-1][2] += f'<p>{M.inline(raw)}</p>'
    rows = ''.join(f'      <article class="system"><h2><a href="{u}">{M.esc(t)}</a></h2>{p}</article>\n' for t, u, p in cards)
    return f'<section class="home-cards">\n  <div class="wrap">\n    <div class="systems">\n{rows}    </div>\n  </div>\n</section>\n'


def r_button(body):
    m = re.match(r'^\[([^\]]+)\]\(([^)\s]+)\)$', body.strip())
    if not m:
        raise SystemExit('::: button must be a single link: [文字](網址)')
    return f'<p class="wrap home-cta"><a class="cta-btn" href="{m.group(2)}">{M.esc(m.group(1))}</a></p>\n'


def blocks_html(text, name):
    """Every "::: type label" block of a page file, in order."""
    parts = []
    for typ, args, body in M.directives(text):
        if typ == 'hero':
            parts.append(r_home_hero(body))
        elif typ == 'cards':
            parts.append(r_cards(body))
        elif typ == 'button':
            parts.append(r_button(body))
        elif typ == 'contact':
            parts.append(B.contact_html(body, EMAIL).replace('<h2>', '<h1>').replace('</h2>', '</h1>'))
        elif typ in ('services', 'skills', 'process', 'projects', 'tools'):
            render = {'services': B.r_skills, 'skills': B.r_skills, 'process': B.r_process, 'projects': B.r_projects, 'tools': B.r_tools}[typ]
            inner = render(args, body)
            h2 = re.search(r'<h2>(.*?)</h2>', inner)
            label = args if typ == 'process' and not (h2 and args in h2.group(1)) else ''      # the small label above the heading
            parts.append(B.section(typ, label, inner))
        else:
            raise SystemExit(f'content/{name}: unknown block "::: {typ}"')
    return ''.join(parts)


def build_page(name, path, current, head=True):
    meta, text = load(name)
    first = text.find(':::')
    lede = ' '.join(r for k, r in M.blocks(text[:first]) if k == 'p')
    body = (page_head(meta['title'], lede) if head else '') + blocks_html(text[first:], name)
    if 'id="copy"' in body:
        extra = B.copy_js()
    else:
        extra = ''
    title = meta['title'] if current is None else f'{meta["title"]}｜{NAME}'
    return path, layout(title=title, desc=meta.get('description', ''), path=path, body=body + extra, current=current)


def build_product(path_md):
    slug = os.path.splitext(os.path.basename(path_md))[0]
    meta, body = load('products', f'{slug}.md')
    title = meta.get('title') or slug
    for_line = f'    <p class="sys-for">適用對象：{M.inline(meta["for"])}</p>\n' if meta.get('for') else ''
    first = body.find(':::')
    intro = ''.join(f'<p>{M.inline(r)}</p>' for k, r in M.blocks(body[:first]) if k == 'p')
    parts = []
    for typ, args, dbody in M.directives(body[first:]):
        render = {'features': B.r_features, 'screens': B.r_screens, 'note': B.r_note, 'callout': B.r_callout}.get(typ)
        if not render:
            raise SystemExit(f'content/products/{slug}.md: unknown block "::: {typ}"')
        parts.append(render(args, dbody))
    inner = (f'<section class="product">\n  <div class="wrap">\n    <div class="page-head"><p class="eyebrow">{M.esc(meta.get("eyebrow", ""))}</p>\n'
             f'    <h1>{M.inline(title)}</h1></div>\n{for_line}    <div class="prose">{intro}</div>\n{"".join(parts)}'
             f'    <p class="back"><a href="/services/systems/">← 回到微型組織管理系統</a></p>\n  </div>\n</section>\n')
    shot = re.search(r'!\[[^\]]*\]\(([^)\s"]+)', body)
    path = f'/appsheet/{slug}/'
    return path, layout(title=f'{title}｜{NAME}', desc=meta.get('description') or title, path=path, body=inner, current='systems',
                        og_image=B.screenshot(shot.group(1)) if shot else None)


def build_portfolio(gi, path_md):
    slug = os.path.splitext(os.path.basename(path_md))[0]
    meta, body = load('portfolio', f'{slug}.md')
    title = meta.get('title') or slug
    rows, labels = B.portfolio_rows(body, gi, f'{slug}.md')
    lab = '、'.join(labels)
    back = '/about/#projects'
    inner = (f'<header class="hero">\n  <div class="wrap">\n    <div class="page-head"><p class="eyebrow"><a href="{back}">作品集</a></p>\n'
             f'    <h1>{M.inline(title)}</h1><p class="lede">{M.esc(lab)}</p></div>\n  </div>\n</header>\n\n'
             f'<section class="pf">\n  <div class="wrap">\n    {rows}\n    <p class="back"><a href="{back}">← 回到做過的專案</a></p>\n  </div>\n</section>\n')
    img = None
    first = re.search(r'!\[[^\]]*\]\(([^)\s"]+)', body)
    if first:
        src = first.group(1)
        img = B.asset(f'portfolio/yt-{src[len("youtube:"):]}.webp') if src.startswith('youtube:') else B.asset(src)
    path = f'/portfolio/{slug}/'
    return path, layout(title=f'{title}｜{NAME}', desc=meta.get('description') or f'{title}：{lab}。', path=path, body=inner,
                        current='about', css=('lightbox',), js=('lightbox', 'yt'), og_image=img)


def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)


def main():
    pages = [build_page('home.md', '/', None, head=False),
             build_page('about.md', '/about/', 'about'),
             build_page('consulting.md', '/services/consulting/', 'consulting'),
             build_page('systems.md', '/services/systems/', 'systems'),
             build_page('contact.md', '/contact/', 'contact', head=False)]
    pages += [build_product(p) for p in sorted(glob.glob(os.path.join(CONTENT, 'products', '*.md'))) if not os.path.basename(p).startswith('_')]
    files = [p for p in sorted(glob.glob(os.path.join(CONTENT, 'portfolio', '*.md'))) if not os.path.basename(p).startswith('_')]
    pages += [build_portfolio(i, p) for i, p in enumerate(files)]
    for path, content in pages:
        write(path.lstrip('/') + 'index.html', content)
    urls = ''.join(f'<url><loc>{SITE}{p}</loc></url>' for p, _ in pages)
    write('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    write('CNAME', DOMAIN + '\n')
    print('wrote', len(pages), 'pages for', DOMAIN)


if __name__ == '__main__':
    main()
