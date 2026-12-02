#!/usr/bin/env python3
"""Check the product versions in content/versions.yaml against their upstream sources.

    python3 tools/check_versions.py                 # print a report, change nothing
    python3 tools/check_versions.py --write         # also update the auto-checked values
    python3 tools/check_versions.py --report r.md   # write the Markdown report to a file

Uses only public endpoints (GitHub API + raw files, AppCo public API). Set GITHUB_TOKEN to
avoid GitHub's unauthenticated rate limit. Exit code is 0 even when versions moved; the
report says what changed and which chapters to re-read.
"""
import datetime as dt
import json
import os
import re
import ssl
import sys
import urllib.request

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VFILE = os.path.join(ROOT, "content", "versions.yaml")
APPCO = "https://api.apps.rancher.io/v1"
STALE_APP_DAYS = 120   # an AppCo app not updated for this long is probably deprecated
TODAY = dt.date.today()
# Upstream data is untrusted: it ends up in versions.yaml, the site and the PR body. Only accept
# plain version / slug tokens, so nothing can inject YAML, Markdown or HTML.
SAFE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+\-]{0,63}$")


def safe(v):
    for item in (v if isinstance(v, list) else [v]):
        if not isinstance(item, str) or not SAFE.match(item):
            raise ValueError("rejected unsafe upstream value %r" % (item,))
    return v


def _ssl_ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:  # python.org builds on macOS ship without a CA bundle
        return ssl.create_default_context(cafile="/etc/ssl/cert.pem") if os.path.exists("/etc/ssl/cert.pem") \
            else ssl.create_default_context()


SSL = _ssl_ctx()


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "saif-notes-version-check",
                                               "Accept": "application/json"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30, context=SSL) as r:
        body = r.read().decode()
    return body if raw else json.loads(body)


def vkey(v):
    """Sort key for versions like v1.2.3, 0.20250819.030501, 2.4.0-dev.1."""
    return [int(x) if x.isdigit() else -1 for x in re.split(r"[.\-+]", v.lstrip("v"))]


# ------------------------------------------------------------------ checkers
def github_release(c, _ctx):
    rels = get("https://api.github.com/repos/%s/releases?per_page=50" % c["repo"])
    p = c.get("prefix", "")
    tags = [r["tag_name"][len(p):] for r in rels
            if not r["draft"] and not r["prerelease"] and r["tag_name"].startswith(p)]
    return max(tags, key=vkey), None


_manifests = {}


def aif_manifest(c, ctx):
    tag = "aif-operator-" + ctx["saif"]
    if tag not in _manifests:
        _manifests[tag] = yaml.safe_load(get(
            "https://raw.githubusercontent.com/SUSE/aif/%s/uc-release-manifest/release_manifest.yaml" % tag, raw=True))
    m = _manifests[tag]
    if c.get("core"):
        return m["corePlatform"]["image"].rsplit(":", 1)[1].split("-")[0], None
    chart = next(x for x in m["components"]["helm"]["charts"] if x["chart"] == c["chart"])
    node = chart
    for part in c.get("path", "version").split("."):
        node = node[part]
    return str(node), None


def appco_app(c, _ctx):
    slug, fmt = c["slug"], c.get("format", "HELM_CHART")
    app = get("%s/applications/%s" % (APPCO, slug))
    items = get("%s/artifacts?name=%s&packaging_formats=%s&page_size=100" % (APPCO, slug, fmt))["items"]
    items = [i for i in items if i["name"].split(":")[0] == slug]
    newest = max(items, key=lambda i: (vkey(i["version"]), i["registered_at"]))
    ver = newest.get("application_version") or newest["version"]
    updated = app["last_updated_at"][:10]
    note = "updated %s" % updated
    if fmt == "HELM_CHART":
        note = "chart %s, %s" % (newest["version"], note)
    if (TODAY - dt.date.fromisoformat(updated)).days > STALE_APP_DAYS:
        note += " — STALE, possibly deprecated"
    return ver, note


def appco_library(c, _ctx):
    lib = get("%s/libraries/python/%s" % (APPCO, c["slug"]))
    return max((v["version_number"] for v in lib["versions"]), key=vkey), "status %s" % lib.get("status", "?")


def appco_stack(c, _ctx):
    st = get("%s/stacks/%s" % (APPCO, c["slug"]))
    apps = sorted(a["slug_name"] for a in st["dependencies"]["applications"])
    stale = []
    for a in apps:
        upd = get("%s/applications/%s" % (APPCO, a))["last_updated_at"][:10]
        if (TODAY - dt.date.fromisoformat(upd)).days > STALE_APP_DAYS:
            stale.append("%s (%s)" % (a, upd))
    return apps, ("STALE, possibly deprecated: " + ", ".join(stale)) if stale else None


CHECKERS = {"github-release": github_release, "aif-manifest": aif_manifest, "appco-app": appco_app,
            "appco-library": appco_library, "appco-stack": appco_stack}


