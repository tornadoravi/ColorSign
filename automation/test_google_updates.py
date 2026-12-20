import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import google_updates as gu  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
PLACES = {"madurai", "vadipatti", "samayanallur"}

VENKATESWARA = """✨ **SIGNAGE INSTALLED | VENKATESWARA HOSPITAL – MADURAI**

Presenting an **Elite Premium UV Backlit LED Glow Sign Board** for Venkateswara Hospital, associated with **Prof. Dr. Padmanabhan (Gastro)**.

**Highlights:**
- Premium UV Backlit Sign Board
- LED Illuminated Glow Effect

📞 **Call VNR Signage & Advertising:** 90805 07526"""

AMIRTHA = """✨ **SIGNAGE INSTALLED | AMIRTHA CARE CLINIC**

Presenting the **Premium UV Backlit Glow Signage** installed for Amirtha Care Clinic, featuring an attractive main clinic sign board, patient wayfinding guide boards and elevated UV backlit signage.

**Highlights:**
- Main UV Backlit LED Glow Sign Board
- Patient Attraction & Direction Guide Boards
- Premium Top-Mounted UV Backlit Signage

📍 **Service Areas:** Vadipatti, Samayanallur"""


class DescribeTest(unittest.TestCase):
    def test_reads_real_google_captions(self):
        self.assertEqual(gu.describe(VENKATESWARA, PLACES),
                         ("Venkateswara Hospital", "Venkateswara Hospital", "UV Backlit LED Glow Sign Board", ["uv"]))
        self.assertEqual(gu.describe(AMIRTHA, PLACES),
                         ("Amirtha Care Clinic", "Amirtha Care Clinic", "UV Backlit Glow Signage", ["uv", "commercial"]))

    def test_unnamed_project_uses_product_as_title(self):
        title, client, label, categories = gu.describe(
            "✨ **PROJECT COMPLETED | 3D LED LETTER BOARD – MADURAI**\n\nA **3D Acrylic LED Letter Board** for a showroom.", PLACES)
        self.assertEqual((title, client, label, categories), ("3D acrylic LED letter board", None, "3D Acrylic LED Letter Board", ["led"]))

    def test_only_project_updates_are_published(self):
        for caption in [VENKATESWARA, AMIRTHA, "PROJECT COMPLETED | SM BROS – HP PETROLEUM BUNK",
                        "🏆 Since 1969 | Rajambigai Sweets & Snacks | Premium ACP Elevation & LED Acrylic Letter Glow Sign Board"]:
            self.assertTrue(gu.is_project(caption), caption)
        for caption in ["🪔 Happy Diwali from VNR Signage & Advertising!\n\nThank you for your support.",
                        "✨ **NEW YEAR OFFER | VNR SIGNAGE**", "Wishing you a happy Pongal – Team ColorSign Signage & Crafts"]:
            self.assertFalse(gu.is_project(caption), caption)


class RunTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        for name in ["index.html", "README.md", "sitemap.xml", "assets/projects/sources.json"]:
            (self.tmp / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / name, self.tmp / name)
        sources = json.loads((self.tmp / "assets/projects/sources.json").read_text())
        sources["googleSync"].update(syncedThrough="2026-12-20T12:00:00Z", importedPosts=[], skippedPosts=["accounts/1/locations/2/localPosts/skip"])
        (self.tmp / "assets/projects/sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n")
        for asset in (REPO / "assets").rglob("*"):
            if asset.is_file() and not (self.tmp / asset.relative_to(REPO)).exists():
                (self.tmp / asset.relative_to(REPO)).parent.mkdir(parents=True, exist_ok=True)
                (self.tmp / asset.relative_to(REPO)).symlink_to(asset)
        self.site = gu.Site(self.tmp)

    def photo(self, name, size):
        path = self.tmp / name
        Image.new("RGB", size, (37, 23, 64)).save(path)
        return {"mediaFormat": "PHOTO", "googleUrl": path.as_uri()}

    def post(self, number, created, summary, media=(), **extra):
        return {"name": f"accounts/1/locations/2/localPosts/{number}", "createTime": created, "summary": summary,
                "state": "LIVE", "topicType": "STANDARD", "media": list(media), **extra}

    def counts(self):
        page = self.site.index.read_text()
        grid = page[page.index('<ul class="client-grid"'):]
        return (len(re.findall(r'<figure id="project-[^"]+" class="project-card"', page)),
                len(re.findall(r'<img src="assets/projects/', page)),
                len(re.findall(r'class="client-link"', grid[:grid.index("</ul>")])),
                int(re.search(r"from (\d+) published Google updates", page).group(1)))

    def snapshot(self):
        return {p: p.read_bytes() for p in self.tmp.rglob("*") if p.is_file()}

    def test_adds_new_photo_updates_once(self):
        dental = "✨ **PROJECT COMPLETED | SRI MEENAKSHI DENTAL & SKIN CARE (TVS NAGAR) – MADURAI**\n\nOur **ACP Elevation with 3D LED Letters** is complete."
        letters = "✨ **PROJECT COMPLETED | 3D LED LETTER BOARD – MADURAI**\n\nA **3D Acrylic LED Letter Board** for a showroom."
        posts = [
            self.post("dental", "2026-12-24T04:00:00Z", dental, [self.photo("a.jpg", (3000, 2000)), self.photo("b.jpg", (1000, 2400)),
                                                                {"mediaFormat": "VIDEO", "googleUrl": "https://example.invalid/video"}]),
            self.post("letters", "2026-12-26T19:00:00.123456789Z", letters, [self.photo("c.png", (800, 600))]),
            self.post("old", "2026-12-13T05:00:00Z", VENKATESWARA, [self.photo("d.jpg", (800, 600))]),
            self.post("offer", "2026-12-25T05:00:00Z", AMIRTHA, [self.photo("e.jpg", (800, 600))], topicType="OFFER"),
            self.post("skip", "2026-12-25T05:00:00Z", AMIRTHA, [self.photo("f.jpg", (800, 600))]),
            self.post("text", "2026-12-25T06:00:00Z", "✨ **NEW YEAR OFFER | VNR SIGNAGE**"),
        ]
        galleries, photos, clients, updates = self.counts()
        galleries, photos, clients, updates = galleries + 2, photos + 3, clients + 1, updates + 2
        greeting = self.post("diwali", "2026-12-25T07:00:00Z", "🪔 Happy Diwali from VNR Signage & Advertising!", [self.photo("g.jpg", (800, 600))])
        result = gu.run(self.site, posts + [greeting])

        self.assertEqual([a["title"] for a in result["added"]], ["Sri Meenakshi Dental & Skin Care", "3D acrylic LED letter board"])
        self.assertEqual(result["added"][0]["categories"], ["led", "acp"])
        self.assertEqual(result["added"][0]["videosSkipped"], 1)
        self.assertEqual(result["added"][1]["posted"], "27 December 2026")
        self.assertEqual([i["reason"] for i in result["ignored"]], ["no photos", "not a project update"])
        self.assertEqual(result["totals"], {"galleries": galleries, "photos": photos, "clients": clients})

        page = self.site.index.read_text()
        gallery = page[page.index(gu.GALLERY_START):]
        self.assertTrue(gallery.index('id="project-3d-acrylic-led-letter-board"') < gallery.index('id="project-sri-meenakshi-dental-skin-care"')
                        < gallery.index('id="project-venkateswara-hospital"'))
        for text in [f"Showing all {galleries} project galleries · {photos} photos", f"<strong>{galleries}</strong><span>Project galleries</span>",
                     f"{photos} real photographs and photo montages from {updates} published Google updates",
                     f"Our {galleries} project galleries contain {photos} photos", f"Explore all {clients} client names",
                     '<span class="project-label">ACP ELEVATION WITH 3D LED LETTERS</span><h3>Sri Meenakshi Dental &amp; Skin Care</h3>',
                     'data-category="led acp"', "View project · 2 photos"]:
            self.assertIn(text, page)
        names = [n.casefold() for n in re.findall(r'class="client-link"[^>]*><span>(.*?)</span>', page)]
        self.assertEqual(names, sorted(names))
        self.assertIn("sri meenakshi dental &amp; skin care", names)

        readme = self.site.readme.read_text()
        for text in [f"**{photos} real photographs and owner-made photo montages across {galleries} project galleries**",
                     f"All {clients} verified business", f"({gu.NUMBER_WORDS[clients % 12 or 12]} on the last page)",
                     f"“Explore all {clients} client names”", f"lists the homepage and its {photos} real project photographs"]:
            self.assertIn(text, readme)

        sitemap = self.site.sitemap.read_text()
        self.assertEqual(sitemap.count("<image:image>"), photos + 1)
        self.assertIn("assets/projects/sri-meenakshi-dental-skin-care-02.jpg", sitemap)
        with Image.open(self.tmp / "assets/projects/sri-meenakshi-dental-skin-care-01.jpg") as image:
            self.assertEqual(image.size, (1400, 933))
        with Image.open(self.tmp / "assets/projects/sri-meenakshi-dental-skin-care-02.jpg") as image:
            self.assertEqual(image.size, (667, 1600))

        sources = json.loads(self.site.sources.read_text())
        self.assertEqual(sources["profileAudit"]["namedClientLinks"], len(names))
        self.assertEqual(sources["googleSync"]["syncedThrough"], "2026-12-26T19:00:00.123456Z")
        self.assertEqual(len(sources["googleSync"]["importedPosts"]), 2)
        self.assertEqual(sources["photos"][0]["file"], "3d-acrylic-led-letter-board-01.jpg")
        message = gu.commit_message(result)
        self.assertTrue(message.startswith("Add new projects from Google updates\n\n- Sri Meenakshi Dental & Skin Care: "))
        self.assertIn(f"{galleries} project galleries, {photos} photos and {clients} client names", message)
        self.assertEqual(gu.check_site(self.site), [])

        before = self.snapshot()
        self.assertEqual(gu.run(self.site, posts)["added"], [])
        self.assertEqual(self.snapshot(), before)

    def test_check_finds_a_broken_page(self):
        page = self.site.index.read_text()
        self.assertEqual(gu.check_site(self.site), [])
        card = re.search(r'<figure id="(project-[^"]+)" class="project-card".*?</figure>\n', page, re.S)
        broken = page.replace(card.group(0), card.group(0).replace("</figure>", "", 1), 1)
        broken = broken.replace('src="assets/projects/', 'src="assets/projects/missing-', 1)
        self.site.index.write_text(broken)
        problems = gu.check_site(self.site)
        self.assertTrue(any(p.startswith("<figure> is not closed") for p in problems), problems)
        self.assertTrue(any(p.startswith("Missing file: assets/projects/missing-") for p in problems), problems)


if __name__ == "__main__":
    unittest.main()
