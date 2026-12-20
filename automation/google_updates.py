#!/usr/bin/env python3
"""Add new Google Business Profile updates to the website's Our projects gallery.

Runs every week from .github/workflows/google-updates.yml. It reads the business's
own updates through the Google Business Profile API, adds a project card for each
new project update that has photos (videos, greetings and offers are skipped), and
refreshes the gallery counts, client directory, sitemap and photo record. It then
checks the page; the workflow publishes the result only if that check passes.
"""
import argparse
import html
import io
import json
import os
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

from PIL import Image, ImageOps

SITE = "https://tornadoravi.github.io/ColorSign/"
API = "https://mybusiness.googleapis.com/v4/"
INDIA = timezone(timedelta(hours=5, minutes=30))
GALLERY_START = '<div class="project-gallery" id="project-gallery">\n'
MAX_SIZE = (1400, 1600)
NUMBER_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()

STATUS = re.compile(r"^(project completed|signage installed|completed|installed|new project|new installation)$", re.I)
PRODUCT = re.compile(r"\b(boards?|signs?|signage|logos?|letters?|glow|backlit|backlight|led|acp|flex|arch|display|frame|branding|printing|installation|elevation)\b", re.I)
NOT_PRODUCT = re.compile(r"\b(vnr|colorsign|call|service areas?|highlights|location)\b", re.I)
PROJECT_STATUS = re.compile(r"\b(project completed|signage installed)\b", re.I)
BUSINESS_NAME = re.compile(r"\b(vnr signage(\s*(&|and)\s*advertising)?|vnr groups?|colorsign(\s*signage\s*(&|and)\s*crafts)?)\b", re.I)
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
LEADING_PRAISE = re.compile(r"^(elite|premium|high[- ]quality|custom[- ]designed|custom|exclusive|professional|stunning|beautiful|quality|new|minimal)\s+", re.I)
CATEGORIES = [
    ("led", r"\b3d\b|embossed|led letter|acrylic led|ss letter|letter board"),
    ("uv", r"\buv\b|backlit|backlight|glow"),
    ("reception", r"reception|backdrop"),
    ("flex", r"\bflex\b"),
    ("name", r"name ?board|name ?plate|\bhouse\b"),
    ("display", r"\bp10\b|scrolling|led display"),
    ("event", r"\barch\b"),
    ("frame", r"photo frame|menu board|menu frame"),
    ("acp", r"\bacp\b|elevation|embedded|cladding"),
    ("reflective", r"reflective"),
    ("commercial", r"wayfinding|direction|safety|department|section board|guide board"),
]
FILTER_NAMES = {
    "led": "3D LED letters", "uv": "UV backlit & glow", "reception": "Reception & logos", "flex": "Flex boards",
    "name": "Home name boards", "display": "P10 LED displays", "event": "LED welcome arches",
    "frame": "LED photo & menu boards", "acp": "ACP elevation & embedded signs", "reflective": "Reflective signage",
    "commercial": "Business & wayfinding",
}


class Site:
    def __init__(self, root):
        self.root = Path(root)
        self.index = self.root / "index.html"
        self.readme = self.root / "README.md"
        self.sitemap = self.root / "sitemap.xml"
        self.projects = self.root / "assets" / "projects"
        self.sources = self.projects / "sources.json"


def parse_time(value):
    match = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?(Z|[+-]\d\d:\d\d)?$", value)
    if not match:
        raise ValueError(f"Unexpected timestamp: {value}")
    base, fraction, offset = match.groups()
    offset = "+00:00" if offset in (None, "Z") else offset
    return datetime.fromisoformat(f"{base}.{(fraction or '0')[:6].ljust(6, '0')}{offset}")


def long_date(moment):
    local = moment.astimezone(INDIA)
    return f"{local.day} {local:%B %Y}"


def plain(text):
    text = re.sub(r"[*_`#]+", "", text)
    text = re.sub(r"^[^\w(]+", "", text.strip())
    return re.sub(r"\s+", " ", text).strip(" .:")


def nice_case(text):
    if text != text.upper():
        return text
    words = []
    for word in text.split():
        letters = re.sub(r"[^A-Za-z]", "", word)
        words.append(word if len(letters) <= 2 else word[:1] + word[1:].lower())
    return " ".join(words)


