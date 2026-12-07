// Loaded as a module: strict mode, and nothing leaks into the global scope.

const PAGE_SIZE = 20;
const SEARCH_DELAY_MS = 300;

const elements = {
  form: document.querySelector("#filters"),
  query: document.querySelector("#query"),
  city: document.querySelector("#city"),
  status: document.querySelector("#status"),
  jobs: document.querySelector("#jobs"),
  more: document.querySelector("#more"),
  retry: document.querySelector("#retry"),
};

const dateFormat = new Intl.DateTimeFormat("en-IN", {
  day: "numeric", month: "short", year: "numeric", timeZone: "UTC",
});

const state = { page: 1, request: null };

// --- Utilities ---

/** Run `fn` only after calls have stopped for `delayMs`. */
function debounce(fn, delayMs) {
  let timer;
  const debounced = (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delayMs);
  };
  debounced.cancel = () => clearTimeout(timer);
  return debounced;
}

// --- Data ---

async function fetchJobs(params = {}, { signal } = {}) {
  const response = await fetch(`/jobs?${new URLSearchParams(params)}`, { signal });
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return { jobs: await response.json(), total: Number(response.headers.get("X-Total-Count")) };
}

// --- Rendering ---

function createElement(tag, props = {}) {
  // Text is set with textContent, never innerHTML, so job data can't inject markup.
  return Object.assign(document.createElement(tag), props);
}

function createJobCard({ title, company, city, experience, posted_on: postedOn, url }) {
  const link = createElement("a", {
    textContent: "View job",
    href: url,
    target: "_blank",
    rel: "noopener noreferrer",
    ariaLabel: `View job: ${title} at ${company}`,
  });

  const card = createElement("li", { className: "job" });
  card.append(
    createElement("h2", { textContent: title }),
    createElement("p", { textContent: `${company} · ${city}` }),
    createElement("p", { textContent: `${experience} · Posted ${dateFormat.format(new Date(postedOn))}` }),
    link,
  );
  return card;
}

function setStatus(message, { canLoadMore = false, canRetry = false } = {}) {
  elements.status.textContent = message;
  elements.more.hidden = !canLoadMore;
  elements.retry.hidden = !canRetry;
}

// --- Actions ---

/** Show the first page for the current filters, or add the next one. */
async function showJobs({ append = false } = {}) {
  // Cancel the previous request so a slow, old reply can't overwrite a newer one.
  state.request?.abort();
  const request = new AbortController();
  state.request = request;

  const page = append ? state.page + 1 : 1;
  if (!append) elements.jobs.replaceChildren();
  setStatus("Loading jobs…");

  try {
    const { jobs, total } = await fetchJobs(
      { q: elements.query.value, city: elements.city.value, page, per_page: PAGE_SIZE },
      { signal: request.signal },
    );
    state.page = page;
    elements.jobs.append(...jobs.map(createJobCard));

    const shown = elements.jobs.children.length;
    setStatus(
      total ? `Showing ${shown} of ${total} jobs` : "No jobs match. Try another search or city.",
      { canLoadMore: shown < total },
    );
  } catch (error) {
    if (error.name === "AbortError") return;
    console.error(error);
    setStatus("Couldn't load jobs. Check your connection and try again.", { canRetry: true });
  }
}

/** Fill the dropdown with the cities that actually have fresher jobs. */
async function loadCities() {
  if (elements.city.options.length > 1) return;
  try {
    const { jobs } = await fetchJobs();
    const cities = [...new Set(jobs.map((job) => job.city))].sort();
    elements.city.append(...cities.map((city) => new Option(city, city)));
  } catch (error) {
    // The job list still works without the dropdown; "Try again" reloads it.
    console.error(error);
  }
}

// --- Events ---

const searchWhenTypingStops = debounce(() => showJobs(), SEARCH_DELAY_MS);

/** Search immediately, dropping any search still waiting on the timer. */
function searchNow() {
  searchWhenTypingStops.cancel();
  showJobs();
}

elements.query.addEventListener("input", () => {
  // The visible results are about to change, so don't offer more of them.
  elements.more.hidden = true;
  searchWhenTypingStops();
});
elements.city.addEventListener("change", searchNow);
elements.form.addEventListener("submit", (event) => {
  event.preventDefault();
  searchNow(); // Pressing Enter skips the wait.
});
elements.more.addEventListener("click", () => showJobs({ append: true }));
elements.retry.addEventListener("click", () => {
  loadCities();
  searchNow();
});

loadCities();
showJobs();
