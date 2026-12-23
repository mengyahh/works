#!/usr/bin/env python3
"""Build mengyahh.com (萌芽 Meng Ya) from content/**/*.md.

    python scripts/build.py

content/home.md          -> /
content/about.md         -> /about/
content/experience.md    -> /experience/
content/consulting.md    -> /services/consulting/
content/systems.md       -> /services/systems/
content/contact.md       -> /contact/
content/products/*.md    -> /appsheet/<name>/      one page per system
content/portfolio/*.md   -> /portfolio/<name>/     project galleries
content/redirects.txt    -> a redirect page for every address of the former site (and 404.html for the rest)
Also writes sitemap.xml, robots.txt and CNAME. Standard library only.
Set GOATCOUNTER= (empty) to build without view counting.
"""
import glob
import html
import json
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
    ('經歷', '/experience/', 'experience'),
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


def layout(*, title, desc, path, body, current=None, css=(), js=(), og_image=None, noindex=False):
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
{'<meta name="robots" content="noindex,nofollow">' if noindex else ''}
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


def prose_block(body):
    """Plain copy: "## " heading, paragraphs, "- " bullets and "1. " numbered items (bold lead-ins work through **text**)."""
    out = ''
    for kind, raw in M.blocks(body):
        lines = [l for l in raw.split('\n') if l.strip()]
        if kind == 'h2':
            out += f'    <h2>{M.inline(M.heading_text(raw))}</h2>\n'
        elif kind == 'p' and all(re.match(r'\d+[.、]\s', l) for l in lines):
            out += '    <ol class="points">' + ''.join(f'<li>{M.inline(re.sub(r"^\d+[.、]\s+", "", l))}</li>' for l in lines) + '</ol>\n'
        elif kind == 'ul':
            out += '    <ul class="points">' + ''.join(f'<li>{M.inline(x)}</li>' for x in M.list_items(raw)) + '</ul>\n'
        elif kind == 'p':
            out += f'    <p class="lede">{M.inline(raw)}</p>\n'
    return out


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
        elif typ == 'prose':
            parts.append(B.section('prose', '', prose_block(body)))
        elif typ == 'timeline':
            parts.append(B.section('timeline', '', timeline_block(body)))
        elif typ in ('services', 'skills', 'process', 'projects'):
            render = {'services': B.r_skills, 'skills': B.r_skills, 'process': B.r_process, 'projects': B.r_projects}[typ]
            inner = render(args, body)
            h2 = re.search(r'<h2>(.*?)</h2>', inner)
            label = args if typ == 'process' and not (h2 and args in h2.group(1)) else ''      # the small label above the heading
            parts.append(B.section(typ, label, inner))
        else:
            raise SystemExit(f'content/{name}: unknown block "::: {typ}"')
    return ''.join(parts)


def product_list():
    """[(slug, front matter, text)] of content/products/, in the order given by "order:"."""
    found = []
    for p in glob.glob(os.path.join(CONTENT, 'products', '*.md')):
        slug = os.path.splitext(os.path.basename(p))[0]
        if not slug.startswith('_'):
            meta, body = load('products', f'{slug}.md')
            found.append((int(meta.get('order', '99')), slug, meta, body))
    return [w[1:] for w in sorted(found, key=lambda w: w[0])]


def timeline_block(body):
    """The 經歷 page: nodes on a vertical line, newest first. Each node is a year (range) with its projects: title, optional period, link, summary."""
    h2, intro, nodes = '', '', []
    for kind, raw in M.blocks(body):
        if kind == 'h2':
            h2 = f'    <h2>{M.inline(M.heading_text(raw))}</h2>\n'
        elif kind == 'h3':
            nodes.append({'label': M.heading_text(raw), 'items': []})
        elif kind == 'h4' and nodes:
            t = M.heading_text(raw)
            m = re.match(r'^(.*?)\s*\[([^\]]+)\]\(([^)\s]+)\)\s*$', t)
            title, link = (m.group(1), B.link_arrow(M.esc(m.group(2)), m.group(3))) if m else (t, '')
            m = re.match(r'^(.*?)（([^）]+)）$', title)
            title, period = (m.group(1), m.group(2)) if m else (title, '')
            nodes[-1]['items'].append({'title': title, 'period': period, 'link': link, 'text': '', 'list': ''})
        elif kind == 'p' and nodes and nodes[-1]['items']:
            nodes[-1]['items'][-1]['text'] = M.inline(raw)
        elif kind == 'ul' and nodes and nodes[-1]['items']:
            lines = [re.sub(r'^\s*[-*]\s+', '', x) for x in raw.split('\n') if x.strip()]
            nodes[-1]['items'][-1]['list'] = '<ul>' + ''.join(f'<li>{M.inline(x)}</li>' for x in lines) + '</ul>'
        elif kind == 'p' and not nodes:
            intro = f'    <p class="intro">{M.inline(raw)}</p>\n'
    lis = ''
    for n in nodes:                                                                      # one dot per project; the year label is shown once per group
        for k, i in enumerate(n['items']):
            period = f'<span class="tl-period">{M.esc(i["period"])}</span>' if i['period'] else ''
            when = f'<span class="when">{M.esc(n["label"])}</span>' if k == 0 else '<span class="when"></span>'
            lis += (f'      <li>{when}<div class="what"><h3>{M.inline(i["title"])}{period}{i["link"]}</h3>'
                    f'<p>{i["text"]}</p>{i["list"]}</div></li>\n')
    return h2 + intro + f'    <ol class="timeline">\n{lis}    </ol>\n'


