# PRODUCT.md — Cyber Journey

## What this is

Cyber Journey is a public, static 90-day cybersecurity field manual. It turns a
structured roadmap into a study experience you can actually use: lessons, hands-on
labs, notes templates, cheatsheets, a local progress tracker, and a MiniSOC capstone.

## Audience

A learner comfortable with computers, Git, and the web, but building cybersecurity
fundamentals from the ground up. Studies in 1–2 hour sessions, often on a Linux
laptop. Wants one place to read, practice, capture evidence, and track progress.

## Voice

Practical, calm, and direct. A field manual — not a marketing page and not a dump of
links. Every page should answer: what is this, why does it matter, and what do I do next?

## Job to be done

1. Open the site and see where to start or what to do next.
2. Read a lesson comfortably; copy commands; open the matching lab.
3. Tick a study day in under two seconds and have it persist locally.
4. Browse all 10 modules and the 90 + 5 day path without getting lost.
5. Keep the MiniSOC build visible as the reason the modules exist.
6. Find quick reference (cheatsheets/glossary) and capture evidence (notes templates).

## Success

- The first viewport answers "what is this, where do I start, how far along am I?"
- A full lesson is comfortable to read on desktop and at 390px.
- Progress survives reloads and is visible on every page.
- The site builds locally with one command (`./serve.sh`) and deploys to GitHub Pages.
- No backend, account system, or third-party runtime dependency.

## Constraints

- Static HTML/CSS/JS; Python 3 build step with the `markdown` package.
- Public repo with GitHub Pages deployment from `main`.
- Content lives in `journey/`, `learn.md`, and the roadmap. Adding content means adding
  Markdown and rebuilding, not editing generated HTML.
- Study ethics: only own systems or written-permission targets; no real credentials or
  personal data in the repository.

## Connected project

CyberSec Hub (https://cybersec-hub-website.netlify.app/ / https://github.com/Tauseef666-ctrl/cybersec-hub)
is the companion hub for broader cybersecurity and developer learning. Cyber Journey is
the structured 90-day path; CyberSec Hub is the wider library.
