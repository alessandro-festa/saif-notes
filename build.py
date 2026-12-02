#!/usr/bin/env python3
"""SAIF Notes — static site builder.

    python3 build.py            # build into ./site
    python3 build.py --serve    # build, then serve http://127.0.0.1:8000 (rebuilds on change)

Content lives in content/: site.yaml (parts, groups, order) and chapters/*.md.
Chapter Markdown supports a few blocks on top of standard Markdown:

    ## Section title            -> numbered section
    :::side ... :::             -> right-hand column of the current section
    :::short ... :::            -> "In short" box (end of chapter)
    :::box green|blue|yellow|red|dash  [Title] ... :::   -> tinted note box
    ```diagram ... ```          -> hand-drawn SVG diagram (DSL, see render_diagram)
    ```yaml / ```bash ...       -> dashed code card
"""
import html
import http.server
import os
import re
import shutil
import socketserver
import sys
import threading
import time

import markdown
import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")
STATIC = os.path.join(ROOT, "static")
OUT = os.path.join(ROOT, "site")
BASE = os.environ.get("SAIF_NOTES_BASE", "/")  # set to "/repo-name/" for GitHub Pages project sites

esc = html.escape


# ============================================================ diagrams
TINTS = {"b": "tint-b", "g": "tint-g", "y": "tint-y", "r": "tint-r", "p": "tint-p", "n": "tint-n",
         "o": "tint-o", "a": "tint-a", "plain": ""}


