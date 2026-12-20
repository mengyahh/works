"""Block renderers for the pages (the "::: type" blocks in content/*.md). Taken from the 工作 section of the former mengyahh.com."""
import os
import re

import mdlite as M

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = '/assets/work/'
PROJECTS_VISIBLE = None                    # None: show every project; a number: show that many and fold the rest behind "show more"
S = dict(copy='複製 email', copied='已複製', selected='已選取，請按複製', projects_more='看其餘 {n} 個專案', video='播放影片：{label}',
         piece='{label}：作品 {i}')


def asset(src):
    return ASSETS + src


def screenshot(src):
    return asset(src)


def copy_js():
    return '''<script>
(function () {
  var b = document.getElementById('copy');
  if (!b) return;
  b.addEventListener('click', function () {
    var text = document.getElementById('addr').textContent;
    function done(msg) { b.textContent = msg; setTimeout(function () { b.textContent = '@@COPY@@'; }, 1800); }
    function fallback() {
      var r = document.createRange(); r.selectNodeContents(document.getElementById('addr'));
      var s = window.getSelection(); s.removeAllRanges(); s.addRange(r); done('@@SELECTED@@');
    }
    try { navigator.clipboard.writeText(text).then(function () { done('@@COPIED@@'); }, fallback); } catch (e) { fallback(); }
  });
})();
</script>'''.replace('@@COPY@@', S['copy']).replace('@@COPIED@@', S['copied']).replace('@@SELECTED@@', S['selected'])


def section(sid, kicker, inner):
    """kicker: the small label above the heading; leave it empty when the heading already says the same."""
    label = f'    <p class="kicker">{M.esc(kicker)}</p>\n' if kicker else ''
    return f'<section class="block" id="{sid}">\n  <div class="wrap">\n{label}{inner}\n  </div>\n</section>\n'


def r_hero(args, body, page_title):
    lines = body.strip().split('\n')
    eyebrow, rest = lines[0].strip(), '\n'.join(lines[1:])
    bl = M.blocks(rest)
    h1 = next((r for k, r in bl if k == 'h1'), None)
    # The "# " line is an optional statement under the page title; leave it out to show the title alone.
    statement = ''
    if h1:
        title = re.sub(r'\*\*(.+?)\*\*', r'<span class="ask">\1</span>', M.esc(M.heading_text(h1)))
        statement = f'    <p class="statement">{title}</p>\n'
    lede = ''.join(f'<p class="lede">{M.inline(r)}</p>' for k, r in bl if k == 'p')
    return (f'<header class="hero" id="about">\n  <div class="wrap">\n    <div class="page-head"><p class="eyebrow">{M.esc(eyebrow)}</p>\n'
            f'    <h1>{M.esc(page_title)}</h1></div>\n{statement}    {lede}\n  </div>\n</header>\n')


def split_pair(item):
    """"label：text" (or "label: text") -> (label, text)"""
    return re.split(r'[：:]\s*', item, maxsplit=1)


