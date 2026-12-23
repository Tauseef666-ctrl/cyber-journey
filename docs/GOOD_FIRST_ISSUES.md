# Good First Issues

Concrete starter tasks grounded in the current repository (verified December 2026).
Each issue names the real files to touch and how to check the result. Pick one, keep
the change focused, and rebuild the site locally with `./serve.sh` before opening a PR.

If you use this file to open GitHub issues, copy each section into its own issue and
add the `good first issue` label.

---

## 1. Refresh the `journey/README.md` folder map

**Grounded in:** `journey/README.md` maps only `lessons/01-network-foundations.md`,
`labs/lab-01-network-basics.md`, and `labs/lab01_probe.py`. The repository now also
contains `lessons/02-security-fundamentals.md`, `labs/lab-02-threat-model.md`,
`notes/`, `cheatsheets/`, `glossary.md`, and the MiniSOC brief. This page is rendered
as Start Here at `start-here.html` by `site/build.py`.

**Task:** Update the folder map and intro text in `journey/README.md` so it matches the
current `journey/` directory.

**Files:** `journey/README.md`

**Done when:** The tree lists every current file/folder in `journey/`, and
`./serve.sh` still builds and shows the updated Start Here page.

---

## 2. Replace the machine-specific environment table in `journey/README.md`

**Grounded in:** `journey/README.md` has a `## Your environment (checked)` table that
lists one person's machine: CachyOS (Arch-based), Linux 7.3, Python 3.14.10, Git
2.56.1, and which tools were not installed yet. It is published as public course
content on `start-here.html`.

**Task:** Replace that table with general prerequisites and a short note about optional
tools (for example Python 3, Git, a terminal, and installing Wireshark/tcpdump only
when a module needs them). Keep the safety rules intact.

**Files:** `journey/README.md`

**Done when:** No single user's OS versions or personal install state remain in the
public Start Here page, and the guidance still tells learners what they need to begin.

---

## 3. Add a Python cheatsheet page

**Grounded in:** Module 04 in `journey/SYLLABUS.md` covers Python basics, files,
JSON/CSV, `argparse`, regex, and standard-library modules for security. The
`journey/cheatsheets/` folder currently has only `networking.md`, `linux.md`, `git.md`,
and `wireshark.md`, and `site/build.py` hardcodes the cheatsheet cards, routes, and
page calls.

**Task:** Add `journey/cheatsheets/python.md` covering the Module 04 concepts, link it
from `journey/cheatsheets/README.md`, and wire it into `site/build.py`:

- Add the `.md` to the document maps (around the `cheatsheets/` entries and basename map).
- Add a card in `build_cheatsheets_page()`.
- Generate the page with `build_cheatsheet(...)` in `main()`.

**Files:** `journey/cheatsheets/python.md`, `journey/cheatsheets/README.md`,
`site/build.py`

**Done when:** `./serve.sh` builds `cheatsheet-python.html`, the cheatsheets index
links to it, and the page appears in site search and navigation.

---

## 4. Draft Lesson 03 + Lab 03 for Module 3 (Linux, Days 15–28)

**Grounded in:** `journey/lessons/` contains only Lessons 01 and 02 and `journey/labs/`
contains only Labs 01 and 02. In `site/build.py`, `CONTENT_STATUS` maps only modules 1
and 2 to "Lesson + Lab ready", so Modules 03–10 show "Field work queued" on the
modules page. Module 3 in `journey/SYLLABUS.md` already defines the goal, concepts,
lab, capstone link, and checkpoint (build `collect.sh` log/asset collector).

**Task:** Write `journey/lessons/03-linux-fundamentals.md` and
`journey/labs/lab-03-linux-collector.md` following the structure of Lesson 01/02 and
Lab 01/02. Safety rules from `journey/README.md` apply: only inspect your own machine
or a lab VM, and never include real secrets or personal data.

**Files:** `journey/lessons/03-linux-fundamentals.md`,
`journey/labs/lab-03-linux-collector.md`, plus page routes and `CONTENT_STATUS` in
`site/build.py`

**Done when:** The lesson and lab render from the site, Module 3 shows "Lesson + lab
ready", and the checkpoint from `journey/SYLLABUS.md` is covered.

---

## 5. Add a CI smoke check for the static site build

**Grounded in:** `.github/workflows/pages.yml` only installs `site/requirements.txt`
and runs `python site/build.py` inside the deploy workflow, and only after the `check`
job sees that GitHub Pages is enabled. There is no separate test or smoke job that
verifies the generated `site/dist/` output.

**Task:** Add a small CI check (workflow job or script) that installs the single
`markdown` dependency from `site/requirements.txt`, runs `python site/build.py`, and
fails if expected files are missing from `site/dist/` (for example `index.html`,
`404.html`, `start-here.html`, `roadmap.html`, `progress.html`, `cheatsheet-linux.html`,
`sitemap.xml`).

**Files:** `.github/workflows/pages.yml` or a new workflow/script, optionally a short
note in `site/README.md`

**Done when:** The check runs on pull requests/pushes and passes locally against the
current builder.

---

## 6. Update translated READMEs to reference Cyber Journey

**Grounded in:** `translations/arabic/`, `chinese/`, `hindi/`, `portuguese/`,
`spanish/`, and `russian/` READMEs still describe the upstream "90 Days of
Cybersecurity" challenge and its resource lists, while the root `README.md` now
describes Cyber Journey and its live site. The French README credits its translator.
These files are inherited from the upstream project.

**Task:** For your language, add a clear note at the top of the translated README
linking to the current root [README](../../README.md) and live site
https://tauseef666-ctrl.github.io/cyber-journey/, or update the text to match the
current project. Keep translator and upstream attribution intact.

**Files:** `translations/<language>/README.md`

**Done when:** Readers of that translation can find the current Cyber Journey site and
README, and attribution is preserved.
