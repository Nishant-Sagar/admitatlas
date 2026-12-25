"""Public reading views use the same admissions data as the planner."""
from html import escape
from pathlib import Path
import json

import re

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from .seo import SITE as origin
from .site_pages import footer
frontend = Path(__file__).resolve().parents[1] / "frontend"


def slug(text):
    return re.sub("[^a-z0-9]+", "-", text.lower()).strip("-")


def metadata(path, title, description, kind="WebPage"):
    url = origin + path
    site = {"@type": "WebSite", "@id": origin + "/#site", "name": "AdmitAtlas", "url": origin + "/"}
    schema = {"@context": "https://schema.org", "@type": kind, "url": url,
              "name": title, "description": description, "inLanguage": "en-IN",
              "isPartOf": site, "publisher": {"@type": "Organization",
              "name": "AdmitAtlas", "url": origin + "/"}}
    return f"""<title>{escape(title)} | AdmitAtlas</title>
<link rel="canonical" href="{escape(url)}">
<meta name="description" content="{escape(description)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{escape(url)}">
<meta property="og:type" content="website">
<script type="application/ld+json">{json.dumps(schema)}</script>"""


def link(url, title):
    return f'<a href="{escape(url)}">{escape(title)}</a>'


def reading_page(path, title, intro, sections, planner, sources, profile=None):
    name = title.split(" · ")[0]
    description = intro if profile else (
        f"{name}: counselling, management quota rules, fees and documents explained, with links to official sources.")
    blocks = []
    for index, (heading, body) in enumerate(sections):
        paragraphs = "".join(f"<p>{escape(text)}</p>" for text in body.split("\n\n"))
        refs = profile["sections"][index]["sources"] if profile else []
        links = "".join(f"<li>{link(url, label)}</li>" for label, url in refs)
        evidence = f'<ul class="evidence">{links}</ul>' if links else ""
        action = profile["sections"][index].get("action") if profile else None
        if action:
            paragraphs += f'<p><strong>Next step</strong> {escape(action)}</p>'
        blocks.append(f'<section id="{slug(heading)}"><h2>{escape(heading)}</h2>{paragraphs}{evidence}</section>')
    content = "".join(blocks)
    if profile:
        jumps = "".join(f'<li>{link("#"+slug(heading), heading)}</li>' for heading, _ in sections)
        content = f'<nav aria-label="In this guide"><strong>In this guide</strong><ol>{jumps}</ol></nav>' + content
    session = f'<a class="planner counselling" href="{planner}?counselling=1">Free 1-to-1 counselling →</a>' if profile else ''
    references = "".join(f'<li>{link(url, name)}</li>' for name, url in sources)
    return f"""<!doctype html><html lang="en-IN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{metadata(path,title,description)}
<link rel="stylesheet" href="/reading.css"><link rel="stylesheet" href="/support.css">
<header>{link('/', '🦊 AdmitAtlas')} {link('/resources/', 'Official resources')}</header>
<script src="/reading.js?v=2" defer></script>
<main><div class="windowbar"><strong>📖 Guide</strong>
<button id="min" title="Minimise to desktop" aria-label="Minimise">−</button>
<button id="max" title="Maximise" aria-label="Maximise" aria-pressed="false">□</button>
<a id="close" href="/#desktop" title="Close to desktop" aria-label="Close">×</a>
</div><article><h1>{escape(title)}</h1><p>{escape(intro)}</p>
<a class="planner" href="{planner}">Open interactive guide →</a> {session}
{content}<h2>Official sources</h2><ul>{references}</ul>
<p>Check the current admission cycle, eligibility and fees with the issuing authority before applying. AdmitAtlas provides guidance and cannot guarantee admission.</p>
</article>{footer}</main></html>"""


def build_router(data, profiles):
    router = APIRouter()
    pages = {}
    directory = []
    def add(path, title, intro, sections, planner, sources, profile=None):
        pages[path] = reading_page(path, title, intro, sections, planner, sources, profile)
        directory.append(link(path, title))

    for _, name, subtitle, topics in data["India"]:
        title = subtitle.replace(" · ", " admissions in India · ")
        sources = dict.fromkeys(tuple(pair) for topic in topics for group in topic[2:] for pair in group)
        add('/guides/india/'+slug(name)+'/', title, topics[0][1],
            [("How does management quota admission work?", topics[1][1]), ("Which fees and documents should I check?", topics[2][1])],
            '/india/'+slug(name)+'/admission-consultancy', sources)

    for name, intro, url, scope in data["Abroad"][0][3]:
        profile = profiles[name]
        sections = [(section["title"], "\n\n".join(section["paragraphs"])) for section in profile["sections"]]
        add('/guides/abroad/'+slug(name)+'/', 'Study in '+('the ' if name.startswith('United ') else '')+name,
            scope + ". " + intro, sections, '/abroad/destinations/'+slug(name), [(name+' study guidance',url)], profile)

    def register(path, body):
        def page():
            return HTMLResponse(body() if callable(body) else body)
        router.add_api_route(path, page, methods=["GET","HEAD"], include_in_schema=False)

    for path, body in pages.items():
        register(path, body)

    links = '<details class="directory"><summary>Full admission guides</summary>'+''.join(directory)+'</details>'
    @router.get('/resources/', include_in_schema=False)
    def resources():
        catalog = json.loads((frontend/'resources/catalog.json').read_text())
        listing = ''.join('<article>'+link(item['url'],item['title'])+' · '+escape(item['issuer'])+'</article>' for item in catalog)
        html = (frontend/'resources/index.html').read_text()
        return HTMLResponse(html.replace('<div id="files"></div>', '<div id="files">'+listing+'</div>'))

    return router, list(pages), links