def r_skills(args, body):
    h2, intro, cards, fields, tools = '', '', [], '', ''
    state, cur, in_tools = 'head', None, None
    for kind, raw in M.blocks(body):
        if kind == 'h2':
            h2 = f'    <h2>{M.inline(M.heading_text(raw))}</h2>\n'
        elif kind == 'h3':
            cur = {'title': M.heading_text(raw), 'parts': []}
            cards.append(cur)
            state = 'cards'
        elif kind == 'hr':
            state, cur = 'after', None
        elif kind == 'h4':
            in_tools = {'title': M.heading_text(raw), 'items': []}
            state = 'tools'
        elif state == 'head' and kind == 'p':
            intro += f'    <p class="intro">{M.inline(raw)}</p>\n'
        elif state == 'cards' and cur is not None:
            if kind == 'p':
                cur['parts'].append(f'<p>{M.inline(raw)}</p>')
            elif kind == 'quote':
                cur['parts'].append(f'<p class="note">{M.inline(M.quote_text(raw))}</p>')
            elif kind == 'ul':
                pairs = [split_pair(i) for i in M.list_items(raw)]
                if all(len(p) == 2 for p in pairs):
                    cur['parts'].append('<dl>' + ''.join(f'<dt>{M.inline(a)}</dt><dd>{M.inline(b)}</dd>' for a, b in pairs) + '</dl>')
                else:
                    cur['parts'].append('<ul class="points">' + ''.join(f'<li>{M.inline(i)}</li>' for i in M.list_items(raw)) + '</ul>')
        elif state == 'after' and kind == 'p':
            fields = f'    <p class="fields">{M.inline(raw)}</p>\n'
        elif state == 'tools' and kind == 'ul':
            in_tools['items'] = [split_pair(i) for i in M.list_items(raw)]
    cards_html = ''.join('      <div class="skill">\n        <h3>%s</h3>\n        %s\n      </div>\n' % (M.inline(c['title']), '\n        '.join(c['parts'])) for c in cards)
    if in_tools:
        dl = ''.join(f'<dt>{M.inline(a)}</dt><dd>' + ''.join(f'<span>{M.inline(x.strip())}</span>' for x in re.split(r'[、,，]\s*', b.replace('\n', ''))) + '</dd>'
                     for a, b in in_tools['items'])
        tools = f'\n    <div class="tools">\n      <h3>{M.inline(in_tools["title"])}</h3>\n      <dl>{dl}</dl>\n    </div>'
    return h2 + intro + f'    <div class="skills">\n{cards_html}    </div>\n' + fields + tools


def link_arrow(text, url):
    return f'<a class="plink" href="{url}">{text} {"↗" if re.match(r"https?://", url) else "→"}</a>'


def r_projects(args, body):
    h2, intro, items, after = '', '', [], ''
    state, cur = 'head', None
    for kind, raw in M.blocks(body):
        if kind == 'h2':
            h2 = f'    <h2>{M.inline(M.heading_text(raw))}</h2>\n'
        elif kind == 'h3':
            t = M.heading_text(raw)
            m = re.match(r'^(.*?)\s*\[([^\]]+)\]\(([^)\s]+)\)\s*$', t)
            title, link = (m.group(1), link_arrow(M.esc(m.group(2)), m.group(3))) if m else (t, '')
            cur = {'title': title, 'link': link, 'tags': ''}
            items.append(cur)
            state = 'items'
        elif kind == 'hr':
            state, cur = 'after', None
        elif state == 'head' and kind == 'p':
            intro = f'    <p class="intro">{M.inline(raw)}</p>\n'
        elif state == 'items' and kind == 'p' and cur is not None:
            cur['tags'] = ''.join(f'<span>{M.inline(x.strip())}</span>' for x in re.split(r'[、,，]\s*', raw.replace('\n', '')) if x.strip())
        elif state == 'after' and kind == 'p':
            after = f'    <p class="after">{M.inline(raw)}</p>\n'

    def row(i):
        return f'      <li><span class="head"><span class="type">{M.inline(i["title"])}</span>{i["link"]}</span><span class="tags">{i["tags"]}</span></li>\n'
    shown, rest = (items, []) if PROJECTS_VISIBLE is None else (items[:PROJECTS_VISIBLE], items[PROJECTS_VISIBLE:])
    out = f'    <ul class="projects">\n{"".join(row(i) for i in shown)}    </ul>\n'
    if rest:
        out += (f'    <details class="more-info proj-more">\n      <summary>{S["projects_more"].format(n=len(rest))}</summary>\n'
                f'      <ul class="projects">\n{"".join(row(i) for i in rest)}      </ul>\n    </details>\n')
    return h2 + intro + out + after


def r_process(args, body):
    h2, intro, steps, diag, cur = '', '', [], '', None
    state = 'head'
    for kind, raw in M.blocks(body):
        if kind == 'h2':
            h2 = f'    <h2>{M.inline(M.heading_text(raw))}</h2>\n'
        elif kind == 'h3':
            cur = {'title': M.heading_text(raw), 'text': ''}
            steps.append(cur)
            state = 'steps'
        elif kind == 'hr':
            state = 'after'
        elif state == 'head' and kind == 'p':
            intro = f'    <p class="intro">{M.inline(raw)}</p>\n'
        elif state == 'steps' and kind == 'p' and cur is not None:
            cur['text'] += f'<p>{M.inline(raw)}</p>'
        elif state == 'after' and kind == 'p':
            diag = f'    <p class="diag">{M.inline(raw)}</p>\n'
    lis = ''.join(f'      <li><h3>{M.inline(s["title"])}</h3>{s["text"]}</li>\n' for s in steps)
    return h2 + intro + f'    <ol class="steps">\n{lis}    </ol>\n' + diag


