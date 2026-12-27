"""Public handbook and private plain-text editor."""
import json
import re
import sqlite3
from contextlib import closing, contextmanager
from html import escape
from pathlib import Path
from time import monotonic
from urllib.parse import parse_qs

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from . import admin
from .seo import SITE, social_schema
from .site_pages import footer

router = APIRouter(include_in_schema=False)
database = Path(__file__).with_name('blog.sqlite3')
categories = ['Study abroad', 'Money & scholarships', 'Applications', 'Study in India']

@contextmanager
def connect():
    with closing(sqlite3.connect(database)) as db, db:
        db.row_factory = sqlite3.Row
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='posts'").fetchone():
            db.execute("""CREATE TABLE IF NOT EXISTS posts(
                slug TEXT PRIMARY KEY, title TEXT, category TEXT, body TEXT,
                published INTEGER, updated TEXT DEFAULT CURRENT_TIMESTAMP)""")
            seeds = json.loads(Path(__file__).with_name('articles.json').read_text())
            db.executemany("INSERT OR IGNORE INTO posts(slug,title,category,body,published) VALUES(?,?,?,?,1)", seeds)
        yield db


def published():
    with connect() as db:
        return db.execute("SELECT * FROM posts WHERE published=1 ORDER BY updated DESC, rowid DESC").fetchall()


def paths():
    return ['/blog/'] + ['/blog/'+p['slug']+'/' for p in published()]


def article_text(body):
    return ''.join('<h2>'+escape(line[3:])+'</h2>' if line.startswith('## ') else
                   '<p>'+escape(line)+'</p>' for line in body.splitlines() if line.strip())


@router.api_route('/blog/', methods=['GET','HEAD'], response_class=HTMLResponse)
@router.api_route('/blog/{slug}/', methods=['GET','HEAD'], response_class=HTMLResponse)
def read(request: Request, slug: str = ''):
    if request.url.path == '/blog/':
        slug = ''
    posts = published()
    current = next((p for p in posts if p['slug']==slug),None)
    if slug and not current:
        if slug in ("packing", "scholarships", "budget"):
            return RedirectResponse("/blog/", 302)
        raise HTTPException(404,'Post unavailable')
    title = escape(current['title']) if current else 'The student handbook'
    intro = escape(current['body'].splitlines()[0][:160]) if current else 'Practical notes on choosing a course, funding your degree and applying in India or abroad.'
    sidebar = contents = ''
    for category in categories:
        group = [p for p in posts if p['category']==category]
        if not group:
            continue
        sidebar += f'<details open><summary>{escape(category)}</summary>'
        contents += f'<h2>{escape(category)}</h2>'
        for post in group:
            active = ' aria-current="page"' if post['slug']==slug else ''
            anchor = f'<a href="/blog/{post["slug"]}/"{active}>{escape(post["title"])}'
            sidebar += anchor+'</a>'
            contents += anchor+f'<i></i><small>{max(1,(len(post["body"].split())+199)//200)} min</small></a>'
        sidebar += '</details>'
    if current:
        content = f"""<a href="/blog/">← All posts</a><h1>{title}</h1>
        <small>{escape(current['category'])} · AdmitAtlas · {current['updated'][:10]}</small>
        {article_text(current['body'])}<hr><a href="/resources/">Browse official resources ↗</a>"""
    else:
        content = f"""<div class="intro"><div><small>ADMITATLAS / BLOG</small><h1>{title}</h1>
        <p>{intro}</p></div><img src="/blog/fox.svg" alt="" width="180"></div>
        <div class="contents">{contents or 'No posts published yet.'}</div>"""
    url = SITE+'/blog/'+(slug+'/' if slug else '')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><link rel="icon" type="image/png" href="/favicon.png">
