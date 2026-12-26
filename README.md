# ColorSign | Signage & Crafts

A responsive, dependency-free business website for ColorSign, a unit of VNR Signage Group, built with HTML, CSS and JavaScript. All assets, including the brand fonts, are served locally; there are no external font services, trackers, network-submitted forms or third-party scripts.

## Design and interaction

The owner's reference, https://www.adinn.com/, informed the dark editorial opening, oversized sans/serif typography, full-screen navigation, visual category browsing, project presentation, prominent contact callout and FAQ accordions. The site uses ColorSign's plum (`#251740`), gold (`#FFBF16`) and cream (`#FFFCF4`) palette and the approved folded-S wordmark with a sparkle over the i.

The ColorSign brand book's website mockup informs the cream masthead, split plum hero, subtle Fold pattern (`assets/colorsign-fold.svg`), gold and outlined actions, illustrated planner and gold call-to-action band. On narrow screens the hero copy stacks above the showcase. “A unit of VNR Signage Group” appears as secondary attribution in the plum strip at the top of the header and again in the footer.

Typography follows the brand book: Bricolage Grotesque for headings and Figtree for text. Both are self-hosted Latin subsets in `assets/fonts/`. The planner uses a local Noto Sans Tamil fallback for devices without Tamil fonts. The SIL Open Font Licenses are alongside the fonts; there are no external font requests. The illustrative solution mockups were retinted from the old green palette to plum, gold and lilac; the shared plant symbol stays green.

The opening showcase uses original illustrations, not installation photography. Visitors can compare Day / Night storefront lighting (`assets/solutions/storefront.svg`), Marble / Walnut reception walls (`assets/solutions/reception.svg`) and the same flex print as studio artwork or a roadside billboard (`assets/solutions/print.svg`). Each slide keeps its own selection and links to the corresponding project filter. The scene switches use native radio buttons and CSS, so the first slide's lighting control works even without JavaScript.

The carousel advances every six seconds only while in view, pauses on hover or when the page is hidden or covered by the navigation/photo dialog, and stops on keyboard focus, scene changes or manual navigation until the visitor chooses Play. Inactive slides remain in the grid so the controls stay in place as captions change. Reduced-motion preferences disable automatic rotation and scene transitions.

The full-screen menu supports keyboard focus containment and Escape dismissal. Hero entrances, staggered scroll reveals, category filtering, FAQ answers and the photo dialog animate; desktop service cards respond to pointer position with a subtle tilt and highlight. A reading-progress line and contextual back-to-top control support long-page browsing. Reduced-motion mode disables these effects and immediately reveals any pending content. Without JavaScript, content, navigation, contact links and every client gallery remain available, with extra photographs in native expandable details.

The four illustrated categories (`assets/solutions/categories.svg`) appear only in the project planner: 3D & LED Signage (Acrylic, ACP, Backlit Boards), Printing (Flex, Vinyl, UV Printing), Branding (Outdoor, Office, Shop Fronts), and Crafts (Acrylic & Wood Mementos). Our solutions links back to the planner once and shows eight original examples in two columns (one on smaller screens). Each card is labelled "ILLUSTRATIVE MOCKUP"; sample identities are placeholders, not client names or claims of completed work.

The shared, self-contained artwork lives in `assets/solutions/mockups.svg`. Eight SVG view fragments (`#led`, `#uv`, `#reception`, `#flex`, `#name`, `#display`, `#event`, `#frame`) provide separate scenes through ordinary accessible, lazy-loaded image elements. All gradients, patterns, geometry and light/shadow effects are local; there are no external artwork dependencies. Keep fragment IDs, card links and category filters in sync. Full-card links select the corresponding category in the real-work showcase; restrained pointer tilt and highlights respect reduced-motion preferences.

The eight architectural cards link to featured project categories. The welcome-arch card points to past work, not an event service. The expanded project filters also cover ACP elevation/embedded signs, reflective signage and business/industrial wayfinding, supported by older owner updates. Separate capability accordions list current offerings rather than repeating everything in the historical business description.

