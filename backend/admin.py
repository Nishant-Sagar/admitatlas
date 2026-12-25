import os
import secrets
import sqlite3
from contextlib import closing
from html import escape
from pathlib import Path

from time import monotonic
from urllib.parse import parse_qs

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from . import leads

router = APIRouter()
sessions = {}
COOKIE = "admitatlas_admin"
LIFETIME = 8 * 3600
HEADERS = {"Cache-Control": "private, no-store", "X-Robots-Tag": "noindex",
           "X-Frame-Options": "DENY"}


def registrations():
    if not leads.database.exists():
        return []
    with closing(sqlite3.connect(leads.database)) as db:
        db.row_factory = sqlite3.Row
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        queries = []
        if "leads" in tables:
            queries.append("""SELECT id, created, name, email, phone, level, track,
                'Counselling' AS kind, interest, '' AS course, '' AS institution, '' AS intake
                FROM leads""")
        if "application_requests" in tables:
            queries.append("""SELECT id, created, name, email, phone, level, 'Abroad' AS track,
                'Application' AS kind, destination AS interest, course, institution, intake
                FROM application_requests""")
        if "service_requests" in tables:
            queries.append("""SELECT id, created, name, email, phone, level, track,
                'Service' AS kind, service AS interest, interest AS course, '' AS institution, '' AS intake
                FROM service_requests""")
        if "contact_requests" in tables:
            queries.append("""SELECT id, created, name, email, '' AS phone, 'Support' AS level,
                'General' AS track, 'Contact' AS kind, topic AS interest, message AS course,
                '' AS institution, '' AS intake FROM contact_requests""")
        if not queries:
            return []
        return db.execute(" UNION ALL ".join(queries) + " ORDER BY created DESC, id DESC").fetchall()


def render_row(row):
    r = {key: escape(str(row[key] or "")) for key in row.keys()}
    phone = f'<a href="tel:{r["phone"]}">{r["phone"]}</a>' if r["phone"] else ""
    details = "<br>".join(r[k] for k in ("interest", "course", "institution", "intake") if r[k])
    return f"""<tr data-kind="{r['kind']}" data-track="{r['track']}">
      <td><strong>{r['name']}</strong><a href="mailto:{r['email']}">{r['email']}</a>
      {phone}</td>
      <td><b>{r['kind']}</b><div>{r['track']} · {r['level']}</div></td>
      <td>{details or '—'}</td>
      <td><time datetime="{r['created'].replace(' ', 'T')}Z">{r['created']} UTC</time></td>
    </tr>"""


def login_page(error=False):
    template = Path(__file__).with_name("login.html").read_text()
    message = "Incorrect admin ID or password. Try again." if error else ""
    return HTMLResponse(template.replace("<!-- error -->", message),
                        status_code=401 if error else 200, headers=HEADERS)


@router.post("/admin/login", include_in_schema=False)
async def login(request: Request):
    if request.headers.get("content-type", "").split(";")[0] != "application/x-www-form-urlencoded":
        raise HTTPException(415)
    fields = parse_qs((await request.body()).decode(errors="replace"))
    password = os.getenv("ADMITATLAS_ADMIN_PASSWORD")
    if password is None:
        try:
            password = Path(__file__).with_name(".admin-password").read_text().strip()
        except OSError:
            password = ""
    if not password:
        raise HTTPException(503, "Admin password is not configured.")
    supplied = fields.get("password", [""])[0]
    if fields.get("username") != ["admin"] or not secrets.compare_digest(
        supplied.encode(), password.encode()
    ):
        return login_page(error=True)

    now = monotonic()
    for key, expiry in list(sessions.items()):
        if expiry <= now:
            sessions.pop(key, None)
    sessions.pop(request.cookies.get(COOKIE), None)
    token = secrets.token_urlsafe(32)
    sessions[token] = now + LIFETIME
    response = RedirectResponse("/admin", status_code=303, headers=HEADERS)
    response.set_cookie(COOKIE, token, max_age=LIFETIME, path="/admin",
                        httponly=True, secure=request.url.scheme == "https", samesite="strict")
    return response


@router.post("/admin/logout", include_in_schema=False)
async def logout(request: Request):
    sessions.pop(request.cookies.get(COOKIE), None)
    response = RedirectResponse("/admin", status_code=303, headers=HEADERS)
    response.delete_cookie(COOKIE, path="/admin")
    return response


@router.get("/admin", response_class=HTMLResponse, include_in_schema=False)
def admin(request: Request):
    if sessions.get(request.cookies.get(COOKIE), 0) <= monotonic():
        return login_page()
    try:
        rows = registrations()
    except sqlite3.Error:
        raise HTTPException(503, "Unable to load registrations.")
    template = Path(__file__).with_name("admin.html").read_text()
    return HTMLResponse(template.replace("<!-- rows -->", "".join(map(render_row, rows))),
                        headers=HEADERS)
