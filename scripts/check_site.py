"""First-pass facts about one website. Prints JSON. Usage: check_site.py URL"""
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import certifi

UA = "Mozilla/5.0 (compatible; LeadScout/1.0; website check)"
CONTEXT = ssl.create_default_context(cafile=certifi.where())
MAX_BYTES = 2_000_000
KEY_PAGE = re.compile(r"contact|book|appointment|schedul|enquir|inquir|quote|reserv", re.I)
BOOKING = re.compile(
    r"\bbook (now|online|an?|your)\b|\bschedule (an?|your|now|online)\b|request an? (appointment|quote|estimate)"
    r"|calendly|zocdoc|acuityscheduling|localmed|nexhealth|opentable|resy\.com|setmore|squareup\.com/appointments"
    r"|fresha|booksy|vagaro|simplybook|jotform|typeform", re.I)
SOCIAL = re.compile(r"(facebook|instagram|linkedin|tiktok|youtube|twitter|x)\.com$", re.I)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.forms, self.scripts, self.iframes = [], [], 0, []
        self.viewport, self.title, self.text = False, "", []
        self._skip, self._title, self._fields = 0, False, None

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "a" and a.get("href"):
            self.links.append(a["href"].strip())
        elif tag == "meta" and a.get("name", "").lower() == "viewport":
            self.viewport = True
        elif tag == "iframe":
            self.iframes.append(a.get("src", ""))
        elif tag == "title":
            self._title = True
        elif tag == "form":
            self._fields = []
        elif tag in ("input", "textarea", "select") and self._fields is not None:
            kind = a.get("type", "text").lower() if tag == "input" else tag
            if kind not in ("hidden", "submit", "button", "search"):
                self._fields.append(kind)
        if tag in ("script", "style", "noscript"):
            self._skip += 1
            self.scripts += tag == "script"

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self._skip = max(0, self._skip - 1)
        elif tag == "title":
            self._title = False
        elif tag == "form" and self._fields is not None:
            self.forms.append(self._fields)
            self._fields = None

    def handle_data(self, data):
        if self._title:
            self.title += data
        elif not self._skip and data.strip():
            self.text.append(data.strip())


def fetch(url):
    start = time.time()
    out = {"url": url, "status": None, "final_url": url, "error": "", "html": ""}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
        with urllib.request.urlopen(req, timeout=20, context=CONTEXT) as r:
            body = r.read(MAX_BYTES)
            out.update(status=r.status, final_url=r.geturl())
            if "html" in r.headers.get("Content-Type", "html"):
                out["html"] = body.decode(r.headers.get_content_charset() or "utf-8", "replace")
    except urllib.error.HTTPError as e:
        out.update(status=e.code, error="HTTP %s" % e.code)
    except Exception as e:  # network errors come in many types
        out["error"] = "%s: %s" % (type(e).__name__, getattr(e, "reason", e))
    out["seconds"] = round(time.time() - start, 2)
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit("Usage: check_site.py URL")
    url = sys.argv[1].strip()
    had_scheme = "://" in url
    if not had_scheme:
        url = "https://" + url
    if urlparse(url).scheme not in ("http", "https") or not urlparse(url).hostname:
        sys.exit("Only http and https addresses are supported.")

    warnings = []
    home = fetch(url)
    if home["status"] is None and url.startswith("https://"):
        plain = fetch("http://" + url[len("https://"):])
        if plain["status"] is not None:
            warnings.append("The https address failed (%s) but http answered." % home["error"])
            home = plain

    result = {"checked": date.today().isoformat(), "requested": url, "status": home["status"],
              "final_url": home["final_url"], "error": home["error"], "response_seconds": home["seconds"]}
    if home["status"] in (401, 403, 405, 406, 429, 503):
        warnings.append("The site may be blocking automated tools. Mark it Not verified, not broken.")
    elif home["status"] is None:
        warnings.append("No answer from here. Confirm in a browser before calling the site broken.")

    if home["html"]:
        base = home["final_url"]
        host = urlparse(base).netloc
        page = Page()
        page.feed(home["html"])
        internal, socials, emails, phones = [], set(), set(), set()

        def collect(p, base_url):
            for href in p.links:
                low = href.lower()
                if low.startswith("mailto:"):
                    emails.add(href[7:].split("?")[0])
                elif low.startswith("tel:"):
                    phones.add(href[4:])
                else:
                    full = urljoin(base_url, href).split("#")[0]
                    parts = urlparse(full)
                    if parts.scheme not in ("http", "https"):
                        continue
                    if SOCIAL.search(parts.netloc):
                        socials.add(full)
                    elif parts.netloc == host and full != base and full not in internal:
                        internal.append(full)

        collect(page, base)
        ordered = [u for u in internal if KEY_PAGE.search(u)][:5]
        ordered += [u for u in internal if u not in ordered][:5]
        dead, unreadable, opened = [], [], [(base, page, home["html"])]
        for link in ordered:
            sub = fetch(link)
            if sub["status"] in (404, 410):
                dead.append(link)
            elif sub["error"]:
                unreadable.append({"url": link, "error": sub["error"]})
            elif sub["html"] and KEY_PAGE.search(link):
                p = Page()
                p.feed(sub["html"])
                collect(p, sub["final_url"])
                opened.append((link, p, sub["html"]))

        booking, forms = [], []
        for where, p, html in opened:
            hay = " ".join(p.text + p.links + p.iframes)
            match = BOOKING.search(hay) or BOOKING.search(html)
            if match:
                booking.append({"page": where, "matched": match.group(0)})
            forms += [{"page": where, "fields": f} for f in p.forms if len(f) >= 2]

        text = " ".join(page.text)
        years = [int(y) for y in re.findall(r"(?:©|\(c\)|copyright)\D{0,12}(?:\d{4}\s*[-–]\s*)?(20\d\d)", text, re.I)]
        if len(text) < 300 and page.scripts:
            warnings.append("Little readable text: the page is probably built by JavaScript. Check it in a browser.")
        if booking:
            warnings.append("Booking matches are keywords only. Open the page to confirm booking works.")
        if unreadable:
            warnings.append("Some pages could not be opened, so missing features are not proven.")

        result.update({
            "title": page.title.strip(), "https": base.startswith("https://"),
            "viewport_tag": page.viewport, "copyright_year": max(years) if years else None,
            "booking_signs": booking, "forms": forms, "emails": sorted(emails), "phones": sorted(phones),
            "social_links": sorted(socials), "pages_read": [w for w, _, _ in opened],
            "links_tested": len(ordered), "dead_links": dead, "unreadable_links": unreadable})
    elif home["status"] == 200:
        warnings.append("The address did not return a readable web page.")

    result["warnings"] = warnings
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
