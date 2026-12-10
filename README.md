# Cyber Journey

[![Deploy site](https://github.com/Tauseef666-ctrl/cyber-journey/actions/workflows/pages.yml/badge.svg)](https://github.com/Tauseef666-ctrl/cyber-journey/actions/workflows/pages.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./License.md)

**Cyber Journey** is a 90-day cybersecurity field manual you can actually study from.
It turns a clear roadmap into a working learning space: lessons, hands-on labs,
cheatsheets, notes templates, a local progress tracker, and a MiniSOC capstone that
gives the work a real output.

**Live site:** https://tauseef666-ctrl.github.io/cyber-journey/

## Why this exists

Most cybersecurity roadmaps tell you *what* to learn. Cyber Journey is built to help you
*do* the learning: read a focused lesson, run a safe lab on your own machine, capture
evidence, and track what you finished.

## What’s inside

- **10 modules / 90 core days + 5 career days** — Networking, Security+, Linux, Python,
  Traffic Analysis, Git, ELK, Cloud, Hacking/Review, and Career.
- **Lessons + labs** — field notes that explain the concept, then labs you run on your
  own system.
- **Study tools** — daily log, weekly review, lab writeup templates, cheatsheets, and a
  glossary.
- **Progress tracker** — saved locally in your browser, with export/import/reset.
- **MiniSOC capstone** — collect logs, normalize events, detect suspicious behavior, and
  write an incident report.
- **Static site** — built from Markdown with Python, deployed on GitHub Pages.

## Start here

1. Open the live site: https://tauseef666-ctrl.github.io/cyber-journey/
2. Read [Start Here](https://tauseef666-ctrl.github.io/cyber-journey/start-here.html).
3. Begin with [Module 01 — Networking](https://tauseef666-ctrl.github.io/cyber-journey/module-01-networking.html).
4. Do [Lab 01 — Map your own network](https://tauseef666-ctrl.github.io/cyber-journey/lab-01.html).
5. Track progress on the [Progress](https://tauseef666-ctrl.github.io/cyber-journey/progress.html) page.

## Connected project: CyberSec Hub

Want a bigger library beyond this 90-day path? **CyberSec Hub** is the companion
learning hub with broader cybersecurity and developer learning material.

- Website: https://cybersec-hub-website.netlify.app/
- GitHub: https://github.com/Tauseef666-ctrl/cybersec-hub

Use **Cyber Journey** for the structured day-by-day path. Use **CyberSec Hub** to go
wider and keep learning.

## Repository layout

```text
.
├── README.md                 # project overview
├── learn.md                  # curated learning resources
├── journey/                  # course content (Markdown source of truth)
│   ├── README.md             # how to use the journey
│   ├── SYLLABUS.md           # 10-module syllabus
│   ├── PROGRESS.md           # 90-day checklist + capstone milestones
│   ├── lessons/              # field-note lessons
│   ├── labs/                 # hands-on labs
│   ├── notes/                # study note templates
│   ├── cheatsheets/          # quick reference sheets
│   ├── glossary.md           # key terms
│   └── capstone/             # MiniSOC design brief
├── site/                     # static site generator
│   ├── build.py              # builds site/dist from Markdown
│   ├── templates/            # HTML templates
│   ├── static/               # CSS/JS/fonts
│   └── README.md             # site build/deploy notes
├── .github/workflows/        # GitHub Pages deploy
└── serve.sh                  # build + local preview
```

## Run locally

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

## Contributing / extending

The site is generated from Markdown. To add or improve content:

- Edit `journey/SYLLABUS.md` for module structure.
- Add lessons in `journey/lessons/` and labs in `journey/labs/`.
- Add or refine notes/cheatsheets/glossary in `journey/`.
- Update `journey/PROGRESS.md` for checklist items.
- Run `./serve.sh` and verify the result.

## Safety

Keep labs ethical and safe:

- Only test systems you own or have explicit written permission to test.
- Never commit real credentials, private keys, tokens, or personal data.
- Prefer evidence, notes, and reproducible commands over screenshots of sensitive info.

## Credits & license

- Roadmap structure and original resource inspiration: [90DaysOfCyberSecurity](https://github.com/farhanashrafdev/90DaysOfCyberSecurity)
  by farhanashrafdev (MIT).
- Cyber Journey course content, labs, study tools, and site: MIT — see [License.md](./License.md).

Study the fundamentals. Build proof. Defend what you build.
