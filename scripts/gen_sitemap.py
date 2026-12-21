#!/usr/bin/env python3
"""Generate sitemap.xml from the site itself.

Run from the repository root:

    python3 scripts/gen_sitemap.py

What it does
------------
1. Reads every catalogue card from products/index.html. Every card must end up
   in the sitemap. If the count of cards and the count of their sitemap entries
   differ, the run fails loudly, writes nothing, and exits non-zero.
2. Adds every other page directory that has an index.html, unless the page is
   marked noindex (delivery pages, redirect stubs) or is a /dl- page.
3. Adds the homepage.
4. Keeps the position of URLs already in the current sitemap, and appends new
   ones alphabetically. Nothing is reordered, so a run that adds one page
   produces a one-line diff.

Add a page, run this, commit the sitemap it writes. That is the whole routine.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://nortiqtools.github.io"
SITEMAP = os.path.join(ROOT, "sitemap.xml")
CATALOGUE = os.path.join(ROOT, "products", "index.html")

CARD_RE = re.compile(r'<a class="card" href="([^"]+)"')
LOC_RE = re.compile(r"<loc>([^<]+)</loc>")
NOINDEX_RE = re.compile(r'<meta[^>]+name="robots"[^>]+content="[^"]*noindex', re.I)


def url_for(slug):
    return BASE + "/" + slug + "/"


def read_cards():
    with open(CATALOGUE, encoding="utf-8") as fh:
        html = fh.read()
    cards = []
    for href in CARD_RE.findall(html):
        if href.startswith("/"):
            url = BASE + href
        else:
            url = href
        if not url.endswith("/"):
            url += "/"
        if url not in cards:
            cards.append(url)
    return cards


def page_urls():
    """Every page directory in the repo, as a URL, walking subdirectories too."""
    urls = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and not d.startswith("dl-") and d not in ("scripts", "node_modules"))
        if "index.html" not in filenames:
            continue
        rel = os.path.relpath(dirpath, ROOT).replace(os.sep, "/")
        if rel == ".":
            urls.append(BASE + "/")
        else:
            urls.append(url_for(rel))
    return urls


def is_noindex(url):
    rel = url[len(BASE):].strip("/")
    path = os.path.join(ROOT, rel, "index.html") if rel else os.path.join(ROOT, "index.html")
    if not os.path.isfile(path):
        return True
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return bool(NOINDEX_RE.search(fh.read(4000)))


def existing_order():
    if not os.path.isfile(SITEMAP):
        return []
    with open(SITEMAP, encoding="utf-8") as fh:
        return LOC_RE.findall(fh.read())


def main():
    cards = read_cards()
    if not cards:
        sys.exit("gen_sitemap: no catalogue cards found in products/index.html - refusing to write")

    cards_set = set(cards)
    pages = set(page_urls())

    # Existing entries stay as long as their page still exists: no churn, no reordering.
    keep = [u for u in existing_order() if u in pages]

    # New pages are added unless they are marked noindex. Catalogue cards are always added.
    candidates = pages - set(keep)
    new = sorted(u for u in candidates if u in cards_set or not is_noindex(u))
    urls = keep + new

    # The hard check: every card, once, and no card left out.
    listed = [u for u in urls if u in cards_set]
    if len(listed) != len(cards):
        sys.exit(
            "gen_sitemap: FAILED - %d catalogue cards, %d card entries in the sitemap.\n"
            "Nothing was written. A card is missing its page or its entry; fix that first."
            % (len(cards), len(listed))
        )

    body = "\n".join("  <url><loc>%s</loc></url>" % u for u in urls)
    out = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + body
        + "\n</urlset>\n"
    )
    with open(SITEMAP, "w", encoding="utf-8") as fh:
        fh.write(out)

    # Read back what was written and check it again, so a short file cannot ship.
    with open(SITEMAP, encoding="utf-8") as fh:
        written = LOC_RE.findall(fh.read())
    written_cards = [u for u in written if u in cards_set]
    if len(written_cards) != len(cards) or len(written) != len(urls):
        sys.exit(
            "gen_sitemap: FAILED after writing - %d cards, %d card entries, %d urls."
            % (len(cards), len(written_cards), len(written))
        )

    print("sitemap.xml written: %d urls, %d catalogue cards, %d new entries."
          % (len(written), len(written_cards), len(new)))


if __name__ == "__main__":
    main()
