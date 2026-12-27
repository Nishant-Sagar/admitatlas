"""Crawlable URLs, page metadata, sitemap and robots.txt for the study guides."""
import json
import re
from html import escape
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response

SITE = "https://admitatlas.co.in"
FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
HOME = (
    "College Admission Counselling & Study Abroad | AdmitAtlas",
    "Admission counselling for engineering, medical and MBA programmes in India, plus study abroad guides for the US, UK, Canada, Australia, Ireland, New Zealand, Germany and Dubai.",
)
INDIA_INTRO = "Get admission counselling and explore management quota options for engineering, medical and MBA programmes."
ABROAD_INTRO = "Compare eight destinations and get free 1-to-1 counselling on courses, costs and applications."
INDIA_NAMES = {"Medical": "MBBS & BDS"}
INDIA_TITLES = ["{} Admission Counselling in India", "{} Management Quota Admission in India", "{} Fees & Documents in India"]
COUNTRY_TITLES = [
    ["Compare Courses in {}", "Eligibility to Study in {}", "Cost of Studying in {}"],
    ["Where to Apply to Study in {}", "Documents to Study in {}", "Review Your Offer to Study in {}"],
]


def slug(text):
    # Must match slug() in frontend/index.html.
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def summary(text, limit=158):
    if len(text) <= limit:
        return text
    return text[:limit - 1].rsplit(" ", 1)[0].rstrip(",.;:") + "…"


def build_pages(guides):
    """Map each URL path to its title, description and visible content."""
    pages = {}

    def add(parts, title, heading, copy, link):
        pages["/" + "/".join(map(slug, parts))] = {
            "title": title + " | AdmitAtlas", "description": summary(copy),
            "heading": heading, "copy": copy, "link": link, "crumbs": parts,
        }

    for row in guides["India"]:
        name = INDIA_NAMES.get(row[1], row[1])
        for k, topic in enumerate(row[3]):
            add(["India", row[1], topic[0]], INDIA_TITLES[k].format(name), topic[0], topic[1], f"{name}: {topic[0]}")
    abroad = guides["Abroad"]
    for country, copy, _, scope in abroad[0][3]:
        place = "the " + country if country.startswith("United") else country
        add(["Abroad", abroad[0][1], country], f"Study in {place} for Indian Students", country, scope + ". " + copy, f"Study in {place}")
        for i, topics in enumerate(guides["countries"][country]):
            for k, (heading, text) in enumerate(topics):
                add(["Abroad", abroad[i + 1][1], country, heading], COUNTRY_TITLES[i][k].format(place), heading, scope + ". " + text, heading)
    return pages


def guide_links(pages):
    def link(path):
        return f'<li><a href="{path}">{escape(pages[path]["link"])}</a></li>'

    india = "".join(link(p) for p in pages if p.startswith("/india/"))
    abroad = ""
    for path in pages:
        if path.startswith("/abroad/destinations/"):
            country = path.rsplit("/", 1)[1]
            topics = "".join(link(p) for p in pages if p.startswith("/abroad/") and p.split("/")[3] == country)
            abroad += f'<details><summary>{escape(pages[path]["heading"])}</summary><ul>{topics}</ul></details>'
    return (
        '<nav id="allguides" aria-label="All guides">'
        f"<div><h2>Study in India</h2><ul>{india}</ul></div><div><h2>Study abroad</h2>{abroad}</div>"
        '<div><h2>More</h2><ul><li><a href="/resources/">Resources &amp; templates</a></li><li><a href="/services/">Services</a></li><li><a href="/blog/">Student handbook and blog</a></li><li><a href="/games/">Study break games</a></li></ul></div></nav>'
    )


def social_schema(url, title, description, kind="WebPage", **extra):
    entity = {"@context": "https://schema.org", "@type": kind, "name": title,
              "url": url, "description": description, "inLanguage": "en-IN",
              "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": "AdmitAtlas"},
              "publisher": {"@type": "Organization", "name": "AdmitAtlas", "url": SITE + "/"},
              **extra}
    encoded = json.dumps(entity, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{escape(url)}">
<meta property="og:type" content="{'article' if kind=='BlogPosting' else 'website'}">
<meta property="og:image" content="{SITE}/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{encoded}</script>"""


def structured_data(path, page):
    organisation = {"@type": "Organization", "@id": SITE + "/#organization", "name": "AdmitAtlas", "url": SITE + "/", "logo": SITE + "/admitatlas-logo.png"}
    graph = [organisation, {"@type": "WebSite", "name": "AdmitAtlas", "url": SITE + "/", "publisher": {"@id": organisation["@id"]}}]
    graph[1]["@id"] = SITE + "/#site"
    title, description = (page["title"], page["description"]) if page else HOME
    graph.append({"@type": "WebPage", "url": SITE + path, "name": title,
                  "description": description, "inLanguage": "en-IN",
                  "isPartOf": {"@id": SITE + "/#site"}})
    if page:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": page["title"].split(" | ")[0], "item": SITE + path},
        ]})
    # "<" is escaped so that text can never close the script element.
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")