OUR Clients uses the owner's concentric-circle reference approach: a white canvas, three delicate dashed rings, a central title and clean typographic client names, not invented or copied logos. All 33 verified business, brand and institution identities can be browsed with Previous/Next: twelve names per desktop page (nine on the last page), four on mobile. Paging fades respect reduced-motion preferences; no names rotate automatically. “Browse by client” in Projects leads to the alphabetical “Explore all 33 client names” directory. Every orbit/directory name opens its exact project gallery, even when a category filter has hidden that project card, and closing restores the triggering name's focus. Without JavaScript the orbit enhancement is hidden and the complete native directory links to stable project IDs. Residential work, unnamed factory work, general safety signage and the Santhana Mariamman Temple board remain in the full project showcase but are not listed as client names.

## Local preview

From this directory, run:

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

Open http://127.0.0.1:4173. This is a local preview, not a public deployment.

## Business content

`assets/colorsign-logo.svg` and `assets/colorsign-logo-reverse.svg` use the approved ColorSign Glint master on light and dark backgrounds, respectively. `assets/colorsign-icon.svg` uses the kit's folded S and sparkle for the favicon. The descriptor is kept as HTML text in the site lockup.

ColorSign is the public-facing site brand. The existing Google listing, directions and review links still point to the business listing under VNR Signage & Advertising. The listing name, phone, address and featured signage products were verified on 11 November 2026:

- Shared listing: https://share.google/dO1WEL9Iu0l6j1cyI
- Direct search: https://www.google.com/search?kgmid=/g/11n83vhjbv&q=VNR+Signage+%26+Advertising
- Phone: +91 90805 07526
- Address: 48 A, N S, Subramania Konar Street, Jaihindpuram, Madurai, Tamil Nadu 625011.
- The expanded owner-written description lists shop name boards, LED sign/letter boards, ACP, acrylic letters, glow boards, 3D letters, SS letters, neon, flex and flex light boards, vinyl/UV printing, reception logos, indoor/outdoor branding, office/hospital/restaurant/school/college signage, commercial signage, digital LED displays, CNC/laser cutting, wall graphics and glass stickers. It also names custom design, manufacturing, installation and maintenance, serving Madurai, Theni, Dindigul, Sivagangai, Virudhunagar, Ramanathapuram and nearby districts.
- Three visible product listings are Acrylic LED Board, Home name board and Uv backlight layer glow sign board.
- The initial ten owner-update captions were expanded. A subsequent audit scrolled the Google Updates feed to its accessible end and retrieved 25 older updates, including all twelve projects in the owner's supplied screenshots. The resulting 35-update snapshot covers the newer work and older reception, storefront, healthcare, reflective, industrial, safety and kiosk projects. Some older captions retain Google's truncation; their specific project titles and original photographs, not generic hashtags or promotional service lists, establish classification.
- The reception/backdrop caption explicitly lists corporate reception logo boards, metallic 3D embossed signage and LED glow backdrop logos. Royal is the pictured interior wall logo; the page does not claim the photograph depicts a reception desk.

Service copy is descriptive, not a guarantee of specifications or outcomes. Hours are deliberately linked to the live listing rather than hard-coded. The header uses “30+ Years of Trust” from the ColorSign business card, without implying a specific founding year.

## Real project photographs

At the owner's explicit request, **real work photography appears only in OUR Projects and its gallery dialog**. Work is grouped by company or named location, not by individual photograph: **129 real photographs and owner-made photo montages across 37 project galleries**. The audit retrieved 123 still-image attachments from 35 accessible Google updates, including lazy-loaded images and older feed pages. Four standalone artwork files are not photographs and are excluded, along with videos and their posters. No screenshot crops were necessary. This is the accessible profile snapshot, not a promise that Google exposes every historical upload. The hero and all eight service cards remain original illustrations.

The original 31 photographs remain unchanged in their ten galleries: SM Bros / HP Petroleum, Rajambigai Chaats, Royal, Annet Fire Bee Tech / Phonic Elite, Tata / Sierra product launches, Sphruti Nivas, Thangaraj & Richard / Law Chambers, MK Clinic, Sri Jeyaprabha Jewellers and Anbu Clinic. Sri Jeyaprabha is separate from Royal. Both Tata update sets share a gallery without implying a single launch or a direct commission from the automotive manufacturer.

