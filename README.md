# Cyber Journey

[![Deploy site](https://github.com/Tauseef666-ctrl/cyber-journey/actions/workflows/pages.yml/badge.svg)](https://github.com/Tauseef666-ctrl/cyber-journey/actions/workflows/pages.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

**A 90-day cybersecurity field manual you can actually study from.** Ten modules turn
networking, security fundamentals, Linux, Python, traffic analysis, Git, ELK, cloud,
and review/hacking into focused lessons, hands-on labs on your own machine, study
templates, and one MiniSOC capstone that gives the work a real output.

[![Open live site](https://img.shields.io/badge/Live%20Site-Open-1a4a3a?style=for-the-badge)](https://tauseef666-ctrl.github.io/cyber-journey/)
[![Start here](https://img.shields.io/badge/Start%20Here-Read-d97a52?style=for-the-badge)](https://tauseef666-ctrl.github.io/cyber-journey/start-here.html)
[![90-day path](https://img.shields.io/badge/90--Day%20Path-Roadmap-12382c?style=for-the-badge)](https://tauseef666-ctrl.github.io/cyber-journey/roadmap.html)
[![License: MIT](https://img.shields.io/badge/License-MIT-4c8c6a?style=for-the-badge)](./LICENSE)

![Cyber Journey home page showing "Learn the wire. Then defend it." next to the 10-module manifest](docs/screenshot.png)

**Live site:** https://tauseef666-ctrl.github.io/cyber-journey/

## Why this exists

Most cybersecurity roadmaps tell you _what_ to learn. Cyber Journey is built to help
you _do_ the learning: read a focused lesson, run a safe lab on your own machine,
capture evidence, and track what you finished.

## Who it's for

- Learners comfortable with computers, Git, and the web who are building cybersecurity
  fundamentals from the ground up.
- Self-studiers who work in 1–2 hour sessions, often on a Linux laptop.
- Anyone who wants one place to read, practice, capture evidence, and track progress
  without an account, backend, or third-party runtime dependency.

It is a field manual, not a link dump or an exploit-development course. Labs stay
defensive and run against systems you own or have written permission to test.

## What's inside

- **10 modules, 90 core days + 5 career days** — Networking, Security+,
  Linux, Python, Traffic Analysis, Git, ELK, Cloud, Review + Hacking, and Career.
- **Lessons and labs** — field notes that explain the concept, then labs you run on
  your own system. Lesson 01–02 and Lab 01–02 are published; Modules 03–10 are mapped
  in the syllabus and marked _Field work queued_ on the site.
- **Study tools** — daily log, weekly review, lab writeup templates, cheatsheets
  (networking, Linux, Git, Wireshark/tcpdump), and a glossary.
- **Progress tracker** — saved locally in your browser, with export/import/reset.
- **MiniSOC capstone** — collect logs, normalize events, detect suspicious behavior
  with rules mapped to MITRE ATT&CK, and write an incident report.
- **Static site** — built from Markdown with Python, deployed on GitHub Pages.

## Quickstart

### Read it online

1. Open the live site: https://tauseef666-ctrl.github.io/cyber-journey/
2. Read [Start Here](https://tauseef666-ctrl.github.io/cyber-journey/start-here.html).
3. Follow the [90-day path](https://tauseef666-ctrl.github.io/cyber-journey/roadmap.html).
4. Begin with [Module 01 — Networking](https://tauseef666-ctrl.github.io/cyber-journey/module-01-networking.html)
   and [Lesson 01](https://tauseef666-ctrl.github.io/cyber-journey/lesson-01.html).
5. Do [Lab 01 — Map your own network](https://tauseef666-ctrl.github.io/cyber-journey/lab-01.html).
6. Track progress on the [Progress](https://tauseef666-ctrl.github.io/cyber-journey/progress.html) page.

### Run it locally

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

Requires Python 3 and the `markdown` package. No Node, no framework, no runtime
services.

## Repository layout

```text
.
├── README.md                 # project overview
├── LICENSE                   # MIT license for Cyber Journey
├── License.md                # upstream MIT license (90DaysOfCyberSecurity)
├── PRODUCT.md                # product brief and scope
├── learn.md                  # curated external learning resources
├── docs/
│   ├── screenshot.png        # real site screenshot (1280×800)
│   ├── social-preview.png    # GitHub social preview (1280×640)
│   └── GOOD_FIRST_ISSUES.md  # starter issues grounded in the repo
├── journey/                  # course content (Markdown source of truth)
│   ├── README.md             # how to use the journey (renders Start Here)
│   ├── SYLLABUS.md           # 10-module syllabus
│   ├── PROGRESS.md           # 90-day checklist + capstone milestones
│   ├── lessons/              # field-note lessons (01–02)
│   ├── labs/                 # hands-on labs (01–02) + lab01_probe.py
│   ├── notes/                # study note templates
│   ├── cheatsheets/          # quick reference sheets
│   ├── glossary.md           # key terms
│   └── capstone/             # MiniSOC design brief
├── site/                     # static site generator
│   ├── build.py              # builds site/dist from Markdown
│   ├── templates/            # HTML templates
│   ├── static/               # CSS/JS/fonts
│   └── README.md             # site build/deploy notes
├── translations/             # translated READMEs from upstream
├── .github/workflows/        # GitHub Pages deploy
└── serve.sh                  # build + local preview
```

## Contributing

Start with [docs/GOOD_FIRST_ISSUES.md](docs/GOOD_FIRST_ISSUES.md) for concrete,
repo-grounded starter tasks. The site is generated from Markdown, so most content
changes mean editing a Markdown file and rebuilding:

- Edit `journey/SYLLABUS.md` for module structure.
- Add lessons in `journey/lessons/` and labs in `journey/labs/`.
- Add or refine notes, cheatsheets, and glossary entries in `journey/`.
- Update `journey/PROGRESS.md` for checklist items.
- Run `./serve.sh` and verify the result.

## Safety

Keep labs ethical and safe:

- Only test systems you own or have explicit written permission to test.
- Never commit real credentials, private keys, tokens, or personal data.
- Prefer evidence, notes, and reproducible commands over screenshots of sensitive info.

## Connected project: CyberSec Hub

Want a wider library beyond this 90-day path? **CyberSec Hub** is the companion
learning hub with broader cybersecurity and developer learning material.

- Website: https://cybersec-hub-website.netlify.app/
- GitHub: https://github.com/Tauseef666-ctrl/cybersec-hub

Use **Cyber Journey** for the structured day-by-day path. Use **CyberSec Hub** to go
wider and keep learning.

## Credits and license

- **Cyber Journey** course content, labs, study tools, and site: MIT © 2026 Tauseef
  Khan — see [LICENSE](./LICENSE).
- Roadmap structure and original resource inspiration: [90DaysOfCyberSecurity](https://github.com/farhanashrafdev/90DaysOfCyberSecurity)
  by farhanashrafdev (MIT) — see [License.md](./License.md).
- Translations in `translations/` were inherited from the upstream project.

### Social preview (maintainer note)

GitHub does not read the social preview image from the repository. Upload
[`docs/social-preview.png`](docs/social-preview.png) manually in **Settings → General →
Social preview** on GitHub. It is 1280×640 and uses the real home page screenshot in
`docs/screenshot.png`.

---

Study the fundamentals. Build proof. Defend what you build.
