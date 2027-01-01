// The server owns matching, ordering, form validation and all calculations.
document.documentElement.classList.add("js");
const search = document.querySelector("#q");
const guide = document.querySelector(".guide");
const library = document.querySelector(".library");
const matches = document.querySelector("#matches");
const formulas = document.querySelector("#formulas");
let timer;
let pending;

function setFormulas() {
  matches.classList.toggle("with-formulas", formulas.checked);
}

function toggleDisciplines() {
  const button = document.querySelector("#toggle");
  button.setAttribute("aria-expanded", button.getAttribute("aria-expanded") !== "true");
}

document.addEventListener("click", event => {
  if (event.target.closest("#toggle")) toggleDisciplines();
  else if (!event.target.closest("nav")) document.querySelector("#toggle").setAttribute("aria-expanded", "false");
});

if (library) {
  const modes = document.querySelectorAll(".modes button");
  modes.forEach((button, index) => button.addEventListener("click", () => {
    modes.forEach(mode => mode.setAttribute("aria-pressed", mode === button));
    matches.classList.toggle("list", index === 1);
  }));
  setFormulas();
  formulas.addEventListener("change", setFormulas);

  search.addEventListener("input", () => {
    clearTimeout(timer);
    pending?.abort();
    matches.setAttribute("aria-busy", "true");
    timer = setTimeout(refresh, 120);
  });
  search.form.addEventListener("submit", event => {
    if (!search.value.trim()) return;
    event.preventDefault();
    if (matches.hasAttribute("aria-busy")) {
      // Enter may arrive before the debounced request, or while it is in flight.
      clearTimeout(timer);
      pending?.abort();
      refresh(true);
    } else {
      matches.querySelector(".entry")?.click();
    }
  });
}

async function refresh(openFirst = false) {
  const url = new URL("/", location.origin);
  for (const [key, value] of new FormData(search.form)) {
    if (value) url.searchParams.set(key, value);
  }
  const controller = new AbortController();
  pending = controller;
  try {
    const response = await fetch(url, { signal: controller.signal });
    if (!response.ok) throw new Error("Search failed");
    const page = new DOMParser().parseFromString(await response.text(), "text/html");
    if (controller.signal.aborted) return;
    const nav = library.querySelector("nav");
    const expanded = nav.querySelector("#toggle").getAttribute("aria-expanded");
    nav.replaceWith(page.querySelector("nav"));
    library.querySelector("#toggle").setAttribute("aria-expanded", expanded);
    matches.replaceChildren(...page.querySelector("#matches").children);
    document.querySelector("#count").textContent = page.querySelector("#count").textContent;
    const scope = document.querySelector(".scope");
    if (scope) scope.href = page.querySelector(".scope").href;
    renderFavorites();
    history.replaceState(null, "", url);
    matches.removeAttribute("aria-busy");
    if (openFirst) matches.querySelector(".entry")?.click();
  } catch (error) {
    if (!controller.signal.aborted) location.assign(url);
  }
}

document.addEventListener("keydown", event => {
  if (event.altKey || event.metaKey || event.ctrlKey || event.isComposing) return;
  const target = event.target;
  const menu = document.querySelector("details[open]");
  const toggle = document.querySelector("#toggle");
  if (event.key === "Escape" && menu) {
    menu.open = false;
    menu.querySelector("summary").focus();
  } else if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
    toggleDisciplines();
    toggle.focus();
  } else if (event.key === "/" && !target.matches("input, textarea, select")) {
    event.preventDefault();
    toggle.setAttribute("aria-expanded", "false");
    if (menu) menu.open = false;
    search.focus();
    search.select();
  } else if (library && (target === search || target.matches(".entry"))) {
    if (event.key === "Escape") {
      event.preventDefault();
      search.focus();
      search.value = "";
      search.dispatchEvent(new Event("input"));
    } else if (["ArrowUp", "ArrowDown"].includes(event.key) && !matches.hasAttribute("aria-busy")) {
      const entries = [search, ...matches.querySelectorAll(".entry")];
      const next = entries.indexOf(target) + (event.key === "ArrowDown" ? 1 : -1);
      if (entries[next]) {
        event.preventDefault();
        entries[next].focus();
      }
    }
  }
});