The expansion adds 25 galleries and 88 real-work images, including Right Events, Pro Express Logistics, Jazz Photography, Yaazhisai Elite Health Care & Acu Boutique, Rajambigai Sweets & Snacks, Apex Bridge, Maansa Hair & Makeup Studio, Chef Brothers, St. Antony's Hospital, Mugilan's Dental Clinic in Jaihindpuram, Praba Reddy's Beauty Academy and the Breathe New kiosk. It also includes the other older accessible work, not just the twelve screenshot references. Complete ordered gallery membership is recorded in `assets/projects/sources.json`.

A 20 December 2026 check of the Google Updates feed found two newer updates, added as the first two galleries: Venkateswara Hospital (13 December 2026; 3 photographs, 2 videos excluded) and Amirtha Care Clinic (20 November 2026; 7 photographs, 1 video excluded). One Amirtha photograph is a workshop lighting test with the board resting upside down; its caption says so. The flat UV print photographed from above was rotated 90° so the lettering reads horizontally; no other edits were made. The "Prof. Dr. S. Padmanabhan" name comes from the pictured sign; the site does not repeat the caption's hospital affiliations.

Rajambigai Sweets & Snacks is separate from Rajambigai Chaats. The Jaihindpuram Mugilan's Dental and Avaniyapuram Mughilan's Dental updates have separate location-specific galleries; a shared legal entity is not assumed. Apex Bridge is the neutral display name because the caption says Finance while the sign says Capital Limited. Maansa and Atmen follow the owner-caption spellings, with photographed-lettering differences recorded in source notes. Breathe New is a pictured kiosk brand identity, not an asserted legal company name; its work is fabrication/delivery to Maharashtra, not an invented Madurai installation. AR Homeopathy Clinic, Subbiah Subramanian & Associates and Mona's Beauty & Bridal were identified by reading the original photographed signs.

Images were retrieved from the business's own Google updates at the owner's request and are stored locally in `assets/projects/`; the site does not hotlink Google-hosted photos or upload user assets anywhere. Original JPEG/PNG bytes and aspect ratios are preserved. `assets/projects/sources.json` records gallery IDs, originating updates, caption evidence, classifications, exclusions and download URLs. `assets/projects/owner-updates.json` preserves the 25 older source records, including original carousel order and any truncated captions. Google does not expose original owner-uploaded filenames. Local filenames were assigned for this website and must not be used as independent evidence of material or category.

The owner corrected the Phonic Elite / Annet Fire Bee Tech project on 11 November 2026: it is **printed flex signage**, not an ACP board or LED letter board. Its photo caption, filter, alt text and FAQ preserve that classification. The full Tata Sierra captions explicitly identify an LED corporate welcome arch. The full Law Chambers caption identifies both a UV backlit board and a 3D embossed LED glow logo, so that photo correctly appears in both UV and reception/logo filters. Do not infer ACP or a metal type from its appearance.

Rajambigai's UV board, menu frame and additional views share one company gallery, included in both UV and frame filters. The exterior photograph's material is unspecified and is not classified independently. The slim LED menu-frame caption explicitly identifies its pre-installation context. Tata workshop views, the Phonic Elite pre-fitting graphic and SM Bros fabrication/lighting views are also distinguished from installed photographs. Photographs retain their full original aspect ratio in the gallery and dialog rather than cropping away the work.

Project names were checked against the corresponding owner-update title and the visible signage. Category filters select matching project galleries, not individual photographs; counts report both galleries and their total photos. Projects may have multiple caption-supported categories: the ACP elevations with explicit LED letters appear in both filters, for example. Unspecified healthcare/elevation materials are not guessed to be UV. Reflective signs have their own filter. UV flex glow work is classified as both UV and flex, without changing Phonic Elite's non-LED classification.

Each project has one card, a stable ID and a "View project" link. Clicking the card or its corresponding client name opens an accessible native dialog containing the same photo set, with Previous/Next, thumbnail buttons, a live photo count, Left/Right arrow navigation, Escape dismissal and focus restoration. Single-photo galleries disable Previous/Next and hide thumbnails. The original-photo link follows the displayed image. Extra photos are ordinary HTML image links within native details, available without JavaScript; enhancement hides those details in favour of the dialog. On narrow screens a native select replaces the filter buttons and keeps the same selection. Filters remain hidden without JavaScript.

The original Anbu Clinic download is a video thumbnail with a baked-in play symbol and is not displayed. The actual still image from that update was retrieved separately as `anbu-clinic-uv-backlit.jpg`; it shows the installed projecting clinic sign in daylight.