def contact_html(body, email):
    h2, lead, links = 'Contact', '', ''
    for kind, raw in M.blocks(body):
        if kind == 'h2':
            h2 = M.inline(M.heading_text(raw))
        elif kind == 'p':
            lead += ('<br>' if lead else '') + M.inline(raw)
        elif kind == 'ul':
            for item in M.list_items(raw):
                m = re.match(r'^\[([^\]]+)\]\(([^)\s]+)\)$', item)
                if not m:
                    raise SystemExit(f'content/work/about.md: ::: contact links must look like "- [文字](網址)" (got "{item[:30]}")')
                links += f'      <a href="{m.group(2)}">{M.esc(m.group(1))}</a>\n'
    links_html = f'    <div class="links">\n{links}    </div>\n' if links else ''
    return (f'<section class="contact" id="contact">\n  <div class="wrap">\n    <h2>{h2}</h2>\n    <p class="lead">{lead}</p>\n'
            f'    <div class="mailbox">\n      <span class="addr" id="addr">{M.esc(email)}</span>\n      <button type="button" id="copy">{S["copy"]}</button>\n    </div>\n'
            f'{links_html}  </div>\n</section>\n')


def r_tools(args, body):
    """A short block: heading, paragraphs, a list, and a closing link (a paragraph that is only a link)."""
    out = ''
    for kind, raw in M.blocks(body):
        if kind == 'h2':
            out += f'    <h2>{M.inline(M.heading_text(raw))}</h2>\n'
        elif kind == 'p':
            cls = 'sys-more' if re.match(r'^\[[^\]]+\]\([^)\s]+\)$', raw.strip()) else 'intro'
            out += f'    <p class="{cls}">{M.inline(raw)}</p>\n'
        elif kind == 'ul':
            out += '    <ul class="points">' + ''.join(f'<li>{M.inline(i)}</li>' for i in M.list_items(raw)) + '</ul>\n'
    return out


def r_features(args, body):
    items = []
    for kind, raw in M.blocks(body):
        if kind == 'h3':
            items.append({'title': M.heading_text(raw), 'text': ''})
        elif kind == 'p' and items:
            items[-1]['text'] = raw
    cells = ''.join(f'      <div class="feature">\n        <h3>{M.inline(i["title"])}</h3>\n        <p>{M.inline(i["text"])}</p>\n      </div>\n' for i in items)
    return f'    <div class="feature-grid">\n{cells}    </div>\n'


def r_screens(args, body):
    shots, note, after = [], '', False
    for kind, raw in M.blocks(body):
        if kind == 'img':
            alt, src, cap = M.IMG.match(raw).groups()
            shots.append(f'        <div class="screen-shot">\n          <img src="{screenshot(src)}" alt="{M.esc(alt)}" loading="lazy">\n          <p>{M.inline(cap or "")}</p>\n        </div>\n')
        elif kind == 'hr':
            after = True
        elif kind == 'p' and after:
            note = f'      <p class="chart-caption">{M.inline(raw)}</p>\n'
    return (f'    <div class="screens-block">\n      <p class="chart-title">{M.inline(args)}</p>\n      <div class="screens-grid">\n{"".join(shots)}'
            f'      </div>\n{note}    </div>\n')


def r_note(args, body):
    return f'    <p class="reference-note">{M.inline(body.strip())}</p>\n'


