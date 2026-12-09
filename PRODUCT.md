# PRODUCT.md — Cyber Journey

## What this is

A private, static learning site for a 90-day cybersecurity field manual, built from
the `90DaysOfCyberSecurity` roadmap and the `journey/` course in this repository.
It turns the Markdown curriculum into a navigable study environment with progress
tracking, lessons, labs, and the MiniSOC capstone brief.

## Audience and scene

**Tauseef** — comfortable with computers, Git and the web; new to cybersecurity.
Studies in 1–2 hour sessions, often at night, on a Linux laptop. Wants one place to
read, run labs, tick off days, and see the capstone take shape. This is a personal
field manual, not a public marketing site.

## Mode

- **Read** for lessons, labs, syllabus and the capstone brief.
- **Operate** for the progress tracker, search, navigation and theme control.

## Job to be done

1. Open the site and immediately see where I am and what to do next.
2. Read a lesson without fighting the layout; copy commands; open the matching lab.
3. Tick a study day in under two seconds and have it persist.
4. Browse all 10 modules and the 90 + 5 day path without getting lost.
5. Keep the MiniSOC build in view as the reason the modules exist.

## Success

- The first viewport answers "what is this, where do I start, how far along am I?"
- A full lesson is comfortable at 65–75 characters per line and works at 390px.
- Progress survives reloads and is visible on every page.
- The site builds and serves locally with one command (`./serve.sh`). The same build
  is ready for GitHub Pages if the account plan supports private Pages.
- No backend, account system, or third-party runtime dependency.

## Constraints and assumptions

- Static HTML/CSS/JS; Python 3 build step with the `markdown` package.
- Hosted locally with `./serve.sh` at `http://127.0.0.1:8899/`; the source repository
  stays private. A GitHub Pages workflow is included but skips deployment on the Free
  plan, which does not support Pages for private repositories. The site is marked
  `noindex` and described as a personal study edition.
- Content lives in `journey/`, `learn.md` and future lesson files. Adding a lesson
  means adding Markdown and rebuilding, not editing generated HTML.
- Study ethics: only own systems or written-permission targets; no real credentials
  or personal data in the repository.