def create_router(guides, reading_paths=(), reading_links=""):
    router = APIRouter(include_in_schema=False)
    pages = build_pages(guides)
    links = guide_links(pages)
    first = next(iter(pages.values()))

    def render(path):
        page = pages.get(path)
        title, description = (page["title"], page["description"]) if page else HOME
        abroad = path.startswith("/abroad/")
        content = page or first
        if abroad:
            country = content["crumbs"][2]
            guide = "/guides/abroad/" + slug(country) + "/"
            sources = [next((name+" study guidance", url) for name, _, url, _ in guides["Abroad"][0][3] if name == country)]
        else:
            guide = "/guides/india/" + slug(content["crumbs"][1]) + "/"
            row = next(r for r in guides["India"] if r[1] == content["crumbs"][1])
            sources = next(t[2] for t in row[3] if t[0] == content["heading"])
        citations = "".join(f'<li><a href="{escape(url)}">{escape(label)}</a></li>' for label,url in sources)
        heading = escape(content["title"].split(" | ")[0])
        title, description, url = escape(title), escape(description), SITE + path
        head = f"""<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="AdmitAtlas"><meta property="og:locale" content="en_IN">
<meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" as="image" fetchpriority="high" href="/{'abroad' if abroad else 'campus'}.webp">
<script type="application/ld+json">{structured_data(path, page)}</script>"""
        html = (FRONTEND / "index.html").read_text(encoding="utf-8")
        for old, new in {
            "<title>AdmitAtlas</title>": head,
            '<div class="hero">': '<div class="hero abroad">' if abroad else '<div class="hero">',
            "<!--h1-->": "Study <br><em>Abroad.</em>" if abroad else "Study in <br><em>India.</em>",
            "<!--intro-->": ABROAD_INTRO if abroad else INDIA_INTRO,
            "<!--guide-->": f'<div id="reader"><h2>{heading}</h2><p>{escape(content["copy"])}</p><a href="{guide}">Read the full guide</a><ul>{citations}</ul></div>',
            "<!--links-->": links + reading_links,
        }.items():
            html = html.replace(old, new, 1)
        return HTMLResponse(html)

    @router.api_route("/", methods=["GET", "HEAD"])
    def home():
        return render("/")

    @router.api_route("/services/", methods=["GET", "HEAD"])
    def services():
        html = (FRONTEND/"services/index.html").read_text()
        catalog = json.loads((FRONTEND/"services/catalog.json").read_text())
        cards = "".join(f'<article><h2>{escape(name)}</h2><p>{escape(info[1])}</p></article>' for name,info in catalog.items())
        services = [{"@type":"Service","name":name,"description":info[1]} for name,info in catalog.items()]
        title = "Admissions services for students in India and abroad"
        desc = "Get feedback on your statement of purpose, CV and scholarship essays. Explore application support and request a free quote from AdmitAtlas."
        head = f'<link rel="canonical" href="{SITE}/services/"><meta name="description" content="{desc}">'
        head += social_schema(SITE+"/services/",title,desc,"CollectionPage",mainEntity={"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i,"item":item} for i,item in enumerate(services,1)]})
        return HTMLResponse(html.replace("Loading services…",cards).replace("<style>",head+"<style>",1))

    @router.api_route("/games/", methods=["GET", "HEAD"])
    def games():
        html = (FRONTEND/"games/index.html").read_text()
        info = social_schema(SITE+"/games/","Study break games","Quizzes, Sudoku and memory games for students.","CollectionPage")
        return HTMLResponse(re.sub('<meta property="og:type".*?<meta name="twitter:card"[^>]*>',info,html,flags=re.S))

    @router.api_route("/{folder}/index.html", methods=["GET", "HEAD"])
    def folder_index(folder: str):
        if folder in ("services","resources","games"):
            return RedirectResponse("/"+folder+"/",301)
        return FileResponse(FRONTEND / "404.html", 404)

    @router.api_route("/index.html", methods=["GET", "HEAD"])
    def index():
        return RedirectResponse("/", 301)

    @router.api_route("/india/{rest:path}", methods=["GET", "HEAD"])
    @router.api_route("/abroad/{rest:path}", methods=["GET", "HEAD"])
    def guide(request: Request):
        path = request.url.path
        if path in pages:
            return render(path)
        if path.rstrip("/") in pages:
            return RedirectResponse(path.rstrip("/"), 301)
        return FileResponse(FRONTEND / "404.html", 404)

    @router.api_route("/robots.txt", methods=["GET", "HEAD"])
    def robots():
        # /api/ stays crawlable because the pages need it to render; it is kept out of results by a header.
        return Response(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", media_type="text/plain")

    @router.api_route("/sitemap.xml", methods=["GET", "HEAD"])
    def sitemap():
        from .blog import paths
        urls = "".join(f"<url><loc>{SITE}{path}</loc></url>\n" for path in ["/", *pages, *reading_paths, *paths(), "/resources/", "/services/", "/games/"])
        return Response(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', media_type="application/xml")

    return router, {path: [p["title"], p["description"]] for path, p in pages.items()} | {"/": list(HOME)}