CHART_PATH = '/experience/chart/'            # an unlisted page: not in the menu, the sitemap or any link
CHART_FROM, CHART_TO = 2015, 2027            # axis: 2015 .. 2026
CHART_SPLIT = {                              # the chart lists every job on its own bar
    '影像與美編製作': [
        ('《通關升級！》書籍美編後製', '書籍的美編後製。'),
        ('【2023 數據賦能公益創新】線上課程剪輯', '線上課程的影片剪輯。'),
        ('《相遇‧連結：大家的東興圳》影片製作', '影片製作。'),
        ('YouTube 頻道標題規劃與封面美編', '頻道的標題規劃，以及封面的美編製作。'),
    ]}
CHART_SKIP = {'專職轉為自由接案'}            # told by the two colours and the legend instead


def chart_pos(part, end):
    if part == '至今':
        return float(CHART_TO)
    m = re.match(r'^(\d{4})(?:/(\d{1,2}))?$', part)
    y, mo = int(m.group(1)), m.group(2)
    return y + (int(mo) - (0 if end else 1)) / 12 if mo else y + (1 if end else 0)


def chart_label_px(s):
    return sum(15 if ord(c) > 0x2E80 else 8.5 for c in s)


def build_chart():
    """/experience/chart/ : the same entries as 經歷, as parallel bars on a year axis; details show on hover, focus or tap."""
    meta, text = load('experience.md')
    body = [b for t, a, b in M.directives(text[text.find(':::'):]) if t == 'timeline'][0]
    items = []
    for kind, raw in M.blocks(body):
        if kind == 'h4':
            t = M.heading_text(raw)
            m = re.match(r'^(.*?)\s*\[([^\]]+)\]\(([^)\s]+)\)\s*$', t)
            title, link = (m.group(1), (m.group(2), m.group(3))) if m else (t, None)
            m = re.match(r'^(.*?)（([^）]+)）$', title)
            title, period = (m.group(1), m.group(2)) if m else (title, '')
            items.append({'title': title, 'period': period, 'link': link, 'text': '', 'list': []})
        elif kind == 'p' and items:
            items[-1]['text'] = raw
        elif kind == 'ul' and items:
            items[-1]['list'] = M.list_items(raw)
    flat = []
    for it in items:
        if it['title'] in CHART_SKIP:
            continue
        for t, x in CHART_SPLIT.get(it['title'], [(None, None)]):
            flat.append(it if t is None else {**it, 'title': t, 'text': x, 'list': [], 'link': None})
    span_y = CHART_TO - CHART_FROM
    for it in flat:
        a, _, z = it['period'].partition('–')
        it['s'], it['e'] = chart_pos(a, False), chart_pos(z or a, True)
        it['job'] = '｜' in it['title']
        it['label'] = it['title'].split('｜')[0] if it['job'] else it['title']
    flat.sort(key=lambda i: (round(i['e'], 3), round(i['s'], 3)), reverse=True)
    rows = ''
    for it in flat:
        s, e = (it['s'] - CHART_FROM) / span_y * 100, (it['e'] - CHART_FROM) / span_y * 100
        w = max(e - s, 1.1)
        side = f'left: calc({s + w:.3f}% + 8px)' if 100 - (s + w) >= (chart_label_px(it['label']) + 18) / 940 * 100 else f'right: calc({100 - s:.3f}% + 8px)'
        d = f'<h4>{M.esc(it["title"])}</h4><p class="gt-when">{M.esc(it["period"])}</p>'
        if it['text']:
            d += f'<p>{M.inline(it["text"])}</p>'
        if it['list']:
            d += '<ul>' + ''.join(f'<li>{M.inline(x)}</li>' for x in it['list']) + '</ul>'
        if it['link']:
            d += f'<p class="gt-link">{B.link_arrow(M.esc(it["link"][0]), it["link"][1])}</p>'
        rows += (f'      <li class="gt-row{" job" if it["job"] else ""}" tabindex="0" style="--s:{s:.3f}%;--w:{w:.3f}%">'
                 f'<span class="gt-label" style="{side}">{M.esc(it["label"])}</span>'
                 f'<span class="gt-track"><span class="gt-bar"></span></span><div class="gt-detail">{d}</div></li>\n')
    years = ''.join(f'<span>{y}</span>' for y in range(CHART_FROM, CHART_TO))
    chart = ('<div class="gantt">\n  <p class="gt-legend"><span class="a"><i></i>自由接案與專案（2021/11 起）</span>'
             '<span class="b"><i></i>專職或兼職任職（至 2021/11）</span></p>\n'
             f'  <div class="gt-axis">{years}</div>\n  <ol class="gt-rows">\n{rows}  </ol>\n</div>\n')
    intro = '專案經驗以人文、生態、政策及非營利組織等領域為主。滑鼠移到橫條上（手機點一下），會顯示工作內容。'
    body_html = (page_head('經歷') +
                 B.section('timeline', '', f'    <h2>專案經驗</h2>\n    <p class="intro">{intro}</p>\n{chart}'))
    return CHART_PATH, layout(title=f'經歷｜{NAME}', desc=meta.get('description', ''), path=CHART_PATH, body=body_html,
                              current='experience', js=('gantt',), noindex=True)


