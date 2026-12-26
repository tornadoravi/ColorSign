document.documentElement.classList.add("js");

const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
const activeAnimations = new Set();
function animateElement(element, keyframes, options) {
  if (motionPreference.matches || !element.animate) return;
  const animation = element.animate(keyframes, options);
  activeAnimations.add(animation);
  animation.onfinish = animation.oncancel = () => activeAnimations.delete(animation);
}

const menuToggle = document.querySelector(".menu-toggle");
const navigation = document.querySelector("#primary-nav");
const mobileContactBar = document.querySelector(".mobile-contact-bar");
const backgroundRegions = [
  document.querySelector("main"),
  document.querySelector(".site-footer"),
  mobileContactBar,
  document.querySelector(".header-shortcuts"),
  document.querySelector(".header-contact"),
  document.querySelector(".site-header .brand"),
  document.querySelector(".back-to-top"),
];

function setMenu(open) {
  menuToggle.setAttribute("aria-expanded", String(open));
  menuToggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
  navigation.classList.toggle("is-open", open);
  document.body.classList.toggle("menu-open", open);
  for (const region of backgroundRegions) region.inert = open;
  scheduleSlide();
}

menuToggle.addEventListener("click", () => {
  const open = menuToggle.getAttribute("aria-expanded") !== "true";
  setMenu(open);
  if (open) navigation.querySelector("a").focus();
});

navigation.addEventListener("click", (event) => {
  if (event.target.closest("a")) setMenu(false);
  if (event.target === navigation) {
    setMenu(false);
    menuToggle.focus();
  }
});

document.addEventListener("keydown", (event) => {
  if (menuToggle.getAttribute("aria-expanded") !== "true") return;
  if (event.key === "Escape") {
    setMenu(false);
    menuToggle.focus();
  }
  if (event.key === "Tab") {
    const focusable = [menuToggle, ...navigation.querySelectorAll("a[href]")];
    const index = focusable.indexOf(document.activeElement);
    if (event.shiftKey && index <= 0) {
      event.preventDefault();
      focusable.at(-1).focus();
    } else if (!event.shiftKey && (index === focusable.length - 1 || index === -1)) {
      event.preventDefault();
      menuToggle.focus();
    }
  }
});

document.querySelector("#year").textContent = String(new Date().getFullYear());

const slides = [...document.querySelectorAll(".hero-slide")];
const slideCount = document.querySelector(".slide-count");
const autoplayButton = document.querySelector(".slide-autoplay");
const showcase = document.querySelector(".hero-showcase");
let currentSlide = 0;
let autoplayRequested = !motionPreference.matches;
let showcaseVisible = false;
let pointerOverShowcase = false;
let slideTimer;
function showSlide(index) {
  currentSlide = (index + slides.length) % slides.length;
  for (const [slideIndex, slide] of slides.entries()) slide.inert = slideIndex !== currentSlide;
  slideCount.textContent = `${String(currentSlide + 1).padStart(2, "0")} / ${String(slides.length).padStart(2, "0")}`;
}
function scheduleSlide() {
  window.clearTimeout(slideTimer);
  if (!autoplayRequested || motionPreference.matches || document.hidden || !showcaseVisible || pointerOverShowcase || document.body.classList.contains("menu-open") || document.body.classList.contains("dialog-open")) return;
  slideTimer = window.setTimeout(() => {
    showSlide(currentSlide + 1);
    scheduleSlide();
  }, 6000);
}
function setAutoplay(playing) {
  autoplayRequested = playing;
  autoplayButton.textContent = playing ? "Pause slideshow" : "Play slideshow";
  slideCount.setAttribute("aria-live", playing ? "off" : "polite");
  scheduleSlide();
}
document.querySelector(".showcase-controls").hidden = false;
autoplayButton.hidden = motionPreference.matches;
setAutoplay(autoplayRequested);
document.querySelector(".slide-previous").addEventListener("click", () => {
  setAutoplay(false);
  showSlide(currentSlide - 1);
});
document.querySelector(".slide-next").addEventListener("click", () => {
  setAutoplay(false);
  showSlide(currentSlide + 1);
});
autoplayButton.addEventListener("click", () => setAutoplay(!autoplayRequested));
showcase.addEventListener("change", () => setAutoplay(false));
showcase.addEventListener("mouseenter", () => {
  pointerOverShowcase = true;
  scheduleSlide();
});
showcase.addEventListener("mouseleave", () => {
  pointerOverShowcase = false;
  scheduleSlide();
});
showcase.addEventListener("focusin", (event) => {
  if (event.target !== autoplayButton) setAutoplay(false);
});
document.addEventListener("visibilitychange", scheduleSlide);
const showcaseObserver = new IntersectionObserver(([entry]) => {
  showcaseVisible = entry.isIntersecting;
  scheduleSlide();
}, { threshold: .2 });
showcaseObserver.observe(showcase);

