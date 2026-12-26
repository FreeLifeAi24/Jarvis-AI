"""Read-only public HTTPS without cookies, credentials or LAN access."""
import html
from html.parser import HTMLParser
import http.client
import ipaddress
import json
import re
import socket
import ssl
import time
from urllib.parse import urlsplit, urljoin, urlencode, quote, parse_qs

LIMIT=1800000


def parts(url):
    u=urlsplit(url)
    if (u.scheme!="https" or not u.hostname or u.username is not None or u.password is not None
            or u.port not in (443,None) or "\\" in url or any(ord(c)<32 for c in url)
            or len(url)>2500 or "%" in u.hostname):
        raise ValueError("Nur öffentliche HTTPS-Adressen ohne Zugangsdaten.")
    return u


def address(host):
    addrs=socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)
    for row in addrs:
        ip=ipaddress.ip_address(row[4][0])
        if (not ip.is_global or ip.is_multicast or ip.is_reserved or ip.is_loopback
                or (ip.version==6 and (ip.ipv4_mapped or ip.sixtofour or ip.teredo
                or ip in ipaddress.ip_network("64:ff9b::/96")))):
            raise ValueError("Kein öffentlicher Server.")
    return sorted(addrs,key=lambda r:r[0]!=socket.AF_INET)[0][4][0]


def fetch(url):
    deadline=time.monotonic()+22
    for _ in range(4):
        u=parts(url)
        host=u.hostname.encode("idna").decode("ascii")
        ip=address(host)
        path=quote(u.path or "/",safe="/%:@!$&'()*+,;=-._~")
        if u.query:
            path+="?"+quote(u.query,safe="/?%:@!$&'()*+,;=-._~")
        # Connect only to a previously checked numeric address. Verify TLS for the original host.
        client=http.client.HTTPSConnection(host,timeout=8)
        try:
            with socket.create_connection((ip,443),timeout=7) as raw:
                client.sock=ssl.create_default_context().wrap_socket(raw,server_hostname=host)
                client.request("GET",path,headers={"User-Agent":"Jarvis-Private/0.4 (+https://github.com/FreeLifeAi24/Jarvis-AI)",
                                 "Accept":"text/html,text/plain,application/json","Accept-Encoding":"identity"})
                r=client.getresponse()
                if r.status in (301,302,303,307,308):
                    url=urljoin(url,r.getheader("Location",""))
                    continue
                mime=r.headers.get_content_type()
                if r.status!=200 or mime not in ("text/html","text/plain","application/json","application/xhtml+xml"):
                    raise ValueError("Seite nicht lesbar.")
                chunks=bytearray()
                while len(chunks)<LIMIT:
                    if time.monotonic()>deadline:
                        raise TimeoutError
                    block=r.read1(min(65536,LIMIT-len(chunks)))
                    if not block:
                        break
                    chunks.extend(block)
                return url,chunks.decode(r.headers.get_content_charset() or "utf-8",errors="replace")
        finally:
            client.close()
    raise ValueError("Zu viele Weiterleitungen.")


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip=None
        self.text=[]
        self.title=[]
        self.in_title=False
        self.results=[]
        self.field=None

    def handle_starttag(self,tag,attrs):
        if self.skip:
            return
        if tag in ("script","style","noscript","svg","nav","footer","template"):
            self.skip=tag
            return
        if tag=="title":
            self.in_title=True
        if tag=="a":
            a=dict(attrs)
            classes=(a.get("class") or "").split()
            self.field=None
            if "result__a" in classes:
                url=a.get("href") or ""
                url=parse_qs(urlsplit(url).query).get("uddg",[url])[0]
                self.results.append(["",url,""])
                self.field=0
            elif "result__snippet" in classes and self.results:
                self.field=2

    def handle_endtag(self,tag):
        if tag==self.skip:
            self.skip=None
        if tag=="title":
            self.in_title=False
        if tag=="a":
            self.field=None

    def handle_data(self,data):
        if self.skip:
            return
        if self.in_title:
            self.title.append(data)
        self.text.append(data)
        if self.field is not None:
            self.results[-1][self.field]+=data


def research(q):
    if q.lower().startswith("https://"):
        url,body=fetch(q)
        p=Reader()
        p.feed(body)
        text=" ".join(" ".join(p.text).split())
        if not text:
            raise ValueError
        return [["".join(p.title)[:150] or urlsplit(url).hostname,url,text[:8500]]]
    if len(q)>350 or "://" in q or not q:
        raise ValueError
    try:
        _,body=fetch("https://html.duckduckgo.com/html/?"+urlencode({"q":q,"kl":"de-de"}))
        p=Reader()
        p.feed(body)
        hits=[]
        for title,url,excerpt in p.results:
            if title and url.startswith("https://") and excerpt.strip():
                parts(url)
                hits.append([title[:180],url,excerpt[:900]])
        if hits:
            return hits[:5]
    except (OSError,ValueError,LookupError,http.client.HTTPException):
        pass
    _,body=fetch("https://de.wikipedia.org/w/api.php?"+urlencode(dict(action="query",list="search",srsearch=q,srlimit=5,format="json")))
    return [[x["title"],"https://de.wikipedia.org/wiki/"+quote(x["title"].replace(" ","_")),
             html.unescape(re.sub("<[^>]+>","",x["snippet"]))] for x in json.loads(body)["query"]["search"]]


def reviewed(q):
    """Expand up to three search hits from distinct hosts. Never follow model output."""
    from concurrent.futures import ThreadPoolExecutor
    hits=research(q)
    if q.lower().startswith("https://"):
        return [[t,u,"Direkt abgerufen · "+body] for t,u,body in hits]
    selected=[]
    seen=set()
    for title,url,excerpt in hits:
        host=parts(url).hostname.lower().removeprefix("www.")
        if host not in seen:
            selected.append((title,url,excerpt))
            seen.add(host)
        if len(selected)==3:
            break

    def inspect(hit):
        title,url,snippet=hit
        try:
            page=research(url)[0]
            text=page[2]
            if len(text)<160:
                raise ValueError
            words=set(re.findall(r"\w{4,}",q.lower()))
            chunks=[text[i:i+1300] for i in range(0,len(text),1300)]
            top=sorted(chunks,key=lambda s:-sum(s.lower().count(w) for w in words))[:2]
            return [page[0] or title,page[1],"Seite abgerufen · "+" … ".join(top)]
        except (ValueError,LookupError,TypeError,OSError,http.client.HTTPException):
            return [title,url,"Nur Suchauszug · "+snippet]
    result=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for hit in pool.map(inspect,selected):
            if hit[1] not in {x[1] for x in result}:
                result.append(hit)
    return result