// Store calculator identifiers and labels only, never values or queries.
const saved = document.querySelector(".saved");
const storageKey = "engineering-toolbox.favorites";
let favorites = new Map();
let persistent = true;

function renderFavorites() {
  document.querySelector("#saved-count").textContent = favorites.size;
  const links = document.querySelector("#saved-links");
  links.replaceChildren();
  for (const [slug, title] of favorites) {
    const link = document.createElement("a");
    link.href = "/calculator/" + encodeURIComponent(slug);
    link.textContent = title;
    links.append(link);
  }
  if (!favorites.size) links.textContent = "Select the star on a calculator to save it here.";
  if (!persistent) links.append(" Storage unavailable. Favorites are temporary.");
  document.querySelectorAll(".favorite").forEach(button => {
    button.setAttribute("aria-pressed", favorites.has(button.dataset.slug));
  });
}

function loadFavorites() {
  try {
    const entries = JSON.parse(localStorage.getItem(storageKey) || "[]");
    favorites = new Map(entries.filter(([slug, title]) =>
      typeof slug === "string" && /^[a-z0-9-]+$/.test(slug) && typeof title === "string"));
  } catch {
    persistent = false;
  }
  renderFavorites();
}

loadFavorites();
window.addEventListener("storage", event => {
  if (!event.key || event.key === storageKey) loadFavorites();
});
window.addEventListener("pageshow", event => {
  if (event.persisted && persistent) loadFavorites();
});

document.addEventListener("click", event => {
  for (const menu of [guide, saved]) {
    if (!menu.contains(event.target)) menu.open = false;
  }
  const button = event.target.closest(".favorite");
  if (!button) return;
  const {slug, title} = button.dataset;
  if (favorites.has(slug)) favorites.delete(slug);
  else favorites.set(slug, title);
  try {
    localStorage.setItem(storageKey, JSON.stringify([...favorites]));
  } catch {
    persistent = false;
  }
  renderFavorites();
});

// A preview uses the same validated POST as Calculate. Never move focus while typing.
const inputs = document.querySelector("#inputs");
if (inputs) {
  const output = document.querySelector("#output");
  const stale = document.querySelector("#stale");
  const error = document.querySelector(".error");
  const panel = document.querySelector(".results");
  let previewTimer;
  let preview;

  function cancelPreview() {
    clearTimeout(previewTimer);
    preview?.abort();
  }

  async function calculate(explicit) {
    cancelPreview();
    const controller = new AbortController();
    preview = controller;
    try {
      const response = await fetch(inputs.action, {
        method: "POST", body: new URLSearchParams(new FormData(inputs)),
        signal: controller.signal
      });
      if (!response.ok && response.status !== 400) throw new Error();
      const page = new DOMParser().parseFromString(await response.text(), "text/html");
      if (controller.signal.aborted) return;
      output.replaceChildren(...page.querySelector("#output").childNodes);
      output.hidden = false;
      stale.hidden = true;
      error.textContent = page.querySelector(".error").textContent;
      error.hidden = response.ok;
      if (explicit) (response.ok ? panel : error).focus();
    } catch {
      if (controller.signal.aborted) return;
      if (explicit) inputs.submit();
      else stale.textContent = "Preview unavailable. Select Calculate to retry.";
    }
  }

  // Browsers may restore edited fields on a history navigation.
  window.addEventListener("pageshow", () => {
    if ([...inputs.querySelectorAll("input")].some(field => field.value !== field.defaultValue)) {
      inputs.dispatchEvent(new Event("input"));
    }
  });
  if (!error.hidden) error.focus();
  else if (panel.dataset.state === "submitted") panel.focus();
  inputs.addEventListener("input", () => {
    cancelPreview();
    error.hidden = output.hidden = true;
    stale.hidden = false;
    if (!inputs.checkValidity()) {
      stale.textContent = "Complete every field with a number.";
      return;
    }
    stale.textContent = "Updating results…";
    previewTimer = setTimeout(() => calculate(false), 320);
  });
  inputs.addEventListener("submit", event => {
    event.preventDefault();
    calculate(true);
  });
}