const galleryFilters = document.querySelector(".gallery-filters");
const filterButtons = [...document.querySelectorAll(".gallery-filter")];
const galleryPicker = document.querySelector(".gallery-picker");
const gallerySelect = galleryPicker.querySelector("select");
const projectCards = [...document.querySelectorAll(".project-card")];
const galleryStatus = document.querySelector(".gallery-status");

function filterProjects(category) {
  const selectedButton = filterButtons.find((button) => button.dataset.filter === category);
  if (!selectedButton) throw new Error(`Unknown signage category: ${category}`);
  for (const card of projectCards) {
    for (const animation of card.getAnimations()) animation.cancel();
    card.hidden = category !== "all" && !card.dataset.category.split(" ").includes(category);
  }
  for (const button of filterButtons) button.setAttribute("aria-pressed", String(button === selectedButton));
  gallerySelect.value = category;
  const visibleCards = projectCards.filter((card) => !card.hidden);
  const count = visibleCards.length;
  const photos = visibleCards.reduce((total, card) => total + card.querySelectorAll(".project-photo").length, 0);
  galleryStatus.textContent = category === "all"
    ? `Showing all ${count} project galleries · ${photos} photos`
    : `Showing ${count} ${count === 1 ? "project gallery" : "project galleries"} · ${photos} ${photos === 1 ? "photo" : "photos"} · ${selectedButton.textContent.trim()}`;
  visibleCards.forEach((card, index) => {
    card.classList.remove("reveal-pending");
    animateElement(card, [{ opacity: 0, transform: "translateY(20px)" }, { opacity: 1, transform: "translateY(0)" }], {
      duration: 450, delay: Math.min(index, 3) * 55, easing: "cubic-bezier(.2,.7,.2,1)", fill: "backwards",
    });
  });
}

galleryFilters.hidden = false;
for (const button of filterButtons) gallerySelect.add(new Option(button.textContent, button.dataset.filter));
galleryPicker.hidden = false;
gallerySelect.addEventListener("change", () => filterProjects(gallerySelect.value));
galleryFilters.addEventListener("click", (event) => {
  const button = event.target.closest(".gallery-filter");
  if (button) filterProjects(button.dataset.filter);
});
for (const link of document.querySelectorAll("[data-gallery-filter]")) {
  link.addEventListener("click", () => filterProjects(link.dataset.galleryFilter));
}
for (const link of document.querySelectorAll('a[href="#work"]:not([data-gallery-filter])')) {
  link.addEventListener("click", () => filterProjects("all"));
}

const photoDialog = document.querySelector("#project-dialog");
const dialogImage = document.querySelector("#dialog-image");
const dialogTitle = document.querySelector("#dialog-title");
const dialogDescription = document.querySelector("#dialog-description");
const dialogCount = document.querySelector("#dialog-count");
const dialogThumbnails = document.querySelector(".dialog-thumbnails");
const dialogPrevious = document.querySelector(".dialog-previous");
const dialogNext = document.querySelector(".dialog-next");
const dialogOriginal = document.querySelector("#dialog-original");
const dialogPhotoError = document.querySelector("#dialog-photo-error");
let projectPhotos = [];
let projectPhotoIndex = 0;
let photoTrigger;