def render_diagram(src):
    """Tiny grid DSL -> SVG.

    grid W H [gap_x gap_y]          cell size (default 170 54) and gaps (default 36 40)
    node ID C,R[,SPAN] "Title" ["sub"] [b|g|y|r|p|n|o|a|plain] [dash]
    group C,R,CS,RS "label"         dashed container drawn behind nodes (C,R may be fractional)
    edge A -> B ["label"] [dash] [both]
    note C,R "text"                 free text
    """
    cw, ch, gx, gy = 170, 54, 36, 40
    nodes, groups, edges, notes = {}, [], [], []
    tok = lambda line: re.findall(r'"[^"]*"|\S+', line)
    for raw in src.strip().splitlines():
        line = raw.split("#", 1)[0].rstrip() if not raw.strip().startswith('"') else raw
        if not line.strip():
            continue
        t = tok(line)
        k = t[0]
        if k == "grid":
            cw, ch = int(t[1]), int(t[2])
            if len(t) > 4:
                gx, gy = int(t[3]), int(t[4])
        elif k == "node":
            pos = [float(v) for v in t[2].split(",")]
            strs = [s.strip('"') for s in t[3:] if s.startswith('"')]
            flags = [s for s in t[3:] if not s.startswith('"')]
            tint = next((TINTS[f] for f in flags if f in TINTS), "")
            nodes[t[1]] = dict(c=pos[0], r=pos[1], span=pos[2] if len(pos) > 2 else 1,
                               title=strs[0], sub=strs[1] if len(strs) > 1 else "",
                               tint=tint, dash="dash" in flags)
        elif k == "group":
            c, r, cs, rs = [float(v) for v in t[1].split(",")]
            groups.append(dict(c=c, r=r, cs=cs, rs=rs, label=t[2].strip('"') if len(t) > 2 else ""))
        elif k == "edge":
            strs = [s.strip('"') for s in t[4:] if s.startswith('"')]
            flags = [s for s in t[4:] if not s.startswith('"')]
            edges.append(dict(a=t[1], b=t[3], label=strs[0] if strs else "", dash="dash" in flags,
                              both="both" in flags))
        elif k == "note":
            c, r = [float(v) for v in t[1].split(",")]
            notes.append(dict(c=c, r=r, text=t[2].strip('"')))

    # widen the column gap so labels on horizontal arrows fit between boxes
    for e in edges:
        if e["label"] and e["a"] in nodes and e["b"] in nodes and nodes[e["a"]]["r"] == nodes[e["b"]]["r"]:
            gx = max(gx, int(len(e["label"]) * 7.2) + 22)
    pad = 14
    X = lambda c: pad + c * (cw + gx)
    Y = lambda r: pad + 18 + r * (ch + gy)

    def geom(n):
        x, y = X(n["c"]), Y(n["r"])
        w = n["span"] * cw + (n["span"] - 1) * gx
        return x, y, w, ch

    maxx = max([geom(n)[0] + geom(n)[2] for n in nodes.values()] +
               [X(g["c"] + g["cs"]) - gx + 10 for g in groups] + [0]) + pad
    maxy = max([geom(n)[1] + ch for n in nodes.values()] +
               [Y(g["r"] + g["rs"]) - gy + 12 for g in groups] + [0]) + pad
    out = ['<svg class="dg" viewBox="0 0 %d %d" role="img" xmlns="http://www.w3.org/2000/svg">' % (maxx, maxy)]
    for g in groups:
        x, y = X(g["c"]) - 10, Y(g["r"]) - 26
        w = g["cs"] * (cw + gx) - gx + 20
        h = g["rs"] * (ch + gy) - gy + 38
        out.append('<rect class="grp" x="%d" y="%d" width="%d" height="%d" rx="8"/>' % (x, y, w, h))
        if g["label"]:
            out.append('<text class="grp-l" x="%d" y="%d">%s</text>' % (x + w / 2, y + 16, esc(g["label"])))
    for e in edges:
        a, b = nodes[e["a"]], nodes[e["b"]]
        ax, ay, aw, ah = geom(a)
        bx, by, bw, bh = geom(b)
        acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
        if abs(acy - bcy) < 1:                       # same row: horizontal
            if bcx > acx:
                pts = [(ax + aw, acy), (bx - 3, bcy)]
            else:
                pts = [(ax, acy), (bx + bw + 3, bcy)]
        elif abs(acx - bcx) < 1 or (bx < ax + aw and ax < bx + bw):   # overlapping columns: vertical
            xs = (max(ax, bx) + min(ax + aw, bx + bw)) / 2
            pts = [(xs, ay + ah), (xs, by - 3)] if bcy > acy else [(xs, ay), (xs, by + bh + 3)]
        else:                                         # elbow: down/up, across, down/up
            if bcy > acy:
                my = ay + ah + (by - ay - ah) / 2
                pts = [(acx, ay + ah), (acx, my), (bcx, my), (bcx, by - 3)]
            else:
                my = by + bh + (ay - by - bh) / 2
                pts = [(acx, ay), (acx, my), (bcx, my), (bcx, by + bh + 3)]
        d = "M" + " L".join("%.1f %.1f" % p for p in pts)
        cls = "ln a" + (" dsh" if e["dash"] else "")
        extra = ' marker-start="url(#ah)"' if e["both"] else ""
        out.append('<path class="%s" d="%s"%s/>' % (cls, d, extra))
        if e["label"]:
            (x1, y1), (x2, y2) = pts[len(pts) // 2 - 1], pts[len(pts) // 2]
            mx, my2 = (x1 + x2) / 2, (y1 + y2) / 2
            if abs(y1 - y2) < 1:
                out.append('<text class="el" x="%.1f" y="%.1f">%s</text>' % (mx, my2 - 6, esc(e["label"])))
            else:
                out.append('<text class="el l" x="%.1f" y="%.1f">%s</text>' % (mx + 6, my2 + 4, esc(e["label"])))
    for n in nodes.values():
        x, y, w, h = geom(n)
        cls = "nd " + n["tint"] + (" dsh" if n["dash"] else "")
        out.append('<rect class="%s" x="%d" y="%d" width="%d" height="%d" rx="7"/>' % (cls, x, y, w, h))
        if n["sub"]:
            out.append('<text class="nt" x="%.1f" y="%.1f">%s</text>' % (x + w / 2, y + h / 2 - 3, esc(n["title"])))
            out.append('<text class="ns" x="%.1f" y="%.1f">%s</text>' % (x + w / 2, y + h / 2 + 14, esc(n["sub"])))
        else:
            out.append('<text class="nt" x="%.1f" y="%.1f">%s</text>' % (x + w / 2, y + h / 2 + 6, esc(n["title"])))
    for nt in notes:
        out.append('<text class="dn" x="%.1f" y="%.1f">%s</text>' % (X(nt["c"]), Y(nt["r"]) + 20, esc(nt["text"])))
    out.append("</svg>")
    return "".join(out)


# ============================================================ markdown
MD_EXT = ["tables", "fenced_code", "attr_list", "sane_lists", "md_in_html"]


def md(text):
    return markdown.markdown(text, extensions=MD_EXT, output_format="html")


def fenced_specials(text, store):
    """Replace ```diagram and code fences with placeholders before Markdown."""
    def repl(m):
        lang, body = (m.group(1) or "").strip(), m.group(2)
        key = "\u0001%d\u0001" % len(store)
        if lang == "diagram":
            store.append('<figure class="dgw">%s</figure>' % render_diagram(body))
        else:
            store.append('<pre class="cmd %s"><code>%s</code></pre>' % (esc(lang), esc(body.rstrip("\n"))))
        return "\n\n" + key + "\n\n"
    return re.sub(r"^```([\w-]*)\n(.*?)^```\s*$", repl, text, flags=re.S | re.M)


def restore(htmltxt, store):
    for i, frag in enumerate(store):
        key = "\u0001%d\u0001" % i
        htmltxt = htmltxt.replace("<p>%s</p>" % key, frag).replace(key, frag)
    return htmltxt


def render_blocks(text, store):
    """:::box / :::short blocks -> HTML (content rendered as Markdown)."""
    def repl(m):
        kind, arg, body = m.group(1), (m.group(2) or "").strip(), m.group(3)
        inner = restore(md(body), store)
        if kind == "short":
            return '\n\n<div class="short"><span class="short-k">In short&nbsp;:</span> %s</div>\n\n' % \
                re.sub(r"^<p>|</p>$", "", inner.strip())
        if kind == "box":
            parts = arg.split(None, 1)
            tint = parts[0] if parts else "blue"
            title = parts[1] if len(parts) > 1 else ""
            h = '<div class="bxh">%s</div>' % esc(title) if title else ""
            return '\n\n<div class="bx tint-%s">%s%s</div>\n\n' % (esc(tint), h, inner)
        return m.group(0)
    prev = None
    while prev != text:  # innermost first
        prev = text
        text = re.sub(r"^:::(box|short)[ \t]*([^\n]*)\n((?:(?!^:::(?:box|short|side)).)*?)^:::\s*$",
                      repl, text, flags=re.S | re.M)
    return text


def render_chapter_body(text):
    store = []
    text = fenced_specials(text, store)
    text = render_blocks(text, store)
    # split into sections on "## "
    chunks = re.split(r"^## +(.+)$", text, flags=re.M)
    intro, secs = chunks[0], list(zip(chunks[1::2], chunks[2::2]))
    out = []
    if intro.strip():
        out.append('<div class="intro">%s</div>' % restore(md(intro), store))
    tail = ""
    for i, (title, body) in enumerate(secs, 1):
        side = ""
        m = re.search(r"^:::side\s*\n(.*?)^:::\s*$", body, flags=re.S | re.M)
        if m:
            side = restore(md(m.group(1)), store)
            body = body[:m.start()] + body[m.end():]
        # a trailing "In short" box belongs after the sections
        sm = re.search(r'\n\n<div class="short">.*?</div>\n\n\s*$', body, flags=re.S)
        if sm and i == len(secs):
            tail = sm.group(0)
            body = body[:sm.start()]
        main = restore(md(body), store)
        anchor = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        head = '<h2 class="sec-h" id="%s"><span class="no">%d.</span> <span class="u">%s</span></h2>' % (
            anchor, i, esc(title))
        vb = [float(w) for w in re.findall(r'viewBox="0 0 ([\d.]+) [\d.]+"', side)]
        if side and vb and max(vb) > 470:   # wide diagram: stack it full width under the text
            out.append('<section class="sec wide">%s%s<div class="col-w">%s</div></section>' % (head, main, side))
        elif side:
            out.append('<section class="sec cols"><div class="col-m">%s%s</div><div class="col-s">%s</div></section>'
                       % (head, main, side))
        else:
            out.append('<section class="sec">%s%s</section>' % (head, main))
    if tail:
        out.append(restore(tail, store))
    return "\n".join(out)


# ============================================================ versions
VERSIONS = {}   # filled by load(): content/versions.yaml
VERSION_SAFE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+\-]{0,63}$")


