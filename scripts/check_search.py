"""Run python3 scripts/check_search.py [https://admitatlas.co.in] against a running site."""
import json
import sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin
from urllib.request import urlopen
from xml.etree import ElementTree

site = sys.argv[1].rstrip('/') if len(sys.argv)>1 else 'http://127.0.0.1:3001'
canonical = 'https://admitatlas.co.in'


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.fields = {}
        self.capture = None
        self.schemas = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == 'a' and 'href' in attr:
            self.links.add(attr['href'])
        if tag == 'link' and attr.get('rel') == 'canonical':
            self.fields.setdefault('canonical', []).append(attr['href'])
        if tag == 'meta':
            key = attr.get('property') or attr.get('name')
            self.fields.setdefault(key, []).append(attr.get('content',''))
        if tag in ('title','h1') or (tag=='script' and attr.get('type')=='application/ld+json'):
            self.capture = tag
            self.buffer = ''

    def handle_data(self, text):
        if self.capture:
            self.buffer += text

    def handle_endtag(self, tag):
        if tag == self.capture:
            if tag == 'script':
                self.schemas.append(json.loads(self.buffer))
            else:
                self.fields.setdefault(tag, []).append(self.buffer.strip())
            self.capture = None


def fetch(path):
    with urlopen(site+path,timeout=15) as response:
        assert response.status==200 and 'noindex' not in response.headers.get('X-Robots-Tag','').lower(),path
        return response.read().decode()


robots=fetch('/robots.txt')
assert canonical+'/sitemap.xml' in robots and 'Disallow: /' not in robots.splitlines(), robots
urls=ElementTree.fromstring(fetch('/sitemap.xml')).findall('.//{*}loc')
paths={urlsplit(u.text).path for u in urls}
assert len(paths)==len(urls) and '/' in paths
seen=set()
titles=set()
pending=['/']
while pending:
    path=pending.pop()
    if path in seen:
        continue
    seen.add(path)
    page=Page()
    page.feed(fetch(path))
    f=page.fields
    for key in ('title','h1','description','canonical','og:title','og:description','og:url','og:image'):
        assert len(f.get(key,[]))==1 and f[key][0],(path,key,f.get(key))
    assert f['canonical']==f['og:url']==[canonical+path],path
    assert page.schemas and 'noindex' not in str(f.get('robots')).lower(),path
    assert f['title'][0] not in titles,(path,f['title'])
    titles.add(f['title'][0])
    for href in page.links:
        target=urlsplit(urljoin(canonical+path,href))
        if target.hostname=='admitatlas.co.in' and target.path in paths:
            pending.append(target.path)
assert seen==paths,sorted(paths-seen)
print(f'{len(seen)} linked sitemap pages passed HTML, metadata and structured data checks.')
