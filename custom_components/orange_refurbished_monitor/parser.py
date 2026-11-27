"""Conservative product-card parsing; never interpret missing cards as stock."""
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from .const import MODELS, URL

VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
CARD = {'product-item', 'product-card'}
OUT = re.compile(r'uitverkocht|uit verkocht|niet op voorraad|sold out|out of stock', re.I)
BADGE = re.compile(r'out-of-stock|outofstock|etiquette-oos|sold-out|stock-unavailable', re.I)

class Node:
    def __init__(self, tag, attrs=(), parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []
    def hidden(self):
        style = re.sub(r'\s+', '', self.attrs.get('style') or '').lower()
        return self.tag in {'script','style','template','noscript'} or 'hidden' in self.attrs or 'display:none' in style or 'visibility:hidden' in style
    def walk(self):
        if self.hidden(): return
        yield self
        for child in self.children:
            if isinstance(child, Node): yield from child.walk()
    def text(self):
        if self.hidden(): return ''
        return ' '.join(x.text() if isinstance(x, Node) else x for x in self.children)
    def classes(self): return set((self.attrs.get('class') or '').split())

class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('root'); self.current = self.root
    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.current); self.current.children.append(n)
        if tag not in VOID: self.current = n
    def handle_startendtag(self, tag, attrs):
        self.current.children.append(Node(tag, attrs, self.current))
    def handle_endtag(self, tag):
        n = self.current
        while n.parent:
            if n.tag == tag: self.current = n.parent; return
            n = n.parent
    def handle_data(self, data): self.current.children.append(data)

def slug(href):
    try:
        u = urlsplit(urljoin(URL, href))
        if u.scheme != 'https' or u.netloc.lower() != 'refurbished.orange.be': return None
        return re.sub(r'^/nl(?=/)', '', u.path).rstrip('/').lower()
    except ValueError: return None

def parse(html, models=MODELS):
    tree = Tree(); tree.feed(html); tree.close()
    found = {}
    for link in tree.root.walk():
        if link.tag != 'a' or not link.attrs.get('href'): continue
        s = slug(link.attrs['href'])
        if s not in {m[1] for m in models}: continue
        n = link
        while n.parent and not (n.classes() & CARD): n = n.parent
        if not n.parent:
            n = link
            while n.parent and 'data-product-id' not in n.attrs: n = n.parent
        if not n.parent: continue
        # Reject containers spanning multiple different products.
        links = {slug(x.attrs['href']) for x in n.walk() if x.tag == 'a' and x.attrs.get('href')}
        products = {x for x in links if x and x.startswith(('/playstation-5-', '/xbox-', '/switch-', '/iphone-13-'))}
        if products != {s}: continue
        model = next(m for m in models if m[1] == s)
        txt = ' '.join(n.text().split())
        normalized = re.sub(r'\s+', '', txt).lower()
        # Require the correct visible title (without capacity) and capacity.
        title = ('Xbox Series X' if s == '/xbox-series-x-1tb-zwart' else model[0].rsplit(' ', 1)[0]).lower().replace(' ', '')
        if s == '/xbox-series-x-1tb-zwart' and 'digitaledition' in normalized: continue
        if title not in normalized or model[2].lower() not in normalized: continue
        out = bool(OUT.search(txt)) or any(BADGE.search(x.attrs.get('class') or '') or x.attrs.get('data-stock') == 'out' for x in n.walk())
        # Conflicting duplicate cards are an error, not a notification.
        if s in found and found[s] != out: raise ValueError('Tegenstrijdige productkaarten: ' + model[0])
        found[s] = out
    missing = [m[0] for m in models if m[1] not in found]
    if missing: raise ValueError('Onvolledige pagina: ' + ', '.join(missing))
    return [{'name': name, 'url': 'https://refurbished.orange.be/nl'+s, 'slug': s} for name,s,_ in models if not found[s]]