def load_versions():
    data = yaml.safe_load(open(os.path.join(CONTENT, "versions.yaml"), encoding="utf-8"))
    VERSIONS.clear()
    VERSIONS.update(data)
    return data


def subst_versions(text, where="?"):
    """{{v.key}}, {{v.key|minor}}, {{v.key|major}} -> the value from content/versions.yaml."""
    def repl(m):
        key, flt = m.group(1), m.group(2)
        e = VERSIONS["versions"].get(key)
        if e is None:
            raise SystemExit("unknown version key {{v.%s}} in %s (add it to content/versions.yaml)" % (key, where))
        v = e["value"]
        for item in (v if isinstance(v, list) else [v]):
            if str(item) and not VERSION_SAFE.match(str(item)):   # never let a value inject HTML/Markdown
                raise SystemExit("unsafe value for version key %s in content/versions.yaml: %r" % (key, item))
        v = ", ".join(v) if isinstance(v, list) else str(v)
        if flt == "minor":
            v = ".".join(v.split(".")[:2])
        elif flt == "major":
            v = v.split(".")[0]
        elif flt:
            raise SystemExit("unknown version filter |%s in %s" % (flt, where))
        return v
    return re.sub(r"\{\{\s*v\.(\w+)(?:\|(\w+))?\s*\}\}", repl, text)