function showProjectPhoto(index) {
  projectPhotoIndex = (index + projectPhotos.length) % projectPhotos.length;
  const link = projectPhotos[projectPhotoIndex];
  const image = link.querySelector("img");
  dialogPhotoError.hidden = true;
  dialogImage.src = link.href;
  dialogImage.alt = image.alt;
  dialogDescription.textContent = `${image.alt}. Photo from our Google business updates.`;
  dialogOriginal.href = link.href;
  dialogCount.textContent = `Photo ${projectPhotoIndex + 1} of ${projectPhotos.length}`;
  for (const [position, button] of [...dialogThumbnails.children].entries()) {
    button.setAttribute("aria-pressed", String(position === projectPhotoIndex));
  }
  const activeThumbnail = dialogThumbnails.children[projectPhotoIndex];
  dialogThumbnails.scrollTo({ left: activeThumbnail.offsetLeft - (dialogThumbnails.clientWidth - activeThumbnail.clientWidth) / 2, behavior: "instant" });
}

function openProjectGallery(card, trigger) {
  photoTrigger = trigger;
  projectPhotos = [...card.querySelectorAll(".project-photo")];
  dialogTitle.textContent = card.querySelector("h3").textContent;
  dialogThumbnails.replaceChildren(...projectPhotos.map((photo, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute("aria-label", `View photo ${index + 1} of ${projectPhotos.length}: ${photo.querySelector("img").alt}`);
    button.setAttribute("aria-controls", "dialog-image");
    const thumbnail = document.createElement("img");
    thumbnail.src = photo.href;
    thumbnail.alt = "";
    thumbnail.loading = "lazy";
    button.append(thumbnail);
    button.addEventListener("click", () => showProjectPhoto(index));
    return button;
  }));
  dialogPrevious.disabled = dialogNext.disabled = projectPhotos.length === 1;
  dialogThumbnails.hidden = projectPhotos.length === 1;
  photoDialog.showModal();
  showProjectPhoto(Math.max(0, projectPhotos.indexOf(trigger)));
  photoDialog.scrollTop = 0;
  document.body.classList.add("dialog-open");
  scheduleSlide();
}

for (const details of document.querySelectorAll(".project-extra-photos")) details.hidden = true;
for (const link of document.querySelectorAll(".project-photo, .project-open, .client-link")) {
  const card = link.classList.contains("client-link")
    ? document.getElementById(link.dataset.clientGallery)
    : link.closest(".project-card");
  if (!card) throw new Error(`Missing project gallery for ${link.getAttribute("href")}`);
  const count = card.querySelectorAll(".project-photo").length;
  link.setAttribute("aria-haspopup", "dialog");
  link.setAttribute("aria-label", `View ${card.querySelector("h3").textContent} gallery: ${count} ${count === 1 ? "photo" : "photos"}`);
  link.addEventListener("click", (event) => {
    event.preventDefault();
    openProjectGallery(card, link);
  });
}

const clientOrbit = document.querySelector(".client-orbit");
const clientDirectory = document.querySelector("#client-directory");
document.querySelector('a[href="#client-directory"]').addEventListener("click", () => {
  clientDirectory.open = true;
});
if (location.hash === "#client-directory") clientDirectory.open = true;
const clientOrbitList = document.querySelector(".client-orbit-list");
const clientPageStatus = document.querySelector(".client-page-status");
const compactClientOrbit = window.matchMedia("(max-width: 760px)");
const featuredClientIds = [
  "project-right-events", "project-tata-sierra", "project-jazz-photography",
  "project-pro-express-logistics", "project-praba-reddys", "project-apex-bridge",
  "project-rajambigai-sweets", "project-chef-brothers", "project-hp-petroleum",
  "project-atmen-attire", "project-sri-jeyaprabha", "project-st-antonys-hospital",
];
const clientRanks = new Map(featuredClientIds.map((id, index) => [id, index]));
const clientDirectoryLinks = [...document.querySelectorAll(".client-grid .client-link")].sort((a, b) =>
  (clientRanks.get(a.dataset.clientGallery) ?? clientRanks.size) - (clientRanks.get(b.dataset.clientGallery) ?? clientRanks.size));
let clientPage = 0;
let clientPageSize = compactClientOrbit.matches ? 4 : 12;