def system_columns():
    """One card per system, taken from its own page: name, who it suits and a one-sentence summary. Features and screens are on the page itself."""
    cols = []
    for slug, meta, body in product_list():
        url = f'/appsheet/{slug}/'
        cols.append(f'      <article class="syscol" id="{slug}">\n        <h3><a href="{url}">{M.inline(meta.get("title", slug))}</a></h3>\n'
                    f'        <p class="sys-for">適用對象：{M.inline(meta.get("for", ""))}</p>\n        <p>{M.inline(meta.get("summary", ""))}</p>\n'
                    f'        <p class="sys-more"><a href="{url}">看詳細功能與畫面 →</a></p>\n      </article>\n')
    return f'    <div class="syscols">\n{"".join(cols)}    </div>\n'


def build_systems():
    """/services/systems/ : the systems side by side, then how they are offered, who they suit, what AppSheet is and the FAQ."""
    meta, text = load('systems.md')
    first = text.find(':::')
    lede = ' '.join(r for k, r in M.blocks(text[:first]) if k == 'p')
    labels = [x.strip() for x in meta.get('nav', '').split('|') if x.strip()]
    ids = ['works', 'services', 'fit', 'what', 'faq']
    detail_ids = ['fit', 'what']
    parts, button, faq = [], '', []
    for typ, args, body in M.directives(text[first:]):
        found = M.blocks(body)
        h2 = f'    <h2>{M.inline(args)}</h2>\n'
        paras = ''.join(f'    <p class="intro">{M.inline(r)}</p>\n' for k, r in found if k == 'p')
        items = [i for k, r in found if k == 'ul' for i in M.list_items(r)]
        if typ == 'systemlist':
            parts.append(B.section('works', '', h2 + paras + system_columns()))
        elif typ == 'offers':
            cards = ''
            for item in items:
                m = re.match(r'^\*\*(.+?)\*\*\s*(.*)$', item)
                label, what = (m.group(1).rstrip('：:'), m.group(2)) if m else (item, '')
                cards += f'      <div class="offer"><h4>{M.inline(label)}</h4><p>{M.inline(what)}</p></div>\n'
            notes = ''.join(f'    <p class="offer-note">{M.inline(r)}</p>\n' for k, r in found if k == 'p')
            parts.append(B.section('services', '', h2 + f'    <div class="offers">\n{cards}    </div>\n{notes}'))
        elif typ == 'details':
            lis = ''.join(f'      <li>{M.inline(i)}</li>\n' for i in items)
            parts.append(B.section(detail_ids.pop(0), '', h2 + paras + f'    <ul class="points">\n{lis}    </ul>\n'))
        elif typ == 'faq':
            for kind, raw in found:
                if kind == 'h3':
                    faq.append([M.heading_text(raw), ''])
                elif kind == 'p' and faq:
                    faq[-1][1] = (faq[-1][1] + ' ' + raw).strip()
            rows = ''.join(f'      <div class="faq-item"><h3>{M.inline(q)}</h3><p>{M.inline(a)}</p></div>\n' for q, a in faq)
            parts.append(B.section('faq', '', h2 + f'    <div class="faq">\n{rows}    </div>\n'))
        elif typ == 'button':
            button = r_button(body)
        else:
            raise SystemExit(f'content/systems.md: unknown block "::: {typ}"')
    nav = ''.join(f'<a href="#{i}">{M.esc(t)}</a>' for i, t in zip(ids, labels))
    head = page_head(meta['title'], lede) + f'<nav class="page-nav" aria-label="頁內導覽"><div class="wrap">{nav}</div></nav>\n'
    data = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}, ensure_ascii=False)
    path = '/services/systems/'
    return path, layout(title=f'{meta["title"]}｜{NAME}', desc=meta.get('description', ''), path=path,
                        body=head + ''.join(parts) + button + f'<script type="application/ld+json">{data.replace("</", "<" + chr(92) + "/")}</script>\n',
                        current='systems')


