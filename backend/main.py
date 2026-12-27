import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from . import blog, india, seo, site_pages
from .discovery import build_router
from .admin import router as admin_router
from .leads import router
from .rates import router as rates_router
app = FastAPI()
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.include_router(router)
app.include_router(site_pages.router)
app.include_router(admin_router)
app.include_router(blog.router)
app.include_router(rates_router)




destination_data = json.loads(Path(__file__).with_name("destinations.json").read_text())


@app.middleware("http")
async def revalidate(request, call_next):
    response = await call_next(request)
    response.headers.setdefault("Cache-Control", "no-cache")
    if request.url.path.startswith(("/api/", "/admin", "/docs", "/redoc")) or request.url.path.endswith((".json", ".docx")) or response.status_code >= 400:
        response.headers["X-Robots-Tag"] = "noindex"
    return response


def guide_data():
    return {
        "India": india.guides,
        "Abroad": [
            ["🌎", "Destinations", "Compare eight study destinations", [
                [name, profile["intro"], profile["url"], profile["scope"]]
                for name, profile in destination_data["profiles"].items()
            ], "Study in the US", "https://educationusa.state.gov/"],
            ["🎓", "Course selection", "Choose a destination", [
                ["Select a destination", "Open Destinations to choose your destination." ]
            ], "View destinations", "#cards"],
            ["📝", "Applications", "Choose a destination", [
                ["Select a destination", "Open Destinations to choose your destination."]
            ], "View destinations", "#cards"]
        ],
        "countries": {
            name: [
                [[title, "\n\n".join(profile["sections"][3 * i + k]["paragraphs"])] for k, title in enumerate(titles)]
                for i, titles in enumerate(destination_data["steps"])
            ]
            for name, profile in destination_data["profiles"].items()
        }
    }


reading_router, reading_paths, reading_links = build_router(guide_data(), destination_data["profiles"])
app.include_router(reading_router)
seo_router, page_meta = seo.create_router(guide_data(), reading_paths + site_pages.paths, reading_links)
app.include_router(seo_router)


@app.get("/api/guides")
def guides():
    references = {
        name: [section["sources"] for section in profile["sections"]]
        for name, profile in destination_data["profiles"].items()
    }
    return guide_data() | {"seo": page_meta, "references": references,
        "actions": {
            name: [section.get("action") for section in profile["sections"]]
            for name, profile in destination_data["profiles"].items()
        },
    }


app.mount("/", StaticFiles(directory=Path(__file__).resolve().parents[1] / "frontend", html=True))