# ============================================================ site model
def load():
    load_versions()
    site = yaml.safe_load(subst_versions(open(os.path.join(CONTENT, "site.yaml")).read(), "site.yaml"))
    chapters = {}
    cdir = os.path.join(CONTENT, "chapters")
    for fn in sorted(os.listdir(cdir)):
        if not fn.endswith(".md"):
            continue
        raw = subst_versions(open(os.path.join(cdir, fn), encoding="utf-8").read(), fn)
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, flags=re.S)
        if not m:
            raise SystemExit("missing front matter: " + fn)
        # tolerate unquoted colons in single-line title/summary values
        fm = re.sub(r'^(title|summary|eyebrow):[ \t]*(?!["\'])(.+)$',
                    lambda mm: '%s: "%s"' % (mm.group(1), mm.group(2).replace('"', '\\"')), m.group(1), flags=re.M)
        try:
            meta, body = yaml.safe_load(fm), m.group(2)
        except yaml.YAMLError as e:
            raise SystemExit("bad front matter in %s: %s" % (fn, e))
        meta.setdefault("slug", fn[:-3])
        meta["body"] = body
        chapters[meta["slug"]] = meta
    order = []
    for part in site["parts"]:
        for grp in part["groups"]:
            for slug in grp["chapters"]:
                if slug not in chapters:
                    raise SystemExit("site.yaml lists missing chapter: " + slug)
                chapters[slug]["_part"], chapters[slug]["_group"] = part, grp
                order.append(slug)
    missing = set(chapters) - set(order)
    if missing:
        raise SystemExit("chapters not listed in site.yaml: " + ", ".join(sorted(missing)))
    return site, chapters, order


PDF_BTN = ('<p class="pdf"><button class="pdf-b" type="button" data-print title="Opens the print dialog: '
           'choose &quot;Save as PDF&quot;">&#10515; Save as PDF</button></p>')


def url(slug=""):
    return BASE + (slug + "/" if slug else "")


def nav(site, chapters, current=None):
    items = []
    for part in site["parts"]:
        cols = []
        for grp in part["groups"]:
            links = "".join('<li><a href="%s"%s>%s</a></li>' % (
                url(s), ' aria-current="page"' if s == current else "", esc(chapters[s]["title"]))
                for s in grp["chapters"])
            gh = '<div class="dd-g">%s</div>' % esc(grp["name"]) if grp.get("name") else ""
            cols.append('<div class="dd-col">%s<ul>%s</ul></div>' % (gh, links))
        active = current and chapters[current]["_part"] is part
        items.append('<li class="dd%s"><button class="dd-b" aria-expanded="false">%s'
                     '<span class="car">&#8964;</span></button><div class="dd-p">%s</div></li>'
                     % (" on" if active else "", esc(part["short"]), "".join(cols)))
    return '<ul class="nav">%s</ul>' % '<li class="sep">·</li>'.join(items)