def r_callout(args, body):
    paras, links = [], []
    for kind, raw in M.blocks(body):
        if kind == 'p':
            paras.append(M.inline(raw))
        elif kind == 'ul':
            for item in M.list_items(raw):
                m = re.match(r'^\[([^\]]+)\]\(([^)\s]+)\)$', item)
                if not m:
                    raise SystemExit(f'::: callout buttons must look like "- [文字](網址)" (got "{item[:30]}")')
                links.append((m.group(1), m.group(2)))
    cls = 'callout open' if args.strip() == 'open' else 'callout'
    q = chr(34)
    btns = ''.join(f'<a class="cta-btn{"" if i == 0 else " secondary"}" href="{u}"{"" if u.startswith("mailto:") else " target=" + q + "_blank" + q + " rel=" + q + "noopener" + q}>{M.esc(t)}</a>\n        '
                   for i, (t, u) in enumerate(links))
    cta = f'\n      <div class="cta-row">\n        {btns.rstrip()}\n      </div>' if links else ''
    return f'    <div class="{cls}">\n      {"<br><br>".join(paras)}{cta}\n    </div>\n'


def portfolio_rows(body, gi, name):
    rows, cur = [], None
    for kind, raw in M.blocks(body):
        if kind == 'h2':
            cur = {'label': M.heading_text(raw), 'desc': [], 'media': []}
            rows.append(cur)
        elif cur is None:
            continue
        elif kind == 'img':
            cur['media'].append(raw)
        elif kind in ('p', 'quote') and not cur['media']:
            cur['desc'].append(raw)
    out = []
    for ri, r in enumerate(rows):
        n = len(r['media'])
        has_video = any('(youtube:' in m for m in r['media'])
        cls = 'wide' if has_video else {1: 'c1', 2: 'c2'}.get(n, 'c3')
        gid, items = f'pf-{gi}-{ri}', []
        for i, raw in enumerate(r['media'], 1):
            lm = M.LINKED_IMG.match(raw)
            if lm:
                alt, src, cap, href = lm.groups()
            else:
                alt, src, cap = M.IMG.match(raw).groups()
                href = None
            figcap = f'<figcaption>{M.inline(cap)}</figcaption>' if cap else ''
            if src.startswith('youtube:'):
                yid = src[len('youtube:'):]
                poster = f'portfolio/yt-{yid}.webp'
                w, h = M.image_size(os.path.join(ROOT, 'assets', 'work', poster))
                items.append(f'<figure class="pf-item"><button type="button" class="yt" data-yt="{M.esc(yid)}" aria-label="{M.esc(S["video"].format(label=r["label"]))}">'
                             f'<img src="{asset(poster)}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'
                             f'<span class="yt-play" aria-hidden="true"></span></button>{figcap}</figure>')
                continue
            full = os.path.join(ROOT, 'assets', 'work', src)
            if not os.path.isfile(full):
                raise SystemExit(f'{name}: picture "{src}" not found in assets/work/')
            thumb = re.sub(r'\.(\w+)$', r'-t.\1', src)
            if not os.path.isfile(os.path.join(ROOT, 'assets', 'work', thumb)):
                thumb = src
            w, h = M.image_size(os.path.join(ROOT, 'assets', 'work', thumb))
            a = alt or S['piece'].format(label=r['label'], i=i)
            if href:
                items.append(f'<figure class="pf-item"><a class="out" href="{M.esc(href)}" target="_blank" rel="noopener">'
                             f'<img src="{asset(thumb)}" width="{w}" height="{h}" alt="{M.esc(a)}" loading="lazy" decoding="async"></a>{figcap}</figure>')
            else:
                items.append(f'<figure class="pf-item"><a class="ph" href="{asset(src)}" data-group="{gid}" data-title="{M.esc(r["label"])}" data-alt="{M.esc(a)}">'
                             f'<img src="{asset(thumb)}" width="{w}" height="{h}" alt="{M.esc(a)}" loading="lazy" decoding="async"></a>{figcap}</figure>')
        desc = ''.join(f'<p>{M.inline(d.replace("@SITE/", "/"))}</p>' for d in r['desc'])
        out.append(f'<article class="pf-row"><div class="pf-info"><h2>{M.esc(r["label"])}</h2>{desc}</div>'
                   f'<div class="pf-grid {cls}">{"".join(items)}</div></article>')
    return ''.join(out), [r['label'] for r in rows]