<meta name="viewport" content="width=device-width, initial-scale=1">
{social_schema(url,current["title"],current["body"].splitlines()[0][:160],"BlogPosting",headline=current["title"],dateModified=current["updated"].replace(" ","T")+"Z",author={"@type":"Organization","name":"AdmitAtlas","url":SITE+"/about/"},articleSection=current["category"]) if current else social_schema(url,title,intro,"Blog")}
<title>{title} | AdmitAtlas Blog</title><meta name="description" content="{intro}">
<link rel="canonical" href="{url}"><link rel="stylesheet" href="/blog/style.css"><link rel="stylesheet" href="/support.css">
<header><a href="/"><img src="/icon.png?v=fox" width="36" height="36" alt="" style="vertical-align:middle"> AdmitAtlas</a><a href="/resources/">Resources</a></header>
<main><div class="windowbar"><strong>📒 Blog</strong><button id="min" aria-label="Minimise">−</button><button id="max" aria-label="Maximise">□</button><a id="close" href="/#desktop" aria-label="Close">×</a></div>
<div class="layout"><aside><input id="search" type="search" placeholder="Search posts…" aria-label="Search posts">
<a href="/blog/">Table of contents</a>{sidebar}<p hidden>No matching posts</p></aside>
<article>{content}</article></div></main>{footer}
<script src="/reading.js"></script><script src="/blog/search.js"></script></html>"""


def authorize(request):
    if admin.sessions.get(request.cookies.get(admin.COOKIE),0)<=monotonic():
        raise HTTPException(403,'Sign in at /admin first')


@router.get('/admin/blog',response_class=HTMLResponse)
def editor(request:Request, edit:str=''):
    authorize(request)
    with connect() as db:
        posts=db.execute('SELECT * FROM posts ORDER BY updated DESC').fetchall()
    post=next((p for p in posts if p['slug']==edit),None)
    if edit and not post:
        raise HTTPException(404)
    links=''.join(f'<a href="?edit={p["slug"]}">{"Live" if p["published"] else "Draft"} · {escape(p["title"])}</a>' for p in posts)
    options=''.join(f'<option {"selected" if post and post["category"]==c else ""}>{escape(c)}</option>' for c in categories)
    return HTMLResponse(f"""<!doctype html><meta charset="utf-8"><link rel="icon" type="image/png" href="/favicon.png"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blog editor</title><link rel="stylesheet" href="/blog/style.css">
<header><a href="/admin">← Dashboard</a><a href="/blog/">View blog</a></header>
<main class="layout"><aside><a href="/admin/blog">+ New post</a>{links}</aside>
<article><h1>{'Edit post' if post else 'New post'}</h1>
<form method="post" action="/admin/blog"><input type="hidden" name="slug" value="{escape(edit)}">
<label>Title<input required maxlength="140" name="title" value="{escape(post['title']) if post else ''}"></label>
<label>Category<select name="category">{options}</select></label>
<label>Post · Start headings with ## and a space<textarea name="body" rows="16" required maxlength="50000">{escape(post['body']) if post else ''}</textarea></label>
<button name="action" value="draft">{'Unpublish and save draft' if post and post['published'] else 'Save draft'}</button>
<button name="action" value="publish">Publish</button></form></article></main>""", headers=admin.HEADERS)


@router.post('/admin/blog')
async def save(request:Request):
    authorize(request)
    if request.headers.get('sec-fetch-site')=='cross-site':
        raise HTTPException(403)
    fields=parse_qs((await request.body()).decode())
    title,category,body,slug,action=[fields.get(k,[''])[0].strip() for k in ('title','category','body','slug','action')]
    if not (0<len(title)<=140 and category in categories and 0<len(body)<=50000 and action in ('draft','publish')):
        raise HTTPException(422,'Check title, category and post text')
    with connect() as db:
        values=(title,category,body,int(action=='publish'))
        if slug:
            if not db.execute('UPDATE posts SET title=?,category=?,body=?,published=?,updated=CURRENT_TIMESTAMP WHERE slug=?',(*values,slug)).rowcount:
                raise HTTPException(404)
        else:
            base=re.sub('[^a-z0-9]+','-',title.lower())[:75].strip('-') or 'post'
            slug=base
            n=1
            while db.execute('SELECT 1 FROM posts WHERE slug=?',(slug,)).fetchone():
                n+=1
                slug=f'{base}-{n}'
            db.execute('INSERT INTO posts(title,category,body,published,slug) VALUES(?,?,?,?,?)',(*values,slug))
    return RedirectResponse('/admin/blog?edit='+slug,303)
