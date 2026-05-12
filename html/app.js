const root = document.documentElement;
const langToggle = document.querySelector("#langToggle");
const themeToggle = document.querySelector("#themeToggle");
const filters = document.querySelectorAll(".filter");
const graphCards = document.querySelectorAll(".graph-card");
const lightbox = document.querySelector("#graphLightbox");
const lightboxImage = document.querySelector("#lightboxImage");
const lightboxTitle = document.querySelector("#lightboxTitle");
const lightboxText = document.querySelector("#lightboxText");
const lightboxClose = document.querySelector(".lightbox-close");
const lightboxBackdrop = document.querySelector(".lightbox-backdrop");
const ASSET_VERSION = "2026-05-12-graph-metrics-2";

function setLanguage(lang) {
  root.dataset.lang = lang;
  root.lang = lang === "cs" ? "cs" : "en";
  langToggle.textContent = lang === "cs" ? "EN" : "CZ";
  localStorage.setItem("romer-audit-lang", lang);

  document.querySelectorAll("[data-en][data-cs]").forEach((node) => {
    node.textContent = node.dataset[lang];
  });
}

function setTheme(theme) {
  root.dataset.theme = theme;
  themeToggle.textContent = theme === "dark" ? "Light" : "Dark";
  localStorage.setItem("romer-audit-theme", theme);
}

langToggle.addEventListener("click", () => {
  setLanguage(root.dataset.lang === "en" ? "cs" : "en");
});

themeToggle.addEventListener("click", () => {
  setTheme(root.dataset.theme === "dark" ? "light" : "dark");
});

filters.forEach((button) => {
  button.addEventListener("click", () => {
    const selected = button.dataset.filter;
    filters.forEach((item) => item.classList.toggle("active", item === button));
    graphCards.forEach((card) => {
      const visible = selected === "all" || card.dataset.kind === selected;
      card.classList.toggle("is-hidden", !visible);
    });
  });
});

function openLightbox(card) {
  const image = card.querySelector(`img.lang-${root.dataset.lang}`) || card.querySelector("img");
  const title = card.querySelector("h3");
  const text = card.querySelector(`.lang-${root.dataset.lang}`);
  const rawSrc = image.getAttribute("src");
  const separator = rawSrc.includes("?") ? "&" : "?";
  lightboxImage.src = `${rawSrc}${separator}v=${ASSET_VERSION}`;
  lightboxImage.alt = image.alt;
  lightboxTitle.textContent = title.textContent;
  lightboxText.textContent = text ? text.textContent.trim() : "";
  lightbox.classList.add("is-open");
  lightbox.setAttribute("aria-hidden", "false");
  document.body.style.overflow = "hidden";
  lightboxClose.focus();
}

function closeLightbox() {
  lightbox.classList.remove("is-open");
  lightbox.setAttribute("aria-hidden", "true");
  document.body.style.overflow = "";
  lightboxImage.removeAttribute("src");
}

document.querySelectorAll(".graph-open").forEach((button) => {
  button.addEventListener("click", () => openLightbox(button.closest(".graph-card")));
});

lightboxClose.addEventListener("click", closeLightbox);
lightboxBackdrop.addEventListener("click", closeLightbox);

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && lightbox.classList.contains("is-open")) {
    closeLightbox();
  }
});

setLanguage(localStorage.getItem("romer-audit-lang") || "en");
setTheme(localStorage.getItem("romer-audit-theme") || "dark");