def page(site, chapters, title, body, current=None, desc=""):
    tpl = open(os.path.join(ROOT, "templates", "base.html"), encoding="utf-8").read()
    return (tpl.replace("{{title}}", esc(title))
               .replace("{{desc}}", esc(desc or site["description"]))
               .replace("{{site}}", esc(site["title"]))
               .replace("{{base}}", BASE)
               .replace("{{nav}}", nav(site, chapters, current))
               .replace("{{icons}}", open(os.path.join(ROOT, "templates", "icons.svg")).read())
               .replace("{{body}}", body)
               .replace("{{year}}", time.strftime("%Y"))
               .replace("{{checked}}", esc(str(VERSIONS.get("checked", "?"))))
               .replace("{{disclaimer}}", esc(site["disclaimer"])))


def chapter_page(site, chapters, order, slug):
    c = chapters[slug]
    i = order.index(slug)
    prev_ = chapters[order[i - 1]] if i else None
    next_ = chapters[order[i + 1]] if i + 1 < len(order) else None
    pn = '<nav class="pn">%s%s</nav>' % (
        '<a class="prev" href="%s">&larr; %s</a>' % (url(prev_["slug"]), esc(prev_["title"])) if prev_ else "<span></span>",
        '<a class="next" href="%s">%s &rarr;</a>' % (url(next_["slug"]), esc(next_["title"])) if next_ else "<span></span>")
    eyebrow = c["_group"].get("name") or c["_part"]["short"]
    srcs = ""
    if c.get("sources"):
        srcs = '<div class="srcs"><span>Sources&nbsp;:</span> %s</div>' % " · ".join(
            '<a href="%s" rel="noopener">%s</a>' % (esc(u), esc(re.sub(r"^https?://(www\.)?", "", u).split("/")[0]))
            for u in c["sources"])
    body = ('<article class="chapter"><header class="ch-head"><div class="ch-eyebrow">%s</div>'
            '<h1 class="ch-title">%s</h1>%s' + PDF_BTN + '</header>%s%s%s</article>') % (
                esc(eyebrow), esc(c["title"]),
                '<p class="ch-sum">%s</p>' % esc(c["summary"]) if c.get("summary") else "",
                render_chapter_body(c["body"]), srcs, pn)
    return page(site, chapters, c["title"] + " · " + site["title"], body, slug, c.get("summary", ""))


def home_page(site, chapters):
    home = subst_versions(open(os.path.join(CONTENT, "home.md"), encoding="utf-8").read(), "home.md")
    store = []
    hero = restore(render_blocks(md(fenced_specials(home, store)), store), store)
    parts_html = []
    for n, part in enumerate(site["parts"], 1):
        groups = []
        count = 0
        for grp in part["groups"]:
            lis = "".join('<li><a href="%s">%s</a></li>' % (url(s), esc(chapters[s]["title"])) for s in grp["chapters"])
            count += len(grp["chapters"])
            gh = '<div class="toc-g">%s</div>' % esc(grp["name"]) if grp.get("name") else ""
            groups.append('<div class="toc-grp">%s<ul>%s</ul></div>' % (gh, lis))
        parts_html.append(
            '<section class="toc-part"><h3 class="toc-h">Part %d.&nbsp; <span class="u">%s</span></h3>'
            '<p class="toc-d">%s <span class="soft">· %d topics</span></p><div class="toc-body">%s</div></section>'
            % (n, esc(part["name"]), esc(part.get("description", "")), count, "".join(groups)))
    body = ('<div class="cover">%s</div><section class="contents"><div class="ch-eyebrow">Start here</div>'
            '<h2 class="ch-title">Contents</h2>' + PDF_BTN + '%s</section>') % (hero, "".join(parts_html))
    return page(site, chapters, site["title"], body)


