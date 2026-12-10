# Cyber Journey site

Static site for the Cyber Journey repository. It reads Markdown from `journey/`,
`learn.md`, and the roadmap, then generates a self-contained site in `site/dist/`.

## Build locally

```bash
./serve.sh
# open http://127.0.0.1:8899/
```

Or build manually:

```bash
python3 -m venv .venv
.venv/bin/pip install -r site/requirements.txt
.venv/bin/python site/build.py
python3 -m http.server 8899 --directory site/dist
```

Requires Python 3 and the `markdown` package. No Node, no framework, no runtime services.

## Structure

```text
site/
├── build.py                 # one-pass static site generator
├── requirements.txt
├── templates/               # page shells and layouts
├── static/
│   ├── css/                 # tokens, chrome, reading surface, page blocks
│   ├── js/site.js           # progress, search, theme, copy, mobile nav
│   └── fonts/               # self-hosted fonts (OFL)
└── dist/                    # generated output (gitignored)
```

## Add or edit content

Content comes from Markdown, not hand-written HTML:

- `journey/SYLLABUS.md` — module structure, days, artifacts.
- `journey/PROGRESS.md` — daily checklist and capstone milestones.
- `journey/lessons/` and `journey/labs/` — field notes and exercises.
- `journey/notes/`, `journey/cheatsheets/`, `journey/glossary.md` — study tools.
- `journey/capstone/DESIGN.md` — MiniSOC brief.
- `learn.md` — resource list.

Then rebuild: `python site/build.py`. Progress state in the browser survives rebuilds
(stable IDs like `day-01`, `capstone-m0`).

## Deploy

`.github/workflows/pages.yml` builds on every push to `main` and deploys `site/dist/`
to GitHub Pages. The canonical URL is set by `SITE_BASE_URL` in `site/build.py`.

## Attribution

Roadmap structure/resource inspiration: [90DaysOfCyberSecurity](https://github.com/farhanashrafdev/90DaysOfCyberSecurity)
by farhanashrafdev (MIT). Cyber Journey content and site are original to this repo (MIT) — see `License.md`.
