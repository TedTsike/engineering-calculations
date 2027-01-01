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

if (library) {
  setFormulas();
  formulas.addEventListener("change", setFormulas);
  library.addEventListener("click", event => {
    if (event.target.closest("#toggle")) toggleDisciplines();
  });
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
  if (event.key === "Escape" && guide.open) {
    guide.open = false;
    guide.querySelector("summary").focus();
  } else if (event.key === "/" && !target.matches("input, textarea, select")) {
    event.preventDefault();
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

document.addEventListener("click", event => {
  if (!guide.contains(event.target)) guide.open = false;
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
