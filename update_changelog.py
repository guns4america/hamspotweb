#!/usr/bin/env python3
"""Render the public release history. Record only a deliberately selected release
after its Play upload/commit succeeds; never scrape unreleased source commits."""
import argparse
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "changelog.json"
APPS = {"hamspot": "HamSpot", "engine": "Programming Engine"}

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], encoding="utf-8").strip()

def release_from_commit(app, repo, commit, notes=(), limitations=()):
    sha, date, subject = git(repo, "show", "-s", "--format=%H%n%as%n%s", commit).splitlines()
    gradle = git(repo, "show", sha + ":app/build.gradle.kts")
    version = re.search(r'versionName\s*=\s*"([^"]+)"', gradle).group(1)
    build = int(re.search(r'versionCode\s*=\s*(\d+)', gradle).group(1))
    match = re.match(r"Release(?: Engine| engine)?\s+" + re.escape(version) + r":\s*(.+)", subject, re.I)
    if not match:
        raise ValueError("Select a versioned release commit with a descriptive release subject.")
    summary = match.group(1)
    return dict(app=app, version=version, build=build, date=date,
                summary=summary if summary.startswith("iRadio") else summary[0].upper()+summary[1:], notes=list(notes), limitations=list(limitations))

def render(data):
    esc = lambda v: html.escape(str(v), quote=True)
    def card(e, latest=False):
        name = APPS[e["app"]]
        detail = []
        for label, key in [("Changes", "notes"), ("Known limitations", "limitations")]:
            if e.get(key):
                detail.append("<h4>" + label + "</h4><ul>" + "".join("<li>"+esc(n)+"</li>" for n in e[key]) + "</ul>")
        inner = '<div class="change-meta"><time datetime="'+esc(e["date"])+'">'+esc(e["date"])+'</time> <span>Build '+esc(e["build"])+'</span></div><p class="change-summary">'+esc(e["summary"])+'</p>'+"".join(detail)
        if latest:
            return '<article class="change-latest"><div class="change-heading"><h3>'+esc(name+" "+e["version"])+'</h3><span class="status confirmed">Latest recorded</span></div>'+inner+'</article>'
        return '<details class="change-entry"><summary><span class="change-version">'+esc(e["version"])+'</span><span class="change-entry-title">'+esc(e["summary"])+'</span><span class="change-entry-date">'+esc(e["date"])+'</span></summary>'+inner+'</details>'
    sections=[]
    for app,name in APPS.items():
        entries=sorted((e for e in data if e["app"]==app),key=lambda e:e["build"],reverse=True)
        if not entries: continue
        sections.append('<section id="'+app+'" class="doc-section changes"><h2>'+esc(name)+'</h2>'+card(entries[0],True)+'<h3>Previous releases</h3>'+"".join(card(e) for e in entries[1:])+'</section>')
    guide = (ROOT/"guides.html").read_text(encoding="utf-8")
    head = guide[guide.index("<header "):guide.index("</header>")+len("</header>")]
    head = head.replace(' aria-current="page"','').replace('<a href="changelog.html">Changelog</a>','<a href="changelog.html" aria-current="page">Changelog</a>')
    footer = guide[guide.index("<footer>"):guide.index("</footer>")+len("</footer>")]
    content = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0b1622"><meta name="description" content="Version history, improvements and known limitations for HamSpot and its Android Programming Engine."><link rel="canonical" href="https://hamspot.live/changelog.html"><link rel="icon" href="assets/icon.png"><title>Changelog - HamSpot</title><link rel="stylesheet" href="styles.css"><script defer src="site.js"></script></head>
<body><a class="skip-link" href="#main">Skip to content</a>
"""+head+"""
<main id="main" class="wrap doc-main changelog"><h1>Changelog</h1><p>Release history for HamSpot and the Programming Engine. Dates are recorded release commit dates. Google Play availability may follow later, and older entries include development and testing releases.</p>
<nav class="toc" aria-label="Release history"><a href="#hamspot">HamSpot</a><a href="#engine">Programming Engine</a><a href="./#download">Get the apps</a></nav>
"""+"\n".join(sections)+"""
</main>
"""+footer+"</body></html>\n"
    (ROOT/"changelog.html").write_text(content, encoding="utf-8")

def save(data):
    data.sort(key=lambda e:(e["app"],-e["build"]))
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    render(data)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record", choices=APPS, help="Record a successfully submitted release")
    p.add_argument("--repo", type=Path)
    p.add_argument("--commit", help="Exact release commit to record")
    p.add_argument("--note", action="append", default=[])
    p.add_argument("--limitation", action="append", default=[])
    p.add_argument("--play-confirmed", action="store_true", help="Confirm Play upload and edit commit succeeded")
    args=p.parse_args()
    data=json.loads(DATA.read_text(encoding="utf-8"))
    if args.record:
        if not(args.repo and args.commit and args.play_confirmed):
            p.error("--record requires --repo, --commit and --play-confirmed")
        entry=release_from_commit(args.record,args.repo,args.commit,args.note,args.limitation)
        existing=next((e for e in data if e["app"]==entry["app"] and e["build"]==entry["build"]),None)
        if existing:
            if existing["version"]!=entry["version"]:
                p.error("Build already exists with a different version")
            if not args.note: entry["notes"]=existing.get("notes",[])
            if not args.limitation: entry["limitations"]=existing.get("limitations",[])
            data.remove(existing)
        data.append(entry)
    save(data)
    print("Generated changelog.html with",len(data),"release entries")

if __name__=="__main__":
    main()
