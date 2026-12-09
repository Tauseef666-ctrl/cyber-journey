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

**Plan requirement.** GitHub Pages for a private repository requires GitHub Pro,
Team, or Enterprise. On the Free plan, enabling Pages returns HTTP 422:
`Your current plan does not support GitHub Pages for this repository.` The workflow
checks whether Pages is enabled first and skips the build/deploy with a notice instead
of failing.

To enable Pages after upgrading:

```bash
gh api -X POST repos/Tauseef666-ctrl/cyber-journey/pages -f build_type=workflow
```

Then push to `main` (or run **Deploy site** manually) and watch the workflow.

The canonical URL is set by `SITE_BASE_URL` in the build (defaults to
`https://tauseef666-ctrl.github.io/cyber-journey/`). Override it if the Pages URL
changes.

## Private preview options

Both options keep the repository and the site private:

1. **Local preview** — build and serve on your machine:

   ```bash
   ./serve.sh
   # http://127.0.0.1:8899/
   ```

2. **GitHub Codespaces** — open the repository in a Codespace:
   <https://codespaces.new/Tauseef666-ctrl/cyber-journey>. The included
   `.devcontainer/devcontainer.json` installs the build dependency, builds the site,
   and serves it on forwarded port `8000` with **private** visibility. The preview URL
   is stable for the life of the Codespace.

A public Pages site is also possible, but that would make the learning material
public; it is not the default.

## Attribution

The roadmap content is MIT licensed, © 2023 farhanashrafdev, and is reused here with
attribution. The `journey/` course layer, the MiniSOC brief and the site are a personal
study build on top of it. See `License.md` at the repository root.
