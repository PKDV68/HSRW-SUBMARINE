# HSRW Submarine Team 🌊

The official website for the **HSRW Submarine Team** — a student engineering group at Hochschule Rhein-Waal (Kleve, Germany) designing and building a human-powered submarine.

**Live site:** https://hsrwsubmarine.de


---

## About the Team

A previous generation of HSRW students designed and built a working human-powered submarine — a serious engineering achievement. After that team graduated, the project went quiet for several years.

We're a new team restarting the mission: rebuilding the group, refreshing the engineering, and preparing to get back in the water.

**Core focus areas:**
- Human-powered propulsion
- Hull design & hydrodynamics
- Mechatronic systems (controls, sensors, drivetrain)

## Team

| Name | Role |
|---|---|
| Pablo | Engineering Lead |
| Philipp | Sponsorship & Marketing |
| Joanna | Team Captain, Project Manager |
| Furkan | Engineering |
| Andres | Events & Logistics |
| Mano | Engineering |

**Faculty Advisor:** Prof. Dr. phil. William M Megill — Bionics, Sensors & Robotics, HSRW

## Tech

Plain static files, no build step. Images live in `img/`, fonts in `fonts/` (self-hosted, no Google requests).

- Plain HTML/CSS/JS
- Fonts: Barlow Condensed + Inter (Google Fonts)
- Scroll-triggered animations via `IntersectionObserver`
- Hosted on the team's IONOS webspace, deployed from GitHub over SFTP
- `/trim` (buoyancy & trim calculator) saves shared configs through `api/trim.php` (PHP on the same webspace)

## Deploying Changes

1. Edit the files (locally or directly in GitHub).
2. Commit to `main`.
3. The GitHub Action `Deploy to IONOS` uploads everything over SFTP to the webspace root within a few minutes. Check the Actions tab if a change doesn't show up.

The action needs the repo secret `SFTP_PASSWORD`. Anything uploaded to the webspace by hand gets deleted on the next deploy, except `api/data/` (saved trim configs) and `logs/`.

## Contact

Want to sponsor us or join the team? Reach out at **submarine-team@hsrw.org**

Follow us: [Instagram](https://www.instagram.com/hsrw.submarine)

---

*Built by students, for students. 🇩🇪*

## German version

`de/index.html` is generated from `index.html` and `tools/de.json` by `tools/build_de.py`, which the deploy runs automatically. After changing English text, run `python3 tools/extract_strings.py` to list what still needs a German translation and add it to `tools/de.json`. Anything untranslated simply stays English on the German page.

## News

Each post is one Markdown file in `news/posts/`, named `YYYY-MM-DD-title.md`, with a short header (title, date, optional image and image_alt, summary). The deploy runs `tools/build_news.py`, which builds `/news/`, one page per post, the RSS feed and `sitemap.xml`. To add a post, copy an existing file, change it and push.