def redirect_page(target):
    """A page that sends the visitor (and search engines) on; the query and #anchor are kept when scripts run."""
    t, full = esc(target), esc(target if target.startswith('http') else SITE + target)
    return (f'<!doctype html>\n<html lang="zh-Hant">\n<head>\n<meta charset="utf-8">\n<title>頁面已搬家</title>\n'
            f'<script>location.replace({json.dumps(target)} + location.search + location.hash)</script>\n'
            f'<meta http-equiv="refresh" content="0; url={t}">\n<link rel="canonical" href="{full}">\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n</head>\n<body>\n'
            f'<p>這個頁面搬到新網址了：<a href="{t}">{full}</a></p>\n</body>\n</html>\n')


# addresses that have no redirect page of their own (e.g. pictures, or a mistyped address under the old blog)
NOT_FOUND_SCRIPT = """<script>
(function () {
  var p = location.pathname;
  if (/^\\/(blog|cooking|en|ja|assets\\/blog|assets\\/cooking)(\\/|$)/.test(p)) location.replace('https://notes.mengyahh.com' + p + location.search + location.hash);
  else if (/^\\/work(\\/|$)/.test(p)) location.replace('/');
})();
</script>"""


def redirects():
    for line in open(os.path.join(CONTENT, 'redirects.txt'), encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            yield line.split()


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
    back = '/experience/'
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
                        current='experience', css=('lightbox',), js=('lightbox', 'yt'), og_image=img)


def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)


def main():
    pages = [build_page('home.md', '/', None, head=False),
             build_page('about.md', '/about/', 'about'),
             build_page('experience.md', '/experience/', 'experience'),
             build_page('consulting.md', '/services/consulting/', 'consulting'),
             build_systems(),
             build_page('contact.md', '/contact/', 'contact', head=False)]
    pages += [build_product(p) for p in sorted(glob.glob(os.path.join(CONTENT, 'products', '*.md'))) if not os.path.basename(p).startswith('_')]
    files = [p for p in sorted(glob.glob(os.path.join(CONTENT, 'portfolio', '*.md'))) if not os.path.basename(p).startswith('_')]
    pages += [build_portfolio(i, p) for i, p in enumerate(files)]
    for path, content in pages:
        write(path.lstrip('/') + 'index.html', content)
    chart_path, chart_page = build_chart()                  # written, but kept out of `pages`: no sitemap entry
    write(chart_path.lstrip('/') + 'index.html', chart_page)
    real = {p for p, _ in pages} | {chart_path}
    for old, new in redirects():
        if old in real:
            raise SystemExit(f'content/redirects.txt: {old} is a real page')
        page = redirect_page(new)
        if old == '/work/':
            page = page.replace('<script>', "<script>if (location.hash === '#projects') location.replace('/experience/'); "
                                "else if (location.hash === '#appsheet') location.replace('/services/systems/'); else ", 1)
        write(old.lstrip('/') + 'index.html', page)
    body = page_head('找不到這個頁面', '請回[首頁](/)看看。')
    write('404.html', layout(title=f'找不到這個頁面｜{NAME}', desc='', path='/404.html', body=body).replace('<head>', '<head>\n' + NOT_FOUND_SCRIPT, 1))
    urls = ''.join(f'<url><loc>{SITE}{p}</loc></url>' for p, _ in pages)
    write('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    write('CNAME', DOMAIN + '\n')
    print('wrote', len(pages), '+ 1 unlisted pages for', DOMAIN)


if __name__ == '__main__':
    main()