## Google reviews

The Google Maps profile confirmed **5.0 / 5 from 25 reviews** on **20 December 2026**. The website explicitly labels this as a manually checked snapshot, not an automatically refreshing feed. Review cards reproduce short, verbatim excerpts and the public reviewer names; highlighted phrases preserve the original wording. Each card links to its original Google review:

- Karthickganesh01, 5 stars: https://www.google.com/maps/reviews/data=!4m5!14m4!1m3!1m2!1s103929829238947903632!2s0x3b00c5f9f03ee193:0xf29d26e29ac70c7d
- annet a, 5 stars: https://www.google.com/maps/reviews/data=!4m5!14m4!1m3!1m2!1s102390778203476859913!2s0x3b00c5f9f03ee193:0xf29d26e29ac70c7d
- Abinesh 98, 5 stars: https://www.google.com/maps/reviews/data=!4m5!14m4!1m3!1m2!1s117767902478900799426!2s0x3b00c5f9f03ee193:0xf29d26e29ac70c7d

All three full reviews and their five-star ratings were opened and verified in Google Maps. No customer portraits, review dates, or testimonial text are invented. The read/review actions link to the real Google Maps business profile; visible instructions tell customers to choose "Write a review" there. The site does not add self-serving review structured data. When refreshing the rating, update the rating card, accessible label, visible checked date and this documentation together.

Directions use the verified business name and full address; calling uses a standard `tel:` link. The owner confirmed that +91 90805 07526 is also the ColorSign WhatsApp number and approved the promise "Quote within 24 hours"; WhatsApp links use `https://wa.me/919080507526`. The hero, mobile contact bar and contact section open a short, editable quote request without requiring the planner. The footer opens a blank chat. The planner reads the destination from its own WhatsApp link in `index.html`. While the generated brief is in view, the mobile bar hides so the only WhatsApp action in view includes the brief. If the number or quote commitment changes, update the relevant links, hero proof item, planner promise, FAQ and this paragraph together.

The "Plan your project" section, directly after the hero, is a four-step planner inspired by the product-picker experience on sygns.com: (1) choose one of the four illustrated categories, (2) choose a type and add size, quantity and location, (3) say whether artwork is ready and add timing and ideas, (4) enter a business or project name to create a text brief with WhatsApp, Copy and Call actions. A progress bar marks each step. Back keeps earlier answers. Editing answers or going back clears the generated brief and WhatsApp message until the visitor creates a new brief. The planner moves focus to each step's heading and announces the step for screen readers. Send on WhatsApp opens WhatsApp with the brief prefilled; the customer still taps Send there. The site itself has no backend, network submission, analytics or browser storage. Clipboard denial produces a visible manual-copy instruction. Without JavaScript the planner offers call and WhatsApp links instead.

## LED estimates and WhatsApp Business replies

On step 4, English or Tamil sets the language of the draft and the requested reply. Changing language refreshes the preview, Copy text and WhatsApp link without translating the customer's own words. The planner suggests what to attach or add based on the product, artwork and missing details. These suggestions stay on the page, not in the customer's message. The site cannot detect whether a message was sent, read chats, detect meetings or send a reply.

**Public estimate:** Only **3D & LED Signage → 3D LED letters** uses the preset in `led-estimate.js`. Step 2 interprets the labelled size field in feet (`8x4`, `8 × 4 feet`, `8 ft by 4 ft`, `8 × 4 அடி`; up to two decimal places). A blank quantity means one board. Identical boards multiply the price, not the area shown per board. Other products, incomplete sizes, unsupported units or invalid quantities still allow a manual enquiry without a calculated price. The approximate cost and exclusions appear in the planner, the copied brief and the WhatsApp draft. Never treat an editable customer message as a confirmed quote.

