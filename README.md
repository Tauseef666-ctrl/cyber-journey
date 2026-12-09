# Cyber Journey

[![Deploy site](https://github.com/Tauseef666-ctrl/cyber-journey/actions/workflows/pages.yml/badge.svg)](https://github.com/Tauseef666-ctrl/cyber-journey/actions/workflows/pages.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./License.md)

**Cyber Journey** is a free, open 90-day cybersecurity learning field manual. It turns
the classic 90DaysOfCyberSecurity roadmap into a structured study experience: a
navigable website, daily lessons, hands-on labs, a progress tracker, and a MiniSOC
capstone project.

**Live site:** https://tauseef666-ctrl.github.io/cyber-journey/

> Built on the [90DaysOfCyberSecurity](https://github.com/farhanashrafdev/90DaysOfCyberSecurity)
> roadmap by farhanashrafdev (MIT). Cyber Journey adds the course structure,
> lessons/labs, and the learning site on top of that roadmap.

## What you get

- **10 modules / 90 core days + 5 career days** — Networking, Security+, Linux,
  Python, Traffic Analysis, Git, ELK, Cloud, Hacking/Review, and Career.
- **Learning site** — generated from Markdown, with search, dark/light theme, and
  mobile-friendly reading.
- **Progress tracker** — tick off days locally in your browser, export/import your
  progress.
- **Hands-on labs** — commands you run on your own machine, with evidence to capture.
- **MiniSOC capstone** — collect logs, normalize events, run detections, and write an
  incident report.
- **Curated resources** — the original roadmap resource list, organized for study.

## Start here

1. Open the live site: https://tauseef666-ctrl.github.io/cyber-journey/
2. Read [Start Here](https://tauseef666-ctrl.github.io/cyber-journey/start-here.html).
3. Follow [Module 01 — Networking](https://tauseef666-ctrl.github.io/cyber-journey/module-01-networking.html).
4. Do [Lab 01 — Map your own network](https://tauseef666-ctrl/cyber-journey/lab-01.html).
5. Log your progress on the [Progress](https://tauseef666-ctrl.github.io/cyber-journey/progress.html) page.

## Repository layout

```text
.
├── README.md                 # you are here
├── learn.md                  # curated learning resources
├── journey/                  # the course (Markdown source of truth)
│   ├── README.md             # how to use the journey
│   ├── SYLLABUS.md           # 10-module syllabus
│   ├── PROGRESS.md           # 90-day checklist + capstone milestones
│   ├── lessons/              # field-note lessons
│   ├── labs/                 # hands-on labs
│   └── capstone/             # MiniSOC design brief
├── site/                     # static site generator
│   ├── build.py              # builds site/dist from journey + roadmap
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
- Update `journey/PROGRESS.md` for checklist items.
- Run `./serve.sh` and verify the result.

Please keep labs safe and ethical: only test systems you own or have explicit written
permission to test. Never commit real credentials, private keys, or personal data.

## Credits & license

- Roadmap and original resource list: [90DaysOfCyberSecurity](https://github.com/farhanashrafdev/90DaysOfCyberSecurity)
  by farhanashrafdev and contributors (MIT).
- Cyber Journey course structure, lessons/labs, and site: MIT — see [License.md](./License.md).

Study the fundamentals. Build proof. Defend what you build.