def versions_page(site, chapters):
    """Generated page: every tracked product version, where it comes from, when it was checked."""
    rows = []
    for key, e in VERSIONS["versions"].items():
        v = e["value"]
        v = ", ".join(v) if isinstance(v, list) else str(v)
        kind = e.get("check", {}).get("type", "manual")
        how = ("checked by hand on %s" % e.get("verified", "?")) if kind == "manual" else "auto · " + kind
        detail = e.get("note", "")
        stale = "STALE" in detail
        src = '<a href="%s" rel="noopener" title="source">&#8599;</a>' % esc(e["source"]) if e.get("source") else ""
        val = '<strong>%s</strong>' % esc(v or "—") if len(v) < 30 else '<span class="vlist">%s</span>' % esc(v)
        rows.append('<tr%s><td>%s<br><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            ' class="stale"' if stale else "", esc(e["label"]), esc(key), val, esc(how), esc(detail), src))
    body = (
        '<article class="chapter"><header class="ch-head"><div class="ch-eyebrow">Reference</div>'
        '<h1 class="ch-title">Product Versions</h1><p class="ch-sum">Every version quoted in these notes, '
        'from one file (<code>content/versions.yaml</code>). Last checked against upstream on <strong>%s</strong>.</p>%s</header>'
        '<section class="sec"><div class="tbl-wrap"><table class="vtbl"><colgroup><col style="width:31%%"><col style="width:20%%"><col style="width:17%%">'
        '<col style="width:27%%"><col style="width:5%%"></colgroup><thead><tr><th>What</th><th>Version</th>'
        '<th>Checked</th><th>Detail</th><th></th></tr></thead><tbody>%s</tbody></table></div>'
        '<div class="bx tint-blue"><div class="bxh">How it stays current</div><p><code>python3 tools/check_versions.py</code> '
        'compares these values with the SAIF GitHub releases and release manifest and the public AppCo API. '
        'A monthly GitHub Action runs it and opens a pull request when something moved, listing the chapters to re-read. '
        'Rows marked <em>STALE</em> are AppCo apps with no update for months, usually deprecated.</p></div>'
        '</section></article>' % (esc(str(VERSIONS.get("checked", "?"))), PDF_BTN, "".join(rows)))
    return page(site, chapters, "Product Versions · " + site["title"], body, desc="Product versions tracked by SAIF Notes.")


def build():
    site, chapters, order = load()
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(STATIC, os.path.join(OUT, "static"))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(home_page(site, chapters))
    for slug in order:
        d = os.path.join(OUT, slug)
        os.makedirs(d)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(chapter_page(site, chapters, order, slug))
    os.makedirs(os.path.join(OUT, "versions"))
    open(os.path.join(OUT, "versions", "index.html"), "w", encoding="utf-8").write(versions_page(site, chapters))
    # 404 + nojekyll for GitHub Pages
    open(os.path.join(OUT, "404.html"), "w").write(page(site, chapters, "Not found", (
        '<article class="chapter"><header class="ch-head"><h1 class="ch-title">Page not found</h1></header>'
        '<p style="text-align:center"><a href="%s">Back to the contents</a></p></article>' % url())))
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print("built %d chapters -> %s" % (len(order), OUT))


def serve(port=8000):
    def mtimes():
        res = 0
        for base in (CONTENT, STATIC, os.path.join(ROOT, "templates"), __file__):
            if os.path.isfile(base):
                res = max(res, os.path.getmtime(base))
                continue
            for dp, _, fns in os.walk(base):
                for f in fns:
                    res = max(res, os.path.getmtime(os.path.join(dp, f)))
        return res

    def watch():
        last = mtimes()
        while True:
            time.sleep(1)
            now = mtimes()
            if now != last:
                last = now
                try:
                    build()
                except Exception as e:  # keep serving on content errors
                    print("build error:", e)

    threading.Thread(target=watch, daemon=True).start()
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=OUT, **k)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print("serving http://127.0.0.1:%d  (Ctrl+C to stop)" % port)
        httpd.serve_forever()


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve(int(os.environ.get("PORT", "8000")))
