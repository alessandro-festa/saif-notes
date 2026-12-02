# SAIF Notes

> [!WARNING]
> **Unofficial community effort.** This is **not** official SUSE documentation, it is **not supported** by SUSE or NVIDIA, and it is not affiliated with or endorsed by them. For authoritative information use the official [SUSE documentation](https://documentation.suse.com/).

**Live site:** https://alessandro-festa.github.io/saif-notes/

Hand-drawn style study notes on **SUSE AI Factory** and **SUSE AI Factory with NVIDIA**: the product and every dependency underneath. A static site with no JavaScript framework and no runtime dependencies.

> Community study notes based on public sources (the [SUSE/aif](https://github.com/SUSE/aif) source code, plus SUSE and NVIDIA documentation). Not official SUSE documentation. Versions reflect SAIF 2.4, updated for later SUSE Application Collection (AppCo) changes: the vLLM and Open WebUI Pipelines deprecations, and the AppCo Python libraries.

## Run it locally

```bash
pip install -r requirements.txt     # markdown, PyYAML
python3 build.py --serve            # http://127.0.0.1:8000, rebuilds on every save
```

`python3 build.py` alone writes the static site to `site/`.

## Layout

```
content/
  site.yaml          parts, groups and chapter order (drives the navigation and contents)
  versions.yaml      every product version, used as {{v.key}} placeholders
  home.md            cover page (HTML + one diagram)
  chapters/*.md      one file per chapter
templates/           base.html (page shell), icons.svg (filters, arrow marker, icons)
static/              site.css (hand-drawn style, light/dark), site.js (menus, theme), favicon
build.py             the builder (Markdown + custom blocks + diagram DSL)
tools/check_versions.py   checks versions.yaml against upstream (GitHub, AppCo)
```

## Writing a chapter

Front matter, then `## ` sections. Each section is numbered automatically.

```markdown
---
title: My Topic
summary: One line shown under the title.
sources: [https://example.com/docs]
---
## First idea
- **Keyword**: explanation. Bold at the start of a bullet renders as an orange keyword.

:::side
Anything here goes in the right-hand column: a table, a box, a diagram.
:::

:::box nvidia Optional title
Tints: green, blue, yellow, red, purple, orange, nvidia, amd, dash.
:::

:::short
The one-sentence summary at the end of the chapter.
:::
```

Then add the slug to `content/site.yaml`. The build fails if a chapter is missing or not listed there.

### Diagrams

````markdown
```diagram
grid 170 50 30 40                 # cell width, height, gap x, gap y (optional)
node op 1,0 "aif-operator" "management cluster" y      # id col,row[,span] "title" "sub" tint
node d 0,1,2 "GPU clusters" "workloads" g              # tints: b g y r p n(vidia) a(md) o plain; add "dash"
group 0,1,2,1 "downstream"                             # dashed container: col,row,colspan,rowspan
edge op -> d "deploys"                                 # add "dash" or "both"
```
````

Arrows are routed automatically: horizontal, vertical or right-angled. A diagram wider than about 470 units moves below the text at full width; narrower ones sit in the side column.

## Product versions

Every product version quoted in the notes lives in **`content/versions.yaml`**. Never type a version in a chapter: write a placeholder.

```markdown
helm install aif-operator oci://ghcr.io/suse/chart/aif-operator:{{v.saif}}
The {{v.saif|minor}} release manifest pins RKE2 {{v.rke2|minor}}.
```

`|minor` gives `2.4` from `2.4.0`, `|major` gives `2`. The build fails on an unknown key. All values are listed on the generated **/versions/** page, linked from the footer.

**Refresh them**

```bash
python3 tools/check_versions.py           # report: what moved upstream, which chapters to re-read
python3 tools/check_versions.py --write   # update the values in content/versions.yaml
```

- *auto* entries come from the SAIF GitHub releases, the SAIF release manifest **at the released tag**, and the public AppCo API (apps, Python libraries, the SUSE AI stack). AppCo apps with no update for 120+ days are flagged **STALE** (usually deprecated).
- *manual* entries (e.g. the Rancher version the docs require) carry a `verified:` date and are flagged after `review_after_days`.
- `notes_saif` is the release the prose describes. When a new SAIF minor ships, the report asks you to re-read the chapters and then bump it by hand.
- `.github/workflows/versions.yml` runs the check on the 1st of each month (or on demand from the Actions tab) and opens a PR with the report. It needs *Settings → Actions → General → Allow GitHub Actions to create and approve pull requests*.

## Save as PDF

Every chapter (and the home page) has a **Save as PDF** button. It opens the browser's print dialog; choose *Save as PDF*. The print stylesheet in `static/site.css` (`@media print`) always prints in light mode, hides the navigation, keeps the box tints, diagrams and the unofficial disclaimer, avoids page breaks inside diagrams, boxes and code, and prints the source URLs. No build dependency is needed.

## Publish

- **GitHub Pages**: push this folder to a repo and enable *Settings → Pages → Source: GitHub Actions*. `.github/workflows/pages.yml` builds with the right base path (`/<repo>/`).
- **Anywhere else**: upload `site/`. For a sub-path, build with `SAIF_NOTES_BASE=/sub/path/ python3 build.py`.