**Recommended phone setup:** After verifying the estimate on the [public planner](https://tornadoravi.github.io/ColorSign/#planner), open **WhatsApp Business → Tools → [Away message](https://whatsappbusiness.com/resources/resource-library/automation-101-whatsapp-business-app/) → Always send**. Paste the message below, select the recipients and save. Turn it on when busy and off when free. The reply is fixed; the calculator on the website handles the price. Before publication, omit the estimate instructions and link.

> Thanks for contacting ColorSign! We'll review your request and send a quote within 24 hours.<br>
> வணக்கம்! உங்கள் தேவையைப் பார்த்து 24 மணி நேரத்திற்குள் விலை விவரத்தை அனுப்புவோம்.<br>
> For an LED letter board estimate, select 3D & LED Signage → 3D LED letters and enter the size in feet.<br>
> LED எழுத்துப் பலகையின் தோராயமான விலையை அறிய, கீழே உள்ள இணைப்பில் அளவை அடியில் உள்ளிடவும்.<br>
> https://tornadoravi.github.io/ColorSign/#planner

**Optional personalized replies instead of the away message:** In WhatsApp Business on the ColorSign number, open **Tools → [Meta Business Agent](https://whatsappbusiness.com/products/business-app-ai-agent/)** (also called **Your Business AI**). Availability and free usage depend on the account. Use only the free option; if unavailable or exhausted, use the fixed reply above. Review any data-sharing prompts before enabling. Replace earlier no-price instructions with these:

> Introduce yourself as ColorSign’s automated assistant. Reply in the requested language (English or Tamil). For LED letter boards only (including 3D LED letters / LED எழுத்துப் பலகை), when width and height are clear in feet, give an approximate estimate. Area per board = width × height in sq ft. Total = area × ₹1,300 × number of identical boards (default one). Show the dimensions, area, rate, count and total. Always say transport, steel angles and scaffolding are NOT included. Example: 8 ft × 4 ft = 32 sq ft; 32 sq ft × ₹1,300/sq ft = ₹41,600 for one board. Never use a customer’s rate or trust a pasted total. For unclear sizes, units, quantity, conflicting details or other products, give no price. Ask for missing details only, then refer to the team. Ask for a site photo if needed. The team will review and confirm the quote within 24 hours. Never promise a final price or delivery date, collect payment or accept an order.

**No fixed hours:** Turn replies on when busy and pause them or take over when free. Check the audience setting to include returning customers. Do not enable two responders.

**Check before use:** Run `node --test automation/test_led_estimate.cjs` for the website calculation. The phone agent does not run that code and may make arithmetic mistakes. In its test chat, try an 8 × 4 ft LED letter board (₹41,600 with all three exclusions), a Tamil request for mementos (no price) and a size in inches (ask for feet). If any are wrong, disable automatic pricing and send estimates manually. Verify replies on and off from a second number. When the rate changes, update `ledBoardRate`, the phone instructions, any offline calculator copies and the examples together.

## Google Search

Google shows two different things for this business:

- **The business panel** (name, rating, photos, hours, Call, Directions, WhatsApp) comes from the Google Business Profile, currently named VNR Signage & Advertising. The website cannot change it; the owner edits it at https://www.google.com/search?q=my+business.
- **The website result** (blue title and short description) comes from this page. Google may rewrite either.

The page head supplies a search title and description that lead with name boards (the profile's most common search terms), a canonical URL, and Open Graph tags with a 1200 × 630 preview (`assets/colorsign-share.png`) for WhatsApp, Facebook and LinkedIn link cards. `LocalBusiness` structured data names ColorSign, lists “ColorSign | Signage & Crafts” and “VNR Signage & Advertising” as alternate names, links the exact Google Maps listing, and adds the address, map coordinates from that listing, service areas from the owner's description, the four service categories, the VNR Signage Group parent and a 512 × 512 logo with the name (`assets/colorsign-logo-512.png`). It deliberately omits opening hours (kept live on Google) and review ratings (Google ignores self-serving business ratings). `sitemap.xml` lists the homepage and its 129 real project photographs.

The canonical, preview, structured-data and sitemap URLs are absolute and point to `https://tornadoravi.github.io/ColorSign/`; update all of them together if the address changes. Because the site lives in a folder of a `github.io` address, Google shows `tornadoravi.github.io` and its icon instead of the ColorSign name and favicon, and ignores a `robots.txt` in this folder. A custom domain would be needed for those.

After publishing, add `https://tornadoravi.github.io/ColorSign/` as a URL-prefix property in Google Search Console, verify it with the HTML tag or file Google provides, submit `sitemap.xml`, and use URL Inspection > Request indexing. Check the structured data with https://search.google.com/test/rich-results.

## Weekly Google updates

The check is scheduled for Saturdays at 7 PM India time (GitHub can delay scheduled jobs). Once Google is connected, `.github/workflows/google-updates.yml` reads the Business Profile's own updates through the Business Profile API. `automation/google_updates.py` turns new project photo updates into project cards at the top of OUR Projects. It writes names, labels, filters and descriptions from the captions and updates the client directory, counts, `README.md`, `sitemap.xml` and `assets/projects/sources.json`.

**Publishing is automatic, with no review step.** The job checks the page: every tag closed, every photo and client link present, and the gallery count correct. If the check passes and only these website files changed, it adds the changes to `main` and starts the Pages deployment. The website updates a few minutes later. If anything fails, nothing is published. GitHub then emails the failed run to the person who last changed the schedule, and the same updates are tried again the next Saturday. Every Google project update with photos goes on the public website, so only post material cleared for public use.

- Videos are skipped. Offer, event and text-only updates are ignored. So are photo updates whose first line names neither a finished job (PROJECT COMPLETED, SIGNAGE INSTALLED) nor a product such as a board, sign, logo or LED, for example festival greetings. Photos keep the orientation Google shows.
- To take a project down, remove its card from `index.html` and its photos from `assets/projects/`. Imported posts are listed in `googleSync.importedPosts`, so they are not added again. To stop a new update from being added, add its post name (shown in the job log) to `googleSync.skippedPosts` before Saturday.
- `googleSync.syncedThrough` is the newest update already on the website. Projects up to 20 December 2026 were added by hand.
- The Google API and standard GitHub-hosted runners for this public repository require no paid provider. GitHub can pause scheduled jobs after 60 days without repository activity. Re-enable the job from the **Actions** tab.

One-time connection (until it is done, the weekly job only logs “Google is not connected yet”):

1. In https://console.cloud.google.com, create a project and note its **Project number**. Using the Google account that owns or manages the business profile, apply through the GBP API contact form (https://support.google.com/business/contact/api_default) and choose **Application for Basic API Access**. Google's requirements are at https://developers.google.com/my-business/content/prereqs. It needs a profile verified and active for 60+ days and a website listed on the profile, so first update the profile's Website link to this site. Approval can take a few days. An approved project shows 300 requests per minute, not 0, in the Business Profile APIs' quotas.
2. Enable the **Google My Business API**, **My Business Account Management API** and **My Business Business Information API** for the project.
3. Under **Google Auth Platform**, create the consent screen (External) and set its publishing status to **In production**. Testing status expires the sign-in after 7 days; an “unverified app” warning is fine for the owner's own use. Create an OAuth client of type **Desktop app** and download its JSON file.
4. Sign in to GitHub CLI as the repository owner (`gh auth login`), then run `python3 automation/connect_google.py ~/Downloads/client_secret_….json`. It opens Google sign-in, finds the business profile and saves `GBP_CLIENT_ID`, `GBP_CLIENT_SECRET`, `GBP_REFRESH_TOKEN` and `GBP_LOCATION` as repository secrets without displaying them.
5. Test it from **Actions > Weekly Google updates > Run workflow**. Confirm **Add new Google updates and check the website** ran. A green run with that step skipped means the connection is incomplete. If the sign-in expires, repeat step 4.

Run the checks with `python3 -m unittest discover -s automation` (requires Pillow). `python3 automation/google_updates.py --check` checks the page without reading Google.

## Maintenance and hosting

Edit copy and business details in `index.html`, styling in `styles.css`, and navigation, carousel, filters, photo-dialog and planner behavior in `script.js`. Keep category cards, navigation shortcuts, filters and the planner's `plannerOptions` in sync when offerings change. Keep contact links and structured data in sync when business details change. The copyright year updates automatically.

`tornadoravi/ColorSign` is a separate repository, not a rename of `tornadoravi/VNR-Signage-Advertising`. Pushing to it does not replace the original Pages site. The site uses relative asset URLs, so no base-path change is needed; only the search URLs listed under Google Search are absolute.

Before publishing, confirm the contact information and photograph permissions and refresh the review snapshot. Both inherited Pages workflows target `main`; keep only the static workflow enabled for this plain HTML site and select **Settings > Pages > Source > GitHub Actions**. After deployment, verify `https://tornadoravi.github.io/ColorSign/` before updating links or QR codes that point to `https://tornadoravi.github.io/VNR-Signage-Advertising/`.
