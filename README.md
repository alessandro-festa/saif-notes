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
  home.md            cover page (HTML + one diagram)
  chapters/*.md      one file per chapter
templates/           base.html (page shell), icons.svg (filters, arrow marker, icons)
static/              site.css (hand-drawn style, light/dark), site.js (menus, theme), favicon
build.py             the builder (Markdown + custom blocks + diagram DSL)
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

## Save as PDF

Every chapter (and the home page) has a **Save as PDF** button. It opens the browser's print dialog; choose *Save as PDF*. The print stylesheet in `static/site.css` (`@media print`) always prints in light mode, hides the navigation, keeps the box tints, diagrams and the unofficial disclaimer, avoids page breaks inside diagrams, boxes and code, and prints the source URLs. No build dependency is needed.

## Publish

- **GitHub Pages**: push this folder to a repo and enable *Settings → Pages → Source: GitHub Actions*. `.github/workflows/pages.yml` builds with the right base path (`/<repo>/`).
- **Anywhere else**: upload `site/`. For a sub-path, build with `SAIF_NOTES_BASE=/sub/path/ python3 build.py`.