def sentence_case(label):
    words = label.split()
    out = [w if (w.isupper() and len(w) > 1) else w.lower() for w in words]
    if out:
        out[0] = out[0][:1].upper() + out[0][1:]
    return " ".join(out)


def describe(summary, places):
    """Return the title, client name (or None), label and filter categories for a Google update caption."""
    lines = [line.strip() for line in summary.splitlines() if line.strip()]
    head = plain(lines[0]) if lines else ""
    body = lines[1:]
    parts = [p.strip() for p in head.split("|") if p.strip()]
    if len(parts) == 1:
        parts = [p.strip() for p in re.split(r"\s+[–—-]\s+", head) if p.strip()]
    client, products = None, []
    for part in parts:
        if STATUS.match(part) or part.casefold() in places or part.lower().startswith("since "):
            continue
        if PRODUCT.search(part):
            products.append(part)
            continue
        if client is None:
            name = re.split(r"\s+[–—-]\s+", part)[0]
            name = re.sub(r"\s*\([^)]*\)?", "", name).strip(" .,:")
            if name and name.casefold() not in places:
                client = nice_case(name)
    bold = [plain(b) for b in re.findall(r"\*\*(.+?)\*\*", "\n".join(body))]
    candidates = [b for b in bold if PRODUCT.search(b) and not NOT_PRODUCT.search(b) and len(b) <= 70]
    label = nice_case(candidates[0] if candidates else (products[0] if products else "Signage project"))
    while LEADING_PRAISE.match(label):
        label = LEADING_PRAISE.sub("", label, count=1)
    highlights = " ".join(line for line in body if re.match(r"^[-•✔✓]", line))
    text = f"{label} {head} {highlights}".lower()
    categories = [key for key, pattern in CATEGORIES if re.search(pattern, text)] or ["commercial"]
    return (client or sentence_case(label)), client, label, categories


