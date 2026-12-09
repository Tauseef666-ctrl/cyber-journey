# Cyber Journey site

The static learning site for this repository. It reads the Markdown in `journey/`,
the resource list in `learn.md`, and the roadmap in `README.md`, then generates a
self-contained site in `site/dist/`.

## Build locally

```bash
python3 -m venv /tmp/opencode/cybersite-venv
/tmp/opencode/cybersite-venv/bin/pip install -r site/requirements.txt
/tmp/opencode/cybersite-venv/bin/python site/build.py
```

Preview:

```bash
cd site/dist
python3 -m http.server 8899
# open http://127.0.0.1:8899/
```

The build needs only Python 3 and the `markdown` package. No Node, no build framework,
no runtime services.

## Structure

```text
site/
├── build.py                 # one-pass static site generator
├── requirements.txt
├── templates/               # page shells and hand-built layouts
├── static/
│   ├── css/                 # tokens, chrome, reading surface, page blocks
│   ├── js/site.js           # progress, search, theme, copy, mobile nav
│   └── fonts/               # self-hosted Hanken Grotesk + Spline Sans Mono (OFL)
└── dist/                    # generated output (gitignored)
```

## Add or edit content

The site is generated from the course files, not hand-written HTML:

- Edit `journey/SYLLABUS.md` to change module structure, days or artifacts.
- Edit `journey/PROGRESS.md` to change the daily checklist or capstone milestones.
- Edit `journey/lessons/` and `journey/labs/` for field notes and exercises.
- Edit `journey/capstone/DESIGN.md` for the MiniSOC brief.
- Edit `learn.md` for the resource list.

Then rerun `python site/build.py`. The progress state in the browser survives rebuilds
because it is keyed by stable day and milestone IDs (`day-01`, `capstone-m0`).

## Deploy

`.github/workflows/pages.yml` builds the site on every push to `main` and deploys
`site/dist/` to GitHub Pages. The repository is intended to remain **private**; the
site is marked `noindex, nofollow`.

To enable Pages once on the repository:

```bash
gh api -X POST repos/Tauseef666-ctrl/cyber-journey/pages -f build_type=workflow
```

Then push to `main` and watch the **Deploy site** workflow.

The canonical URL is set by `SITE_BASE_URL` in the build (defaults to
`https://tauseef666-ctrl.github.io/cyber-journey/`). Override it if the Pages URL
changes.

## Attribution

The roadmap content is MIT licensed, © 2023 farhanashrafdev, and is reused here with
attribution. The `journey/` course layer, the MiniSOC brief and the site are a personal
study build on top of it. See `License.md` at the repository root.