function renderClientOrbit() {
  const pageCount = Math.ceil(clientDirectoryLinks.length / clientPageSize);
  clientPage = (clientPage + pageCount) % pageCount;
  const links = clientDirectoryLinks.slice(clientPage * clientPageSize, (clientPage + 1) * clientPageSize);
  const positions = clientPageSize === 4
    ? [[0, -.38], [.38, 0], [0, .38], [-.38, 0]]
    : links.length === 7
      ? [[0, -.38], [.205, -.205], [.38, 0], [.205, .205], [-.205, .205], [-.38, 0], [-.205, -.205]]
      : [[0, -.38], [.205, -.205], [.2, 0], [.38, 0], [.205, .205], [0, .2], [0, .38], [-.205, .205], [-.2, 0], [-.38, 0], [-.205, -.205], [0, -.2]];
  const ratio = clientOrbit.clientWidth / clientOrbit.clientHeight;
  clientOrbitList.replaceChildren(...links.map((source, index) => {
    const item = document.createElement("li");
    item.style.setProperty("--orbit-x", `${50 + positions[index][0] * 100}%`);
    item.style.setProperty("--orbit-y", `${50 + positions[index][1] * 100 * ratio}%`);
    const link = source.cloneNode(true);
    link.className = "client-orbit-link";
    link.querySelector(".client-arrow").remove();
    item.append(link);
    return item;
  }));
  clientPageStatus.textContent = `${String(clientPage + 1).padStart(2, "0")} / ${String(pageCount).padStart(2, "0")}`;
  clientOrbitList.setAttribute("aria-label", `Client project galleries, page ${clientPage + 1} of ${pageCount}`);
  animateElement(clientOrbitList, [{ opacity: .2 }, { opacity: 1 }], { duration: 420, easing: "ease-out" });
}

clientOrbitList.addEventListener("click", (event) => {
  const link = event.target.closest(".client-orbit-link");
  if (!link) return;
  event.preventDefault();
  const card = document.getElementById(link.dataset.clientGallery);
  if (!card) throw new Error(`Missing client project gallery: ${link.dataset.clientGallery}`);
  openProjectGallery(card, link);
});
document.querySelector(".client-previous").addEventListener("click", () => {
  clientPage--;
  renderClientOrbit();
});
document.querySelector(".client-next").addEventListener("click", () => {
  clientPage++;
  renderClientOrbit();
});
compactClientOrbit.addEventListener("change", () => {
  const firstClient = clientPage * clientPageSize;
  clientPageSize = compactClientOrbit.matches ? 4 : 12;
  clientPage = Math.floor(firstClient / clientPageSize);
  renderClientOrbit();
});
document.querySelector(".client-orbit-controls").hidden = false;
renderClientOrbit();

dialogPrevious.addEventListener("click", () => showProjectPhoto(projectPhotoIndex - 1));
dialogNext.addEventListener("click", () => showProjectPhoto(projectPhotoIndex + 1));
photoDialog.addEventListener("keydown", (event) => {
  if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
    event.preventDefault();
    showProjectPhoto(projectPhotoIndex + (event.key === "ArrowLeft" ? -1 : 1));
  }
});
dialogImage.addEventListener("error", () => {
  dialogPhotoError.hidden = false;
  console.error("Project photo failed to load:", dialogImage.src);
});
document.querySelector(".dialog-close").addEventListener("click", () => photoDialog.close());
photoDialog.addEventListener("click", (event) => {
  if (event.target === photoDialog) photoDialog.close();
});
photoDialog.addEventListener("close", () => {
  document.body.classList.remove("dialog-open");
  photoTrigger?.focus({ preventScroll: true });
  scheduleSlide();
});

const sectionLinks = [...navigation.querySelectorAll(".nav-main a")];
const sectionObserver = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (!entry.isIntersecting) continue;
    for (const link of sectionLinks) {
      if (link.hash === `#${entry.target.id}`) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  }
}, { rootMargin: "-10% 0px -65% 0px" });
for (const link of sectionLinks) sectionObserver.observe(document.querySelector(link.hash));