def is_project(summary):
    """True when the caption's heading names a finished job or a product, not a greeting or notice."""
    head = next((plain(line) for line in summary.splitlines() if re.search(r"[A-Za-z]", line)), "")
    head = BUSINESS_NAME.sub("", head)
    return bool(PROJECT_STATUS.search(head) or PRODUCT.search(head))


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def fetch(url, data=None, headers=None):
    request = urllib.request.Request(url, data=data, headers={"User-Agent": "ColorSign-website-updates", **(headers or {})})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def google_posts():
    env = os.environ
    form = urllib.parse.urlencode({
        "client_id": env["GBP_CLIENT_ID"],
        "client_secret": env["GBP_CLIENT_SECRET"],
        "refresh_token": env["GBP_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    try:
        token = json.loads(fetch("https://oauth2.googleapis.com/token", form))["access_token"]
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Google sign-in failed ({error.code}: {error.read().decode(errors='replace')[:300]}). "
                         "If it has expired, run automation/connect_google.py again.") from None
    location = env["GBP_LOCATION"].strip().strip("/")
    posts, page = [], None
    while True:
        query = {"pageSize": 100, **({"pageToken": page} if page else {})}
        try:
            data = json.loads(fetch(f"{API}{location}/localPosts?{urllib.parse.urlencode(query)}",
                                    headers={"Authorization": f"Bearer {token}"}))
        except urllib.error.HTTPError as error:
            raise SystemExit(f"Google refused to list the profile's updates ({error.code}: "
                             f"{error.read().decode(errors='replace')[:300]}). Check that Business Profile API access "
                             "is approved and the Google My Business API is enabled.") from None
        posts += data.get("localPosts", [])
        page = data.get("nextPageToken")
        if not page:
            return posts


def download_photo(url):
    if url.startswith("http"):
        try:
            return fetch(re.sub(r"=[^/]*$", "", url) + "=s1600")
        except OSError:
            pass
    return fetch(url)


def save_photo(raw, target):
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    image.thumbnail(MAX_SIZE, Image.Resampling.LANCZOS)
    with target.open("xb") as out:
        image.save(out, "JPEG", quality=85, optimize=True, progressive=True, dpi=(72, 72))
    return image.size


def card_html(card_id, title, label, description, categories, photos):
    e = lambda s: html.escape(s, quote=True)
    first, rest = photos[0], photos[1:]
    count = f"{len(photos)} photo{'s' if len(photos) > 1 else ''}"
    lines = [
        f'            <figure id="{card_id}" class="project-card" data-category="{" ".join(categories)}">',
        f'              <a class="project-photo" href="assets/projects/{first["file"]}" aria-label="View full photo: {e(title)}">'
        f'<img src="assets/projects/{first["file"]}" width="{first["width"]}" height="{first["height"]}" alt="{e(first["alt"])}" loading="lazy" decoding="async">'
        '<span><svg class="icon" aria-hidden="true"><use href="#icon-external"/></svg></span></a>',
        f'              <figcaption><span class="project-label">{e(label.upper())}</span><h3>{e(title)}</h3><p>{e(description)}</p>'
        f'<a class="project-open text-link" href="assets/projects/{first["file"]}">View project · {count} <span aria-hidden="true">↗</span></a></figcaption>',
    ]
    if rest:
        lines.append(f'              <details class="project-extra-photos"><summary>More {e(title)} photographs</summary>')
        lines += [f'                <a class="project-photo" href="assets/projects/{p["file"]}"><img src="assets/projects/{p["file"]}" '
                  f'width="{p["width"]}" height="{p["height"]}" alt="{e(p["alt"])}" loading="lazy" decoding="async"></a>' for p in rest]
        lines.append("              </details>")
    lines.append("            </figure>")
    return "\n".join(lines) + "\n"


def add_client(page, name, card_id):
    start = page.index('<ul class="client-grid"')
    end = page.index("</ul>", start)
    items = list(re.finditer(r'            <li><a class="client-link" href="#[^"]+"[^>]*><span>(.*?)</span>.*\n', page[start:end]))
    names = [html.unescape(m.group(1)).casefold() for m in items]
    if name.casefold() in names:
        return page, False
    entry = (f'            <li><a class="client-link" href="#{card_id}" data-client-gallery="{card_id}"><span>{html.escape(name)}</span>'
             '<span class="client-arrow" aria-hidden="true">↗</span></a></li>\n')
    after = next((m for m, n in zip(items, names) if n > name.casefold()), None)
    position = start + (after.start() if after else items[-1].end())
    return page[:position] + entry + page[position:], True


def replace_once(text, pattern, value):
    updated, count = re.subn(pattern, value, text)
    if count != 1:
        raise RuntimeError(f"Expected one match for {pattern!r} in index.html, found {count}")
    return updated


def refresh_counts(site, page, new_updates):
    galleries = len(re.findall(r'<figure id="project-[^"]+" class="project-card"', page))
    photos = len(re.findall(r'<img src="assets/projects/', page))
    grid = page[page.index('<ul class="client-grid"'):]
    clients = len(re.findall(r'class="client-link"', grid[:grid.index("</ul>")]))
    updates = int(re.search(r"from (\d+) published Google updates", page).group(1)) + new_updates
    page = replace_once(page, r"Showing all \d+ project galleries · \d+ photos", f"Showing all {galleries} project galleries · {photos} photos")
    page = replace_once(page, r"<strong>\d+</strong><span>Project galleries</span>", f"<strong>{galleries}</strong><span>Project galleries</span>")
    page = replace_once(page, r"\d+ real photographs and photo montages from \d+ published Google updates",
                        f"{photos} real photographs and photo montages from {updates} published Google updates")
    page = replace_once(page, r"Our \d+ project galleries contain \d+ photos", f"Our {galleries} project galleries contain {photos} photos")
    page = replace_once(page, r"Explore all \d+ client names", f"Explore all {clients} client names")

    readme = site.readme.read_text()
    for pattern, value in [
        (r"\*\*\d+ real photographs and owner-made photo montages across \d+ project galleries\*\*",
         f"**{photos} real photographs and owner-made photo montages across {galleries} project galleries**"),
        (r"All \d+ verified business, brand and institution identities(.*?)\(\w+ on the last page\)",
         rf"All {clients} verified business, brand and institution identities\g<1>({NUMBER_WORDS[clients % 12 or 12]} on the last page)"),
        (r"“Explore all \d+ client names”", f"“Explore all {clients} client names”"),
        (r"lists the homepage and its \d+ real project photographs", f"lists the homepage and its {photos} real project photographs"),
    ]:
        readme, count = re.subn(pattern, value, readme)
        if count != 1:
            print(f"Note: README sentence not found for {pattern!r}; update it by hand.")
    site.readme.write_text(readme)
    return page, galleries, photos, clients, updates


def write_sitemap(site, page):
    images = ["assets/colorsign-share.png"] + list(dict.fromkeys(re.findall(r'src="(assets/projects/[^"]+\.(?:jpe?g|png|webp))"', page)))
    rows = "".join(f"\n    <image:image><image:loc>{SITE}{image}</image:loc></image:image>" for image in images)
    site.sitemap.write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
  <url>
    <loc>{SITE}</loc>
    <lastmod>{datetime.now(INDIA).date().isoformat()}</lastmod>{rows}
  </url>
</urlset>
''')


def is_candidate(post, since, seen):
    return (post.get("state", "LIVE") == "LIVE" and post.get("topicType", "STANDARD") == "STANDARD"
            and post.get("name") not in seen and parse_time(post["createTime"]) > since)


def run(site, posts):
    sources = json.loads(site.sources.read_text())
    sync = sources["googleSync"]
    since = parse_time(sync["syncedThrough"])
    seen = set(sync.get("importedPosts", [])) | set(sync.get("skippedPosts", []))
    places = {p.casefold() for p in sources["profileAudit"].get("serviceAreas", []) + ["Madurai", "Tamil Nadu", "India"]}
    page = site.index.read_text()
    if GALLERY_START not in page:
        raise RuntimeError("Could not find the project gallery in index.html")
    added, ignored = [], []

    for post in sorted((p for p in posts if is_candidate(p, since, seen)), key=lambda p: parse_time(p["createTime"])):
        media = post.get("media", [])
        pictures = [m for m in media if m.get("mediaFormat") == "PHOTO" and (m.get("googleUrl") or m.get("sourceUrl"))]
        videos = sum(1 for m in media if m.get("mediaFormat") == "VIDEO")
        posted = parse_time(post["createTime"])
        date = long_date(posted)
        summary = post.get("summary", "").strip()
        title, client, label, categories = describe(summary, places)
        if not pictures:
            ignored.append({"title": title, "posted": date, "reason": "no photos"})
            continue
        if not is_project(summary):
            ignored.append({"title": title, "posted": date, "reason": "not a project update"})
            continue
        base = slugify(title) or f"google-update-{posted.astimezone(INDIA):%Y-%m-%d}"
        slug, n = base, 2
        while f'id="project-{slug}"' in page or (site.projects / f"{slug}-01.jpg").exists():
            slug, n = f"{base}-{n}", n + 1
        card_id = f"project-{slug}"
        photos = []
        for i, item in enumerate(pictures, 1):
            file = f"{slug}-{i:02d}.jpg"
            width, height = save_photo(download_photo(item.get("googleUrl") or item["sourceUrl"]), site.projects / file)
            alt = (f"{title}: photo {i} of {len(pictures)} from our Google update of {date}" if len(pictures) > 1
                   else f"{title}: photo from our Google update of {date}")
            photos.append({"file": file, "width": width, "height": height, "alt": alt,
                           "url": item.get("googleUrl") or item.get("sourceUrl")})
        description = (f"{sentence_case(label)} for {client}. Photos from our Google update of {date}." if client
                       else f"Photos from our Google update of {date}.")
        page = page.replace(GALLERY_START, GALLERY_START + card_html(card_id, title, label, description, categories, photos), 1)
        listed = False
        if client:
            page, listed = add_client(page, client, card_id)
        heading = plain(summary.splitlines()[0]) if summary else title
        sources["photos"] = [{
            "file": p["file"], "title": f"{title}: photo {i}", "displayed": True, "categories": categories,
            "captionEvidence": label, "update": heading, "posted": posted.astimezone(INDIA).date().isoformat(),
            "googlePost": post["name"], "url": p["url"],
        } for i, p in enumerate(photos, 1)] + sources["photos"]
        sources["clientGalleries"].insert(0, {"name": title, "photos": [p["file"] for p in photos], "id": card_id, "namedClient": bool(client)})
        sync.setdefault("importedPosts", []).append(post["name"])
        sync["syncedThrough"] = max(parse_time(sync["syncedThrough"]), posted).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        added.append({"id": card_id, "title": title, "label": label, "posted": date, "photos": len(photos),
                      "videosSkipped": videos, "categories": categories, "newClient": listed})

    if not added:
        return {"added": [], "ignored": ignored}
    page, galleries, photo_count, clients, updates = refresh_counts(site, page, len(added))
    site.index.write_text(page)
    write_sitemap(site, page)
    audit = sources["profileAudit"]
    audit.update(availableStillPhotos=photo_count, clientGalleryCount=galleries, ownerUpdatesReviewed=updates,
                 namedClientLinks=clients)
    sources["verifiedOn"] = datetime.now(INDIA).date().isoformat()
    site.sources.write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n")
    return {"added": added, "ignored": ignored, "totals": {"galleries": galleries, "photos": photo_count, "clients": clients}}


def commit_message(result):
    lines = [f"- {a['title']}: {a['label']}, {a['photos']} photo{'s' if a['photos'] > 1 else ''} (posted {a['posted']})"
             for a in result["added"]]
    totals = result["totals"]
    return "\n".join(["Add new projects from Google updates", "", *lines, "",
                      f"The website now shows {totals['galleries']} project galleries, {totals['photos']} photos "
                      f"and {totals['clients']} client names."]) + "\n"


class TagBalance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.open, self.problems = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID_TAGS:
            self.open.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        if tag in self.open:
            while self.open[-1] != tag:
                self.problems.append(f"<{self.open.pop()}> is not closed (line {self.getpos()[0]})")
            self.open.pop()
        else:
            self.problems.append(f"</{tag}> has no opening tag (line {self.getpos()[0]})")


def check_site(site):
    """Return problems that would break the published page; an empty list means it is safe to publish."""
    page = site.index.read_text()
    problems = []
    parser = TagBalance()
    parser.feed(page)
    parser.close()
    problems += parser.problems + [f"<{tag}> is not closed" for tag in parser.open]
    problems += [f"Missing file: {ref}" for ref in sorted(set(re.findall(r'(?:src|href)="(assets/[^"#?]+)"', page)))
                 if not (site.root / ref).is_file()]
    ids = set(re.findall(r'\bid="([^"]+)"', page))
    problems += [f"Client link to missing gallery: #{target}" for target in re.findall(r'class="client-link" href="#([^"]+)"', page)
                 if target not in ids]
    sources = json.loads(site.sources.read_text())
    problems += [f"Photo record without a file: {photo['file']}" for photo in sources["photos"]
                 if photo.get("displayed") and not (site.projects / photo["file"]).is_file()]
    galleries = len(re.findall(r'<figure id="project-[^"]+" class="project-card"', page))
    if f"Showing all {galleries} project galleries" not in page:
        problems.append(f"Gallery count text does not match the {galleries} galleries on the page")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=Path(__file__).resolve().parents[1], help="Website folder (defaults to this repository).")
    parser.add_argument("--posts", help="Read updates from this JSON file instead of the Google API, for testing.")
    parser.add_argument("--summary", help="Write a JSON summary of the changes here.")
    parser.add_argument("--message", help="Write the commit message here when projects are added.")
    parser.add_argument("--check", action="store_true", help="Only check the website; do not read Google.")
    args = parser.parse_args()
    site = Site(args.root)
    if not args.check:
        posts = json.loads(Path(args.posts).read_text()) if args.posts else google_posts()
        result = run(site, posts)
        if args.summary:
            Path(args.summary).write_text(json.dumps(result, ensure_ascii=False, indent=2))
        if args.message and result["added"]:
            Path(args.message).write_text(commit_message(result))
        for item in result["added"]:
            print(f"Added {item['title']}: {item['photos']} photos ({item['posted']})")
        for item in result["ignored"]:
            print(f"Skipped {item['title']} ({item['posted']}): {item['reason']}")
        if not result["added"]:
            print("No new Google updates with project photos.")
    problems = check_site(site)
    if problems:
        raise SystemExit("Website check failed, nothing will be published:\n" + "\n".join(f"- {p}" for p in problems))
    print("Website check passed.")


if __name__ == "__main__":
    main()