# ------------------------------------------------------------------ helpers
def usages(key):
    pat = re.compile(r"\{\{\s*v\.%s(\|\w+)?\s*\}\}" % re.escape(key))
    hits = []
    for base in ("content",):
        for dp, _, fns in os.walk(os.path.join(ROOT, base)):
            for fn in fns:
                if fn.endswith((".md", ".yaml")) and fn != "versions.yaml":
                    if pat.search(open(os.path.join(dp, fn), encoding="utf-8").read()):
                        hits.append(os.path.relpath(os.path.join(dp, fn), ROOT))
    return sorted(hits)


def fmt(v):
    return ", ".join(v) if isinstance(v, list) else str(v)


def set_line(text, key, field, value):
    """Replace (or add after value:) the single line `    field: ...` inside the `  key:` block."""
    m = re.search(r"^  %s:\n((?:    .*\n?)*)" % re.escape(key), text, flags=re.M)
    block = m.group(1)
    line = "    %s: %s" % (field, json.dumps(value))   # JSON is valid single-line YAML
    if re.search(r"^    %s:.*$" % field, block, flags=re.M):
        nb = re.sub(r"^    %s:.*$" % field, lambda _: line, block, count=1, flags=re.M)
    else:
        nb = re.sub(r"^(    value:.*)$", lambda mm: mm.group(1) + "\n" + line, block, count=1, flags=re.M)
    return text[:m.start(1)] + nb + text[m.end(1):]


# ------------------------------------------------------------------ main
def main():
    write = "--write" in sys.argv
    report_path = sys.argv[sys.argv.index("--report") + 1] if "--report" in sys.argv else None
    text = open(VFILE, encoding="utf-8").read()
    data = yaml.safe_load(text)
    vers = data["versions"]
    ctx, rows, changed, errors, todo = {}, [], [], [], []
    review_days = int(data.get("review_after_days", 90))

    # resolve "saif" first: manifest checks read the manifest at that release
    order = ["saif"] + [k for k in vers if k != "saif"]
    for key in order:
        e = vers[key]
        c = e.get("check", {"type": "manual"})
        old = e.get("value")
        if c["type"] == "manual":
            ver = e.get("verified", "never")
            age = (TODAY - dt.date.fromisoformat(ver)).days if ver != "never" else 10 ** 6
            status = "manual" if age <= review_days else "re-verify (last %s)" % ver
            if age > review_days:
                todo.append(key)
            rows.append((key, e["label"], fmt(old), fmt(old), status, c.get("note", "")))
            continue
        try:
            new, note = CHECKERS[c["type"]](c, ctx)
            new = safe(new)
        except Exception as ex:  # keep going; report the failure
            errors.append(key)
            rows.append((key, e["label"], fmt(old), "?", "ERROR", re.sub(r"[^\w .:/()'-]", " ", str(ex))[:120]))
            ctx[key] = old
            continue
        ctx[key] = new
        st = "same" if new == old else "CHANGED"
        if new != old:
            changed.append((key, old, new))
            if write:
                text = set_line(text, key, "value", new)
        if write and note:
            text = set_line(text, key, "note", note)
        if note and "STALE" in note:
            st += " · stale"
        if isinstance(new, list) and isinstance(old, list) and new != old:
            note = "added: %s · removed: %s" % (fmt(sorted(set(new) - set(old))) or "—",
                                                fmt(sorted(set(old) - set(new))) or "—")
        rows.append((key, e["label"], fmt(old), fmt(new), st, note or ""))

    # a new SAIF minor means the narrative needs a human review
    saif_minor = ".".join(str(ctx.get("saif", "")).split(".")[:2])
    minor_alert = saif_minor and saif_minor != str(vers["notes_saif"]["value"])

    if write:
        text = re.sub(r'^checked: .*$', 'checked: "%s"' % TODAY.isoformat(), text, count=1, flags=re.M)
        open(VFILE, "w", encoding="utf-8").write(text)

    out = ["# Product version check (%s)" % TODAY.isoformat(), ""]
    if minor_alert:
        out += ["> [!IMPORTANT]",
                "> SAIF **%s** is out but the notes describe **%s**. Re-read the chapters (blueprints, "
                "catalog, known issues, upgrade notes), then bump `notes_saif` in `content/versions.yaml`."
                % (saif_minor, vers["notes_saif"]["value"]), ""]
    out += ["**%d changed · %d errors · %d manual entries to re-verify**" % (len(changed), len(errors), len(todo)), "",
            "| Key | What | Notes say | Upstream | Status | Detail |", "|---|---|---|---|---|---|"]
    out += ["| `%s` | %s | %s | %s | %s | %s |" % r for r in rows]
    if changed:
        out += ["", "## Chapters to re-read", ""]
        for key, old, new in changed:
            u = usages(key)
            out.append("- `%s`: %s → **%s** — %s" % (key, fmt(old), fmt(new),
                                                    ", ".join("`%s`" % x for x in u) if u else "versions page only"))
    report = "\n".join(out) + "\n"
    print(report)
    if report_path:
        open(report_path, "w", encoding="utf-8").write(report)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write("changed=%s\n" % ("true" if changed or minor_alert or todo else "false"))


if __name__ == "__main__":
    main()