const planner = document.querySelector(".planner-form");
const plannerSteps = [...planner.querySelectorAll(".planner-step")];
const plannerProgress = [...planner.querySelectorAll(".planner-progress li")];
const plannerBack = planner.querySelector(".planner-back");
const plannerNext = planner.querySelector(".planner-next");
const plannerLive = planner.querySelector(".planner-live");
const plannerTypes = planner.querySelector('[data-step="2"] .planner-chips');
const plannerEstimate = planner.querySelector(".planner-estimate");
const plannerSizeLabel = planner.querySelector(".planner-size-label");
const briefResult = planner.querySelector(".brief-result");
const briefText = planner.elements.namedItem("result");
const briefStatus = planner.querySelector(".brief-status");
const briefWhatsApp = planner.querySelector(".send-whatsapp");
const briefGuide = briefResult.querySelector(".brief-guide p");
const briefLabels = [...briefResult.querySelectorAll("[data-ta]")].map(element => ({
  element, en: element.textContent, ta: element.dataset.ta,
}));
const colorSignWhatsApp = briefWhatsApp.href;
const plannerOptions = {
  signage: {
    label: "3D & LED Signage", ta: "3D மற்றும் LED பெயர்ப் பலகைகள்",
    types: {
      "3D LED letters": "3D LED எழுத்துகள்", "Acrylic letter board": "அக்ரிலிக் எழுத்துப் பலகை",
      "ACP board": "ACP பலகை", "UV backlit / glow board": "UV ஒளிரும் பலகை",
      "Reception logo": "வரவேற்பறை லோகோ", "Name board": "பெயர்ப் பலகை",
    },
    tip: { en: "Share a photo of the spot where the sign will go.", ta: "பலகை பொருத்தும் இடத்தின் புகைப்படத்தைப் பகிரவும்." },
  },
  printing: {
    label: "Printing", ta: "அச்சிடுதல்",
    types: { "Flex board": "ஃப்ளெக்ஸ் பலகை", "Vinyl graphics / stickers": "வினைல் படங்கள் / ஸ்டிக்கர்கள்", "UV printing": "UV அச்சிடுதல்" },
    tip: { en: "Tell us what material you want to print on, if known.", ta: "எந்தப் பொருளில் அச்சிட வேண்டும் என்று தெரிந்தால் தெரிவிக்கவும்." },
  },
  branding: {
    label: "Branding", ta: "பிராண்டிங்",
    types: { "Shop front": "கடை முகப்பு", "Office interior": "அலுவலக உட்புறம்", "Outdoor branding": "வெளிப்புற பிராண்டிங்" },
    tip: { en: "Share a photo of the wall, glass or shop front you want to brand.", ta: "பிராண்டிங் செய்ய வேண்டிய சுவர், கண்ணாடி அல்லது கடை முகப்பின் புகைப்படத்தைப் பகிரவும்." },
  },
  crafts: {
    label: "Crafts", ta: "கைவினைப் பொருட்கள்",
    types: { "Acrylic memento": "அக்ரிலிக் நினைவுப் பரிசு", "Wooden memento": "மர நினைவுப் பரிசு", "Award / trophy": "விருது / கோப்பை", "Gift / keepsake": "பரிசுப் பொருள்" },
    tip: { en: "Share the exact wording you want on the gift or award.", ta: "பரிசு அல்லது விருதில் இடம்பெற வேண்டிய வாசகத்தைப் பகிரவும்." },
  },
};
let plannerStep = 0;
document.querySelector(".planner-fallback").hidden = true;
planner.hidden = false;

// Only the brief's WhatsApp button includes the customer's project details.
const briefObserver = new IntersectionObserver(([entry]) => {
  mobileContactBar.hidden = entry.isIntersecting;
});
briefObserver.observe(briefResult);

function renderPlannerTypes(category) {
  const current = planner.elements.namedItem("type")?.value;
  plannerSteps[1].querySelector("legend").textContent = `${plannerOptions[category].label} details`;
  plannerTypes.replaceChildren(...[...Object.keys(plannerOptions[category].types), "Need advice"].map((type, index) => {
    const chip = document.createElement("label");
    chip.className = "planner-chip";
    const input = Object.assign(document.createElement("input"), { type: "radio", name: "type", value: type });
    input.checked = current ? type === current : index === 0;
    const text = document.createElement("span");
    text.textContent = type;
    chip.append(input, text);
    return chip;
  }));
  if (!planner.elements.namedItem("type").value) plannerTypes.querySelector("input").checked = true;
  updateEstimate();
}

function estimateForBrief(data) {
  if (data.get("category") !== "signage" || data.get("type") !== "3D LED letters") return null;
  return ledBoardEstimate(data.get("size"), data.get("quantity"), data.get("language"));
}

function updateEstimate() {
  const data = new FormData(planner);
  const estimate = estimateForBrief(data);
  plannerSizeLabel.textContent = estimate ? "Board size · width × height in feet" : "Approximate size";
  plannerEstimate.hidden = !estimate;
  plannerEstimate.lang = data.get("language");
  if (!estimate?.message) {
    plannerEstimate.textContent = estimate ? estimate.error : "";
    return;
  }
  const [title, ...details] = estimate.message.split("\n");
  const heading = document.createElement("strong");
  heading.textContent = title;
  plannerEstimate.replaceChildren(heading, `\n${details.join("\n")}`);
}

function clearBrief() {
  if (briefResult.hidden) return;
  briefResult.hidden = true;
  briefText.value = "";
  briefWhatsApp.href = colorSignWhatsApp;
  briefGuide.textContent = "";
  briefStatus.textContent = "";
  plannerNext.hidden = false;
  plannerProgress.at(-1).classList.remove("is-done");
}

function showPlannerStep(index, moveFocus = true) {
  clearBrief();
  plannerStep = index;
  if (index === 1) renderPlannerTypes(planner.elements.namedItem("category").value);
  for (const [stepIndex, step] of plannerSteps.entries()) step.hidden = stepIndex !== index;
  for (const [stepIndex, item] of plannerProgress.entries()) {
    item.classList.toggle("is-done", stepIndex < index);
    item.classList.toggle("is-current", stepIndex === index);
    if (stepIndex === index) item.setAttribute("aria-current", "step"); else item.removeAttribute("aria-current");
  }
  plannerBack.hidden = index === 0;
  plannerNext.firstChild.textContent = index === plannerSteps.length - 1 ? "Create my brief " : "Next ";
  const legend = plannerSteps[index].querySelector("legend");
  plannerLive.textContent = `Step ${index + 1} of ${plannerSteps.length}: ${legend.textContent}`;
  animateElement(plannerSteps[index], [{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "translateY(0)" }], { duration: 300, easing: "ease-out" });
  if (moveFocus) {
    legend.focus({ preventScroll: true });
    if (planner.getBoundingClientRect().top < 0) planner.scrollIntoView({ block: "start", behavior: "instant" });
  }
}

function plannerError(step, visible) {
  plannerSteps[step].querySelector(".planner-error").hidden = !visible;
  const field = plannerSteps[step].querySelector("input[required]");
  if (visible) {
    field.setAttribute("aria-invalid", "true");
    field.focus({ preventScroll: true });
    plannerSteps[step].querySelector("legend").scrollIntoView({ block: "nearest", behavior: "instant" });
  } else {
    field.removeAttribute("aria-invalid");
  }
  return !visible;
}

function briefCopy(english, tamil) {
  return briefResult.lang === "ta" ? tamil : english;
}

function renderBrief(data) {
  const language = data.get("language");
  const category = data.get("category");
  const product = plannerOptions[category];
  const type = data.get("type");
  const artwork = planner.querySelector("[name=artwork]:checked");
  const estimate = estimateForBrief(data);
  briefResult.lang = language;
  for (const label of briefLabels) label.element.textContent = label[language];

  const fields = [
    [briefCopy("Business / project", "நிறுவனம் / திட்டம்"), data.get("business")],
    [briefCopy("Category", "பிரிவு"), briefCopy(product.label, product.ta)],
    [briefCopy("Type", "வகை"), briefCopy(type, type === "Need advice" ? "ஆலோசனை தேவை" : product.types[type])],
    [briefCopy("Approximate size", "தோராயமான அளவு"), data.get("size")],
    [briefCopy("Quantity", "எண்ணிக்கை"), data.get("quantity")],
    [briefCopy("Location", "இடம்"), data.get("location")],
    [briefCopy("Artwork", "வடிவமைப்பு"), briefCopy(artwork.value, artwork.dataset.ta)],
    [briefCopy("Needed by", "தேவைப்படும் தேதி"), data.get("timeline")],
    [briefCopy("Notes", "குறிப்புகள்"), data.get("notes")],
  ];
  briefText.value = [
    briefCopy("ColorSign — PROJECT BRIEF", "ColorSign — திட்ட விவரங்கள்"),
    briefCopy("Reply language: English", "பதில் மொழி: தமிழ்"),
    ...fields.filter(([, value]) => value.trim()).map(([label, value]) => `${label}: ${value.trim()}`),
    ...(estimate?.message ? ["", estimate.message] : []),
  ].join("\n");
  const greeting = briefCopy("Hi ColorSign, please send me a quote.", "வணக்கம் ColorSign, விலை விவரத்தைத் தெரிவிக்கவும்.");
  briefWhatsApp.href = `${colorSignWhatsApp}?text=${encodeURIComponent(`${greeting}\n\n${briefText.value}`)}`;

  const tips = [product.tip[language]];
  if (artwork.value === "Logo / artwork ready") tips.push(briefCopy("Attach your artwork in WhatsApp.", "WhatsApp-ல் உங்கள் வடிவமைப்பை இணைக்கவும்."));
  const missing = [];
  if (!data.get("size").trim()) missing.push(briefCopy("size", "அளவு"));
  if (category === "signage" || category === "branding") {
    if (!data.get("location").trim()) missing.push(briefCopy("installation area", "பொருத்தும் இடம்"));
  } else if (!data.get("quantity").trim()) {
    missing.push(briefCopy("quantity", "எண்ணிக்கை"));
  }
  if (missing.length) tips.push(briefCopy("If known, also include:", "தெரிந்தால் இவற்றையும் சேர்க்கவும்:") + ` ${missing.join(", ")}.`);
  briefGuide.textContent = tips.join(" ");
  briefStatus.textContent = briefCopy("WhatsApp will open with your brief. Tap Send there to request your quote.", "விவரங்களுடன் WhatsApp திறக்கும். விலை விவரம் பெற அங்கே அனுப்பு என்பதைத் தட்டவும்.");
  briefText.setSelectionRange(0, 0);
  briefText.scrollTop = 0;
}

planner.addEventListener("input", (event) => {
  if (event.target.name === "language" && !briefResult.hidden) {
    renderBrief(new FormData(planner));
    return;
  }
  clearBrief();
  if (["type", "size", "quantity"].includes(event.target.name)) updateEstimate();
  if (event.target.name === "category") plannerError(0, false);
  if (event.target.name === "business" && event.target.value.trim()) plannerError(3, false);
});

planner.addEventListener("submit", (event) => {
  event.preventDefault();
  const data = new FormData(planner);
  if (plannerStep === 0 && !plannerError(0, !data.get("category"))) return;
  if (plannerStep < plannerSteps.length - 1) {
    showPlannerStep(plannerStep + 1);
    return;
  }
  if (!plannerError(3, !data.get("business").trim())) return;
  renderBrief(data);
  briefResult.hidden = false;
  plannerNext.hidden = true;
  plannerProgress.at(-1).classList.add("is-done");
  animateElement(briefResult, [{ opacity: 0, transform: "translateY(12px)" }, { opacity: 1, transform: "translateY(0)" }], { duration: 350 });
  briefText.focus({ preventScroll: true });
  briefResult.scrollIntoView({ block: "nearest", behavior: "instant" });
});

plannerBack.addEventListener("click", () => showPlannerStep(plannerStep - 1));

showPlannerStep(0, false);
document.querySelector(".copy-brief").addEventListener("click", async () => {
  briefText.focus();
  briefText.select();
  if (!navigator.clipboard?.writeText) {
    briefStatus.textContent = briefCopy("Automatic copying is unavailable in this browser. Your brief is selected; use your device’s Copy command.", "தானாக நகலெடுக்க முடியவில்லை. தேர்ந்தெடுத்த விவரங்களை உங்கள் சாதனத்தில் நகலெடுக்கவும்.");
    return;
  }
  try {
    await navigator.clipboard.writeText(briefText.value);
    briefStatus.textContent = briefCopy("Brief copied. Paste it into WhatsApp or keep it ready when you call ColorSign.", "விவரங்கள் நகலெடுக்கப்பட்டன. WhatsApp-ல் ஒட்டவும் அல்லது ColorSign-ஐ அழைக்கும்போது பயன்படுத்தவும்.");
  } catch (error) {
    console.warn("Clipboard access was denied.", error);
    briefStatus.textContent = briefCopy("Your browser blocked clipboard access. Your brief is selected; use your device’s Copy command.", "உலாவி நகலெடுப்பதைத் தடுத்தது. தேர்ந்தெடுத்த விவரங்களை உங்கள் சாதனத்தில் நகலெடுக்கவும்.");
  }
});

const revealObserver = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (!entry.isIntersecting) continue;
    const element = entry.target;
    if (!element.classList.contains("reveal-pending")) {
      revealObserver.unobserve(element);
      continue;
    }
    element.classList.remove("reveal-pending");
    animateElement(element, [{ opacity: 0, transform: "translateY(28px)" }, { opacity: 1, transform: "translateY(0)" }], {
      duration: 700, delay: Number(element.dataset.revealDelay), easing: "cubic-bezier(.16,1,.3,1)", fill: "backwards",
    });
    revealObserver.unobserve(element);
  }
}, { threshold: .08, rootMargin: "0px 0px -25px 0px" });

if (!motionPreference.matches && Element.prototype.animate) {
  const targets = document.querySelectorAll(".section-heading > *, .about > .container > .eyebrow, .about h2, .about-body > *, .project-names, .service-card, .project-card, .client-grid > li, .process-item, .review-card, .faq-layout > div:first-child, .faq-list details, .contact-copy, .contact-panel, .planner-intro, .planner-form");
  for (const element of targets) {
    if (element.getBoundingClientRect().top < window.innerHeight * .95) continue;
    const siblings = [...element.parentElement.children];
    element.dataset.revealDelay = String((siblings.indexOf(element) % 4) * 65);
    element.classList.add("reveal-pending");
    revealObserver.observe(element);
  }
}

for (const card of document.querySelectorAll(".service-card")) {
  card.addEventListener("pointermove", (event) => {
    if (motionPreference.matches || !window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
    const rect = card.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width;
    const y = (event.clientY - rect.top) / rect.height;
    card.style.setProperty("--pointer-x", `${x * 100}%`);
    card.style.setProperty("--pointer-y", `${y * 100}%`);
    card.style.setProperty("--tilt-x", `${(0.5 - y) * 2.5}deg`);
    card.style.setProperty("--tilt-y", `${(x - 0.5) * 2.5}deg`);
  });
  card.addEventListener("pointerleave", () => {
    card.style.setProperty("--tilt-x", "0deg");
    card.style.setProperty("--tilt-y", "0deg");
  });
}

motionPreference.addEventListener("change", (event) => {
  autoplayButton.hidden = event.matches;
  if (!event.matches) return;
  setAutoplay(false);
  for (const animation of activeAnimations) animation.cancel();
  for (const element of document.querySelectorAll(".reveal-pending")) element.classList.remove("reveal-pending");
  revealObserver.disconnect();
});

const progress = document.querySelector(".scroll-progress");
let scrollFramePending = false;
function updateScrollProgress() {
  const range = document.documentElement.scrollHeight - window.innerHeight;
  const fraction = range > 0 ? Math.min(1, Math.max(0, window.scrollY / range)) : 0;
  progress.style.transform = `scaleX(${fraction})`;
  scrollFramePending = false;
}
window.addEventListener("scroll", () => {
  if (scrollFramePending) return;
  scrollFramePending = true;
  window.requestAnimationFrame(updateScrollProgress);
}, { passive: true });
window.addEventListener("resize", updateScrollProgress);
updateScrollProgress();

const backToTop = document.querySelector(".back-to-top");
const heroObserver = new IntersectionObserver(([entry]) => {
  backToTop.hidden = entry.isIntersecting;
});
heroObserver.observe(document.querySelector(".hero"));
